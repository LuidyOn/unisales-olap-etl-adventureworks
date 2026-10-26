-- =============================================================================
-- 03_kpis.sql
-- Os 10 indicadores do trabalho, calculados sobre o Data Warehouse (Star Schema).
-- Cada consulta é independente e pode ser executada isoladamente.
-- Valores monetários estão na moeda do AdventureWorks (dólar) e são arredondados
-- a 2 casas apenas para apresentação; percentuais estão em %.
--
-- KPIs 01 a 06: totais e médias do negócio (faturamento, pedidos, unidades,
-- ticket médio, descontos e clientes).
-- KPIs 07 a 10: evolução e composição da receita (crescimento anual, participação
-- por categoria, participação por território e concentração nos 5 maiores
-- produtos). Cada um é um indicador próprio; a receita absoluta de cada grupo
-- aparece nas consultas apenas como coluna de contexto.
-- Correspondência com as medidas do Power BI: docs/indicadores.md.
--
-- Como executar:
--   docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/03_kpis.sql
-- =============================================================================

-- KPI 01 - Receita líquida total (faturamento)
SELECT ROUND(SUM(net_amount), 2) AS receita_liquida_total
FROM dw.fact_sales;

-- KPI 02 - Total de pedidos (um pedido tem vários itens, por isso COUNT DISTINCT)
SELECT COUNT(DISTINCT sales_order_id) AS total_pedidos
FROM dw.fact_sales;

-- KPI 03 - Quantidade total de itens vendidos (unidades)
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

-- KPI 07 - Crescimento anual da receita líquida (%)
-- (receita do ano / receita do ano anterior - 1) * 100, calculado somente entre
-- dois anos completos (com vendas nos 12 meses). A base começa em 30/05/2022 e
-- termina em 29/06/2025: comparar um ano parcial com um completo mostraria uma
-- diferença de cobertura, não um crescimento. Anos sem comparação válida ficam NULL.
WITH meses AS (
    SELECT year AS ano, COUNT(DISTINCT month) AS meses_com_venda
    FROM dw.dim_date
    GROUP BY year
),
receita AS (
    SELECT d.year AS ano, SUM(f.net_amount) AS receita_liquida
    FROM dw.fact_sales f
    JOIN dw.dim_date d ON d.date_key = f.date_key
    GROUP BY d.year
)
SELECT r.ano,
       m.meses_com_venda,
       ROUND(r.receita_liquida, 2) AS receita_liquida,
       ROUND(a.receita_liquida, 2) AS receita_ano_anterior,
       CASE WHEN m.meses_com_venda = 12 AND ma.meses_com_venda = 12
            THEN ROUND((r.receita_liquida / a.receita_liquida - 1) * 100, 2)
       END AS crescimento_pct
FROM receita r
JOIN meses m       ON m.ano  = r.ano
LEFT JOIN receita a ON a.ano  = r.ano - 1
LEFT JOIN meses ma  ON ma.ano = r.ano - 1
ORDER BY r.ano;

-- KPI 08 - Participação de cada categoria de produto na receita líquida (%)
-- SUM(SUM(net_amount)) OVER () é a receita total, usada como denominador.
SELECT p.category_name                                                     AS categoria,
       ROUND(SUM(f.net_amount), 2)                                         AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2)  AS participacao_pct
FROM dw.fact_sales f
JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.category_name
ORDER BY receita_liquida DESC;

-- KPI 09 - Participação de cada território na receita líquida (%)
SELECT t.territory_name                                                    AS territorio,
       t.country_region_code                                               AS pais,
       t.territory_group                                                   AS grupo,
       ROUND(SUM(f.net_amount), 2)                                         AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2)  AS participacao_pct
FROM dw.fact_sales f
JOIN dw.dim_territory t ON t.territory_key = f.territory_key
GROUP BY t.territory_name, t.country_region_code, t.territory_group
ORDER BY receita_liquida DESC;

-- KPI 10 - Participação dos 5 produtos de maior receita na receita líquida (%)
-- Mede a concentração da receita em poucos produtos. O valor do indicador é a
-- participacao_acumulada_pct da quinta linha.
WITH receita_produto AS (
    SELECT p.product_name     AS produto,
           p.category_name    AS categoria,
           SUM(f.net_amount)  AS receita_liquida
    FROM dw.fact_sales f
    JOIN dw.dim_product p ON p.product_key = f.product_key
    GROUP BY p.product_name, p.category_name
)
SELECT produto,
       categoria,
       ROUND(receita_liquida, 2)                                       AS receita_liquida,
       ROUND(receita_liquida * 100 / SUM(receita_liquida) OVER (), 2)  AS participacao_pct,
       ROUND(SUM(receita_liquida) OVER (ORDER BY receita_liquida DESC ROWS UNBOUNDED PRECEDING) * 100
             / SUM(receita_liquida) OVER (), 2)                        AS participacao_acumulada_pct
FROM receita_produto
ORDER BY receita_liquida DESC
LIMIT 5;
