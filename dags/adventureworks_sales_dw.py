from __future__ import annotations

import logging
from datetime import datetime, timedelta
from pathlib import Path

import pendulum
from airflow.providers.postgres.hooks.postgres import PostgresHook

try:
    from airflow.sdk import dag, task
except ImportError:
    from airflow.decorators import dag, task

log = logging.getLogger("airflow.task")


POSTGRES_CONN_ID = "adventureworks_db"


PROCESS_NAME = "adventureworks_sales_dw"


SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


INITIAL_WATERMARK = datetime(1900, 1, 1)


RECHECK_WINDOW = timedelta(days=1)


SQL_GET_WATERMARK = """
SELECT last_successful_modified_at
FROM dw.etl_control
WHERE process_name = %(process_name)s
"""


SQL_EXTRACT = """
WITH origem AS (
    SELECT
        sod.salesorderdetailid                                        AS sales_order_detail_id,
        sod.salesorderid                                              AS sales_order_id,
        soh.orderdate::date                                           AS order_date,
        p.productid                                                   AS product_id,
        p.name                                                        AS product_name,
        psc.name                                                      AS subcategory_name,
        pc.name                                                       AS category_name,
        c.customerid                                                  AS customer_id,
        COALESCE(s.name, pe.firstname || ' ' || pe.lastname)          AS customer_name,
        CASE WHEN c.storeid IS NOT NULL THEN 'Loja' ELSE 'Pessoa' END AS customer_type,
        st.territoryid                                                AS territory_id,
        st.name                                                       AS territory_name,
        st.countryregioncode                                          AS country_region_code,
        st."group"                                                    AS territory_group,
        sod.orderqty                                                  AS order_qty,
        sod.unitprice                                                 AS unit_price,
        sod.unitpricediscount                                         AS unit_price_discount,
        GREATEST(sod.modifieddate, soh.modifieddate,
                 p.modifieddate, psc.modifieddate, pc.modifieddate,
                 c.modifieddate, pe.modifieddate, s.modifieddate,
                 st.modifieddate)                                     AS source_modified_at
    FROM sales.salesorderdetail sod
    JOIN sales.salesorderheader soh             ON soh.salesorderid = sod.salesorderid
    JOIN production.product p                   ON p.productid = sod.productid
    LEFT JOIN production.productsubcategory psc ON psc.productsubcategoryid = p.productsubcategoryid
    LEFT JOIN production.productcategory pc     ON pc.productcategoryid = psc.productcategoryid
    JOIN sales.customer c                       ON c.customerid = soh.customerid
    LEFT JOIN person.person pe                  ON pe.businessentityid = c.personid
    LEFT JOIN sales.store s                     ON s.businessentityid = c.storeid
    JOIN sales.salesterritory st                ON st.territoryid = soh.territoryid
)
INSERT INTO stg.sales_incremental (
    sales_order_detail_id, sales_order_id, order_date,
    product_id, product_name, subcategory_name, category_name,
    customer_id, customer_name, customer_type,
    territory_id, territory_name, country_region_code, territory_group,
    order_qty, unit_price, unit_price_discount, source_modified_at)
SELECT
    sales_order_detail_id, sales_order_id, order_date,
    product_id, product_name, subcategory_name, category_name,
    customer_id, customer_name, customer_type,
    territory_id, territory_name, country_region_code, territory_group,
    order_qty, unit_price, unit_price_discount, source_modified_at
FROM origem
WHERE source_modified_at > %(lower_bound)s
EXCEPT
SELECT
    f.sales_order_detail_id, f.sales_order_id, d.full_date,
    p.product_id, p.product_name, p.subcategory_name, p.category_name,
    c.customer_id, c.customer_name, c.customer_type,
    t.territory_id, t.territory_name, t.country_region_code, t.territory_group,
    f.order_qty, f.unit_price, f.unit_price_discount, f.source_modified_at
FROM dw.fact_sales f
JOIN dw.dim_date      d ON d.date_key      = f.date_key
JOIN dw.dim_product   p ON p.product_key   = f.product_key
JOIN dw.dim_customer  c ON c.customer_key  = f.customer_key
JOIN dw.dim_territory t ON t.territory_key = f.territory_key
WHERE f.source_modified_at > %(lower_bound)s
  AND f.gross_amount    = f.order_qty * f.unit_price
  AND f.discount_amount = ROUND(f.order_qty * f.unit_price * f.unit_price_discount, 4)
  AND f.net_amount      = f.gross_amount - f.discount_amount
"""


SQL_LOAD_DIM_DATE = """
INSERT INTO dw.dim_date (date_key, full_date, day, month, month_name, quarter, year)
SELECT DISTINCT
    TO_CHAR(order_date, 'YYYYMMDD')::INTEGER,
    order_date,
    EXTRACT(DAY     FROM order_date)::SMALLINT,
    EXTRACT(MONTH   FROM order_date)::SMALLINT,
    TO_CHAR(order_date, 'FMMonth'),
    EXTRACT(QUARTER FROM order_date)::SMALLINT,
    EXTRACT(YEAR    FROM order_date)::SMALLINT
FROM stg.sales_incremental
ON CONFLICT (date_key) DO NOTHING
"""

SQL_LOAD_DIM_PRODUCT = """
INSERT INTO dw.dim_product (product_id, product_name, subcategory_name, category_name)
SELECT DISTINCT product_id, product_name, subcategory_name, category_name
FROM stg.sales_incremental
ON CONFLICT (product_id) DO UPDATE
SET product_name     = EXCLUDED.product_name,
    subcategory_name = EXCLUDED.subcategory_name,
    category_name    = EXCLUDED.category_name
"""

SQL_LOAD_DIM_CUSTOMER = """
INSERT INTO dw.dim_customer (customer_id, customer_name, customer_type)
SELECT DISTINCT customer_id, customer_name, customer_type
FROM stg.sales_incremental
ON CONFLICT (customer_id) DO UPDATE
SET customer_name = EXCLUDED.customer_name,
    customer_type = EXCLUDED.customer_type
"""

SQL_LOAD_DIM_TERRITORY = """
INSERT INTO dw.dim_territory (territory_id, territory_name, country_region_code, territory_group)
SELECT DISTINCT territory_id, territory_name, country_region_code, territory_group
FROM stg.sales_incremental
ON CONFLICT (territory_id) DO UPDATE
SET territory_name      = EXCLUDED.territory_name,
    country_region_code = EXCLUDED.country_region_code,
    territory_group     = EXCLUDED.territory_group
"""


SQL_LOAD_FACT_SALES = """
WITH calc AS (
    SELECT s.*,
           s.order_qty * s.unit_price                                   AS gross_amount,
           ROUND(s.order_qty * s.unit_price * s.unit_price_discount, 4) AS discount_amount
    FROM stg.sales_incremental s
)
INSERT INTO dw.fact_sales (
    sales_order_detail_id, sales_order_id,
    date_key, product_key, customer_key, territory_key,
    order_qty, unit_price, unit_price_discount,
    gross_amount, discount_amount, net_amount, source_modified_at)
SELECT
    c.sales_order_detail_id, c.sales_order_id,
    d.date_key, p.product_key, cu.customer_key, t.territory_key,
    c.order_qty, c.unit_price, c.unit_price_discount,
    c.gross_amount, c.discount_amount, c.gross_amount - c.discount_amount, c.source_modified_at
FROM calc c
JOIN dw.dim_date      d  ON d.full_date    = c.order_date
JOIN dw.dim_product   p  ON p.product_id   = c.product_id
JOIN dw.dim_customer  cu ON cu.customer_id = c.customer_id
JOIN dw.dim_territory t  ON t.territory_id = c.territory_id
ON CONFLICT (sales_order_detail_id) DO UPDATE
SET sales_order_id      = EXCLUDED.sales_order_id,
    date_key            = EXCLUDED.date_key,
    product_key         = EXCLUDED.product_key,
    customer_key        = EXCLUDED.customer_key,
    territory_key       = EXCLUDED.territory_key,
    order_qty           = EXCLUDED.order_qty,
    unit_price          = EXCLUDED.unit_price,
    unit_price_discount = EXCLUDED.unit_price_discount,
    gross_amount        = EXCLUDED.gross_amount,
    discount_amount     = EXCLUDED.discount_amount,
    net_amount          = EXCLUDED.net_amount,
    source_modified_at  = EXCLUDED.source_modified_at
"""


SQL_VALIDATIONS = {
    "itens da staging ausentes na fato": """
        SELECT COUNT(*)
        FROM stg.sales_incremental s
        LEFT JOIN dw.fact_sales f ON f.sales_order_detail_id = s.sales_order_detail_id
        WHERE f.sales_order_detail_id IS NULL
    """,
    "itens da staging com valores diferentes na fato": """
        SELECT COUNT(*)
        FROM stg.sales_incremental s
        JOIN dw.fact_sales f ON f.sales_order_detail_id = s.sales_order_detail_id
        JOIN dw.dim_date d ON d.date_key = f.date_key
        JOIN dw.dim_product p ON p.product_key = f.product_key
        JOIN dw.dim_customer c ON c.customer_key = f.customer_key
        JOIN dw.dim_territory t ON t.territory_key = f.territory_key
        WHERE f.sales_order_id <> s.sales_order_id
           OR d.full_date <> s.order_date
           OR p.product_id <> s.product_id
           OR c.customer_id <> s.customer_id
           OR t.territory_id <> s.territory_id
           OR f.order_qty <> s.order_qty
           OR f.unit_price <> s.unit_price
           OR f.unit_price_discount <> s.unit_price_discount
           OR f.source_modified_at <> s.source_modified_at
    """,
    "linhas da fato sem dimensao correspondente": """
        SELECT COUNT(*)
        FROM dw.fact_sales f
        LEFT JOIN dw.dim_date      d ON d.date_key      = f.date_key
        LEFT JOIN dw.dim_product   p ON p.product_key   = f.product_key
        LEFT JOIN dw.dim_customer  c ON c.customer_key  = f.customer_key
        LEFT JOIN dw.dim_territory t ON t.territory_key = f.territory_key
        WHERE d.date_key IS NULL OR p.product_key IS NULL
           OR c.customer_key IS NULL OR t.territory_key IS NULL
    """,
    "sales_order_detail_id duplicado na fato": """
        SELECT COUNT(*) - COUNT(DISTINCT sales_order_detail_id)
        FROM dw.fact_sales
    """,
    "linhas da fato com calculo financeiro incoerente": """
        SELECT COUNT(*)
        FROM dw.fact_sales
        WHERE gross_amount <> order_qty * unit_price
           OR discount_amount <> ROUND(order_qty * unit_price * unit_price_discount, 4)
           OR net_amount   <> gross_amount - discount_amount
    """,
}


SQL_UPDATE_WATERMARK = """
UPDATE dw.etl_control
SET last_successful_modified_at = GREATEST(
        last_successful_modified_at,
        (SELECT MAX(source_modified_at) FROM dw.fact_sales)),
    last_run_at         = NOW(),
    last_rows_processed = (SELECT COUNT(*) FROM stg.sales_incremental)
WHERE process_name = %(process_name)s
"""


def get_hook() -> PostgresHook:
    return PostgresHook(postgres_conn_id=POSTGRES_CONN_ID, log_sql=False)


def affected_rows(cursor) -> int:
    return cursor.rowcount


@dag(
    dag_id="adventureworks_sales_dw",
    description="ETL incremental AdventureWorks (vendas) -> DW Star Schema",
    schedule="0 6 * * *",
    start_date=pendulum.datetime(2025, 1, 1, tz="America/Sao_Paulo"),
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,
    tags=["unisales", "olap", "etl", "adventureworks"],
    doc_md="Origem PostgreSQL → staging → dimensões → fato → validação → watermark. Carga diária às 06h de São Paulo.",
)
def adventureworks_sales_dw():
    @task
    def prepare_staging() -> None:
        hook = get_hook()
        for script in ("01_create_dw.sql", "02_create_staging.sql"):
            hook.run((SQL_DIR / script).read_text(encoding="utf-8"))
            log.info("Script %s executado.", script)

    @task
    def extract_incremental() -> int:
        hook = get_hook()
        row = hook.get_first(SQL_GET_WATERMARK, parameters={"process_name": PROCESS_NAME})
        watermark = row[0] if row else None
        if watermark is None:
            log.info("Watermark inexistente: comparando toda a origem com o DW.")
            lower_bound = INITIAL_WATERMARK
        else:
            lower_bound = watermark - RECHECK_WINDOW
            log.info("Watermark atual: %s. Comparando com o DW os itens modificados depois de %s.", watermark, lower_bound)

        hook.run(SQL_EXTRACT, parameters={"lower_bound": lower_bound})
        total = hook.get_first("SELECT COUNT(*) FROM stg.sales_incremental")[0]
        log.info("%s itens novos ou alterados extraídos para stg.sales_incremental.", total)
        return total

    @task
    def load_dimensions() -> None:
        hook = get_hook()
        for name, sql in (
            ("dim_date", SQL_LOAD_DIM_DATE),
            ("dim_product", SQL_LOAD_DIM_PRODUCT),
            ("dim_customer", SQL_LOAD_DIM_CUSTOMER),
            ("dim_territory", SQL_LOAD_DIM_TERRITORY),
        ):
            afetadas = hook.run(sql, handler=affected_rows)
            log.info("%s: %s linhas inseridas/atualizadas.", name, afetadas)

    @task
    def load_fact_sales() -> int:
        hook = get_hook()
        afetadas = hook.run(SQL_LOAD_FACT_SALES, handler=affected_rows)
        log.info("fact_sales: %s linhas inseridas/atualizadas.", afetadas)
        return afetadas

    @task
    def validate_load() -> None:
        hook = get_hook()
        erros = []
        for descricao, sql in SQL_VALIDATIONS.items():
            valor = hook.get_first(sql)[0]
            log.info("Validação '%s': %s", descricao, valor)
            if valor != 0:
                erros.append(f"{descricao}: {valor}")
        if erros:
            raise ValueError("Validação da carga falhou -> " + "; ".join(erros))
        total = hook.get_first("SELECT COUNT(*) FROM dw.fact_sales")[0]
        log.info("Carga validada. fact_sales possui %s registros.", total)

    @task
    def update_watermark() -> None:
        hook = get_hook()
        antes = hook.get_first(SQL_GET_WATERMARK, parameters={"process_name": PROCESS_NAME})[0]
        hook.run(SQL_UPDATE_WATERMARK, parameters={"process_name": PROCESS_NAME})
        depois = hook.get_first(SQL_GET_WATERMARK, parameters={"process_name": PROCESS_NAME})[0]
        log.info("Watermark: antes = %s | depois = %s", antes, depois)


    (
        prepare_staging()
        >> extract_incremental()
        >> load_dimensions()
        >> load_fact_sales()
        >> validate_load()
        >> update_watermark()
    )


adventureworks_sales_dw()
