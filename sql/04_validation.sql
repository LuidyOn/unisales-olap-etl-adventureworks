-- =============================================================================
-- 04_validation.sql
-- Consultas simples de validação do Data Warehouse após a execução da DAG.
-- (A task validate_load da DAG executa verificações equivalentes às de
--  números 3, 4 e 6 e falha se algum resultado for diferente de zero.)
--
-- Como executar: psql -d adventureworks -f sql/04_validation.sql
-- =============================================================================

-- 1) Quantidade de registros da fact_sales
SELECT COUNT(*) AS registros_fact_sales
FROM dw.fact_sales;

-- 2) Existência e tamanho das dimensões
SELECT 'dw.dim_date'      AS tabela, COUNT(*) AS registros FROM dw.dim_date
UNION ALL SELECT 'dw.dim_product',   COUNT(*) FROM dw.dim_product
UNION ALL SELECT 'dw.dim_customer',  COUNT(*) FROM dw.dim_customer
UNION ALL SELECT 'dw.dim_territory', COUNT(*) FROM dw.dim_territory;

-- 3) Registros da fato sem dimensão correspondente (esperado: 0 em todas as colunas)
SELECT COUNT(*) FILTER (WHERE d.date_key      IS NULL) AS sem_dim_date,
       COUNT(*) FILTER (WHERE p.product_key   IS NULL) AS sem_dim_product,
       COUNT(*) FILTER (WHERE c.customer_key  IS NULL) AS sem_dim_customer,
       COUNT(*) FILTER (WHERE t.territory_key IS NULL) AS sem_dim_territory
FROM dw.fact_sales f
LEFT JOIN dw.dim_date      d ON d.date_key      = f.date_key
LEFT JOIN dw.dim_product   p ON p.product_key   = f.product_key
LEFT JOIN dw.dim_customer  c ON c.customer_key  = f.customer_key
LEFT JOIN dw.dim_territory t ON t.territory_key = f.territory_key;

-- 4) Duplicidade indevida de sales_order_detail_id (esperado: nenhuma linha)
SELECT sales_order_detail_id, COUNT(*) AS ocorrencias
FROM dw.fact_sales
GROUP BY sales_order_detail_id
HAVING COUNT(*) > 1;

-- 5) Intervalo de datas carregado na fato
SELECT MIN(d.full_date)         AS primeira_data,
       MAX(d.full_date)         AS ultima_data,
       COUNT(DISTINCT d.date_key) AS dias_com_venda
FROM dw.fact_sales f
JOIN dw.dim_date d ON d.date_key = f.date_key;

-- 6) Coerência dos cálculos financeiros (esperado: 0)
SELECT COUNT(*) AS linhas_com_calculo_incoerente
FROM dw.fact_sales
WHERE gross_amount <> order_qty * unit_price
   OR net_amount   <> gross_amount - discount_amount;

-- 7) Último watermark salvo (controle do ETL incremental)
SELECT process_name, last_successful_modified_at, last_run_at, last_rows_processed
FROM dw.etl_control;

-- 8) Comparação com a origem: itens de venda no OLTP x na fato (esperado: iguais)
SELECT (SELECT COUNT(*) FROM sales.salesorderdetail) AS itens_origem,
       (SELECT COUNT(*) FROM dw.fact_sales)          AS itens_dw;
