# Rastreabilidade dos requisitos acadêmicos

Este repositório atende a dois trabalhos individuais da UniSales:

- **Trabalho A — OLAP e ETL: Demonstração de Competência.**
- **Trabalho B — Projeto de Desenvolvimento de Dashboard Analítico: Demonstração de Competência.**

As listas abaixo seguem os requisitos dos dois enunciados na forma resumida usada no planejamento do projeto. Em caso de divergência, prevalece o texto original do professor. Situação em 26/10/2026.

Legenda da coluna "Situação":

- **Atendido e validado**: o artefato existe e foi executado ou conferido.
- **Atendido**: requisito documental, cumprido pelo texto indicado.
- **Implementado, não validado**: o artefato existe, mas a verificação depende de uma etapa ainda não realizada.
- **Pendente**: ainda não feito.
- **Ambíguo**: a forma de cumprimento depende de confirmação do professor.

## 1. Trabalho A — OLAP e ETL

| Nº | Requisito | Artefato | Evidência | Situação |
|----|-----------|----------|-----------|----------|
| 1 | AdventureWorks OLTP como origem | banco `Adventureworks` (schemas `sales`, `production`, `person`), carregado por `scripts/prepare_adventureworks.py` | `sql/00_validate_source.sql`; 121.317 itens de pedido na origem (`docs/evidencias_artigo.md`, seções 6 e 11) | Atendido e validado |
| 2 | Analisar o modelo operacional | `docs/documentacao_tecnica.md`, seções 1 a 3 | tabelas usadas, volumes e características do OLTP | Atendido |
| 3 | Propor dez indicadores relevantes | `docs/indicadores.md` | matriz de rastreabilidade; mudança dos KPIs 07 a 10 documentada | Atendido e validado |
| 4 | Data Warehouse em PostgreSQL | `sql/01_create_dw.sql` (schema `dw`) | contagens e validações nas execuções reais | Atendido e validado |
| 5 | Modelagem multidimensional em Star Schema | `docs/star_schema.puml` e `docs/prints/00_star_schema.png`; uma fato e quatro dimensões | 4 chaves estrangeiras da fato conferidas no banco (seção 11 das evidências) | Atendido e validado |
| 6 | Definir e justificar fatos, dimensões e granularidade | `docs/documentacao_tecnica.md`, seções 4 a 7 e 16; `docs/dicionario_dados.md` | granularidade: um registro por item de pedido | Atendido |
| 7 | ETL verdadeiramente incremental | watermark em `dw.etl_control`, staging `stg.sales_incremental`, UPSERT | execuções 1 a 8 (carga inicial, sem alterações, 4 itens, 1 item) | Atendido e validado |
| 8 | Orquestração com Apache Airflow | `dags/adventureworks_sales_dw.py`, `docker-compose.yml` | prints 01 a 10; execuções 6 a 8 de 26/10/2026 com a imagem oficial `apache/airflow:3.3.1` | Atendido e validado |
| 9 | Processar novos ou modificados sem recarga integral | filtro `source_modified_at > watermark` e `ON CONFLICT DO UPDATE` | execução 3 (1 alterado, 1 novo, 2 do produto renomeado) e execução 7 (1 item alterado, fato sem duplicata) | Atendido e validado |
| 10 | Executar e apresentar dez KPIs em SQL | `sql/03_kpis.sql` | resultados nas seções 5 e 11 das evidências | Atendido e validado |
| 11 | DDL, scripts, diagrama, dicionário e documentação | `sql/`, `docs/star_schema.puml`, `docs/dicionario_dados.md`, `docs/documentacao_tecnica.md` | — | Atendido |
| 12 | Evidências reais do funcionamento | `docs/evidencias_artigo.md`, `docs/prints/` | logs, `run_id`, contagens e capturas da interface do Airflow | Atendido e validado |
| 13 | Artigo acadêmico de até dez páginas | `docs/artigos/olap_etl/` | — | Pendente (aguarda o template institucional) |
| 14 | Repositório GitHub disponível para avaliação | remoto `https://github.com/LuidyOn/unisales-olap-etl-adventureworks` | em 26/10/2026 a página respondeu 404 sem autenticação (repositório privado) | Pendente (publicar e conferir o endereço antes de citá-lo no artigo) |

## 2. Trabalho B — Dashboard Analítico

| Nº | Requisito | Artefato | Evidência | Situação |
|----|-----------|----------|-----------|----------|
| 1 | Utilizar o AdventureWorks Data Warehouse | o Power BI importa as tabelas do schema `dw` do banco `Adventureworks` (seção 3) | parâmetros `PostgresServidor` e `PostgresBanco` do modelo | Ambíguo (ver seção 3) |
| 2 | Pelo menos dez KPIs relevantes | dez medidas DAX, uma por dimensão do negócio (`docs/indicadores.md`) | 66 comparações DAX × SQL sem divergência no motor do Power BI Desktop | Atendido e validado |
| 3 | Dashboard no Power BI | projeto `powerbi/dashboard_adventureworks.pbip`: 4 páginas e 37 visuais | modelo carregado no Power BI Desktop 2.157; páginas renderizadas com os dados do DW em uma cópia de validação (`powerbi/README.md`, seção 6) | Implementado; falta abrir o projeto com a conexão ao PostgreSQL e salvar o `.pbix` |
| 4 | Entregar o arquivo `.pbix` | — | — | Pendente (gerado ao salvar o projeto no Desktop) |
| 5 | Identidade visual consistente | tema próprio `TemaAdventureWorks.json`, cabeçalho e segmentadores na mesma posição em todas as páginas, títulos com o número do KPI | tema validado contra o esquema oficial de temas; capturas das páginas | Atendido e validado |
| 6 | Análise interativa | segmentadores sincronizados entre páginas (ano, grupo de territórios, tipo de cliente), segmentador de categoria, filtragem cruzada entre visuais, matriz expansível, dicas de ferramenta | definição dos visuais validada; os cliques não foram exercitados porque a validação não usou automação de interface | Implementado, não validado |
| 7 | Data storytelling | `docs/storytelling.md` e ordem das páginas | números conferidos em SQL e DAX | Atendido |
| 8 | Insights baseados nos dados | `docs/storytelling.md`, seções 1 a 6 | idem | Atendido |
| 9 | Decisões empresariais justificáveis | `docs/storytelling.md`, decisões de cada seção | decisões apresentadas como hipóteses, por se tratar de empresa fictícia | Atendido |
| 10 | Material para a defesa individual | `docs/storytelling.md`, seção 8 (roteiro de defesa) | — | Atendido (a defesa é feita pelo aluno) |
| — | Artigo acadêmico (entrega adicional decidida pelo aluno) | `docs/artigos/dashboard_analitico/` | — | Pendente (após o `.pbix` e o template) |

## 3. Fonte do Power BI: AdventureWorks OLTP e AdventureWorks Data Warehouse

**O que cada enunciado pede.** O Trabalho A parte do AdventureWorks OLTP e exige a construção de um Data Warehouse em PostgreSQL. O Trabalho B pede um dashboard sobre o "AdventureWorks Data Warehouse".

**O que o projeto tem.** Um Data Warehouse construído a partir do AdventureWorks OLTP: o schema `dw` do banco `Adventureworks`, em Star Schema (`fact_sales` com `dim_date`, `dim_product`, `dim_customer` e `dim_territory`), alimentado pela DAG `adventureworks_sales_dw`. É esse DW que o Power BI consome:

| Item | Valor |
|------|-------|
| Servidor | `localhost:5432` (parâmetro `PostgresServidor`; é a porta publicada pelo `docker-compose.yml`) |
| Banco | `Adventureworks` (parâmetro `PostgresBanco`) |
| Tabelas importadas | `dw.dim_date`, `dw.dim_product`, `dw.dim_customer`, `dw.dim_territory`, `dw.fact_sales`, `dw.etl_control` |
| Modo | Importação; a atualização no Desktop relê o DW |
| Não usadas | tabelas do OLTP (`sales.*`, `production.*`, `person.*`) e a staging `stg.sales_incremental` |

**O que é o AdventureWorksDW da Microsoft.** A Microsoft também distribui um banco de exemplo chamado AdventureWorksDW, pronto para análise, com fatos separados para vendas pela internet e para revendedores e mais dimensões do que as quatro deste projeto. Ele é distribuído para SQL Server e não faz parte deste repositório.

**Decisão.** O dashboard usa o DW construído no Trabalho A:

- é um Data Warehouse do AdventureWorks, em Star Schema, com os mesmos dados de vendas do OLTP de origem;
- segue a arquitetura de BI estudada na disciplina: fonte de dados, ETL, Data Warehouse e apresentação;
- os dez KPIs do dashboard são os mesmos do SQL, com resultados idênticos (`docs/indicadores.md`, seção 5);
- o dashboard passa a refletir as cargas incrementais do Airflow sem uma segunda base analítica para manter.

**Ambiguidade registrada.** Se o professor exigir especificamente o banco de exemplo AdventureWorksDW da Microsoft, a fonte atual não atende a essa leitura do enunciado. Nesse caso, a alternativa mais simples é carregar os arquivos oficiais do AdventureWorksDW em um banco PostgreSQL separado e mapear o modelo do Power BI para as tabelas dele. Isso exigiria refazer o mapeamento das medidas, porque as tabelas e colunas são outras. A alternativa não foi implementada para não criar uma base redundante sem confirmação. **Situação: depende de confirmação do professor.**

## 4. Pendências que dependem do aluno

1. Confirmar com o professor a leitura de "AdventureWorks Data Warehouse" (seção 3).
2. Abrir `powerbi/dashboard_adventureworks.pbip` no Power BI Desktop, informar usuário e senha do PostgreSQL, atualizar os dados, conferir com `powerbi/conferencia_adventureworks.sql` e salvar como `powerbi/dashboard_adventureworks.pbix`.
3. Tornar o repositório público e conferir o endereço antes de citá-lo nos artigos.
4. Escrever os dois artigos com o template institucional da UniSales.
