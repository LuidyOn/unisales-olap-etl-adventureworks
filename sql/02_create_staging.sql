-- =============================================================================
-- 02_create_staging.sql
-- Área de staging do ETL incremental.
--
-- stg.sales_incremental guarda SOMENTE os registros novos/alterados da execução
-- atual, já com os atributos das dimensões resolvidos a partir do OLTP.
-- A DAG executa este script na task prepare_staging: cria a tabela caso não
-- exista e a esvazia (TRUNCATE) antes de cada execução.
--
-- Como executar manualmente: psql -d adventureworks -f sql/02_create_staging.sql
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.sales_incremental (
    -- identificação do item de venda (granularidade da fato)
    sales_order_detail_id INTEGER       NOT NULL,
    sales_order_id        INTEGER       NOT NULL,
    order_date            DATE          NOT NULL,
    -- atributos para dim_product
    product_id            INTEGER       NOT NULL,
    product_name          VARCHAR(100)  NOT NULL,
    subcategory_name      VARCHAR(100),
    category_name         VARCHAR(100),
    -- atributos para dim_customer
    customer_id           INTEGER       NOT NULL,
    customer_name         VARCHAR(150),
    customer_type         VARCHAR(10)   NOT NULL,
    -- atributos para dim_territory
    territory_id          INTEGER       NOT NULL,
    territory_name        VARCHAR(50)   NOT NULL,
    country_region_code   VARCHAR(3)    NOT NULL,
    territory_group       VARCHAR(50)   NOT NULL,
    -- medidas para fact_sales
    order_qty             SMALLINT      NOT NULL,
    unit_price            NUMERIC(19,4) NOT NULL,
    unit_price_discount   NUMERIC(5,4)  NOT NULL,
    -- controle incremental: GREATEST dos modifieddate das tabelas de origem
    source_modified_at    TIMESTAMP     NOT NULL
);

-- A staging é transitória: cada execução começa vazia.
TRUNCATE TABLE stg.sales_incremental;
