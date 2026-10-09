-- =============================================================================
-- sql/b3/03_kpis.sql
-- Os dez indicadores financeiros do domínio B3, calculados sobre o Star Schema
-- do banco "b3". Cada consulta é independente.
--
-- Unidades: indicadores 1 a 5, 8, 9 e 10 em percentual (%); 6 e 7 em R$ milhões.
-- Divisões protegidas com NULLIF: denominador zero produz NULL, não zero.
-- Crescimentos (8 e 9) são NULL quando não há o exercício imediatamente
-- anterior ou quando a base é zero ou negativa (um percentual sobre base
-- negativa seria enganoso); o indicador 9 traz também a variação absoluta.
-- Datas: "exercicio" é o ano da demonstração (DT_REFER 31/12); as cotações
-- usam a data do pregão; data_coleta registra quando o ETL coletou o dado.
--
-- Como executar: docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/03_kpis.sql
-- =============================================================================

-- KPI 01 - ROE (retorno sobre o patrimônio líquido) = lucro líquido / patrimônio líquido x 100
SELECT e.ticker, f.exercicio,
       ROUND(f.lucro_liquido / NULLIF(f.patrimonio_liquido, 0) * 100, 2) AS roe_pct
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 02 - ROA (retorno sobre ativos) = lucro líquido / ativo total x 100
SELECT e.ticker, f.exercicio,
       ROUND(f.lucro_liquido / NULLIF(f.ativo_total, 0) * 100, 2) AS roa_pct
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 03 - Margem líquida = lucro líquido / receita líquida x 100
SELECT e.ticker, f.exercicio,
       ROUND(f.lucro_liquido / NULLIF(f.receita_liquida, 0) * 100, 2) AS margem_liquida_pct
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 04 - Margem operacional = resultado antes do resultado financeiro e dos tributos / receita líquida x 100
SELECT e.ticker, f.exercicio,
       ROUND(f.resultado_operacional / NULLIF(f.receita_liquida, 0) * 100, 2) AS margem_operacional_pct
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 05 - Endividamento geral = (passivo circulante + passivo não circulante) / ativo total x 100
SELECT e.ticker, f.exercicio,
       ROUND((f.passivo_circulante + f.passivo_nao_circulante) / NULLIF(f.ativo_total, 0) * 100, 2) AS endividamento_geral_pct
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 06 - Receita líquida anual (R$ milhões)
SELECT e.ticker, f.exercicio,
       ROUND(f.receita_liquida, 2) AS receita_liquida_mi
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 07 - Lucro líquido anual (R$ milhões)
SELECT e.ticker, f.exercicio,
       ROUND(f.lucro_liquido, 2) AS lucro_liquido_mi
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- KPI 08 - Crescimento anual da receita líquida = (receita do ano / receita do ano anterior - 1) x 100
--          NULL quando não existe o exercício imediatamente anterior ou a base é <= 0.
WITH serie AS (
    SELECT e.ticker, f.exercicio, f.receita_liquida,
           LAG(f.exercicio)       OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS exercicio_anterior,
           LAG(f.receita_liquida) OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS receita_anterior
    FROM dw.fact_financeiro_anual f
    JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
)
SELECT ticker, exercicio,
       ROUND(receita_liquida, 2) AS receita_liquida_mi,
       ROUND(receita_anterior, 2) AS receita_anterior_mi,
       CASE WHEN exercicio_anterior = exercicio - 1 AND receita_anterior > 0
            THEN ROUND((receita_liquida / receita_anterior - 1) * 100, 2) END AS crescimento_receita_pct
FROM serie
ORDER BY ticker, exercicio;

-- KPI 09 - Crescimento anual do lucro líquido = (lucro do ano / lucro do ano anterior - 1) x 100
--          NULL quando a base é <= 0 (prejuízo ou zero no ano anterior); a variação
--          absoluta em R$ milhões é informada para esses casos.
WITH serie AS (
    SELECT e.ticker, f.exercicio, f.lucro_liquido,
           LAG(f.exercicio)     OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS exercicio_anterior,
           LAG(f.lucro_liquido) OVER (PARTITION BY f.empresa_key ORDER BY f.exercicio) AS lucro_anterior
    FROM dw.fact_financeiro_anual f
    JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
)
SELECT ticker, exercicio,
       ROUND(lucro_liquido, 2)  AS lucro_liquido_mi,
       ROUND(lucro_anterior, 2) AS lucro_anterior_mi,
       CASE WHEN exercicio_anterior = exercicio - 1
            THEN ROUND(lucro_liquido - lucro_anterior, 2) END AS variacao_lucro_mi,
       CASE WHEN exercicio_anterior = exercicio - 1 AND lucro_anterior > 0
            THEN ROUND((lucro_liquido / lucro_anterior - 1) * 100, 2) END AS crescimento_lucro_pct
FROM serie
ORDER BY ticker, exercicio;

-- KPI 10 - Variação percentual da cotação ajustada no período
--          = (último fechamento ajustado do período / primeiro fechamento ajustado do período - 1) x 100
-- 10a) por empresa e ano-calendário (primeiro e último pregão de cada ano)
SELECT e.ticker, d.ano,
       MIN(d.data) AS primeiro_pregao,
       MAX(d.data) AS ultimo_pregao,
       (ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data))[1]      AS primeiro_fechamento,
       (ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data DESC))[1] AS ultimo_fechamento,
       ROUND(((ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data DESC))[1]
              / NULLIF((ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data))[1], 0) - 1) * 100, 2) AS variacao_cotacao_pct
FROM dw.fact_cotacao_diaria c
JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
JOIN dw.dim_data d    ON d.data_key = c.data_key
GROUP BY e.ticker, d.ano
ORDER BY e.ticker, d.ano;

-- 10b) para um período qualquer: ajuste as duas datas do CTE "periodo"
WITH periodo AS (
    SELECT DATE '2023-01-01' AS inicio, CURRENT_DATE AS fim
),
serie AS (
    SELECT e.ticker, d.data, c.fechamento_ajustado
    FROM dw.fact_cotacao_diaria c
    JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
    JOIN dw.dim_data d    ON d.data_key = c.data_key
    CROSS JOIN periodo p
    WHERE d.data BETWEEN p.inicio AND p.fim
)
SELECT ticker,
       MIN(data) AS primeiro_pregao,
       MAX(data) AS ultimo_pregao,
       (ARRAY_AGG(fechamento_ajustado ORDER BY data))[1]      AS primeiro_fechamento,
       (ARRAY_AGG(fechamento_ajustado ORDER BY data DESC))[1] AS ultimo_fechamento,
       ROUND(((ARRAY_AGG(fechamento_ajustado ORDER BY data DESC))[1]
              / NULLIF((ARRAY_AGG(fechamento_ajustado ORDER BY data))[1], 0) - 1) * 100, 2) AS variacao_cotacao_pct
FROM serie
GROUP BY ticker
ORDER BY ticker;
