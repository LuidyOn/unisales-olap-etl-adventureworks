-- =============================================================================
-- 03_kpis.sql
-- Os 10 indicadores do trabalho, calculados sobre o Data Warehouse (Star Schema).
-- Cada consulta é independente e pode ser executada isoladamente.
-- Valores monetários são arredondados a 2 casas apenas para apresentação.
--
-- Como executar: psql -d adventureworks -f sql/03_kpis.sql
-- =============================================================================

-- KPI 01 - Receita líquida total
SELECT ROUND(SUM(net_amount), 2) AS receita_liquida_total
FROM dw.fact_sales;

-- KPI 02 - Total de pedidos
SELECT COUNT(DISTINCT sales_order_id) AS total_pedidos
FROM dw.fact_sales;

-- KPI 03 - Quantidade total de itens vendidos
SELECT SUM(order_qty) AS itens_vendidos
FROM dw.fact_sales;

-- KPI 04 - Ticket médio por pedido (receita líquida / quantidade de pedidos)
SELECT ROUND(SUM(net_amount) / COUNT(DISTINCT sales_order_id), 2) AS ticket_medio_pedido
FROM dw.fact_sales;

-- KPI 05 - Desconto total concedido
SELECT ROUND(SUM(discount_amount), 2) AS desconto_total
FROM dw.fact_sales;

-- KPI 06 - Clientes compradores distintos
SELECT COUNT(DISTINCT customer_key) AS clientes_distintos
FROM dw.fact_sales;

-- KPI 07 - Receita mensal (evolução das vendas ao longo do tempo)
SELECT d.year                     AS ano,
       d.month                    AS mes,
       d.month_name               AS nome_mes,
       ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f
JOIN dw.dim_date d ON d.date_key = f.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- KPI 08 - Receita por categoria de produto
SELECT p.category_name            AS categoria,
       ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f
JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.category_name
ORDER BY receita_liquida DESC;

-- KPI 09 - Receita por território
SELECT t.territory_name           AS territorio,
       t.country_region_code      AS pais,
       t.territory_group          AS grupo,
       ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f
JOIN dw.dim_territory t ON t.territory_key = f.territory_key
GROUP BY t.territory_name, t.country_region_code, t.territory_group
ORDER BY receita_liquida DESC;

-- KPI 10 - Top 5 produtos por receita
SELECT p.product_name             AS produto,
       p.category_name            AS categoria,
       ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f
JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.product_name, p.category_name
ORDER BY receita_liquida DESC
LIMIT 5;
