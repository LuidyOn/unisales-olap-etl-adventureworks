# Evidências do OLAP e ETL

A [Figura 1](figura1_dbdiagram.png) é a captura original do modelo dimensional desenhado no dbdiagram.io. O [DBML](../star_schema.dbml) descreve a mesma estrela do [DDL](../../sql/01_create_dw.sql).

## Ensaios em ambiente isolado

A tabela abaixo resume as oito execuções citadas na seção 4.1 do [artigo](../artigo_olap_etl_adventureworks.pdf), realizadas em 23/11/2026 numa base descartável.

| Execução | Situação | Itens extraídos | Resultado |
|---|---|---:|---|
| 1 | carga inicial, sem marca gravada | 121.317 | sucesso |
| 2 | sem alterações | 0 | sucesso |
| 3 | 1 item alterado com a data da marca | 1 | sucesso |
| 4 | 1 produto renomeado | 5 | sucesso |
| 5 | 1 linha da fato adulterada | 0 | falha |
| 6 | marca zerada para recuperação | 1 | sucesso |
| 7 | 3 itens alterados com data nova | 3 | sucesso |
| 8 | valores originais restaurados | 9 | sucesso |

A [Figura 2](airflow_grafo_execucao7.png) corresponde ao grafo das seis tarefas da execução 7. A [Figura 3](airflow_log_extracao_execucao7.png) mostra o log dessa extração, que retornou três itens. A [Figura 4](dbeaver_kpi09_territorios.png) mostra os resultados do indicador por território no DBeaver após restaurar os valores da origem na pilha de teste.

Os ensaios também verificaram confronto de conteúdo, alterações com a mesma data da marca, transações tardias dentro da janela e recuperação após falha.

## Homologação no ambiente local

Em 28/11/2026 às 22h28, horário de São Paulo, a execução manual `marco19_pc_pessoal_20261128_222827` concluiu as seis tarefas do Airflow na primeira tentativa, em 23,33 segundos. Foram extraídos e gravados zero itens, com o watermark mantido em `2025-09-11 11:15:07.497`.

A [conferência da origem](../../sql/00_validate_source.sql), os [dez KPIs](../../sql/03_kpis.sql) e a [validação de integridade](../../sql/04_validation.sql) foram executados em leitura no PostgreSQL. A reconciliação confirmou 121.317 itens na origem e no DW, com zero duplicatas, órfãos ou divergências de medidas. Os indicadores reproduziram os resultados da Tabela 2 do artigo, incluindo US$ 109.846.381,39 de receita líquida, 31.465 pedidos, 19.119 clientes e crescimento de 38,18% em 2024 sobre 2023.
