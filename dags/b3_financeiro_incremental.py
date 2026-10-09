"""
DAG b3_financeiro_incremental
=============================

Carga incremental das demonstrações financeiras anuais (DFP consolidada) das
cinco empresas analisadas, a partir do Portal de Dados Abertos da CVM, para o
DW financeiro (banco b3, schema dw).

Agendamento: toda segunda-feira às 7h (America/Sao_Paulo).

Fluxo:

    prepare_structures >> check_cvm_updates >> extract_financeiro
        >> load_financeiro >> validate_load >> update_control

Incrementalidade e retificações:
- a CVM publica um arquivo por ano (dfp_cia_aberta_AAAA.zip), substituído quando
  há novas entregas ou retificações; check_cvm_updates consulta os cabeçalhos
  HTTP (Last-Modified, ETag e tamanho) de cada ano desde 2023 e compara com a
  versão registrada em dw.etl_control na última carga bem-sucedida;
- somente arquivos novos ou alterados são baixados e processados; dentro deles
  usa-se a maior VERSAO da DFP de cada empresa (retificação = versão maior);
- o UPSERT por (empresa, exercício) altera apenas linhas cuja versão ou cujos
  valores mudaram, registrando inseridas, atualizadas e inalteradas;
- o arquivo do ano corrente só gera linhas quando contém DFPs de 31/12 do
  exercício encerrado; um exercício em andamento nunca é tratado como anual;
- o controle só é atualizado após a validação; forcar_reprocessamento=true
  ignora as versões registradas e reprocessa todos os anos.
"""

from __future__ import annotations

import logging

import pendulum
from airflow.sdk import Param, dag, task

from b3.comum import DATA_DIR, agora, criar_estruturas, get_hook, sql_load_dim_data
from b3.fontes import (
    COLUNAS_FINANCEIRO,
    PRIMEIRO_EXERCICIO,
    baixar_dfp,
    extrair_fundamentos,
    validar_fundamentos,
    verificar_arquivo_cvm,
)

log = logging.getLogger("airflow.task")

PROCESS_NAME = "b3_financeiro_incremental"

SQL_GET_CONTROL = """
SELECT chave, versao_arquivo_fonte
FROM dw.etl_control
WHERE process_name = %(process_name)s
"""

SQL_LOAD_DIM_DATA = sql_load_dim_data("SELECT dt_refer AS d FROM stg.financeiro_anual")

MEDIDAS = (
    "receita_liquida", "resultado_operacional", "lucro_liquido", "ativo_total",
    "passivo_circulante", "passivo_nao_circulante", "patrimonio_liquido",
)
_COLS_FATO = ", ".join(f"f.{m}" for m in MEDIDAS)
_COLS_STG = ", ".join(f"s.{m}" for m in MEDIDAS)
_COLS_EXCLUDED = ", ".join(f"EXCLUDED.{m}" for m in MEDIDAS)
_COLS_ATUAIS = ", ".join(f"dw.fact_financeiro_anual.{m}" for m in MEDIDAS)
_SET_MEDIDAS = ",\n    ".join(f"{m} = EXCLUDED.{m}" for m in MEDIDAS)

# Compara staging e fato (versão + valores) antes do UPSERT.
SQL_CONTAR_DIFERENCAS = f"""
SELECT COUNT(*) FILTER (WHERE f.empresa_key IS NULL)                                                          AS novos,
       COUNT(*) FILTER (WHERE f.empresa_key IS NOT NULL
                          AND (f.versao, {_COLS_FATO}) IS DISTINCT FROM (s.versao, {_COLS_STG}))             AS alterados,
       COUNT(*) FILTER (WHERE f.empresa_key IS NOT NULL
                          AND (f.versao, {_COLS_FATO}) IS NOT DISTINCT FROM (s.versao, {_COLS_STG}))         AS inalterados
FROM stg.financeiro_anual s
JOIN dw.dim_empresa e ON e.ticker = s.ticker
LEFT JOIN dw.fact_financeiro_anual f ON f.empresa_key = e.empresa_key AND f.exercicio = s.exercicio
"""

# UPSERT por (empresa, exercício); linhas idênticas não são tocadas.
SQL_UPSERT_FACT = f"""
INSERT INTO dw.fact_financeiro_anual (
    empresa_key, data_key, exercicio, dt_refer, versao,
    {", ".join(MEDIDAS)}, fonte_arquivo, data_coleta)
SELECT e.empresa_key, TO_CHAR(s.dt_refer, 'YYYYMMDD')::INTEGER, s.exercicio, s.dt_refer, s.versao,
       {_COLS_STG}, s.fonte_arquivo, s.data_coleta
FROM stg.financeiro_anual s
JOIN dw.dim_empresa e ON e.ticker = s.ticker
ON CONFLICT (empresa_key, exercicio) DO UPDATE
SET data_key      = EXCLUDED.data_key,
    dt_refer      = EXCLUDED.dt_refer,
    versao        = EXCLUDED.versao,
    {_SET_MEDIDAS},
    fonte_arquivo = EXCLUDED.fonte_arquivo,
    data_coleta   = EXCLUDED.data_coleta
WHERE (dw.fact_financeiro_anual.versao, {_COLS_ATUAIS}) IS DISTINCT FROM (EXCLUDED.versao, {_COLS_EXCLUDED})
"""

SQL_VALIDATIONS = {
    "tickers da staging sem cadastro em dim_empresa": """
        SELECT COUNT(DISTINCT s.ticker)
        FROM stg.financeiro_anual s
        LEFT JOIN dw.dim_empresa e ON e.ticker = s.ticker
        WHERE e.empresa_key IS NULL
    """,
    "demonstracoes da staging ausentes ou diferentes na fato": f"""
        SELECT COUNT(*)
        FROM stg.financeiro_anual s
        JOIN dw.dim_empresa e ON e.ticker = s.ticker
        LEFT JOIN dw.fact_financeiro_anual f ON f.empresa_key = e.empresa_key AND f.exercicio = s.exercicio
        WHERE f.empresa_key IS NULL
           OR (f.versao, {_COLS_FATO}) IS DISTINCT FROM (s.versao, {_COLS_STG})
    """,
    "linhas da fato sem dimensao correspondente": """
        SELECT COUNT(*)
        FROM dw.fact_financeiro_anual f
        LEFT JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
        LEFT JOIN dw.dim_data d    ON d.data_key = f.data_key
        WHERE e.empresa_key IS NULL OR d.data_key IS NULL
    """,
    "exercicios com data de referencia fora de 31/12 ou futuros": """
        SELECT COUNT(*)
        FROM dw.fact_financeiro_anual
        WHERE dt_refer <> MAKE_DATE(exercicio, 12, 31)
           OR exercicio >= EXTRACT(YEAR FROM CURRENT_DATE)
    """,
    "denominadores zerados (receita, ativo ou patrimonio liquido)": """
        SELECT COUNT(*)
        FROM dw.fact_financeiro_anual
        WHERE receita_liquida = 0 OR ativo_total = 0 OR patrimonio_liquido = 0
    """,
}

SQL_CONTROL_UPSERT = """
INSERT INTO dw.etl_control (process_name, chave, versao_arquivo_fonte, last_run_at, last_rows_processed)
VALUES (%(process_name)s, %(chave)s, %(versao)s, %(agora)s, %(linhas)s)
ON CONFLICT (process_name, chave) DO UPDATE
SET versao_arquivo_fonte = EXCLUDED.versao_arquivo_fonte,
    last_run_at          = EXCLUDED.last_run_at,
    last_rows_processed  = EXCLUDED.last_rows_processed
"""


@dag(
    dag_id="b3_financeiro_incremental",
    description="Demonstrações anuais (DFP/CVM) das empresas B3 -> DW financeiro, carga incremental semanal",
    schedule="0 7 * * 1",
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Sao_Paulo"),
    catchup=False,
    max_active_runs=1,
    params={
        "forcar_reprocessamento": Param(
            False, type="boolean",
            description="Ignora as versões de arquivo registradas e reprocessa todos os anos",
        ),
    },
    tags=["unisales", "b3", "etl", "cvm"],
    doc_md=__doc__,
)
def b3_financeiro_incremental():

    @task
    def prepare_structures() -> None:
        """Garante DW e staging (scripts idempotentes) e esvazia stg.financeiro_anual."""
        hook = get_hook()
        criar_estruturas(hook)
        hook.run("TRUNCATE TABLE stg.financeiro_anual")
        log.info("Estruturas verificadas e stg.financeiro_anual esvaziada.")

    @task
    def check_cvm_updates(params: dict | None = None) -> list[dict]:
        """Compara a versão publicada de cada arquivo anual da CVM com a registrada no controle."""
        hook = get_hook()
        forcar = bool(params["forcar_reprocessamento"])
        registrados = dict(hook.get_records(SQL_GET_CONTROL, parameters={"process_name": PROCESS_NAME}))
        momento = agora()
        log.info("Execução iniciada às %s (America/Sao_Paulo).", momento)

        pendentes = []
        for ano in range(PRIMEIRO_EXERCICIO, momento.year + 1):
            versao = verificar_arquivo_cvm(ano)
            if versao is None:
                log.info("DFP %s: arquivo ainda não publicado pela CVM.", ano)
                continue
            if not forcar and registrados.get(str(ano)) == versao:
                log.info("DFP %s: sem alteração desde a última carga (%s).", ano, versao)
                continue
            situacao = "reprocessamento forçado" if forcar else ("arquivo novo" if str(ano) not in registrados else "arquivo alterado")
            log.info("DFP %s: %s (versão publicada: %s).", ano, situacao, versao)
            pendentes.append({"ano": ano, "versao_fonte": versao})
        log.info("%s arquivo(s) da CVM a processar.", len(pendentes))
        return pendentes

    @task
    def extract_financeiro(pendentes: list[dict]) -> int:
        """Baixa os arquivos pendentes, extrai as contas das cinco empresas e grava na staging."""
        if not pendentes:
            log.info("Nenhum arquivo novo ou alterado; a staging permanece vazia.")
            return 0
        hook = get_hook()
        momento = agora()
        pasta = DATA_DIR / "cvm"
        total = 0
        for item in pendentes:
            ano = item["ano"]
            zip_path = baixar_dfp(ano, pasta)
            try:
                tamanho = zip_path.stat().st_size
                registros = extrair_fundamentos(zip_path, ano, momento)
                validar_fundamentos(registros, ano)
                if registros:
                    hook.insert_rows(
                        "stg.financeiro_anual",
                        [tuple(r[coluna] for coluna in COLUNAS_FINANCEIRO) for r in registros],
                        target_fields=COLUNAS_FINANCEIRO,
                        executemany=True,
                    )
                log.info("DFP %s: %s empresa(s) com demonstração do exercício (%s, %s bytes).", ano, len(registros), zip_path.name, tamanho)
                total += len(registros)
            finally:
                zip_path.unlink(missing_ok=True)   # o arquivo é transitório; não fica no repositório
        log.info("%s demonstração(ões) extraída(s) no total.", total)
        return total

    @task
    def load_financeiro() -> dict:
        """UPSERT de dim_data e fact_financeiro_anual a partir da staging, com contagem do que mudou."""
        hook = get_hook()
        hook.run(SQL_LOAD_DIM_DATA)
        novos, alterados, inalterados = hook.get_first(SQL_CONTAR_DIFERENCAS)
        afetadas = hook.run(SQL_UPSERT_FACT, handler=lambda cursor: cursor.rowcount)
        log.info(
            "fact_financeiro_anual: %s inseridas, %s atualizadas, %s inalteradas (%s linhas afetadas pelo UPSERT).",
            novos, alterados, inalterados, afetadas,
        )
        if afetadas != novos + alterados:
            raise ValueError(f"Linhas afetadas ({afetadas}) diferem de inseridas + atualizadas ({novos + alterados})")
        return {"inseridas": novos, "atualizadas": alterados, "inalteradas": inalterados}

    @task
    def validate_load() -> None:
        """Verifica a carga; qualquer resultado diferente de zero falha a task."""
        hook = get_hook()
        erros = []
        for descricao, sql in SQL_VALIDATIONS.items():
            valor = hook.get_first(sql)[0]
            log.info("Validação '%s': %s", descricao, valor)
            if valor != 0:
                erros.append(f"{descricao}: {valor}")
        if erros:
            raise ValueError("Validação da carga falhou -> " + "; ".join(erros))
        total = hook.get_first("SELECT COUNT(*) FROM dw.fact_financeiro_anual")[0]
        log.info("Carga validada. fact_financeiro_anual possui %s registros.", total)

    @task
    def update_control(pendentes: list[dict]) -> None:
        """Registra, por arquivo processado, a versão publicada pela CVM (somente após a validação)."""
        hook = get_hook()
        momento = agora()
        for item in pendentes:
            linhas = hook.get_first(
                "SELECT COUNT(*) FROM stg.financeiro_anual WHERE exercicio = %(ano)s", parameters={"ano": item["ano"]}
            )[0]
            hook.run(SQL_CONTROL_UPSERT, parameters={
                "process_name": PROCESS_NAME, "chave": str(item["ano"]), "versao": item["versao_fonte"],
                "agora": momento, "linhas": linhas,
            })
            log.info("Controle DFP %s: versão %s registrada; %s demonstração(ões) processada(s).", item["ano"], item["versao_fonte"], linhas)
        if not pendentes:
            log.info("Nenhum arquivo processado; controle inalterado.")
        log.info("Execução concluída com sucesso às %s.", momento)

    preparar = prepare_structures()
    pendentes = check_cvm_updates()
    extracao = extract_financeiro(pendentes)
    carga = load_financeiro()
    validacao = validate_load()
    controle = update_control(pendentes)

    preparar >> pendentes
    extracao >> carga >> validacao >> controle


b3_financeiro_incremental()
