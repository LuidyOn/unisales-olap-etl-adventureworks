-- =============================================================================
-- powerbi/conferencia_adventureworks.sql
-- Consultas de conferência SQL x DAX: cada consulta reproduz um visual do
-- dashboard. Os valores esperados (comentários) são do DW no estado da carga
-- inicial (121.317 itens) e foram conferidos em 26/10/2026 contra as medidas DAX
-- no motor do Power BI Desktop (66 comparações, nenhuma divergência).
--
-- Como executar (a pasta powerbi/ não é montada no container; o arquivo vai pela
-- entrada padrão):
--   Git Bash:   docker compose exec -T postgres psql -U airflow -d Adventureworks < powerbi/conferencia_adventureworks.sql
--   PowerShell: Get-Content powerbi/conferencia_adventureworks.sql | docker compose exec -T postgres psql -U airflow -d Adventureworks
-- =============================================================================

-- 1) Página 1, cartões (KPIs 01 a 06) e apoio, sem filtros
--    Esperado: 109846381.39 | 31465 | 274914 | 3491.07 | 527507.93 | 19119 | receita bruta 110373889.31 | taxa de desconto 0.48%
SELECT ROUND(SUM(net_amount), 2)                                  AS receita_liquida,
       COUNT(DISTINCT sales_order_id)                             AS total_pedidos,
       SUM(order_qty)                                             AS itens_vendidos,
       ROUND(SUM(net_amount) / COUNT(DISTINCT sales_order_id), 2) AS ticket_medio,
       ROUND(SUM(discount_amount), 2)                             AS desconto_total,
       COUNT(DISTINCT customer_key)                               AS clientes_distintos,
       ROUND(SUM(gross_amount), 2)                                AS receita_bruta,
       ROUND(SUM(discount_amount) * 100 / SUM(gross_amount), 2)   AS taxa_desconto_pct
FROM dw.fact_sales;

-- 2) Página 1, cartão "Última carga do DW (UTC)"
SELECT process_name, last_run_at, last_successful_modified_at, last_rows_processed FROM dw.etl_control;

-- 3) Página 2, tabela do KPI 07 (crescimento só entre anos completos)
--    Esperado: 2022 8 meses; 2023 12; 2024 12 e crescimento 38.18; 2025 6 meses
WITH meses AS (SELECT year AS ano, COUNT(DISTINCT month) AS meses FROM dw.dim_date GROUP BY year),
receita AS (SELECT d.year AS ano, SUM(f.net_amount) AS receita
            FROM dw.fact_sales f JOIN dw.dim_date d ON d.date_key = f.date_key GROUP BY d.year)
SELECT r.ano, m.meses AS meses_com_venda, ROUND(r.receita, 2) AS receita_liquida,
       ROUND(a.receita, 2) AS receita_ano_anterior,
       CASE WHEN m.meses = 12 AND ma.meses = 12 THEN ROUND((r.receita / a.receita - 1) * 100, 2) END AS crescimento_pct
FROM receita r JOIN meses m ON m.ano = r.ano
LEFT JOIN receita a ON a.ano = r.ano - 1 LEFT JOIN meses ma ON ma.ano = r.ano - 1
ORDER BY r.ano;

-- 4) Página 2, colunas e linha por ano (pedidos e ticket médio)
--    Esperado: 2023 3830 pedidos e ticket 8251.94; 2024 14244 e 3065.98; 2025 11699 e 1710.28
SELECT d.year AS ano, COUNT(DISTINCT f.sales_order_id) AS pedidos,
       ROUND(SUM(f.net_amount) / COUNT(DISTINCT f.sales_order_id), 2) AS ticket_medio
FROM dw.fact_sales f JOIN dw.dim_date d ON d.date_key = f.date_key
GROUP BY d.year ORDER BY d.year;

-- 5) Página 2, sazonalidade (receita por mês em cada ano)
--    Esperado: maiores meses de 2024 = junho (5063798.38), julho (4918580.18) e outubro (4820725.33)
SELECT d.year AS ano, d.month AS mes, ROUND(SUM(f.net_amount), 2) AS receita_liquida
FROM dw.fact_sales f JOIN dw.dim_date d ON d.date_key = f.date_key
GROUP BY d.year, d.month ORDER BY d.year, d.month;

-- 6) Página 3, KPI 08 e matriz de categorias
--    Esperado: Bikes 86.17% | Components 10.74% | Clothing 1.93% | Accessories 1.16%
SELECT p.category_name AS categoria,
       ROUND(SUM(f.net_amount), 2)                                        AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2) AS participacao_pct,
       SUM(f.order_qty)                                                   AS itens_vendidos,
       ROUND(SUM(f.discount_amount), 2)                                   AS desconto_total,
       ROUND(SUM(f.discount_amount) * 100 / SUM(f.gross_amount), 2)       AS taxa_desconto_pct
FROM dw.fact_sales f JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.category_name ORDER BY receita_liquida DESC;

-- 7) Página 3, KPI 10 (cartão = participação acumulada da quinta linha) e gráfico dos 5 maiores
--    Esperado: Mountain-200 Black, 38 (4400592.80) ... Silver, 46 (3434256.94); acumulado 17.28%
WITH receita_produto AS (
    SELECT p.product_name AS produto, SUM(f.net_amount) AS receita
    FROM dw.fact_sales f JOIN dw.dim_product p ON p.product_key = f.product_key
    GROUP BY p.product_name)
SELECT produto, ROUND(receita, 2) AS receita_liquida,
       ROUND(SUM(receita) OVER (ORDER BY receita DESC ROWS UNBOUNDED PRECEDING) * 100 / SUM(receita) OVER (), 2) AS participacao_acumulada_pct
FROM receita_produto ORDER BY receita DESC LIMIT 5;

-- 8) Página 4, KPI 09 e tabela de territórios
--    Esperado: Southwest 22.02% (24184609.60) ... Germany 4.47%; ticket médio por território na tabela
SELECT t.territory_name AS territorio, t.territory_group AS grupo,
       ROUND(SUM(f.net_amount), 2)                                        AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2) AS participacao_pct,
       COUNT(DISTINCT f.sales_order_id)                                   AS pedidos,
       ROUND(SUM(f.net_amount) / COUNT(DISTINCT f.sales_order_id), 2)     AS ticket_medio,
       COUNT(DISTINCT f.customer_key)                                     AS clientes
FROM dw.fact_sales f JOIN dw.dim_territory t ON t.territory_key = f.territory_key
GROUP BY t.territory_name, t.territory_group ORDER BY receita_liquida DESC;

-- 9) Página 4, rosca e tabela por tipo de cliente
--    Esperado: Loja 635 clientes, 3806 pedidos, ticket 21147.58, receita 80487704.17 (73.27%);
--              Pessoa 18484 clientes, 27659 pedidos, ticket 1061.45, receita 29358677.22 (26.73%)
SELECT c.customer_type AS tipo_cliente,
       COUNT(DISTINCT f.customer_key)                                     AS clientes,
       COUNT(DISTINCT f.sales_order_id)                                   AS pedidos,
       ROUND(SUM(f.net_amount) / COUNT(DISTINCT f.sales_order_id), 2)     AS ticket_medio,
       ROUND(SUM(f.net_amount), 2)                                        AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2) AS participacao_pct
FROM dw.fact_sales f JOIN dw.dim_customer c ON c.customer_key = f.customer_key
GROUP BY c.customer_type ORDER BY receita_liquida DESC;

-- 10) Conferência com filtros: segmentador Ano = 2024 na tabela de territórios por grupo (KPI 07)
--     Esperado: Europe 172.10 | Pacific 100.87 | North America 13.92
SELECT t.territory_group AS grupo,
       ROUND((SUM(f.net_amount) FILTER (WHERE d.year = 2024) / SUM(f.net_amount) FILTER (WHERE d.year = 2023) - 1) * 100, 2) AS crescimento_2024_pct
FROM dw.fact_sales f JOIN dw.dim_date d ON d.date_key = f.date_key
JOIN dw.dim_territory t ON t.territory_key = f.territory_key
GROUP BY t.territory_group ORDER BY crescimento_2024_pct DESC;

-- 11) Conferência com filtros: segmentador Categoria = Bikes no cartão do KPI 10
--     Esperado: 20.05
SELECT ROUND(SUM(receita) * 100 / (SELECT SUM(f.net_amount) FROM dw.fact_sales f
                                   JOIN dw.dim_product p ON p.product_key = f.product_key
                                   WHERE p.category_name = 'Bikes'), 2) AS top5_bikes_pct
FROM (SELECT SUM(f.net_amount) AS receita
      FROM dw.fact_sales f JOIN dw.dim_product p ON p.product_key = f.product_key
      WHERE p.category_name = 'Bikes'
      GROUP BY p.product_name ORDER BY receita DESC LIMIT 5) cinco_maiores;
