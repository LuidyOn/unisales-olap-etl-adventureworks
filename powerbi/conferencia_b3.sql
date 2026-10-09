-- =============================================================================
-- powerbi/conferencia_b3.sql
-- Consultas de conferência SQL x DAX do domínio 2 (banco b3).
-- Valores entre comentários obtidos na carga real de 09/10/2026
-- (15 demonstrações 2023-2025; 4.715 pregões de 02/01/2023 a 09/10/2026).
-- Como executar: docker compose exec postgres psql -U airflow -d b3 -f /powerbi/conferencia_b3.sql
-- =============================================================================

-- 1) Matriz da página 4 e tabela da página 5: os dez indicadores por empresa e exercício
--    (mesmos valores das medidas ROE, ROA, Margem Líquida, Margem Operacional,
--    Endividamento Geral, Receita/Lucro (R$ mi), Crescimento da Receita/Lucro,
--    Variação da Cotação com o ano selecionado).
--    Esperado (2025): PETR4 roe 26.49 | SMFT3 11.31 | VIVT3 8.95 | VALE3 6.25 | MGLU3 1.81;
--    SMFT3 2025 endividamento 73.66 e crescimento da receita 29.77; MGLU3 2024 crescimento do lucro NULL (base negativa).
SELECT ticker, exercicio, roe_pct, roa_pct, margem_liquida_pct, margem_operacional_pct,
       endividamento_geral_pct, receita_liquida_mi, lucro_liquido_mi,
       crescimento_receita_pct, crescimento_lucro_pct, variacao_lucro_mi, variacao_cotacao_ano_pct
FROM dw.vw_indicadores_anuais
ORDER BY ticker, exercicio;

-- 2) Mesmos indicadores calculados diretamente sobre a fato (conferência da view
--    e das medidas "sobre a fato"): devem coincidir com a consulta 1.
SELECT e.ticker, f.exercicio,
       ROUND(f.lucro_liquido / NULLIF(f.patrimonio_liquido, 0) * 100, 2)                           AS roe_pct,
       ROUND(f.lucro_liquido / NULLIF(f.ativo_total, 0) * 100, 2)                                  AS roa_pct,
       ROUND(f.lucro_liquido / NULLIF(f.receita_liquida, 0) * 100, 2)                              AS margem_liquida_pct,
       ROUND(f.resultado_operacional / NULLIF(f.receita_liquida, 0) * 100, 2)                      AS margem_operacional_pct,
       ROUND((f.passivo_circulante + f.passivo_nao_circulante) / NULLIF(f.ativo_total, 0) * 100, 2) AS endividamento_geral_pct
FROM dw.fact_financeiro_anual f
JOIN dw.dim_empresa e ON e.empresa_key = f.empresa_key
ORDER BY e.ticker, f.exercicio;

-- 3) Cartões da página 6 com uma empresa e um intervalo de datas (medidas Primeiro
--    Fechamento, Último Fechamento, Variação da Cotação, Pregões).
--    Ajuste ticker e datas conforme a seleção feita no dashboard.
--    Esperado para MGLU3 em 2025: 5.889587 -> 8.856711 = +50.38% em 250 pregões
--    Esperado para PETR4 de 2023-01-02 a 2026-10-09: 12.196251 -> 56.070000 = +359.73%
WITH periodo AS (SELECT 'MGLU3' AS ticker, DATE '2025-01-01' AS inicio, DATE '2025-12-31' AS fim),
serie AS (
    SELECT d.data, c.fechamento_ajustado
    FROM dw.fact_cotacao_diaria c
    JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
    JOIN dw.dim_data d    ON d.data_key = c.data_key
    JOIN periodo p ON p.ticker = e.ticker AND d.data BETWEEN p.inicio AND p.fim
)
SELECT MIN(data) AS primeiro_pregao, MAX(data) AS ultimo_pregao, COUNT(*) AS pregoes,
       (ARRAY_AGG(fechamento_ajustado ORDER BY data))[1]      AS primeiro_fechamento,
       (ARRAY_AGG(fechamento_ajustado ORDER BY data DESC))[1] AS ultimo_fechamento,
       ROUND(((ARRAY_AGG(fechamento_ajustado ORDER BY data DESC))[1]
              / NULLIF((ARRAY_AGG(fechamento_ajustado ORDER BY data))[1], 0) - 1) * 100, 2) AS variacao_pct
FROM serie;

-- 4) Tabela da página 6 por ano (KPI 10 por ano-calendário, todas as empresas)
SELECT e.ticker, d.ano,
       (ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data))[1]      AS primeiro_fechamento,
       (ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data DESC))[1] AS ultimo_fechamento,
       ROUND(((ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data DESC))[1]
              / NULLIF((ARRAY_AGG(c.fechamento_ajustado ORDER BY d.data))[1], 0) - 1) * 100, 2) AS variacao_pct,
       COUNT(*) AS pregoes
FROM dw.fact_cotacao_diaria c
JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
JOIN dw.dim_data d    ON d.data_key = c.data_key
GROUP BY e.ticker, d.ano
ORDER BY e.ticker, d.ano;

-- 5) Fechamento médio por ano (medida Fechamento Médio (R$)), uma empresa
SELECT e.ticker, d.ano, ROUND(AVG(c.fechamento_ajustado), 2) AS fechamento_medio
FROM dw.fact_cotacao_diaria c
JOIN dw.dim_empresa e ON e.empresa_key = c.empresa_key
JOIN dw.dim_data d    ON d.data_key = c.data_key
GROUP BY e.ticker, d.ano
ORDER BY e.ticker, d.ano;

-- 6) Cartões de controle (Última Carga do DW, Último Pregão Carregado)
SELECT process_name, chave, ultima_data_pregao, last_run_at FROM dw.etl_control ORDER BY 1, 2;
