SELECT ROUND(SUM(net_amount), 2) AS receita_liquida_total
FROM dw.fact_sales;

SELECT COUNT(DISTINCT sales_order_id) AS total_pedidos
FROM dw.fact_sales;

SELECT SUM(order_qty) AS itens_vendidos
FROM dw.fact_sales;

SELECT ROUND(SUM(net_amount) / COUNT(DISTINCT sales_order_id), 2) AS ticket_medio_pedido
FROM dw.fact_sales;

SELECT ROUND(SUM(discount_amount), 2) AS desconto_total
FROM dw.fact_sales;

SELECT COUNT(DISTINCT customer_key) AS clientes_distintos
FROM dw.fact_sales;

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

SELECT p.category_name                                                     AS categoria,
       ROUND(SUM(f.net_amount), 2)                                         AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2)  AS participacao_pct
FROM dw.fact_sales f
JOIN dw.dim_product p ON p.product_key = f.product_key
GROUP BY p.category_name
ORDER BY receita_liquida DESC;

SELECT t.territory_name                                                    AS territorio,
       t.country_region_code                                               AS pais,
       t.territory_group                                                   AS grupo,
       ROUND(SUM(f.net_amount), 2)                                         AS receita_liquida,
       ROUND(SUM(f.net_amount) * 100 / SUM(SUM(f.net_amount)) OVER (), 2)  AS participacao_pct
FROM dw.fact_sales f
JOIN dw.dim_territory t ON t.territory_key = f.territory_key
GROUP BY t.territory_name, t.country_region_code, t.territory_group
ORDER BY receita_liquida DESC;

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
