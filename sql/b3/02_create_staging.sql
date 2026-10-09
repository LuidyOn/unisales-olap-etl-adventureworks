-- =============================================================================
-- sql/b3/02_create_staging.sql
-- Staging do domínio B3 (banco "b3", schema stg).
--
-- Cada DAG usa somente a sua tabela de staging e a esvazia (TRUNCATE) no início
-- da própria execução, para que as duas DAGs não interfiram uma na outra:
--   b3_cotacoes_incremental   -> stg.cotacao
--   b3_financeiro_incremental -> stg.financeiro_anual
--
-- Como executar manualmente:
--   docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/02_create_staging.sql
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS stg;

-- Cotações obtidas do Yahoo Finance (yfinance) na execução atual.
CREATE TABLE IF NOT EXISTS stg.cotacao (
    ticker              VARCHAR(10)   NOT NULL,
    data_pregao         DATE          NOT NULL,
    fechamento_ajustado NUMERIC(14,6) NOT NULL,
    data_coleta         TIMESTAMP     NOT NULL
);

-- Demonstrações financeiras (DFP consolidada da CVM) extraídas na execução atual.
-- Valores em R$ milhões; uma linha por empresa e exercício.
CREATE TABLE IF NOT EXISTS stg.financeiro_anual (
    ticker                 VARCHAR(10)   NOT NULL,
    cd_cvm                 VARCHAR(6)    NOT NULL,
    exercicio              SMALLINT      NOT NULL,
    dt_refer               DATE          NOT NULL,
    versao                 SMALLINT      NOT NULL,
    receita_liquida        NUMERIC(18,6) NOT NULL,
    resultado_operacional  NUMERIC(18,6) NOT NULL,
    lucro_liquido          NUMERIC(18,6) NOT NULL,
    ativo_total            NUMERIC(18,6) NOT NULL,
    passivo_circulante     NUMERIC(18,6) NOT NULL,
    passivo_nao_circulante NUMERIC(18,6) NOT NULL,
    patrimonio_liquido     NUMERIC(18,6) NOT NULL,
    fonte_arquivo          VARCHAR(60)   NOT NULL,
    data_coleta            TIMESTAMP     NOT NULL
);
