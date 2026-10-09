-- =============================================================================
-- powerbi/conferencia_adventureworks.sql
-- Consultas de conferência SQL x DAX do domínio 1 (banco Adventureworks).
-- Cada consulta corresponde a uma medida/visual do dashboard; os valores entre
-- comentários foram obtidos na carga real de 09/10/2026 (121.317 itens).
-- Como executar: docker compose exec postgres psql -U airflow -d Adventureworks -f /powerbi/conferencia_adventureworks.sql
-- (ou cole as consultas em um cliente SQL conectado a localhost:5432)
-- =============================================================================

-- 1) Cartões sem filtros (medidas Receita Líquida, Total de Pedidos, Itens Vendidos,
--    Ticket Médio, Desconto Total, Clientes Distintos, Receita Bruta, Taxa de Desconto)
--    Esperado: 109846381.39 | 31465 | 274914 | 3491.07 | 527507.93 | 19119 | 110373889.31 | 0.48%
SELECT ROUND(SUM(net_amount), 2)                                   AS receita_liquida,
       COUNT(DISTINCT sales_order_id)                              AS total_pedidos,
       SUM(order_qty)                                              AS itens_vendidos,
       ROUND(SUM(net_amount) / COUNT(DISTINCT sales_order_id), 2)  AS ticket_medio,
       ROUND(SUM(discount_amount), 2)                              AS desconto_total,
       COUNT(DISTINCT customer_key)                                AS clientes_distintos,
       ROUND(SUM(gross_amount), 2)                                 AS receita_bruta,
       ROUND(SUM(discount_amount) / SUM(gross_amount) * 100, 2)    AS taxa_desconto_pct
FROM dw.fact_sales;

-- 2) Por ano (segmentador dim_date[year]): Receita Líquida, Total de Pedidos, Clientes,
--    Ticket Médio, Receita Ano Anterior e Crescimento Anual da Receita
--    Esperado 2024: receita 43671889.49 | pedidos 14244 | crescimento 38.18 (2023 -> 2024)
WITH ano AS (
    SELECT d.year,
           SUM(f.net_amount)                 AS receita,
           COUNT(DISTINCT f.sales_order_id)  AS pedidos,
           COUNT(DISTINCT f.customer_key)    AS clientes
    FROM dw.fact_sales f
    JOIN dw.dim_date d ON d.date_key = f.date_key
    GROUP BY d.year
)
SELECT year,
       ROUND(receita, 2) AS receita_liquida,
       pedidos,
       clientes,
       ROUND(receita / pedidos, 2) AS ticket_medio,
       ROUND(LAG(receita) OVER (ORDER BY year), 2) AS receita_ano_anterior,
       ROUND((receita / LAG(receita) OVER (ORDER BY year) - 1) * 100, 2) AS crescimento_pct
FROM ano
ORDER BY year;

-- 3) Por categoria (KPI 08 + Participação na Receita (Categoria) + Taxa de Desconto)
--    Esperado: Bikes 94651172.70 (86.17%) | Components 11802593.29 (10.74%) | Clothing 2120542.52 (1.93%) | Accessories 1272072.88 (1.16%)
SELECT p.category_name,
       ROUND(SUM(f.net_amount), 2) AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2) AS participacao_pct,
       ROUND(SUM(f.discount_amount) / SUM(f.gross_amount) * 100, 2)        AS taxa_desconto_pct
FROM dw.fact_sales f
JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.category_name
ORDER BY receita_liquida DESC;

-- 4) Por território (KPI 09 + Participação na Receita (Território))
--    Esperado: Southwest 24184609.60 (22.02%) ... Germany 4915407.59 (4.47%)
SELECT t.territory_name, t.territory_group,
       ROUND(SUM(f.net_amount), 2) AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2) AS participacao_pct
FROM dw.fact_sales f
JOIN dw.dim_territory t ON t.territory_key = f.territory_key
GROUP BY t.territory_name, t.territory_group
ORDER BY receita_liquida DESC;

-- 5) Top 5 produtos (KPI 10, filtro "N principais = 5" por Receita Líquida)
--    Esperado: Mountain-200 Black, 38 (4400592.80); Black, 42; Silver, 38; Silver, 42; Silver, 46 -> 17.28% da receita
SELECT p.product_name, ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f
JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.product_name
ORDER BY receita_liquida DESC
LIMIT 5;

-- 6) Por tipo de cliente (página 3): Receita, Pedidos, Clientes, Ticket Médio
--    Esperado: Loja 80487704.17 | 3806 | 635 | 21147.58 ; Pessoa 29358677.22 | 27659 | 18484 | 1061.45
SELECT c.customer_type,
       ROUND(SUM(f.net_amount), 2)                                  AS receita_liquida,
       COUNT(DISTINCT f.sales_order_id)                             AS total_pedidos,
       COUNT(DISTINCT f.customer_key)                               AS clientes_distintos,
       ROUND(SUM(f.net_amount) / COUNT(DISTINCT f.sales_order_id), 2) AS ticket_medio
FROM dw.fact_sales f
JOIN dw.dim_customer c ON c.customer_key = f.customer_key
GROUP BY c.customer_type
ORDER BY receita_liquida DESC;

-- 7) Receita mensal (KPI 07, gráfico de linhas por ano e mês)
SELECT d.year, d.month, d.month_name, ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f
JOIN dw.dim_date d ON d.date_key = f.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

-- 8) Última carga (cartão Última Carga do DW)
SELECT process_name, last_run_at, last_rows_processed FROM dw.etl_control;
