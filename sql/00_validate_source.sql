-- =============================================================================
-- 00_validate_source.sql
-- Verificação da base de origem (AdventureWorks OLTP no PostgreSQL)
--
-- Objetivo: confirmar, ANTES de executar o ETL, que as tabelas do domínio de
-- vendas existem, estão carregadas e possuem a coluna modifieddate usada pela
-- carga incremental.
--
-- Premissa: AdventureWorks carregado com o script "AdventureWorks-for-Postgres"
-- (lorint). Nesse script os identificadores não são citados, portanto o
-- PostgreSQL grava schemas, tabelas e colunas em letras minúsculas
-- (ex.: sales.salesorderheader, production.product, modifieddate).
--
-- Como executar: psql -d adventureworks -f sql/00_validate_source.sql
-- =============================================================================

-- 1) Existência das tabelas necessárias (a coluna "existe" deve ser true em todas)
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

-- 2) Quantidade de registros das tabelas principais
--    Referência AdventureWorks: 31.465 pedidos, 121.317 itens, 19.820 clientes,
--    504 produtos, 37 subcategorias, 4 categorias, 10 territórios.
SELECT 'sales.salesorderheader'        AS tabela, COUNT(*) AS registros FROM sales.salesorderheader
UNION ALL SELECT 'sales.salesorderdetail',         COUNT(*) FROM sales.salesorderdetail
UNION ALL SELECT 'sales.customer',                 COUNT(*) FROM sales.customer
UNION ALL SELECT 'sales.store',                    COUNT(*) FROM sales.store
UNION ALL SELECT 'sales.salesterritory',           COUNT(*) FROM sales.salesterritory
UNION ALL SELECT 'person.person',                  COUNT(*) FROM person.person
UNION ALL SELECT 'production.product',             COUNT(*) FROM production.product
UNION ALL SELECT 'production.productsubcategory',  COUNT(*) FROM production.productsubcategory
UNION ALL SELECT 'production.productcategory',     COUNT(*) FROM production.productcategory;

-- 3) Intervalo de datas das vendas (período que o DW irá cobrir)
SELECT MIN(orderdate)::date AS primeira_venda,
       MAX(orderdate)::date AS ultima_venda,
       COUNT(*)             AS pedidos
FROM sales.salesorderheader;

-- 4) Existência da coluna modifieddate (base da estratégia incremental por watermark)
--    As 9 tabelas devem aparecer no resultado.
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

-- 5) Maior modifieddate de cada tabela usada pelo ETL.
--    O watermark gravado após a carga inicial será o maior desses valores
--    (o ETL usa GREATEST entre as datas de modificação das tabelas relacionadas).
SELECT 'sales.salesorderdetail'        AS tabela, MAX(modifieddate) AS max_modifieddate FROM sales.salesorderdetail
UNION ALL SELECT 'sales.salesorderheader',        MAX(modifieddate) FROM sales.salesorderheader
UNION ALL SELECT 'sales.customer',                MAX(modifieddate) FROM sales.customer
UNION ALL SELECT 'sales.store',                   MAX(modifieddate) FROM sales.store
UNION ALL SELECT 'sales.salesterritory',          MAX(modifieddate) FROM sales.salesterritory
UNION ALL SELECT 'person.person',                 MAX(modifieddate) FROM person.person
UNION ALL SELECT 'production.product',            MAX(modifieddate) FROM production.product
UNION ALL SELECT 'production.productsubcategory', MAX(modifieddate) FROM production.productsubcategory
UNION ALL SELECT 'production.productcategory',    MAX(modifieddate) FROM production.productcategory;
