SELECT e.schema_name,
       e.table_name,
       (t.table_name IS NOT NULL) AS existe
FROM (VALUES
        ('sales',      'salesorderheader'),
        ('sales',      'salesorderdetail'),
        ('sales',      'customer'),
        ('sales',      'store'),
        ('sales',      'salesterritory'),
        ('person',     'person'),
        ('production', 'product'),
        ('production', 'productsubcategory'),
        ('production', 'productcategory')
     ) AS e (schema_name, table_name)
LEFT JOIN information_schema.tables t
       ON t.table_schema = e.schema_name
      AND t.table_name   = e.table_name
ORDER BY e.schema_name, e.table_name;

SELECT 'sales.salesorderheader'        AS tabela, COUNT(*) AS registros FROM sales.salesorderheader
UNION ALL SELECT 'sales.salesorderdetail',         COUNT(*) FROM sales.salesorderdetail
UNION ALL SELECT 'sales.customer',                 COUNT(*) FROM sales.customer
UNION ALL SELECT 'sales.store',                    COUNT(*) FROM sales.store
UNION ALL SELECT 'sales.salesterritory',           COUNT(*) FROM sales.salesterritory
UNION ALL SELECT 'person.person',                  COUNT(*) FROM person.person
UNION ALL SELECT 'production.product',             COUNT(*) FROM production.product
UNION ALL SELECT 'production.productsubcategory',  COUNT(*) FROM production.productsubcategory
UNION ALL SELECT 'production.productcategory',     COUNT(*) FROM production.productcategory;

SELECT MIN(orderdate)::date AS primeira_venda,
       MAX(orderdate)::date AS ultima_venda,
       COUNT(*)             AS pedidos
FROM sales.salesorderheader;

SELECT table_schema, table_name, column_name, data_type
FROM information_schema.columns
WHERE column_name = 'modifieddate'
  AND (table_schema, table_name) IN (
        ('sales', 'salesorderheader'), ('sales', 'salesorderdetail'),
        ('sales', 'customer'),         ('sales', 'store'),
        ('sales', 'salesterritory'),   ('person', 'person'),
        ('production', 'product'),     ('production', 'productsubcategory'),
        ('production', 'productcategory'))
ORDER BY table_schema, table_name;

SELECT 'sales.salesorderdetail'        AS tabela, MAX(modifieddate) AS max_modifieddate FROM sales.salesorderdetail
UNION ALL SELECT 'sales.salesorderheader',        MAX(modifieddate) FROM sales.salesorderheader
UNION ALL SELECT 'sales.customer',                MAX(modifieddate) FROM sales.customer
UNION ALL SELECT 'sales.store',                   MAX(modifieddate) FROM sales.store
UNION ALL SELECT 'sales.salesterritory',          MAX(modifieddate) FROM sales.salesterritory
UNION ALL SELECT 'person.person',                 MAX(modifieddate) FROM person.person
UNION ALL SELECT 'production.product',            MAX(modifieddate) FROM production.product
UNION ALL SELECT 'production.productsubcategory', MAX(modifieddate) FROM production.productsubcategory
UNION ALL SELECT 'production.productcategory',    MAX(modifieddate) FROM production.productcategory;
