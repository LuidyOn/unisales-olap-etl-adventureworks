"""
DAG b3_cotacoes_incremental
===========================

Carga incremental das cotações de fechamento ajustadas das cinco empresas
analisadas (VALE3, PETR4, VIVT3, SMFT3 e MGLU3), obtidas do Yahoo Finance
(biblioteca yfinance), para o DW financeiro (banco b3, schema dw).

Agendamento: dias úteis às 19h (America/Sao_Paulo), depois do pregão.

Fluxo:

    prepare_structures >> extract_cotacoes >> load_cotacoes >> validate_load >> update_control

Incrementalidade:
- dw.etl_control guarda, por ticker, o último pregão carregado com sucesso;
- cada execução busca da data (último pregão - dias_reconferencia) até hoje e
  faz UPSERT por (empresa, data), registrando quantas cotações foram inseridas,
  atualizadas (revisões da série ajustada) e mantidas sem alteração;
- a janela de reconferência cobre revisões recentes; o parâmetro
  recarga_completa=true refaz toda a série desde 2023 (proventos alteram todo o
  histórico ajustado);
- sem pregão novo (feriado, fim de semana), a execução termina com zero inserções;
- falha de conexão ou resposta inválida do yfinance interrompe a DAG antes da
  atualização do controle, que só avança após a validação da carga.
"""

from __future__ import annotations

import logging
from datetime import timedelta

import pendulum
from airflow.sdk import Param, dag, task

from b3.comum import agora, criar_estruturas, get_hook, sql_load_dim_data
from b3.fontes import COLUNAS_COTACAO, DATA_INICIAL_COTACOES, TICKERS, coletar_cotacoes, validar_cotacoes

log = logging.getLogger("airflow.task")

PROCESS_NAME = "b3_cotacoes_incremental"

SQL_GET_CONTROL = """
SELECT chave, ultima_data_pregao
FROM dw.etl_control
WHERE process_name = %(process_name)s
"""

SQL_LOAD_DIM_DATA = sql_load_dim_data("SELECT data_pregao AS d FROM stg.cotacao")

# Compara a staging com a fato antes do UPSERT para registrar o que será
# inserido, atualizado ou mantido.
SQL_CONTAR_DIFERENCAS = """
WITH s AS (
    SELECT e.empresa_key, TO_CHAR(c.data_pregao, 'YYYYMMDD')::INTEGER AS data_key, c.fechamento_ajustado
    FROM stg.cotacao c
    JOIN dw.dim_empresa e ON e.ticker = c.ticker
)
SELECT COUNT(*) FILTER (WHERE f.empresa_key IS NULL)                                                         AS novos,
       COUNT(*) FILTER (WHERE f.empresa_key IS NOT NULL AND f.fechamento_ajustado <> s.fechamento_ajustado) AS alterados,
       COUNT(*) FILTER (WHERE f.empresa_key IS NOT NULL AND f.fechamento_ajustado = s.fechamento_ajustado)  AS inalterados
FROM s
LEFT JOIN dw.fact_cotacao_diaria f ON f.empresa_key = s.empresa_key AND f.data_key = s.data_key
"""

# UPSERT por (empresa, data). Linhas iguais não são tocadas (WHERE ... IS DISTINCT FROM).
SQL_UPSERT_FACT = """
INSERT INTO dw.fact_cotacao_diaria (empresa_key, data_key, fechamento_ajustado, data_coleta)
SELECT e.empresa_key, TO_CHAR(c.data_pregao, 'YYYYMMDD')::INTEGER, c.fechamento_ajustado, c.data_coleta
FROM stg.cotacao c
JOIN dw.dim_empresa e ON e.ticker = c.ticker
ON CONFLICT (empresa_key, data_key) DO UPDATE
SET fechamento_ajustado = EXCLUDED.fechamento_ajustado,
    data_coleta         = EXCLUDED.data_coleta
WHERE dw.fact_cotacao_diaria.fechamento_ajustado IS DISTINCT FROM EXCLUDED.fechamento_ajustado
"""

# Cada consulta deve devolver 0; caso contrário a task validate_load falha.
SQL_VALIDATIONS = {
    "tickers da staging sem cadastro em dim_empresa": """
        SELECT COUNT(DISTINCT c.ticker)
        FROM stg.cotacao c
        LEFT JOIN dw.dim_empresa e ON e.ticker = c.ticker
        WHERE e.empresa_key IS NULL
    """,
    "cotacoes da staging ausentes ou diferentes na fato": """
        SELECT COUNT(*)
        FROM stg.cotacao c
        JOIN dw.dim_empresa e ON e.ticker = c.ticker
        LEFT JOIN dw.fact_cotacao_diaria f
               ON f.empresa_key = e.empresa_key
              AND f.data_key = TO_CHAR(c.data_pregao, 'YYYYMMDD')::INTEGER
        WHERE f.empresa_key IS NULL OR f.fechamento_ajustado <> c.fechamento_ajustado
    """,
    "linhas da fato sem dimensao correspondente": """
        SELECT COUNT(*)
        FROM dw.fact_cotacao_diaria f
        LEFT JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
        LEFT JOIN dw.dim_data d    ON d.data_key = f.data_key
        WHERE e.empresa_key IS NULL OR d.data_key IS NULL
    """,
    "cotacoes nao positivas, futuras ou em fim de semana": """
        SELECT COUNT(*)
        FROM dw.fact_cotacao_diaria f
        JOIN dw.dim_data d ON d.data_key = f.data_key
        WHERE f.fechamento_ajustado <= 0
           OR d.data > CURRENT_DATE
           OR EXTRACT(ISODOW FROM d.data) IN (6, 7)
    """,
}

SQL_CONTROL_RESET_RUN = """
UPDATE dw.etl_control
SET last_run_at = %(agora)s, last_rows_processed = 0
WHERE process_name = %(process_name)s
"""

# O último pregão só avança (GREATEST) e somente depois da validação.
SQL_CONTROL_UPSERT = """
INSERT INTO dw.etl_control (process_name, chave, ultima_data_pregao, last_run_at, last_rows_processed)
SELECT %(process_name)s, ticker, MAX(data_pregao), %(agora)s, COUNT(*)
FROM stg.cotacao
GROUP BY ticker
ON CONFLICT (process_name, chave) DO UPDATE
SET ultima_data_pregao  = GREATEST(dw.etl_control.ultima_data_pregao, EXCLUDED.ultima_data_pregao),
    last_run_at         = EXCLUDED.last_run_at,
    last_rows_processed = EXCLUDED.last_rows_processed
"""

SQL_CONTROL_LISTAR = """
SELECT chave, ultima_data_pregao, last_rows_processed
FROM dw.etl_control
WHERE process_name = %(process_name)s
ORDER BY chave
"""


@dag(
    dag_id="b3_cotacoes_incremental",
    description="Cotações ajustadas (Yahoo Finance) das empresas B3 -> DW financeiro, carga incremental",
    schedule="0 19 * * 1-5",
    start_date=pendulum.datetime(2026, 1, 1, tz="America/Sao_Paulo"),
    catchup=False,
    max_active_runs=1,
    params={
        "dias_reconferencia": Param(
            30, type="integer", minimum=0,
            description="Dias anteriores ao último pregão carregado que são reconferidos em cada execução",
        ),
        "recarga_completa": Param(
            False, type="boolean",
            description="Refaz toda a série desde 2023 (use após proventos que alterem o histórico ajustado)",
        ),
    },
    tags=["unisales", "b3", "etl", "cotacoes"],
    doc_md=__doc__,
)
def b3_cotacoes_incremental():

    @task
    def prepare_structures() -> None:
        """Garante DW e staging (scripts idempotentes) e esvazia stg.cotacao."""
        hook = get_hook()
        criar_estruturas(hook)
        hook.run("TRUNCATE TABLE stg.cotacao")
        log.info("Estruturas verificadas e stg.cotacao esvaziada.")

    @task
    def extract_cotacoes(params: dict | None = None) -> int:
        """Busca no yfinance as cotações novas (mais a janela de reconferência) de cada ticker e grava na staging."""
        hook = get_hook()
        inicio_execucao = agora()
        dias = int(params["dias_reconferencia"])
        recarga = bool(params["recarga_completa"])
        controle = dict(hook.get_records(SQL_GET_CONTROL, parameters={"process_name": PROCESS_NAME}))
        hoje = inicio_execucao.date()
        log.info("Execução iniciada às %s (America/Sao_Paulo).", inicio_execucao)

        total = 0
        for ticker in TICKERS:
            ultimo_pregao = controle.get(ticker)
            if recarga or ultimo_pregao is None:
                inicio = DATA_INICIAL_COTACOES
                motivo = "recarga completa" if recarga else "carga inicial"
            else:
                inicio = ultimo_pregao - timedelta(days=dias)
                motivo = f"incremental: último pregão carregado {ultimo_pregao}, reconferência de {dias} dias"
            registros = coletar_cotacoes(ticker, inicio, hoje, inicio_execucao)
            validar_cotacoes(registros, ticker, inicio, hoje)
            hook.insert_rows(
                "stg.cotacao",
                [tuple(r[coluna] for coluna in COLUNAS_COTACAO) for r in registros],
                target_fields=COLUNAS_COTACAO,
                executemany=True,
            )
            log.info("%s: %s cotações consultadas de %s a %s (%s).", ticker, len(registros), inicio, hoje, motivo)
            total += len(registros)
        log.info("%s cotações consultadas no total.", total)
        return total

    @task
    def load_cotacoes() -> dict:
        """UPSERT de dim_data e fact_cotacao_diaria a partir da staging, com contagem do que mudou."""
        hook = get_hook()
        hook.run(SQL_LOAD_DIM_DATA)
        novos, alterados, inalterados = hook.get_first(SQL_CONTAR_DIFERENCAS)
        afetadas = hook.run(SQL_UPSERT_FACT, handler=lambda cursor: cursor.rowcount)
        log.info(
            "fact_cotacao_diaria: %s inseridas, %s atualizadas, %s inalteradas (%s linhas afetadas pelo UPSERT).",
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
        total = hook.get_first("SELECT COUNT(*) FROM dw.fact_cotacao_diaria")[0]
        log.info("Carga validada. fact_cotacao_diaria possui %s registros.", total)

    @task
    def update_control() -> None:
        """Registra a execução e avança o último pregão de cada ticker (somente após a validação)."""
        hook = get_hook()
        momento = agora()
        parametros = {"process_name": PROCESS_NAME, "agora": momento}
        hook.run(SQL_CONTROL_RESET_RUN, parameters=parametros)
        hook.run(SQL_CONTROL_UPSERT, parameters=parametros)
        for chave, ultimo_pregao, processadas in hook.get_records(SQL_CONTROL_LISTAR, parameters=parametros):
            log.info("Controle %s: último pregão = %s | cotações processadas nesta execução = %s", chave, ultimo_pregao, processadas)
        log.info("Execução concluída com sucesso às %s.", momento)

    (
        prepare_structures()
        >> extract_cotacoes()
        >> load_cotacoes()
        >> validate_load()
        >> update_control()
    )


b3_cotacoes_incremental()
