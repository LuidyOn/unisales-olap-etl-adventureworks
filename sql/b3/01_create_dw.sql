-- =============================================================================
-- sql/b3/01_create_dw.sql
-- Data Warehouse financeiro: empresas brasileiras da B3 (banco PostgreSQL "b3")
--
-- Star Schema com duas tabelas fato de granularidades diferentes:
--   dw.fact_financeiro_anual  -> uma empresa por exercício anual (DFP da CVM)
--   dw.fact_cotacao_diaria    -> uma empresa por pregão (cotação ajustada, Yahoo Finance)
-- e duas dimensões compartilhadas: dw.dim_empresa e dw.dim_data.
--
-- Valores das demonstrações em R$ milhões (convertidos a partir da escala da CVM).
-- O script é idempotente e é executado pelas DAGs b3_* na task prepare_structures.
--
-- Como executar manualmente:
--   docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/01_create_dw.sql
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS dw;

-- -----------------------------------------------------------------------------
-- dim_empresa: as cinco empresas analisadas (ticker na B3 e código na CVM).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.dim_empresa (
    empresa_key SERIAL,
    ticker      VARCHAR(10)  NOT NULL,   -- código de negociação na B3
    nome        VARCHAR(100) NOT NULL,
    setor       VARCHAR(100) NOT NULL,
    cd_cvm      VARCHAR(6)   NOT NULL,   -- código da companhia aberta na CVM (CD_CVM)
    CONSTRAINT pk_dim_empresa PRIMARY KEY (empresa_key),
    CONSTRAINT uq_dim_empresa_ticker UNIQUE (ticker),
    CONSTRAINT uq_dim_empresa_cd_cvm UNIQUE (cd_cvm)
);

-- Cadastro das empresas (mesmas cinco do projeto anterior). Reexecutável.
INSERT INTO dw.dim_empresa (ticker, nome, setor, cd_cvm) VALUES
    ('VALE3', 'Vale',           'Mineração',                                 '004170'),
    ('PETR4', 'Petrobras',      'Petróleo e gás',                            '009512'),
    ('VIVT3', 'Vivo',           'Telecomunicações',                          '017671'),
    ('SMFT3', 'Smart Fit',      'Academias e serviços de saúde e bem-estar', '024260'),
    ('MGLU3', 'Magazine Luiza', 'Varejo',                                    '022470')
ON CONFLICT (ticker) DO UPDATE
SET nome   = EXCLUDED.nome,
    setor  = EXCLUDED.setor,
    cd_cvm = EXCLUDED.cd_cvm;

-- -----------------------------------------------------------------------------
-- dim_data: calendário. data_key no formato AAAAMMDD (ex.: 20241231).
-- Recebe as datas de pregão e as datas de referência das demonstrações.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.dim_data (
    data_key  INTEGER     NOT NULL,
    data      DATE        NOT NULL,
    dia       SMALLINT    NOT NULL,
    mes       SMALLINT    NOT NULL,
    nome_mes  VARCHAR(20) NOT NULL,
    trimestre SMALLINT    NOT NULL,
    ano       SMALLINT    NOT NULL,
    CONSTRAINT pk_dim_data PRIMARY KEY (data_key),
    CONSTRAINT uq_dim_data_data UNIQUE (data)
);

-- -----------------------------------------------------------------------------
-- fact_financeiro_anual
-- GRANULARIDADE: uma empresa por exercício financeiro anual (DFP consolidada,
-- data de referência 31/12, última versão entregue à CVM, ORDEM_EXERC = ÚLTIMO).
-- Cada medida corresponde a uma conta da CVM, o que preserva a rastreabilidade.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.fact_financeiro_anual (
    empresa_key            INTEGER       NOT NULL,
    data_key               INTEGER       NOT NULL,   -- data de referência (31/12 do exercício)
    exercicio              SMALLINT      NOT NULL,   -- ano do exercício social
    dt_refer               DATE          NOT NULL,   -- DT_REFER da DFP
    versao                 SMALLINT      NOT NULL,   -- VERSAO da DFP (retificações geram versões maiores)
    receita_liquida        NUMERIC(18,6) NOT NULL,   -- conta 3.01 - Receita de venda de bens e/ou serviços
    resultado_operacional  NUMERIC(18,6) NOT NULL,   -- conta 3.05 - Resultado antes do resultado financeiro e dos tributos
    lucro_liquido          NUMERIC(18,6) NOT NULL,   -- conta 3.11 - Lucro/prejuízo consolidado do período
    ativo_total            NUMERIC(18,6) NOT NULL,   -- conta 1    - Ativo total
    passivo_circulante     NUMERIC(18,6) NOT NULL,   -- conta 2.01 - Passivo circulante
    passivo_nao_circulante NUMERIC(18,6) NOT NULL,   -- conta 2.02 - Passivo não circulante
    patrimonio_liquido     NUMERIC(18,6) NOT NULL,   -- conta 2.03 - Patrimônio líquido consolidado
    fonte_arquivo          VARCHAR(60)   NOT NULL,   -- arquivo da CVM de origem (ex.: dfp_cia_aberta_2024.zip)
    data_coleta            TIMESTAMP     NOT NULL,   -- quando o ETL coletou o dado
    CONSTRAINT pk_fact_financeiro_anual PRIMARY KEY (empresa_key, exercicio),
    CONSTRAINT fk_fin_empresa FOREIGN KEY (empresa_key) REFERENCES dw.dim_empresa (empresa_key),
    CONSTRAINT fk_fin_data    FOREIGN KEY (data_key)    REFERENCES dw.dim_data (data_key),
    CONSTRAINT ck_fin_exercicio CHECK (exercicio = EXTRACT(YEAR FROM dt_refer)),
    CONSTRAINT ck_fin_versao    CHECK (versao >= 1)
);

-- -----------------------------------------------------------------------------
-- fact_cotacao_diaria
-- GRANULARIDADE: uma empresa por data de negociação (pregão).
-- fechamento_ajustado = preço de fechamento ajustado por proventos e desdobramentos
-- (yfinance, auto_adjust=True). Não há linhas para dias sem negociação.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.fact_cotacao_diaria (
    empresa_key         INTEGER       NOT NULL,
    data_key            INTEGER       NOT NULL,   -- data do pregão
    fechamento_ajustado NUMERIC(14,6) NOT NULL,   -- R$ por ação
    data_coleta         TIMESTAMP     NOT NULL,
    CONSTRAINT pk_fact_cotacao_diaria PRIMARY KEY (empresa_key, data_key),
    CONSTRAINT fk_cot_empresa FOREIGN KEY (empresa_key) REFERENCES dw.dim_empresa (empresa_key),
    CONSTRAINT fk_cot_data    FOREIGN KEY (data_key)    REFERENCES dw.dim_data (data_key),
    CONSTRAINT ck_cot_positivo CHECK (fechamento_ajustado > 0)
);

-- -----------------------------------------------------------------------------
-- etl_control: controle incremental das duas DAGs.
--   b3_cotacoes_incremental  -> uma linha por ticker; ultima_data_pregao = último pregão carregado com sucesso
--   b3_financeiro_incremental -> uma linha por ano de arquivo DFP; versao_arquivo_fonte = Last-Modified/ETag
--                                do arquivo da CVM na última carga bem-sucedida
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.etl_control (
    process_name         VARCHAR(50)  NOT NULL,
    chave                VARCHAR(20)  NOT NULL,
    ultima_data_pregao   DATE,
    versao_arquivo_fonte VARCHAR(120),
    last_run_at          TIMESTAMP,
    last_rows_processed  INTEGER,
    CONSTRAINT pk_etl_control PRIMARY KEY (process_name, chave)
);

-- -----------------------------------------------------------------------------
-- vw_indicadores_anuais: os dez indicadores por empresa e exercício, prontos
-- para importação no Power BI. As fórmulas são as mesmas de sql/b3/03_kpis.sql.
-- Percentuais em por cento, valores absolutos em R$ milhões; NULL quando o indicador
-- não é calculável (denominador zero, exercício anterior ausente ou base <= 0).
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW dw.vw_indicadores_anuais AS
WITH base AS (
    SELECT e.ticker,
           e.nome,
           e.setor,
           f.exercicio,
           f.receita_liquida,
           f.resultado_operacional,
           f.lucro_liquido,
           f.ativo_total,
           f.patrimonio_liquido,
           f.passivo_circulante + f.passivo_nao_circulante AS passivo_total,
           LAG(f.exercicio)       OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS exercicio_anterior,
           LAG(f.receita_liquida) OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS receita_anterior,
           LAG(f.lucro_liquido)   OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS lucro_anterior,
           f.empresa_key
    FROM dw.fact_financeiro_anual f
    JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
),
cotacao_ano AS (
    SELECT c.empresa_key,
           d.ano,
           (ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data))[1]      AS primeiro_fechamento,
           (ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data DESC))[1] AS ultimo_fechamento
    FROM dw.fact_cotacao_diaria c
    JOIN dw.dim_data d ON d.data_key = c.data_key
    GROUP BY c.empresa_key, d.ano
)
SELECT b.ticker,
       b.nome,
       b.setor,
       b.exercicio,
       ROUND(b.lucro_liquido / NULLIF(b.patrimonio_liquido, 0) * 100, 2)       AS roe_pct,
       ROUND(b.lucro_liquido / NULLIF(b.ativo_total, 0) * 100, 2)              AS roa_pct,
       ROUND(b.lucro_liquido / NULLIF(b.receita_liquida, 0) * 100, 2)          AS margem_liquida_pct,
       ROUND(b.resultado_operacional / NULLIF(b.receita_liquida, 0) * 100, 2)  AS margem_operacional_pct,
       ROUND(b.passivo_total / NULLIF(b.ativo_total, 0) * 100, 2)              AS endividamento_geral_pct,
       ROUND(b.receita_liquida, 2)                                              AS receita_liquida_mi,
       ROUND(b.lucro_liquido, 2)                                                AS lucro_liquido_mi,
       CASE WHEN b.exercicio_anterior = b.exercicio - 1 AND b.receita_anterior > 0
            THEN ROUND((b.receita_liquida / b.receita_anterior - 1) * 100, 2) END AS crescimento_receita_pct,
       CASE WHEN b.exercicio_anterior = b.exercicio - 1 AND b.lucro_anterior > 0
            THEN ROUND((b.lucro_liquido / b.lucro_anterior - 1) * 100, 2) END     AS crescimento_lucro_pct,
       CASE WHEN b.exercicio_anterior = b.exercicio - 1
            THEN ROUND(b.lucro_liquido - b.lucro_anterior, 2) END                  AS variacao_lucro_mi,
       ROUND((ca.ultimo_fechamento / NULLIF(ca.primeiro_fechamento, 0) - 1) * 100, 2) AS variacao_cotacao_ano_pct
FROM base b
LEFT JOIN cotacao_ano ca ON ca.empresa_key = b.empresa_key AND ca.ano = b.exercicio;
