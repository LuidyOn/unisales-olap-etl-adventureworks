"""
Funções de extração do domínio B3, adaptadas do projeto Dashboard Analítico P1
(src/etl.py), cujas regras já foram validadas:

- demonstrações financeiras anuais consolidadas (DFP) do Portal de Dados Abertos
  da CVM: data de referência 31/12, maior versão entregue, ORDEM_EXERC = ÚLTIMO,
  conferência do código e da descrição de cada conta e conversão da escala
  monetária para R$ milhões;
- cotações de fechamento ajustadas por proventos e desdobramentos, do Yahoo
  Finance, por meio da biblioteca yfinance (auto_adjust=True).

Adaptações para o Airflow: leitura dos CSVs da CVM em blocos (menor uso de
memória no container), verificação de versão do arquivo por requisição HEAD,
empresa ainda sem DFP do exercício é ignorada em vez de interromper a carga,
e as funções devolvem listas de dicionários prontas para a staging.
"""

from __future__ import annotations

import logging
import math
import shutil
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

log = logging.getLogger("airflow.task")

TICKERS = ("VALE3", "PETR4", "VIVT3", "SMFT3", "MGLU3")
CD_CVM = {
    "VALE3": "004170",
    "PETR4": "009512",
    "VIVT3": "017671",
    "SMFT3": "024260",
    "MGLU3": "022470",
}
PRIMEIRO_EXERCICIO = 2023                  # primeiro exercício anual carregado no DW
DATA_INICIAL_COTACOES = date(2023, 1, 1)   # início da série de cotações
URL_DFP = "https://dados.cvm.gov.br/dados/CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_{ano}.zip"
CABECALHOS_HTTP = {"User-Agent": "Mozilla/5.0"}

# conta CVM -> (coluna no DW, descrição esperada, demonstração em que a conta aparece)
CONTAS = {
    "3.01": ("receita_liquida", "RECEITA DE VENDA DE BENS E/OU SERVICOS", "DRE"),
    "3.05": ("resultado_operacional", "RESULTADO ANTES DO RESULTADO FINANCEIRO E DOS TRIBUTOS", "DRE"),
    "3.11": ("lucro_liquido", "LUCRO/PREJUIZO CONSOLIDADO DO PERIODO", "DRE"),
    "1": ("ativo_total", "ATIVO TOTAL", "BPA"),
    "2.01": ("passivo_circulante", "PASSIVO CIRCULANTE", "BPP"),
    "2.02": ("passivo_nao_circulante", "PASSIVO NAO CIRCULANTE", "BPP"),
    "2.03": ("patrimonio_liquido", "PATRIMONIO LIQUIDO CONSOLIDADO", "BPP"),
}
COLUNAS_OBRIGATORIAS = {
    "CD_CVM", "DENOM_CIA", "DT_REFER", "VERSAO", "ORDEM_EXERC",
    "CD_CONTA", "DS_CONTA", "VL_CONTA", "MOEDA", "ESCALA_MOEDA",
}
COLUNAS_FINANCEIRO = [
    "ticker", "cd_cvm", "exercicio", "dt_refer", "versao",
    "receita_liquida", "resultado_operacional", "lucro_liquido", "ativo_total",
    "passivo_circulante", "passivo_nao_circulante", "patrimonio_liquido",
    "fonte_arquivo", "data_coleta",
]
COLUNAS_COTACAO = ["ticker", "data_pregao", "fechamento_ajustado", "data_coleta"]


def normalizar_texto(valor: object) -> str:
    texto = unicodedata.normalize("NFKD", str(valor))
    texto = texto.encode("ascii", "ignore").decode("ascii")
    return " ".join(texto.upper().split())


# -----------------------------------------------------------------------------
# CVM - demonstrações financeiras anuais (DFP)
# -----------------------------------------------------------------------------

def verificar_arquivo_cvm(ano: int) -> str | None:
    """
    Faz uma requisição HEAD ao arquivo DFP do ano e devolve a "versão" publicada
    (Last-Modified, ETag e tamanho). Devolve None quando o arquivo ainda não existe.
    """
    requisicao = urllib.request.Request(URL_DFP.format(ano=ano), method="HEAD", headers=CABECALHOS_HTTP)
    try:
        with urllib.request.urlopen(requisicao, timeout=60) as resposta:
            partes = (
                resposta.headers.get("Last-Modified", ""),
                resposta.headers.get("ETag", "").strip('"'),
                resposta.headers.get("Content-Length", ""),
            )
            return "|".join(partes)
    except urllib.error.HTTPError as erro:
        if erro.code == 404:
            return None
        raise


def baixar_dfp(ano: int, pasta: Path) -> Path:
    """Baixa o ZIP anual da CVM para a pasta e confere a integridade do arquivo."""
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"dfp_cia_aberta_{ano}.zip"
    requisicao = urllib.request.Request(URL_DFP.format(ano=ano), headers=CABECALHOS_HTTP)
    with urllib.request.urlopen(requisicao, timeout=300) as resposta, destino.open("wb") as arquivo:
        shutil.copyfileobj(resposta, arquivo)
    with ZipFile(destino) as arquivo_zip:
        if arquivo_zip.testzip() is not None:
            raise ValueError(f"ZIP da CVM corrompido: {destino.name}")
    return destino


def ler_demonstracao(zip_path: Path, demonstracao: str, ano: int, codigos_cvm: set[str]) -> pd.DataFrame:
    """
    Lê o CSV consolidado (DRE, BPA ou BPP) de dentro do ZIP, em blocos, mantendo
    apenas as linhas das companhias de interesse.
    """
    sufixo = f"_{demonstracao}_con_{ano}.csv"
    with ZipFile(zip_path) as arquivo_zip:
        candidatos = [nome for nome in arquivo_zip.namelist() if nome.endswith(sufixo)]
        if len(candidatos) != 1:
            raise ValueError(f"Arquivo {sufixo} não localizado de forma unívoca em {zip_path.name}")
        partes = []
        with arquivo_zip.open(candidatos[0]) as arquivo:
            leitor = pd.read_csv(arquivo, sep=";", encoding="latin1", dtype=str, chunksize=100_000)
            for indice, bloco in enumerate(leitor):
                if indice == 0:
                    ausentes = COLUNAS_OBRIGATORIAS - set(bloco.columns)
                    if ausentes:
                        raise ValueError(f"Colunas ausentes em {candidatos[0]}: {sorted(ausentes)}")
                partes.append(bloco.loc[bloco["CD_CVM"].isin(codigos_cvm)])
    return pd.concat(partes, ignore_index=True)


def selecionar_ultima_demonstracao(frame: pd.DataFrame, cd_cvm: str, ano: int) -> pd.DataFrame | None:
    """Linhas da última versão da DFP do exercício (31/12) com ORDEM_EXERC = ÚLTIMO; None se a companhia não consta."""
    linhas = frame.loc[(frame["CD_CVM"] == cd_cvm) & (frame["DT_REFER"] == f"{ano}-12-31")].copy()
    if linhas.empty:
        return None
    versoes = pd.to_numeric(linhas["VERSAO"], errors="raise")
    linhas = linhas.loc[versoes == versoes.max()].copy()
    ordem = linhas["ORDEM_EXERC"].map(normalizar_texto)
    linhas = linhas.loc[ordem == "ULTIMO"].copy()
    if linhas.empty:
        raise ValueError(f"Valor do exercício atual ausente para CVM {cd_cvm} em {ano}")
    return linhas


def valor_em_milhoes(linhas: pd.DataFrame, codigo_conta: str) -> float:
    """Valor da conta em R$ milhões, conferindo descrição, moeda e escala (regra do P1)."""
    conta = linhas.loc[linhas["CD_CONTA"] == codigo_conta]
    if len(conta) != 1:
        candidatas = linhas.loc[linhas["CD_CONTA"].str.startswith(codigo_conta, na=False), ["CD_CONTA", "DS_CONTA"]]
        raise ValueError(
            f"Conta {codigo_conta} encontrada {len(conta)} vez(es). Candidatas: {candidatas.drop_duplicates().to_dict('records')}"
        )
    linha = conta.iloc[0]
    _, descricao_esperada, _ = CONTAS[codigo_conta]
    if normalizar_texto(linha["DS_CONTA"]) != descricao_esperada:
        raise ValueError(f"Descrição inesperada para {codigo_conta}: {linha['DS_CONTA']}")
    if normalizar_texto(linha["MOEDA"]) != "REAL":
        raise ValueError(f"Moeda não suportada: {linha['MOEDA']}")
    escala = normalizar_texto(linha["ESCALA_MOEDA"])
    divisores = {"UNIDADE": 1_000_000, "MIL": 1_000, "MILHAO": 1}
    if escala not in divisores:
        raise ValueError(f"Escala monetária não suportada: {linha['ESCALA_MOEDA']}")
    valor = float(str(linha["VL_CONTA"]).replace(",", ".")) / divisores[escala]
    return round(valor, 6)


def extrair_fundamentos(zip_path: Path, ano: int, data_coleta: datetime) -> list[dict]:
    """
    Uma linha por empresa com DFP consolidada do exercício `ano` presente no
    arquivo. Empresas ainda sem a demonstração do exercício são ignoradas (log).
    """
    codigos = set(CD_CVM.values())
    demonstracoes = {nome: ler_demonstracao(zip_path, nome, ano, codigos) for nome in ("DRE", "BPA", "BPP")}
    registros = []
    for ticker in TICKERS:
        cd_cvm = CD_CVM[ticker]
        selecionadas = {nome: selecionar_ultima_demonstracao(frame, cd_cvm, ano) for nome, frame in demonstracoes.items()}
        if any(linhas is None for linhas in selecionadas.values()):
            log.info("%s: DFP do exercício %s ainda não consta em %s; ignorada.", ticker, ano, zip_path.name)
            continue
        versoes = {int(pd.to_numeric(linhas["VERSAO"]).max()) for linhas in selecionadas.values()}
        registro = {
            "ticker": ticker,
            "cd_cvm": cd_cvm,
            "exercicio": ano,
            "dt_refer": date(ano, 12, 31),
            "versao": max(versoes),
            "fonte_arquivo": zip_path.name,
            "data_coleta": data_coleta,
        }
        for codigo, (coluna, _, demonstracao) in CONTAS.items():
            registro[coluna] = valor_em_milhoes(selecionadas[demonstracao], codigo)
        registros.append(registro)
        log.info("%s %s: DFP versão %s (%s).", ticker, ano, registro["versao"], zip_path.name)
    return registros


def validar_fundamentos(registros: list[dict], ano: int) -> None:
    chaves = [(r["ticker"], r["exercicio"]) for r in registros]
    if len(chaves) != len(set(chaves)):
        raise ValueError(f"Duplicidade ticker/exercício nos fundamentos de {ano}")
    colunas_valor = [coluna for coluna, _, _ in CONTAS.values()]
    for registro in registros:
        if registro["cd_cvm"] != CD_CVM[registro["ticker"]]:
            raise ValueError(f"Código CVM inconsistente para {registro['ticker']}")
        if registro["exercicio"] != ano or registro["dt_refer"] != date(ano, 12, 31):
            raise ValueError(f"Exercício/data de referência inconsistentes para {registro['ticker']} em {ano}")
        for coluna in colunas_valor:
            valor = registro[coluna]
            if valor is None or not math.isfinite(valor):
                raise ValueError(f"{registro['ticker']} {ano}: {coluna} sem valor numérico")
        for coluna in ("receita_liquida", "ativo_total", "patrimonio_liquido"):
            if registro[coluna] == 0:
                raise ValueError(f"{registro['ticker']} {ano}: {coluna} igual a zero impediria o cálculo dos indicadores")


# -----------------------------------------------------------------------------
# Yahoo Finance - cotações ajustadas (yfinance)
# -----------------------------------------------------------------------------

def coletar_cotacoes(ticker: str, inicio: date, fim: date, data_coleta: datetime) -> list[dict]:
    """
    Fechamentos ajustados diários do ticker entre `inicio` e `fim` (inclusive).
    Levanta ValueError quando a resposta é vazia ou não traz a coluna Close
    (resposta inválida da fonte), e deixa propagar erros de conexão.
    """
    import yfinance as yf  # dependência exclusiva deste domínio (ver docker/airflow/Dockerfile)

    historico = yf.download(
        f"{ticker}.SA",
        start=inicio.isoformat(),
        end=(fim + timedelta(days=1)).isoformat(),   # end é exclusivo no yfinance
        auto_adjust=True,
        actions=False,
        progress=False,
        threads=False,
        timeout=90,
    )
    if historico is None or historico.empty or "Close" not in historico:
        raise ValueError(f"Resposta inválida do yfinance para {ticker}: série vazia ou sem a coluna Close")
    fechamento = historico["Close"]
    if isinstance(fechamento, pd.DataFrame):
        fechamento = fechamento.iloc[:, 0]
    registros = []
    for indice, valor in fechamento.items():
        if pd.isna(valor):
            continue
        carimbo = pd.Timestamp(indice)
        if carimbo.tzinfo is not None:
            carimbo = carimbo.tz_localize(None)
        registros.append({
            "ticker": ticker,
            "data_pregao": carimbo.date(),
            "fechamento_ajustado": round(float(valor), 6),
            "data_coleta": data_coleta,
        })
    return registros


def validar_cotacoes(registros: list[dict], ticker: str, inicio: date, fim: date) -> None:
    datas = [r["data_pregao"] for r in registros]
    if len(datas) != len(set(datas)):
        raise ValueError(f"{ticker}: datas de pregão duplicadas na resposta do yfinance")
    for registro in registros:
        if registro["ticker"] != ticker:
            raise ValueError(f"Ticker inesperado na resposta: {registro['ticker']}")
        if not inicio <= registro["data_pregao"] <= fim:
            raise ValueError(f"{ticker}: pregão {registro['data_pregao']} fora do período {inicio} a {fim}")
        if registro["data_pregao"].isoweekday() >= 6:
            raise ValueError(f"{ticker}: pregão em fim de semana ({registro['data_pregao']})")
        if not registro["fechamento_ajustado"] > 0:
            raise ValueError(f"{ticker}: fechamento não positivo em {registro['data_pregao']}")
