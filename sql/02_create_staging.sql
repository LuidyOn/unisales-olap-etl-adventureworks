CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.sales_incremental (

    sales_order_detail_id INTEGER       NOT NULL,
    sales_order_id        INTEGER       NOT NULL,
    order_date            DATE          NOT NULL,

    product_id            INTEGER       NOT NULL,
    product_name          VARCHAR(100)  NOT NULL,
    subcategory_name      VARCHAR(100),
    category_name         VARCHAR(100),

    customer_id           INTEGER       NOT NULL,
    customer_name         VARCHAR(150),
    customer_type         VARCHAR(10)   NOT NULL,

    territory_id          INTEGER       NOT NULL,
    territory_name        VARCHAR(50)   NOT NULL,
    country_region_code   VARCHAR(3)    NOT NULL,
    territory_group       VARCHAR(50)   NOT NULL,

    order_qty             SMALLINT      NOT NULL,
    unit_price            NUMERIC(19,4) NOT NULL,
    unit_price_discount   NUMERIC(5,4)  NOT NULL,

    source_modified_at    TIMESTAMP     NOT NULL
);

TRUNCATE TABLE stg.sales_incremental;
