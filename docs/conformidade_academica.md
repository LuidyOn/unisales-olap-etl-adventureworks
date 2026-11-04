# Requisitos acadêmicos e decisões do professor

Este repositório atende a dois trabalhos individuais da UniSales, com entregas separadas:

| Trabalho | Entrega no AVA | Prazo |
|----------|----------------|-------|
| **A — OLAP e ETL: Demonstração de Competência** | artigo acadêmico com o link completo deste repositório ao final | 01/12/2026, 18h |
| **B — Projeto de Desenvolvimento de Dashboard Analítico: Demonstração de Competência** | arquivo `.pbix` com os dados importados, mais apresentação e arguição individual | 25/11/2026, 18h |

Situação em 04/11/2026. Em caso de divergência com o texto dos enunciados, prevalece o texto original do professor.

## 1. Decisões confirmadas pelo professor

Orientações verbais dadas pelo professor em conversa presencial, relatadas pelo aluno e registradas aqui em 04/11/2026 (não são transcrição de um documento oficial):

1. **Origem do Trabalho A:** o AdventureWorks OLTP original da Microsoft, com um Data Warehouse próprio em PostgreSQL, modelado em Star Schema e carregado por ETL incremental no Apache Airflow.
2. **Fonte do Trabalho B:** o dashboard pode usar exatamente o DW construído no Trabalho A. Não é necessário instalar o banco de exemplo AdventureWorksDW da Microsoft.
3. **KPIs:** os mesmos 10 KPIs podem ser usados nos dois trabalhos, calculados em SQL no A e apresentados no Power BI no B, desde que corretos, relevantes e não repetitivos.
4. **Entrega do Trabalho B:** sem artigo. Entregam-se o arquivo `.pbix` com os dados importados, que deve abrir sem depender do banco, e a apresentação com defesa individual. Não é preciso colocar o link do GitHub no `.pbix`.
5. **Repositório:** os dois trabalhos podem ficar no mesmo repositório. O link completo vai no artigo do Trabalho A.
6. **Artigo do Trabalho A:** até dez páginas. Uma pequena ultrapassagem justificada é aceitável, mas a meta é ficar perto de dez páginas.
7. **Diagrama:** o professor recomendou o dbdiagram.io para o Star Schema.
8. **Escopo:** a proposta com dados de empresas da bolsa foi recusada. O projeto usa somente o AdventureWorks.

Legenda da coluna "Situação": **Atendido e validado** (executado ou conferido), **Atendido** (requisito documental cumprido), **Implementado, não validado** e **Pendente**.

## 2. Trabalho A — OLAP e ETL

| Nº | Requisito | Artefato | Evidência | Situação |
|----|-----------|----------|-----------|----------|
| 1 | AdventureWorks OLTP como origem | banco `Adventureworks` (schemas `sales`, `production`, `person`), carregado por `scripts/prepare_adventureworks.py` com os CSVs originais da Microsoft | `sql/00_validate_source.sql`; 121.317 itens de pedido na origem (`docs/evidencias_artigo.md`, seções 6 e 11) | Atendido e validado |
| 2 | Analisar o modelo de origem | `docs/documentacao_tecnica.md`, seções 1 a 3 | tabelas usadas, volumes e características do OLTP | Atendido |
| 3 | Definir dez KPIs e calculá-los em SQL | `sql/03_kpis.sql`, `docs/indicadores.md` | resultados nas seções 5 e 11 das evidências, repetidos sem diferença em 04/11/2026 | Atendido e validado |
| 4 | Star Schema e granularidade da fato | `docs/star_schema.dbml`, `docs/documentacao_tecnica.md` (seções 4 a 7 e 16) | DBML conferido contra o catálogo do PostgreSQL em 04/11/2026: tabelas, colunas, tipos e chaves sem divergência | Atendido e validado; falta exportar a figura no dbdiagram.io |
| 5 | Dicionário de dados | `docs/dicionario_dados.md` | — | Atendido |
| 6 | Data Warehouse em PostgreSQL | `sql/01_create_dw.sql` (schema `dw`) | contagens e validações das execuções reais | Atendido e validado |
| 7 | ETL incremental de registros novos ou modificados | watermark em `dw.etl_control`, staging `stg.sales_incremental`, UPSERT | execuções 1 a 8: carga inicial, 0 itens sem alterações, 4 itens e 1 item após alterações | Atendido e validado |
| 8 | Apache Airflow com DAG, tasks e dependências | `dags/adventureworks_sales_dw.py`; `docs/documentacao_tecnica.md`, seções 12 a 14 | prints 01 a 10; seis tasks sem erros de importação em 04/11/2026 | Atendido e validado |
| 9 | Evidências reais e prints | `docs/evidencias_artigo.md`, `docs/prints/` | logs, `run_id`, contagens e capturas | Atendido e validado |
| 10 | Scripts, documentação e código no GitHub | este repositório | o remoto `https://github.com/LuidyOn/unisales-olap-etl-adventureworks` respondeu 404 sem login em 04/11/2026 (privado) | Pendente: tornar público |
| 11 | Artigo com introdução, desenvolvimento (dados, ETL, modelo, indicadores e resultados), considerações finais, diagrama e link do repositório | material reunido em `docs/evidencias_artigo.md`, seção 12 | — | Pendente: aguarda o template da UniSales |

## 3. Trabalho B — Dashboard Analítico

| Nº | Requisito | Artefato | Evidência | Situação |
|----|-----------|----------|-----------|----------|
| 1 | Usar o DW AdventureWorks | o Power BI importa o schema `dw` do banco `Adventureworks` (seção 4) | fonte autorizada pelo professor (seção 1) | Atendido |
| 2 | Pelo menos dez KPIs | dez medidas DAX, as mesmas do SQL (`docs/indicadores.md`) | 66 comparações DAX × SQL sem divergência no motor do Power BI Desktop | Atendido e validado |
| 3 | Dashboard no Power BI com identidade visual | projeto `powerbi/dashboard_adventureworks.pbip`: 4 páginas, 37 visuais, tema próprio | as 4 páginas exibidas com os dados do DW no Power BI Desktop (`docs/prints/dashboard_*.png`) | Atendido e validado |
| 4 | Interatividade | segmentadores sincronizados entre páginas, filtragem cruzada, matriz expansível | definição validada; os cliques ainda não foram testados no Desktop | Implementado, não validado |
| 5 | Insights, decisões e storytelling | `docs/storytelling.md` | números conferidos em SQL e DAX | Atendido |
| 6 | Arquivo `.pbix` com os dados, que abre sem o banco | `powerbi/dashboard_adventureworks.pbix` | — | Pendente: salvar no Desktop e testar sem conexão (`powerbi/README.md`, seção 4) |
| 7 | Apresentação e arguição individual | roteiro em `docs/storytelling.md`; estudo em `docs/guia_de_estudo.md` | — | Material pronto; a apresentação é feita pelo aluno |

Não são exigidos no Trabalho B: artigo e link do GitHub dentro do `.pbix`.

## 4. Fonte de dados do Power BI

| Item | Valor |
|------|-------|
| Servidor | `localhost:5433` (parâmetro `PostgresServidor`; é a porta `POSTGRES_PORT` do `.env`) |
| Banco | `Adventureworks` (parâmetro `PostgresBanco`) |
| Tabelas importadas | `dw.dim_date`, `dw.dim_product`, `dw.dim_customer`, `dw.dim_territory`, `dw.fact_sales`, `dw.etl_control` |
| Modo | Importação: os dados ficam dentro do `.pbix`, que abre sem conexão; a atualização relê o DW |
| Não usadas | tabelas do OLTP (`sales.*`, `production.*`, `person.*`) e a staging `stg.sales_incremental` |

## 5. O que falta

1. Gerar o `.pbix` com os dados e testá-lo sem conexão ao banco (`powerbi/README.md`, seção 4), antes de 25/11/2026.
2. Testar segmentadores e filtros cruzados no Power BI Desktop.
3. Exportar a figura do Star Schema no dbdiagram.io a partir de `docs/star_schema.dbml`, salvando-a como `docs/prints/00_star_schema.png`.
4. Enviar os commits ao GitHub, tornar o repositório público e conferir o link.
5. Escrever o artigo do Trabalho A no template da UniSales, antes de 01/12/2026.
