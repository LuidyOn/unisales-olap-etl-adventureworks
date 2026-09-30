-- =============================================================================
-- 01_create_dw.sql
-- Criação do Data Warehouse (Star Schema) - domínio de VENDAS do AdventureWorks
--
-- Premissa: o DW é criado no MESMO banco PostgreSQL do AdventureWorks, em um
-- schema separado (dw). Assim o ETL pode ser feito somente com SQL
-- (INSERT ... SELECT), sem necessidade de conexão entre bancos diferentes.
--
-- O script é idempotente: pode ser executado várias vezes sem erro
-- (CREATE ... IF NOT EXISTS e INSERT ... ON CONFLICT DO NOTHING).
-- A DAG também o executa na task prepare_staging, por segurança.
--
-- Como executar: psql -d adventureworks -f sql/01_create_dw.sql
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS dw;

-- -----------------------------------------------------------------------------
-- dim_date: uma linha por data em que houve venda.
-- date_key é uma chave "inteligente" no formato AAAAMMDD (ex.: 20240315).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.dim_date (
    date_key    INTEGER     NOT NULL,
    full_date   DATE        NOT NULL,
    day         SMALLINT    NOT NULL,
    month       SMALLINT    NOT NULL,
    month_name  VARCHAR(20) NOT NULL,
    quarter     SMALLINT    NOT NULL,
    year        SMALLINT    NOT NULL,
    CONSTRAINT pk_dim_date PRIMARY KEY (date_key),
    CONSTRAINT uq_dim_date_full_date UNIQUE (full_date)
);

-- -----------------------------------------------------------------------------
-- dim_product: produto já "achatado" com subcategoria e categoria
-- (no OLTP são 3 tabelas; no DW é uma só, para manter o modelo estrela).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.dim_product (
    product_key      SERIAL,
    product_id       INTEGER      NOT NULL,   -- chave natural: production.product.productid
    product_name     VARCHAR(100) NOT NULL,
    subcategory_name VARCHAR(100),
    category_name    VARCHAR(100),
    CONSTRAINT pk_dim_product PRIMARY KEY (product_key),
    CONSTRAINT uq_dim_product_product_id UNIQUE (product_id)  -- permite o UPSERT
);

-- -----------------------------------------------------------------------------
-- dim_customer: cliente com nome resolvido a partir de person.person ou
-- sales.store; customer_type indica se o cliente é 'Pessoa' ou 'Loja'.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.dim_customer (
    customer_key  SERIAL,
    customer_id   INTEGER      NOT NULL,   -- chave natural: sales.customer.customerid
    customer_name VARCHAR(150),
    customer_type VARCHAR(10)  NOT NULL,   -- 'Pessoa' ou 'Loja'
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_key),
    CONSTRAINT uq_dim_customer_customer_id UNIQUE (customer_id)
);

-- -----------------------------------------------------------------------------
-- dim_territory: território de vendas do pedido.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.dim_territory (
    territory_key       SERIAL,
    territory_id        INTEGER     NOT NULL,   -- chave natural: sales.salesterritory.territoryid
    territory_name      VARCHAR(50) NOT NULL,
    country_region_code VARCHAR(3)  NOT NULL,
    territory_group     VARCHAR(50) NOT NULL,   -- ex.: North America, Europe, Pacific
    CONSTRAINT pk_dim_territory PRIMARY KEY (territory_key),
    CONSTRAINT uq_dim_territory_territory_id UNIQUE (territory_id)
);

-- -----------------------------------------------------------------------------
-- fact_sales
-- GRANULARIDADE: um registro por ITEM de pedido de venda
-- (cada linha de sales.salesorderdetail gera uma linha da fato).
-- sales_order_detail_id é a chave natural e a PK, o que permite o UPSERT
-- (INSERT ... ON CONFLICT DO UPDATE) sem gerar duplicatas.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.fact_sales (
    sales_order_detail_id INTEGER       NOT NULL,
    sales_order_id        INTEGER       NOT NULL,
    date_key              INTEGER       NOT NULL,
    product_key           INTEGER       NOT NULL,
    customer_key          INTEGER       NOT NULL,
    territory_key         INTEGER       NOT NULL,
    order_qty             SMALLINT      NOT NULL,
    unit_price            NUMERIC(19,4) NOT NULL,
    unit_price_discount   NUMERIC(5,4)  NOT NULL,   -- fração (0.02 = 2%)
    gross_amount          NUMERIC(19,4) NOT NULL,   -- order_qty * unit_price
    discount_amount       NUMERIC(19,4) NOT NULL,   -- gross_amount * unit_price_discount
    net_amount            NUMERIC(19,4) NOT NULL,   -- gross_amount - discount_amount
    source_modified_at    TIMESTAMP     NOT NULL,   -- maior modifieddate da origem (watermark)
    CONSTRAINT pk_fact_sales PRIMARY KEY (sales_order_detail_id),
    CONSTRAINT fk_fact_sales_date      FOREIGN KEY (date_key)      REFERENCES dw.dim_date (date_key),
    CONSTRAINT fk_fact_sales_product   FOREIGN KEY (product_key)   REFERENCES dw.dim_product (product_key),
    CONSTRAINT fk_fact_sales_customer  FOREIGN KEY (customer_key)  REFERENCES dw.dim_customer (customer_key),
    CONSTRAINT fk_fact_sales_territory FOREIGN KEY (territory_key) REFERENCES dw.dim_territory (territory_key)
);

-- -----------------------------------------------------------------------------
-- etl_control: tabela de controle do ETL incremental (watermark).
-- last_successful_modified_at = maior source_modified_at processado com sucesso.
-- NULL significa que o processo nunca rodou (a próxima execução é a carga inicial).
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dw.etl_control (
    process_name                VARCHAR(50) NOT NULL,
    last_successful_modified_at TIMESTAMP,
    last_run_at                 TIMESTAMP,
    last_rows_processed         INTEGER,
    CONSTRAINT pk_etl_control PRIMARY KEY (process_name)
);

-- Registro de controle do processo (um por DAG). Não é recriado se já existir.
INSERT INTO dw.etl_control (process_name)
VALUES ('adventureworks_sales_dw')
ON CONFLICT (process_name) DO NOTHING;
