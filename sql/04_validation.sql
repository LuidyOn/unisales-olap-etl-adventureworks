SELECT COUNT(*) AS registros_fact_sales
FROM dw.fact_sales;

SELECT 'dw.dim_date'      AS tabela, COUNT(*) AS registros FROM dw.dim_date
UNION ALL SELECT 'dw.dim_product',   COUNT(*) FROM dw.dim_product
UNION ALL SELECT 'dw.dim_customer',  COUNT(*) FROM dw.dim_customer
UNION ALL SELECT 'dw.dim_territory', COUNT(*) FROM dw.dim_territory;

SELECT COUNT(*) FILTER (WHERE d.date_key      IS NULL) AS sem_dim_date,
       COUNT(*) FILTER (WHERE p.product_key   IS NULL) AS sem_dim_product,
       COUNT(*) FILTER (WHERE c.customer_key  IS NULL) AS sem_dim_customer,
       COUNT(*) FILTER (WHERE t.territory_key IS NULL) AS sem_dim_territory
FROM dw.fact_sales f
LEFT JOIN dw.dim_date      d ON d.date_key      = f.date_key
LEFT JOIN dw.dim_product   p ON p.product_key   = f.product_key
LEFT JOIN dw.dim_customer  c ON c.customer_key  = f.customer_key
LEFT JOIN dw.dim_territory t ON t.territory_key = f.territory_key;

SELECT sales_order_detail_id, COUNT(*) AS ocorrencias
FROM dw.fact_sales
GROUP BY sales_order_detail_id
HAVING COUNT(*) > 1;

SELECT MIN(d.full_date)         AS primeira_data,
       MAX(d.full_date)         AS ultima_data,
       COUNT(DISTINCT d.date_key) AS dias_com_venda
FROM dw.fact_sales f
JOIN dw.dim_date d ON d.date_key = f.date_key;

SELECT COUNT(*) AS linhas_com_calculo_incoerente
FROM dw.fact_sales
WHERE gross_amount <> order_qty * unit_price
   OR discount_amount <> ROUND(order_qty * unit_price * unit_price_discount, 4)
   OR net_amount   <> gross_amount - discount_amount;

SELECT process_name, last_successful_modified_at, last_run_at, last_rows_processed
FROM dw.etl_control;

SELECT (SELECT COUNT(*) FROM sales.salesorderdetail) AS itens_origem,
       (SELECT COUNT(*) FROM dw.fact_sales)          AS itens_dw;

SELECT COUNT(*) FILTER (WHERE f.sales_order_detail_id IS NULL)              AS itens_da_origem_ausentes_na_fato,
       COUNT(*) FILTER (WHERE o.salesorderdetailid IS NULL)                 AS itens_da_fato_sem_origem,
       COUNT(*) FILTER (WHERE f.order_qty <> o.orderqty
                           OR f.unit_price <> o.unitprice
                           OR f.unit_price_discount <> o.unitpricediscount) AS itens_com_medidas_diferentes
FROM sales.salesorderdetail o
FULL JOIN dw.fact_sales f ON f.sales_order_detail_id = o.salesorderdetailid;
