-- =============================================================================
-- sql/b3/04_validation.sql
-- Consultas de validação do DW financeiro (banco "b3") após as cargas.
-- As tasks validate_load das DAGs executam verificações equivalentes e falham
-- quando algum resultado esperado como zero é diferente de zero.
--
-- Como executar: docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/04_validation.sql
-- =============================================================================

-- 1) Tamanho das tabelas
SELECT 'dw.dim_empresa'            AS tabela, COUNT(*) AS registros FROM dw.dim_empresa
UNION ALL SELECT 'dw.dim_data',              COUNT(*) FROM dw.dim_data
UNION ALL SELECT 'dw.fact_financeiro_anual', COUNT(*) FROM dw.fact_financeiro_anual
UNION ALL SELECT 'dw.fact_cotacao_diaria',   COUNT(*) FROM dw.fact_cotacao_diaria;

-- 2) As cinco empresas e seus códigos CVM (esperado: 5 linhas, códigos de 6 dígitos)
SELECT ticker, nome, setor, cd_cvm, (cd_cvm ~ '^[0-9]{6}$') AS cd_cvm_valido
FROM dw.dim_empresa
ORDER BY ticker;

-- 3) Granularidade e integridade das demonstrações (esperado: 0 em todas as colunas)
SELECT COUNT(*) FILTER (WHERE e.empresa_key IS NULL)                     AS fin_sem_empresa,
       COUNT(*) FILTER (WHERE d.data_key IS NULL)                        AS fin_sem_data,
       COUNT(*) FILTER (WHERE f.dt_refer <> MAKE_DATE(f.exercicio, 12, 31)) AS fin_dt_refer_fora_de_31_12,
       COUNT(*) FILTER (WHERE f.receita_liquida = 0 AND f.lucro_liquido = 0
                          AND f.ativo_total = 0)                         AS fin_linhas_zeradas
FROM dw.fact_financeiro_anual f
LEFT JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
LEFT JOIN dw.dim_data d    ON d.data_key = f.data_key;

-- 4) Exercícios carregados por empresa (um registro por empresa e exercício)
SELECT e.ticker, f.exercicio, f.dt_refer, f.versao, f.fonte_arquivo, f.data_coleta
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- 5) Integridade das cotações (esperado: 0 em todas as colunas)
SELECT COUNT(*) FILTER (WHERE e.empresa_key IS NULL)      AS cot_sem_empresa,
       COUNT(*) FILTER (WHERE d.data_key IS NULL)         AS cot_sem_data,
       COUNT(*) FILTER (WHERE c.fechamento_ajustado <= 0) AS cot_nao_positiva,
       COUNT(*) FILTER (WHERE d.data > CURRENT_DATE)      AS cot_data_futura,
       COUNT(*) FILTER (WHERE EXTRACT(ISODOW FROM d.data) IN (6, 7)) AS cot_fim_de_semana
FROM dw.fact_cotacao_diaria c
LEFT JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
LEFT JOIN dw.dim_data d    ON d.data_key = c.data_key;

-- 6) Cobertura das cotações por empresa (primeiro e último pregão, quantidade de pregões)
SELECT e.ticker, MIN(d.data) AS primeiro_pregao, MAX(d.data) AS ultimo_pregao, COUNT(*) AS pregoes
FROM dw.fact_cotacao_diaria c
JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
JOIN dw.dim_data d    ON d.data_key = c.data_key
GROUP BY e.ticker
ORDER BY e.ticker;

-- 7) Duplicidade (esperado: nenhuma linha; as chaves primárias já impedem)
SELECT 'financeiro' AS fato, empresa_key, exercicio::text AS chave, COUNT(*) AS ocorrencias
FROM dw.fact_financeiro_anual GROUP BY empresa_key, exercicio HAVING COUNT(*) > 1
UNION ALL
SELECT 'cotacao', empresa_key, data_key::text, COUNT(*)
FROM dw.fact_cotacao_diaria GROUP BY empresa_key, data_key HAVING COUNT(*) > 1;

-- 8) Controle incremental (watermarks das duas DAGs)
SELECT process_name, chave, ultima_data_pregao, versao_arquivo_fonte, last_run_at, last_rows_processed
FROM dw.etl_control
ORDER BY process_name, chave;

-- 9) Indicadores anuais prontos para o Power BI (view com os dez KPIs)
SELECT * FROM dw.vw_indicadores_anuais ORDER BY ticker, exercicio;
