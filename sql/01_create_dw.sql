CREATE SCHEMA IF NOT EXISTS dw;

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

CREATE TABLE IF NOT EXISTS dw.dim_product (
    product_key      SERIAL,
    product_id       INTEGER      NOT NULL,
    product_name     VARCHAR(100) NOT NULL,
    subcategory_name VARCHAR(100),
    category_name    VARCHAR(100),
    CONSTRAINT pk_dim_product PRIMARY KEY (product_key),
    CONSTRAINT uq_dim_product_product_id UNIQUE (product_id)
);

CREATE TABLE IF NOT EXISTS dw.dim_customer (
    customer_key  SERIAL,
    customer_id   INTEGER      NOT NULL,
    customer_name VARCHAR(150),
    customer_type VARCHAR(10)  NOT NULL,
    CONSTRAINT pk_dim_customer PRIMARY KEY (customer_key),
    CONSTRAINT uq_dim_customer_customer_id UNIQUE (customer_id)
);

CREATE TABLE IF NOT EXISTS dw.dim_territory (
    territory_key       SERIAL,
    territory_id        INTEGER     NOT NULL,
    territory_name      VARCHAR(50) NOT NULL,
    country_region_code VARCHAR(3)  NOT NULL,
    territory_group     VARCHAR(50) NOT NULL,
    CONSTRAINT pk_dim_territory PRIMARY KEY (territory_key),
    CONSTRAINT uq_dim_territory_territory_id UNIQUE (territory_id)
);

CREATE TABLE IF NOT EXISTS dw.fact_sales (
    sales_order_detail_id INTEGER       NOT NULL,
    sales_order_id        INTEGER       NOT NULL,
    date_key              INTEGER       NOT NULL,
    product_key           INTEGER       NOT NULL,
    customer_key          INTEGER       NOT NULL,
    territory_key         INTEGER       NOT NULL,
    order_qty             SMALLINT      NOT NULL,
    unit_price            NUMERIC(19,4) NOT NULL,
    unit_price_discount   NUMERIC(5,4)  NOT NULL,
    gross_amount          NUMERIC(19,4) NOT NULL,
    discount_amount       NUMERIC(19,4) NOT NULL,
    net_amount            NUMERIC(19,4) NOT NULL,
    source_modified_at    TIMESTAMP     NOT NULL,
    CONSTRAINT pk_fact_sales PRIMARY KEY (sales_order_detail_id),
    CONSTRAINT fk_fact_sales_date      FOREIGN KEY (date_key)      REFERENCES dw.dim_date (date_key),
    CONSTRAINT fk_fact_sales_product   FOREIGN KEY (product_key)   REFERENCES dw.dim_product (product_key),
    CONSTRAINT fk_fact_sales_customer  FOREIGN KEY (customer_key)  REFERENCES dw.dim_customer (customer_key),
    CONSTRAINT fk_fact_sales_territory FOREIGN KEY (territory_key) REFERENCES dw.dim_territory (territory_key)
);

CREATE TABLE IF NOT EXISTS dw.etl_control (
    process_name                VARCHAR(50) NOT NULL,
    last_successful_modified_at TIMESTAMP,
    last_run_at                 TIMESTAMP,
    last_rows_processed         INTEGER,
    CONSTRAINT pk_etl_control PRIMARY KEY (process_name)
);

INSERT INTO dw.etl_control (process_name)
VALUES ('adventureworks_sales_dw')
ON CONFLICT (process_name) DO NOTHING;
