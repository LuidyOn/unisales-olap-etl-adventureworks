# Índice de evidências do artigo e do Marco 10

## Evidências históricas preservadas

As oito execuções anteriores, seus run_ids e resultados foram registrados no commit-base `6c36816`. O texto completo anterior foi preservado em `../Auxiliares/AdventureWorks_Marco10_2026-11-21/antes/docs/evidencias_artigo.md` (caminho a partir da raiz do repositório) e pode ser recuperado também por `git show 6c36816:docs/evidencias_artigo.md`. Seus horários/resultados não devem ser confundidos com o metadatabase novo do Marco 10.

| Evidência | Conteúdo/origem |
|---|---|
| `prints/00_star_schema.png` | PlantUML histórico; ainda não exportado pelo dbdiagram.io |
| `prints/01_lista_dags.png` a `05_execucao1.png` | Capturas reais históricas da interface Airflow |
| `prints/06_execucao1_log_extract.png` | Carga inicial histórica de 121.317 itens |
| `prints/07_execucao2_log_extract.png` | Execução histórica sem alterações: 0 |
| `prints/08_execucao3_log_extract.png` | Alterações históricas: 4 itens |
| `prints/09_execucao3_log_watermark.png`, `10_execucao1_log_watermark.png` | Watermarks históricos |
| `prints/dashboard_*.png` | Quatro páginas na revisão visual anterior |

A Tabela 1 do artigo continua com as oito execuções históricas manuais. As definições vigentes dos dez KPIs estão em `indicadores.md` e `../sql/03_kpis.sql`; os KPIs 07–10 da primeira versão eram diferentes e não devem ser reutilizados sem essa distinção.

## Coleta atual — 21/11/2026, São Paulo

`validacoes_marco10.json` contém as consultas SQL e DAX efetivamente executadas, catálogo, runs/tasks, conexão sem senha, parâmetros da DAG, hashes, inventário e testes temporários. São dois runs novos: um `scheduled`, com 121.317 itens; um manual, com 0. Há 12 tasks em sucesso, 51 comparações numéricas iguais e 16 expressões PBIX/TMDL iguais. O relatório completo e seus limites estão em `marco10_auditoria.md`.

| Arquivo | Teste real observado |
|---|---|
| `prints/marco10_powerbi_1.png` a `marco10_powerbi_4.png` | Quatro páginas com dados, marca Salesiano, narrativa e KPIs |
| `prints/marco10_powerbi_filtro_europe.png` | Europe sincronizado ao navegar e KPI 07 em 172,10% |
| `prints/marco10_powerbi_limpar.png` | Botão ativado por teclado, Todos e 38,18% restaurados |
| `prints/marco10_powerbi_drill_down.png` | Avanço da hierarquia temporal de anos a trimestres |
| `prints/marco10_powerbi_drill_up.png` | Retorno da hierarquia a anos |
| `prints/marco10_powerbi_offline.png` | Página respondendo com PostgreSQL/Airflow parados e valores totais preservados |

As capturas do Desktop foram feitas de janelas reais. Não são evidência de execução no DBeaver, tela Connections ou exportação dbdiagram.io. Esses testes/capturas continuam manuais. Os SQLs reais e o teste em temporárias não alteraram as tabelas da origem; o PBIX manteve o hash original.

Scripts de coleta, logs e prévias de paginação ficam em Auxiliares/validacao e no diretório local ignorado `logs/marco10`. A revisão final do DOCX teve nove páginas; as prévias não substituem o arquivo de entrega.
