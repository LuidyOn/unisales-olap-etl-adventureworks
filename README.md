# Demonstração de Competência — OLAP e ETL: Data Warehouse AdventureWorks

**Autor:** Luiz Gabriel de Oliveira Ferreira
**RA:** 6924106557
**Instituição:** UniSales
**Disciplinas atendidas:** OLAP e ETL (Trabalho A) e Dashboard Analítico (Trabalho B)

## Objetivo

Construir, a partir do banco transacional AdventureWorks (OLTP), um Data Warehouse em **Star Schema** no PostgreSQL para o domínio de **vendas**, carregado por um **ETL incremental** orquestrado pelo **Apache Airflow**, calcular **10 indicadores** em SQL e disponibilizar o modelo para o **Power BI**. O mesmo ambiente (Docker Compose com Airflow e PostgreSQL) hospeda um segundo domínio, de **empresas brasileiras da B3**, com demonstrações financeiras da CVM e cotações do Yahoo Finance atualizadas automaticamente.

## Estado do projeto

| Entrega | Situação |
|---------|----------|
| Infraestrutura Docker Compose (Airflow 3.3.1 + PostgreSQL 16), baseada no ambiente da disciplina | Concluída e validada |
| Domínio 1: DW AdventureWorks (Star Schema), DAG `adventureworks_sales_dw`, ETL incremental, 10 KPIs | Concluído e executado no Airflow real (`docs/evidencias_artigo.md`) |
| Domínio 2: DW financeiro B3 (CVM + yfinance), DAGs `b3_cotacoes_incremental` e `b3_financeiro_incremental`, 10 KPIs | Concluído e executado no Airflow real (`docs/evidencias_b3.md`) |
| Preparação dos modelos para o Power BI (medidas DAX, relacionamentos, páginas, conferência SQL × DAX) | Concluída em `powerbi/` e `docs/powerbi_preparacao.md` |
| Data storytelling com resultados reais | Concluído em `docs/storytelling.md` |
| Dashboard Power BI: projeto PBIP (modelo semântico TMDL com 41 medidas e relatório PBIR com 7 páginas e 49 visuais) | Implementado em arquivos em `powerbi/`; modelo carregado pelo Power BI Desktop 2.157 sem erros; visuais, atualização dos dados e arquivo `.pbix` **pendentes de validação no Desktop** (`powerbi/README.md`, seção 0) |
| Artigos acadêmicos (`docs/artigos/`) | Próxima etapa |

## Arquitetura resumida

```
Docker Compose (unisales-etl)
|-- postgres (PostgreSQL 16)
|     |-- banco airflow         : metadados do Airflow
|     |-- banco Adventureworks  : OLTP (sales, production, person...) + DW de vendas (schemas dw e stg)
|     `-- banco b3              : DW financeiro das empresas da B3 (schemas dw e stg)
`-- airflow-apiserver / scheduler / dag-processor / triggerer
      (imagem unisales-etl-airflow:3.3.1 = apache/airflow:3.3.1 + yfinance, LocalExecutor)

Domínio 1  AdventureWorks OLTP --extract_incremental--> stg.sales_incremental --> dw.dim_* / dw.fact_sales
           (modifieddate > watermark; UPSERT; validate_load; update_watermark)

Domínio 2  CVM (DFP anual) ------> b3_financeiro_incremental (segundas 7h)  --> dw.fact_financeiro_anual
           Yahoo Finance (yfinance) -> b3_cotacoes_incremental (dias úteis 19h) --> dw.fact_cotacao_diaria
           (controle por ticker / por arquivo; UPSERT; validação; controle atualizado após sucesso)
```

## Tecnologias

- Docker Compose (infraestrutura reaproveitada do repositório da disciplina, pasta `aula.etl.2`)
- PostgreSQL 16 (origem OLTP, os dois Data Warehouses e os metadados do Airflow)
- Apache Airflow 3.3.1 com `LocalExecutor`, provider PostgreSQL (`PostgresHook`) e TaskFlow API
- Python com pandas (já incluído na imagem) e yfinance (adicionado na imagem derivada) para o domínio B3
- SQL puro para extração, carga, validação e indicadores
- Power BI Desktop para o dashboard (Trabalho B), no formato de projeto PBIP (modelo semântico em TMDL e relatório em PBIR)

## Estrutura de pastas

```
unisales-olap-etl-adventureworks/
|-- dags/
|   |-- adventureworks_sales_dw.py      # DAG do domínio 1 (SQL do ETL embutido)
|   |-- b3_cotacoes_incremental.py      # DAG de cotações (Yahoo Finance)
|   |-- b3_financeiro_incremental.py    # DAG de demonstrações (CVM)
|   |-- b3/                             # código compartilhado do domínio 2 (empresas, extração, validação)
|   `-- .airflowignore
|-- sql/
|   |-- 00_validate_source.sql ... 04_validation.sql   # domínio 1 (ver seções abaixo)
|   `-- b3/
|       |-- 01_create_dw.sql            # DW financeiro (dimensões, fatos, controle, view para o Power BI)
|       |-- 02_create_staging.sql
|       |-- 03_kpis.sql                 # os 10 indicadores financeiros
|       `-- 04_validation.sql
|-- docker/
|   |-- airflow/Dockerfile              # imagem oficial + yfinance (docker/airflow/requirements.txt)
|   `-- postgres-init/01_create_databases.sql   # cria os bancos Adventureworks e b3
|-- scripts/prepare_adventureworks.py   # baixa e prepara os CSVs do AdventureWorks
|-- docs/
|   |-- star_schema.puml / star_schema_b3.puml   # diagramas (PlantUML)
|   |-- dicionario_dados.md             # dicionário de dados dos dois domínios
|   |-- documentacao_tecnica.md         # documentação técnica completa
|   |-- evidencias_artigo.md            # execuções reais do domínio 1
|   |-- evidencias_b3.md                # execuções reais do domínio 2
|   |-- powerbi_preparacao.md           # conexão, tabelas, relacionamentos e limitações para o Power BI
|   |-- storytelling.md                 # perguntas de negócio, resultados reais e decisões para a apresentação
|   `-- prints/                         # capturas reais do Airflow e diagramas renderizados
|-- powerbi/
|   |-- README.md                       # projeto PBIP, validações, roteiro do dashboard e conferência
|   |-- dashboard_adventureworks_b3.pbip             # projeto Power BI (abrir no Power BI Desktop)
|   |-- dashboard_adventureworks_b3.SemanticModel/   # modelo semântico em TMDL (tabelas, relacionamentos, medidas)
|   |-- dashboard_adventureworks_b3.Report/          # relatório em PBIR (7 páginas, 49 visuais)
|   |-- gerar_projeto_pbip.py           # gerador do projeto PBIP a partir das definições
|   |-- medidas_adventureworks.dax      # medidas DAX do domínio 1
|   |-- medidas_b3.dax                  # medidas DAX do domínio 2
|   |-- conferencia_adventureworks.sql  # valores que as medidas devem reproduzir (domínio 1)
|   `-- conferencia_b3.sql              # valores que as medidas devem reproduzir (domínio 2)
|-- config/, plugins/, logs/, data/     # pastas montadas nos containers (logs e data não são versionados)
|-- docker-compose.yml
|-- .env.example
|-- requirements.txt                    # alternativa sem Docker
`-- README.md
```

## Domínio 1 — AdventureWorks

### Modelo dimensional

Star Schema com quatro dimensões ligadas diretamente à fato (diagrama em `docs/star_schema.puml`, imagem em `docs/prints/00_star_schema.png`):

| Tabela | Conteúdo |
|--------|----------|
| `dw.dim_date` | `date_key` (AAAAMMDD), `full_date`, `day`, `month`, `month_name`, `quarter`, `year` |
| `dw.dim_product` | `product_key`, `product_id`, `product_name`, `subcategory_name`, `category_name` |
| `dw.dim_customer` | `customer_key`, `customer_id`, `customer_name`, `customer_type` (`Pessoa`/`Loja`) |
| `dw.dim_territory` | `territory_key`, `territory_id`, `territory_name`, `country_region_code`, `territory_group` |
| `dw.fact_sales` | `sales_order_detail_id` (PK), `sales_order_id`, chaves das 4 dimensões, `order_qty`, `unit_price`, `unit_price_discount`, `gross_amount`, `discount_amount`, `net_amount`, `source_modified_at` |
| `dw.etl_control` | `process_name`, `last_successful_modified_at` (watermark), `last_run_at`, `last_rows_processed` |

**Granularidade:** a tabela `fact_sales` corresponde a um item de um pedido de venda do AdventureWorks (cada registro de `sales.salesorderdetail` origina um registro da fato). Cálculos: `gross_amount = order_qty * unit_price`; `discount_amount = gross_amount * unit_price_discount`; `net_amount = gross_amount - discount_amount`.

### Estratégia incremental

Na primeira execução são processados os registros existentes. Nas execuções seguintes, o sistema compara o `modifieddate` dos dados de origem com o último watermark salvo em `dw.etl_control` e processa apenas registros novos ou alterados (`source_modified_at` = `GREATEST` dos `modifieddate` das tabelas envolvidas; cargas com `INSERT ... ON CONFLICT ... DO UPDATE`; watermark avançado só após a validação).

### DAG `adventureworks_sales_dw`

```
prepare_staging >> extract_incremental >> load_dimensions >> load_fact_sales >> validate_load >> update_watermark
```

Execução manual (`schedule=None`) para a demonstração. Os 10 indicadores estão em `sql/03_kpis.sql`: receita líquida total, total de pedidos, itens vendidos, ticket médio, desconto total, clientes distintos, receita mensal, receita por categoria, receita por território e top 5 produtos.

## Domínio 2 — Empresas brasileiras da B3

Cinco empresas (VALE3, PETR4, VIVT3, SMFT3 e MGLU3), com demonstrações anuais consolidadas da CVM (exercícios 2023 em diante) e cotações ajustadas do Yahoo Finance (desde 02/01/2023), no banco `b3`. Diagrama em `docs/star_schema_b3.puml` (imagem em `docs/prints/b3_00_star_schema.png`).

| Tabela | Granularidade / conteúdo |
|--------|--------------------------|
| `dw.dim_empresa` | ticker, nome, setor, código CVM |
| `dw.dim_data` | calendário (pregões e datas de referência 31/12) |
| `dw.fact_financeiro_anual` | **uma empresa por exercício**: contas 3.01, 3.05, 3.11, 1, 2.01, 2.02 e 2.03 da DFP em R$ milhões, versão da DFP, arquivo de origem e data de coleta |
| `dw.fact_cotacao_diaria` | **uma empresa por pregão**: fechamento ajustado e data de coleta |
| `dw.etl_control` | controle incremental por ticker (último pregão) e por arquivo anual da CVM (versão publicada) |
| `dw.vw_indicadores_anuais` | os 10 indicadores por empresa e exercício, prontos para o Power BI |

| DAG | Agendamento (America/Sao_Paulo) | Incrementalidade |
|-----|---------------------------------|------------------|
| `b3_cotacoes_incremental` | dias úteis às 19h | busca do último pregão carregado menos 30 dias (reconferência) até hoje; UPSERT por empresa e data; parâmetros `dias_reconferencia` e `recarga_completa` |
| `b3_financeiro_incremental` | segundas-feiras às 7h | compara `Last-Modified`/`ETag` de cada arquivo anual da CVM com o registrado; baixa só arquivos novos/alterados; maior versão da DFP; UPSERT por empresa e exercício; parâmetro `forcar_reprocessamento` |

Os 10 indicadores financeiros (`sql/b3/03_kpis.sql`): ROE, ROA, margem líquida, margem operacional, endividamento geral, receita líquida anual, lucro líquido anual, crescimento anual da receita, crescimento anual do lucro e variação percentual da cotação ajustada no período. Fórmulas, unidades e regras em `docs/documentacao_tecnica.md`, seção 27.

## Como executar (Docker)

Pré-requisitos: Docker Desktop (com WSL2 no Windows), Python 3.10 ou superior (apenas para o script de preparação do AdventureWorks) e cerca de 4 GB livres em disco. Não é necessário privilégio administrativo além do próprio Docker; as portas são publicadas apenas em `127.0.0.1`.

### 1. Configurar o `.env`

```bash
cp .env.example .env
```

Edite o `.env` e substitua os segredos (`AIRFLOW_FERNET_KEY`, `AIRFLOW_API_SECRET_KEY`, `AIRFLOW_JWT_SECRET`) e as senhas:

```bash
python -c "import secrets, base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"   # Fernet
python -c "import secrets; print(secrets.token_urlsafe(48))"                                                # demais segredos
```

A senha do PostgreSQL é gravada no volume na primeira inicialização; para trocá-la depois é preciso recriar o volume (`docker compose down -v`, que apaga os dados).

### 2. Construir a imagem e subir o ambiente

```bash
docker compose build                # imagem oficial + yfinance (uma vez; exige internet)
docker compose up airflow-init      # migra o banco de metadados e cria o usuário admin (uma vez)
docker compose up -d                # sobe PostgreSQL e os serviços do Airflow
docker compose ps                   # todos os serviços devem ficar "healthy"/"Up"
```

Interface: `http://localhost:8080` (usuário e senha definidos em `_AIRFLOW_WWW_USER_*` no `.env`). Na primeira inicialização o PostgreSQL executa `docker/postgres-init/01_create_databases.sql`, criando os bancos `Adventureworks` e `b3`. As conexões `adventureworks_db` e `b3_db` são definidas no `docker-compose.yml` pelas variáveis `AIRFLOW_CONN_*`.

> Git Bash no Windows converte argumentos iniciados por `/` em caminhos do Windows. Nele, prefixe os comandos `docker compose exec` com `MSYS_NO_PATHCONV=1` ou use o PowerShell.

### 3. Domínio 1: carregar o AdventureWorks e executar a DAG

```bash
python scripts/prepare_adventureworks.py
docker compose exec postgres sh -c "cd /data/adventureworks && psql -U airflow -d Adventureworks -f install.sql"
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/00_validate_source.sql
docker compose exec airflow-scheduler airflow dags unpause adventureworks_sales_dw
docker compose exec airflow-scheduler airflow dags trigger adventureworks_sales_dw
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/03_kpis.sql
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/04_validation.sql
```

O script baixa o pacote oficial da Microsoft e o `install.sql` do projeto [AdventureWorks-for-Postgres](https://github.com/lorint/AdventureWorks-for-Postgres), extrai tudo em `data/adventureworks/` e ajusta os CSVs. A task `prepare_staging` cria o DW (scripts idempotentes `sql/01_create_dw.sql` e `sql/02_create_staging.sql`); eles também podem ser executados manualmente com `psql -f /sql/...`. Os logs das tasks ficam em `logs/` e na interface.

### 4. Domínio 2: ativar as DAGs B3

As DAGs nascem pausadas. Ao despausar, o Airflow cria imediatamente a execução agendada mais recente, que faz a carga inicial (exige acesso à internet a partir dos containers):

```bash
docker compose exec airflow-scheduler airflow dags unpause b3_financeiro_incremental
docker compose exec airflow-scheduler airflow dags unpause b3_cotacoes_incremental
docker compose exec airflow-scheduler airflow dags list-runs b3_cotacoes_incremental
docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/03_kpis.sql
docker compose exec postgres psql -U airflow -d b3 -f /sql/b3/04_validation.sql
```

Disparos manuais com parâmetros (por exemplo, recarga completa das cotações ou reprocessamento de todos os arquivos da CVM):

```bash
docker compose exec airflow-scheduler airflow dags trigger b3_cotacoes_incremental --conf '{"recarga_completa": true}'
docker compose exec airflow-scheduler airflow dags trigger b3_financeiro_incremental --conf '{"forcar_reprocessamento": true}'
```

Os arquivos da CVM são baixados para `data/cvm/` durante a execução e removidos ao final.

### 5. Parar o ambiente

```bash
docker compose down        # para os containers; os dados ficam no volume postgres-db-volume
docker compose down -v     # apaga também o volume (tudo precisa ser recarregado)
```

## Como testar a incrementalidade (domínio 1)

1. **Execução 1 (carga inicial):** com `dw.etl_control.last_successful_modified_at = NULL`, dispare a DAG. Todos os itens são carregados (121.317 no pacote atual) e o watermark passa a ser o maior `source_modified_at` processado.
2. **Execução 2 (sem alterações):** dispare novamente. O log de `extract_incremental` mostra `0 itens extraídos` e o watermark permanece igual.
3. **Execução 3 (após alterações de teste):** aplique as alterações abaixo na origem e dispare a DAG. Somente os itens impactados são processados: 1 item alterado + 1 item novo + os 2 itens do produto renomeado = **4 itens**, e `fact_sales` passa a ter 121.318 linhas.

```sql
-- (a) alterar um item existente
UPDATE sales.salesorderdetail
SET orderqty = orderqty + 1, modifieddate = NOW()
WHERE salesorderdetailid = 1;

-- (b) inserir um item novo em um pedido existente (id explícito: a sequência
--     não é ajustada pelo script de carga do AdventureWorks)
INSERT INTO sales.salesorderdetail
    (salesorderid, salesorderdetailid, orderqty, productid, specialofferid,
     unitprice, unitpricediscount, modifieddate)
SELECT 43659, MAX(salesorderdetailid) + 1, 2, 776, 1, 2024.994, 0, NOW()
FROM sales.salesorderdetail;

-- (c) alterar um atributo de dimensão (produto com apenas 2 itens vendidos)
UPDATE production.product
SET name = name || ' (teste)', modifieddate = NOW()
WHERE productid = 897;
```

Para executar, abra o `psql` do container (`docker compose exec postgres psql -U airflow -d Adventureworks`) e cole os comandos. Consultas para conferir: `SELECT * FROM dw.etl_control;`, `SELECT COUNT(*) FROM dw.fact_sales;`, `SELECT * FROM stg.sales_incremental;`. Uma quarta execução, sem novas alterações, volta a processar 0 itens.

### Reset da demonstração

Para repetir a demonstração do zero com o pacote atual do AdventureWorks (valores originais do item 1 e do produto 897):

```sql
DELETE FROM sales.salesorderdetail WHERE salesorderdetailid > 121317;
UPDATE sales.salesorderdetail SET orderqty = 1, modifieddate = '2022-05-30 00:00:00' WHERE salesorderdetailid = 1;
UPDATE production.product SET name = 'LL Touring Frame - Blue, 58', modifieddate = '2025-02-07 10:01:36.827' WHERE productid = 897;
DROP SCHEMA dw CASCADE;
DROP SCHEMA stg CASCADE;
```

A próxima execução da DAG recria o DW e faz a carga inicial novamente. Exclusões na origem não são detectadas pelo watermark (limitação documentada), por isso o DW é recriado no reset.

## Como testar a incrementalidade (domínio 2)

Os testes executados (segunda carga sem alterações, cotação removida e reinserida, valor corrigido, retificação simulada com `forcar_reprocessamento`, falha de validação com controle inalterado e recuperação) estão descritos passo a passo em `docs/evidencias_b3.md`. Para repetir a carga inicial do domínio B3: `DROP SCHEMA dw CASCADE; DROP SCHEMA stg CASCADE;` no banco `b3` e dispare as duas DAGs.

## Alternativa sem Docker

As DAGs também rodam em uma instalação local do Airflow (Linux, macOS ou WSL2): instale `requirements.txt` com o arquivo de constraints oficial (`https://raw.githubusercontent.com/apache/airflow/constraints-3.3.1/constraints-<versão do Python>.txt`), aponte `AIRFLOW__CORE__DAGS_FOLDER` para a pasta `dags/` deste repositório (as pastas `sql/` e `data/` precisam ser irmãs de `dags/`) e defina `AIRFLOW_CONN_ADVENTUREWORKS_DB` e `AIRFLOW_CONN_B3_DB` com as URIs do seu PostgreSQL.

## Onde encontrar cada evidência

| Evidência | Onde |
|-----------|------|
| Diagramas dos Star Schemas | `docs/star_schema.puml`, `docs/star_schema_b3.puml`, imagens em `docs/prints/` |
| Código das DAGs | `dags/adventureworks_sales_dw.py`, `dags/b3_cotacoes_incremental.py`, `dags/b3_financeiro_incremental.py`, `dags/b3/` |
| Infraestrutura | `docker-compose.yml`, `docker/`, `.env.example` |
| Scripts de criação dos DWs | `sql/01_create_dw.sql`, `sql/02_create_staging.sql`, `sql/b3/01_create_dw.sql`, `sql/b3/02_create_staging.sql` |
| SQL dos indicadores | `sql/03_kpis.sql`, `sql/b3/03_kpis.sql` |
| Consultas de validação | `sql/04_validation.sql`, `sql/b3/04_validation.sql` |
| Verificação da fonte AdventureWorks | `sql/00_validate_source.sql` |
| Dicionário de dados e granularidades | `docs/dicionario_dados.md` |
| Estratégias incrementais, tasks, dependências e justificativas | `docs/documentacao_tecnica.md` |
| Execuções reais, logs, resultados dos KPIs, prints | `docs/evidencias_artigo.md` (domínio 1) e `docs/evidencias_b3.md` (domínio 2) |
| Preparação para o Power BI (modelo, medidas DAX, páginas, conferência) | `docs/powerbi_preparacao.md`, `powerbi/README.md`, `powerbi/*.dax`, `powerbi/conferencia_*.sql` |
| Projeto Power BI (PBIP), gerador e validações (esquemas oficiais, TOM, carga no Desktop) | `powerbi/dashboard_adventureworks_b3.pbip`, `powerbi/*.SemanticModel/`, `powerbi/*.Report/`, `powerbi/gerar_projeto_pbip.py`, `powerbi/README.md` (seção 0) |
| Storytelling e roteiro de apresentação | `docs/storytelling.md` |
