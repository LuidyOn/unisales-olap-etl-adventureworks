# Demonstração de Competência — Data Warehouse e Dashboard AdventureWorks

**Autor:** Luiz Gabriel de Oliveira Ferreira
**RA:** 6924106557
**Instituição:** UniSales
**Disciplinas atendidas:** OLAP e ETL (Trabalho A) e Projeto de Desenvolvimento de Dashboard Analítico (Trabalho B)

## Objetivo

Construir, a partir do banco transacional AdventureWorks (OLTP), um Data Warehouse em **Star Schema** no PostgreSQL para o domínio de **vendas**, carregado por um **ETL incremental** orquestrado pelo **Apache Airflow**, calcular **10 indicadores** em SQL e apresentar os mesmos indicadores em um **dashboard Power BI** com análise interativa e data storytelling. A AdventureWorks é uma empresa fictícia criada pela Microsoft para demonstração.

## Estado do projeto

| Entrega | Situação |
|---------|----------|
| Infraestrutura Docker Compose (Airflow 3.3.1 + PostgreSQL 16), baseada no ambiente da disciplina | Concluída e validada (26/10/2026) |
| DW AdventureWorks (Star Schema), DAG `adventureworks_sales_dw`, ETL incremental com watermark | Concluído e executado no Airflow real (`docs/evidencias_artigo.md`) |
| 10 KPIs em SQL | Concluídos e executados (`sql/03_kpis.sql`, `docs/indicadores.md`) |
| Dashboard Power BI (projeto PBIP com 4 páginas e 37 visuais) | Implementado; medidas conferidas contra o SQL e páginas renderizadas com dados no Power BI Desktop (`powerbi/README.md`). **Pendentes:** abrir com a conexão ao PostgreSQL e salvar o `.pbix` |
| Data storytelling e roteiro de defesa | Concluídos (`docs/storytelling.md`) |
| Rastreabilidade dos requisitos dos dois trabalhos | `docs/conformidade_academica.md` |
| Artigos acadêmicos (`docs/artigos/`) | Próxima etapa |

## Arquitetura

```
AdventureWorks OLTP (PostgreSQL, banco Adventureworks: schemas sales, production, person)
  |
  |  DAG adventureworks_sales_dw (Apache Airflow 3.3.1)
  |  prepare_staging >> extract_incremental >> load_dimensions >> load_fact_sales >> validate_load >> update_watermark
  v
Data Warehouse (mesmo banco, schema dw): fact_sales + dim_date, dim_product, dim_customer, dim_territory
  |
  |-- sql/03_kpis.sql ............................ 10 KPIs em SQL (Trabalho A)
  `-- powerbi/dashboard_adventureworks.pbip ...... modelo semântico (Importação) e relatório (Trabalho B)
```

Tudo roda em Docker Compose: um container PostgreSQL 16 (bancos `airflow` e `Adventureworks`) e os serviços do Airflow com a imagem oficial `apache/airflow:3.3.1` e `LocalExecutor`.

## Tecnologias

- Docker Compose (infraestrutura reaproveitada do repositório da disciplina, pasta `aula.etl.2`)
- PostgreSQL 16 (origem OLTP, Data Warehouse e metadados do Airflow)
- Apache Airflow 3.3.1 com `LocalExecutor`, provider PostgreSQL (`PostgresHook`) e TaskFlow API
- SQL puro para extração, carga, validação e indicadores
- Power BI Desktop, com o projeto em formato PBIP (modelo semântico em TMDL e relatório em PBIR)
- Python apenas para preparar o AdventureWorks e gerar o projeto Power BI

## Estrutura de pastas

```
unisales-olap-etl-adventureworks/
|-- dags/
|   `-- adventureworks_sales_dw.py      # DAG do ETL incremental (SQL do ETL embutido)
|-- sql/
|   |-- 00_validate_source.sql          # conferência da base de origem
|   |-- 01_create_dw.sql                # Star Schema (schema dw) e tabela de controle
|   |-- 02_create_staging.sql           # staging do ETL incremental
|   |-- 03_kpis.sql                     # os 10 indicadores
|   `-- 04_validation.sql               # validações do DW
|-- docker/
|   `-- postgres-init/01_create_databases.sql   # cria o banco Adventureworks
|-- scripts/prepare_adventureworks.py   # baixa e prepara os CSVs do AdventureWorks
|-- docs/
|   |-- star_schema.puml                # diagrama (PlantUML); imagem em prints/00_star_schema.png
|   |-- dicionario_dados.md             # dicionário de dados
|   |-- documentacao_tecnica.md         # documentação técnica completa
|   |-- indicadores.md                  # os 10 KPIs: SQL, DAX, resultados e visuais
|   |-- evidencias_artigo.md            # execuções reais, logs e resultados
|   |-- storytelling.md                 # análise, decisões e roteiro de defesa
|   |-- conformidade_academica.md       # requisitos dos dois trabalhos e onde são atendidos
|   `-- prints/                         # capturas reais do Airflow e do dashboard
|-- powerbi/
|   |-- README.md                       # modelo, páginas, validações e como gerar o .pbix
|   |-- dashboard_adventureworks.pbip   # projeto Power BI (abrir no Power BI Desktop)
|   |-- dashboard_adventureworks.SemanticModel/   # modelo semântico (TMDL)
|   |-- dashboard_adventureworks.Report/          # relatório (PBIR) e tema
|   |-- gerar_projeto_pbip.py           # gerador do projeto a partir das definições
|   |-- medidas_adventureworks.dax      # medidas DAX em texto (gerado)
|   `-- conferencia_adventureworks.sql  # valores esperados de cada visual (SQL)
|-- config/, plugins/, logs/, data/     # pastas montadas nos containers (logs e data não são versionados)
|-- docker-compose.yml
|-- .env.example
|-- requirements.txt                    # alternativa sem Docker
`-- README.md
```

## Modelo dimensional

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

## Estratégia incremental

Na primeira execução são processados os registros existentes. Nas execuções seguintes, o sistema compara o `modifieddate` dos dados de origem com o último watermark salvo em `dw.etl_control` e processa apenas registros novos ou alterados (`source_modified_at` = `GREATEST` dos `modifieddate` das tabelas envolvidas; cargas com `INSERT ... ON CONFLICT ... DO UPDATE`; watermark avançado só após a validação).

DAG `adventureworks_sales_dw`, execução manual (`schedule=None`):

```
prepare_staging >> extract_incremental >> load_dimensions >> load_fact_sales >> validate_load >> update_watermark
```

## Indicadores

Os 10 KPIs, cada um sobre uma dimensão diferente do negócio, estão em `sql/03_kpis.sql` e, com as mesmas definições, nas medidas DAX do Power BI. A matriz completa (fórmula, tabelas, SQL, DAX, unidade, resultado e visual) está em `docs/indicadores.md`.

| Nº | Indicador | Resultado (carga inicial) |
|----|-----------|---------------------------|
| 01 | Receita líquida total | 109.846.381,39 |
| 02 | Total de pedidos | 31.465 |
| 03 | Itens vendidos | 274.914 |
| 04 | Ticket médio por pedido | 3.491,07 |
| 05 | Desconto total concedido | 527.507,93 |
| 06 | Clientes compradores distintos | 19.119 |
| 07 | Crescimento anual da receita (só anos completos) | 2024 × 2023: +38,18% |
| 08 | Participação da categoria na receita | Bikes 86,17% |
| 09 | Participação do território na receita | Southwest 22,02% |
| 10 | Participação dos 5 maiores produtos na receita | 17,28% |

## Dashboard Power BI

O dashboard é um projeto Power BI (PBIP) gerado por `powerbi/gerar_projeto_pbip.py` e lido diretamente pelo Power BI Desktop. Ele importa as tabelas do schema `dw` do banco `Adventureworks`. Páginas:

1. **Visão executiva:** KPIs 01 a 06 e receita mensal.
2. **Evolução das vendas:** KPI 07, pedidos e ticket por ano, sazonalidade.
3. **Produtos e categorias:** KPIs 08 e 10, taxa de desconto, matriz de categorias.
4. **Territórios e clientes:** KPI 09, territórios, lojas e pessoas físicas.

Para abrir, atualizar e salvar o `.pbix`, siga `powerbi/README.md`.

## Como executar (Docker)

Pré-requisitos: Docker Desktop (com WSL2 no Windows), Python 3.10 ou superior (apenas para preparar o AdventureWorks) e cerca de 4 GB livres em disco. Não é necessário privilégio administrativo além do próprio Docker; as portas são publicadas apenas em `127.0.0.1`.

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

Se a porta 5432 do computador já estiver em uso por outro PostgreSQL, defina outra porta em `POSTGRES_PORT` no `.env` (por exemplo, `5433`) e use `localhost:5433` no parâmetro `PostgresServidor` do Power BI. Os containers continuam se comunicando pela porta interna 5432.

### 2. Subir o ambiente

```bash
docker compose up airflow-init      # migra o banco de metadados e cria o usuário admin (uma vez)
docker compose up -d                # sobe PostgreSQL e os serviços do Airflow
docker compose ps                   # todos os serviços devem ficar "healthy"/"Up"
```

Interface: `http://localhost:8080` (usuário e senha definidos em `_AIRFLOW_WWW_USER_*` no `.env`). Na primeira inicialização o PostgreSQL executa `docker/postgres-init/01_create_databases.sql`, criando o banco `Adventureworks`; o banco `airflow` guarda os metadados. A conexão `adventureworks_db` é definida no `docker-compose.yml` pela variável `AIRFLOW_CONN_ADVENTUREWORKS_DB`.

> Git Bash no Windows converte argumentos iniciados por `/` em caminhos do Windows. Nele, prefixe os comandos `docker compose exec` com `MSYS_NO_PATHCONV=1` ou use o PowerShell.

### 3. Carregar o AdventureWorks e executar a DAG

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

### 4. Parar o ambiente

```bash
docker compose down        # para os containers; os dados ficam no volume postgres-db-volume
docker compose down -v     # apaga também o volume (tudo precisa ser recarregado)
```

## Como testar a incrementalidade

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

Um teste que não muda nenhum valor de negócio é atualizar só a data de modificação de um item (`UPDATE sales.salesorderdetail SET modifieddate = NOW() WHERE salesorderdetailid = 1;`): a execução seguinte processa 1 item, a fato continua com o mesmo número de linhas e os KPIs não mudam (execução 7 em `docs/evidencias_artigo.md`).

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

## Alternativa sem Docker

A DAG também roda em uma instalação local do Airflow (Linux, macOS ou WSL2): instale `requirements.txt` com o arquivo de constraints oficial (`https://raw.githubusercontent.com/apache/airflow/constraints-3.3.1/constraints-<versão do Python>.txt`), aponte `AIRFLOW__CORE__DAGS_FOLDER` para a pasta `dags/` deste repositório (a pasta `sql/` precisa ser irmã de `dags/`) e defina `AIRFLOW_CONN_ADVENTUREWORKS_DB` com a URI do seu PostgreSQL.

## Onde encontrar cada evidência

| Evidência | Onde |
|-----------|------|
| Diagrama do Star Schema | `docs/star_schema.puml`, `docs/prints/00_star_schema.png` |
| Código da DAG | `dags/adventureworks_sales_dw.py` |
| Infraestrutura | `docker-compose.yml`, `docker/`, `.env.example` |
| Scripts de criação do DW | `sql/01_create_dw.sql`, `sql/02_create_staging.sql` |
| SQL dos indicadores | `sql/03_kpis.sql` |
| Consultas de validação | `sql/04_validation.sql` |
| Verificação da fonte AdventureWorks | `sql/00_validate_source.sql` |
| Dicionário de dados e granularidade | `docs/dicionario_dados.md` |
| Estratégia incremental, tasks, dependências e justificativas | `docs/documentacao_tecnica.md` |
| Execuções reais, logs, resultados dos KPIs, prints | `docs/evidencias_artigo.md` |
| KPIs: SQL, DAX, resultados e visuais | `docs/indicadores.md` |
| Dashboard Power BI, validações e conferência SQL × DAX | `powerbi/README.md`, `powerbi/conferencia_adventureworks.sql` |
| Storytelling, decisões e roteiro de defesa | `docs/storytelling.md` |
| Requisitos dos dois trabalhos | `docs/conformidade_academica.md` |
