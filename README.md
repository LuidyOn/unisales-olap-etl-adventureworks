# Demonstração de Competência — OLAP e ETL: Data Warehouse AdventureWorks

**Autor:** Luiz Gabriel de Oliveira Ferreira
**RA:** 6924106557
**Instituição:** UniSales
**Disciplinas atendidas:** OLAP e ETL (Trabalho A) e Dashboard Analítico (Trabalho B)

## Objetivo

Construir, a partir do banco transacional AdventureWorks (OLTP), um Data Warehouse em **Star Schema** no PostgreSQL para o domínio de **vendas**, carregado por um **ETL incremental** orquestrado pelo **Apache Airflow**, calcular **10 indicadores** em SQL e disponibilizar o modelo para consumo no **Power BI**. O mesmo ambiente (Docker Compose com Airflow e PostgreSQL) hospedará o segundo domínio do projeto, com dados de empresas brasileiras da B3 (demonstrações da CVM e cotações).

## Estado do projeto

| Entrega | Situação |
|---------|----------|
| Infraestrutura Docker Compose (Airflow 3.3.1 + PostgreSQL 16), baseada no ambiente da disciplina | Concluída e validada |
| DW AdventureWorks (Star Schema), DAG `adventureworks_sales_dw`, ETL incremental, 10 KPIs | Concluídos e executados no Airflow real (ver `docs/evidencias_artigo.md`) |
| Domínio 2: empresas da B3 (CVM + yfinance) no mesmo Airflow/PostgreSQL | Próxima etapa |
| Dashboard Power BI (`.pbix`) sobre o DW AdventureWorks | Próxima etapa |
| Artigos acadêmicos (`docs/artigos/`) | Próxima etapa |

## Arquitetura resumida

```
Docker Compose (unisales-etl)
|-- postgres (PostgreSQL 16)
|     |-- banco airflow         : metadados do Airflow
|     |-- banco Adventureworks  : OLTP (sales, production, person...) + DW (schemas dw e stg)
|     `-- banco b3              : reservado ao domínio 2 (empresas brasileiras)
`-- airflow-apiserver / scheduler / dag-processor / triggerer (Airflow 3.3.1, LocalExecutor)

AdventureWorks OLTP ---extract_incremental---> stg.sales_incremental ---load_dimensions---> dw.dim_*
        (modifieddate > watermark)                                   ---load_fact_sales---> dw.fact_sales
                                                 validate_load ---> update_watermark (dw.etl_control)
```

O DW fica no **mesmo banco PostgreSQL** do AdventureWorks, em schemas separados (`dw` e `stg`), o que permite fazer todo o ETL em SQL.

## Tecnologias

- Docker Compose (infraestrutura reaproveitada do repositório da disciplina, pasta `aula.etl.2`)
- PostgreSQL 16 (origem OLTP, Data Warehouse e metadados do Airflow)
- Apache Airflow 3.3.1 com `LocalExecutor` e provider PostgreSQL (`PostgresHook`)
- SQL puro para extração, carga, validação e indicadores
- Power BI Desktop para o dashboard (Trabalho B)

## Estrutura de pastas

```
unisales-olap-etl-adventureworks/
|-- dags/
|   `-- adventureworks_sales_dw.py   # DAG única com o SQL do ETL
|-- sql/
|   |-- 00_validate_source.sql       # verificação da base de origem
|   |-- 01_create_dw.sql             # criação do DW (dimensões, fato, etl_control)
|   |-- 02_create_staging.sql        # staging
|   |-- 03_kpis.sql                  # os 10 indicadores
|   `-- 04_validation.sql            # validações pós-carga
|-- docker/
|   `-- postgres-init/01_create_databases.sql   # cria os bancos Adventureworks e b3
|-- scripts/
|   `-- prepare_adventureworks.py    # baixa e prepara os CSVs do AdventureWorks
|-- docs/
|   |-- star_schema.puml             # diagrama do Star Schema (PlantUML)
|   |-- dicionario_dados.md          # dicionário de dados
|   |-- documentacao_tecnica.md      # documentação técnica completa
|   `-- evidencias_artigo.md         # evidências das execuções reais
|-- config/, plugins/, logs/, data/  # pastas montadas nos containers (logs e data não são versionados)
|-- docker-compose.yml
|-- .env.example
|-- .gitignore
|-- requirements.txt                 # alternativa sem Docker
`-- README.md
```

## Modelo dimensional

Star Schema com quatro dimensões ligadas diretamente à fato (diagrama em `docs/star_schema.puml`):

| Tabela | Conteúdo |
|--------|----------|
| `dw.dim_date` | `date_key` (AAAAMMDD), `full_date`, `day`, `month`, `month_name`, `quarter`, `year` |
| `dw.dim_product` | `product_key`, `product_id`, `product_name`, `subcategory_name`, `category_name` |
| `dw.dim_customer` | `customer_key`, `customer_id`, `customer_name`, `customer_type` (`Pessoa`/`Loja`) |
| `dw.dim_territory` | `territory_key`, `territory_id`, `territory_name`, `country_region_code`, `territory_group` |
| `dw.fact_sales` | `sales_order_detail_id` (PK), `sales_order_id`, chaves das 4 dimensões, `order_qty`, `unit_price`, `unit_price_discount`, `gross_amount`, `discount_amount`, `net_amount`, `source_modified_at` |
| `dw.etl_control` | `process_name`, `last_successful_modified_at` (watermark), `last_run_at`, `last_rows_processed` |

Detalhes coluna a coluna em `docs/dicionario_dados.md`.

## Granularidade

**A granularidade da tabela `fact_sales` corresponde a um item de um pedido de venda do AdventureWorks**: cada registro de `sales.salesorderdetail` origina um registro da fato.

Cálculos: `gross_amount = order_qty * unit_price`; `discount_amount = gross_amount * unit_price_discount`; `net_amount = gross_amount - discount_amount`.

## Estratégia incremental

Na primeira execução são processados os registros existentes. Nas execuções seguintes, o sistema compara o `modifieddate` dos dados de origem com o último watermark salvo em `dw.etl_control` e processa apenas registros novos ou alterados.

- `source_modified_at` = `GREATEST` dos `modifieddate` das tabelas envolvidas no item (item, pedido, produto, subcategoria, categoria, cliente, pessoa, loja, território).
- Filtro: `source_modified_at > watermark`.
- Cargas com `INSERT ... ON CONFLICT ... DO UPDATE` (UPSERT): alterações atualizam a linha existente, reexecuções não geram duplicatas.
- O watermark só avança na última task, após a validação da carga.

## Fluxo da DAG (`adventureworks_sales_dw`)

```
prepare_staging >> extract_incremental >> load_dimensions >> load_fact_sales >> validate_load >> update_watermark
```

| Task | O que faz |
|------|-----------|
| `prepare_staging` | Executa `01_create_dw.sql` (idempotente) e `02_create_staging.sql` (cria e esvazia a staging) |
| `extract_incremental` | Lê o watermark e copia para a staging só os itens novos/alterados |
| `load_dimensions` | UPSERT das quatro dimensões a partir da staging |
| `load_fact_sales` | Calcula as medidas e faz UPSERT da fato |
| `validate_load` | Cinco verificações; falha se algum resultado for diferente de zero |
| `update_watermark` | Grava o novo watermark, a data da execução e a quantidade processada |

## Os 10 indicadores (`sql/03_kpis.sql`)

1. Receita líquida total — `SUM(net_amount)`
2. Total de pedidos — `COUNT(DISTINCT sales_order_id)`
3. Quantidade total de itens vendidos — `SUM(order_qty)`
4. Ticket médio por pedido — receita líquida / pedidos
5. Desconto total concedido — `SUM(discount_amount)`
6. Clientes compradores distintos — `COUNT(DISTINCT customer_key)`
7. Receita mensal — por ano e mês (`dim_date`)
8. Receita por categoria de produto (`dim_product`)
9. Receita por território (`dim_territory`)
10. Top 5 produtos por receita

Os indicadores 7 a 10 permitem observar padrões: evolução das vendas no tempo, categorias com maior receita, diferenças entre territórios e produtos com maior participação.

## Como executar (Docker)

Pré-requisitos: Docker Desktop (com WSL2 no Windows), Python 3.10 ou superior (apenas para o script de preparação dos dados) e cerca de 3 GB livres em disco. Os comandos abaixo foram executados no Windows 11 com Docker Desktop 29.

### 1. Configurar o `.env`

```bash
cp .env.example .env
```

Edite o `.env` e substitua os segredos (`AIRFLOW_FERNET_KEY`, `AIRFLOW_API_SECRET_KEY`, `AIRFLOW_JWT_SECRET`) e as senhas. Comandos para gerar valores:

```bash
python -c "import secrets, base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"   # Fernet
python -c "import secrets; print(secrets.token_urlsafe(48))"                                                # demais segredos
```

A senha do PostgreSQL é gravada no volume na primeira inicialização; para trocá-la depois é preciso recriar o volume (`docker compose down -v`).

### 2. Subir o ambiente

```bash
docker compose up airflow-init      # migra o banco de metadados e cria o usuário admin (uma vez)
docker compose up -d                # sobe PostgreSQL e os serviços do Airflow
docker compose ps                   # todos os serviços devem ficar "healthy"/"Up"
```

Interface: `http://localhost:8080` (usuário e senha definidos em `_AIRFLOW_WWW_USER_*` no `.env`). Na primeira inicialização o PostgreSQL executa `docker/postgres-init/01_create_databases.sql`, criando os bancos `Adventureworks` e `b3`.

### 3. Carregar o AdventureWorks

```bash
python scripts/prepare_adventureworks.py
docker compose exec postgres sh -c "cd /data/adventureworks && psql -U airflow -d Adventureworks -f install.sql"
```

O script baixa o pacote oficial da Microsoft (CSVs) e o `install.sql` do projeto [AdventureWorks-for-Postgres](https://github.com/lorint/AdventureWorks-for-Postgres), extrai tudo em `data/adventureworks/` e ajusta os CSVs (equivalente em Python do `update_csvs.rb`). A carga leva cerca de dois minutos. Os nomes ficam em minúsculas (`sales.salesorderheader`, `modifieddate`).

> Git Bash no Windows converte argumentos iniciados por `/` em caminhos do Windows. Nele, prefixe os comandos `docker compose exec` com `MSYS_NO_PATHCONV=1` ou use o PowerShell.

### 4. Validar a fonte

```bash
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/00_validate_source.sql
```

Confira as 9 tabelas, as contagens (121.317 itens de venda no pacote atual) e a coluna `modifieddate` nas 9 tabelas.

### 5. Criar o DW

A task `prepare_staging` da DAG executa os scripts idempotentes `01_create_dw.sql` e `02_create_staging.sql`. Para criar manualmente:

```bash
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/01_create_dw.sql
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/02_create_staging.sql
```

### 6. Conexão do Airflow

A DAG usa a conexão de id **`adventureworks_db`**, definida no `docker-compose.yml` pela variável `AIRFLOW_CONN_ADVENTUREWORKS_DB` (montada com `POSTGRES_USER`/`POSTGRES_PASSWORD` do `.env`, host `postgres`, banco `Adventureworks`). Conexões definidas por variável de ambiente não aparecem na lista da interface, mas podem ser verificadas com:

```bash
docker compose exec airflow-scheduler airflow connections get adventureworks_db
```

Alternativa: cadastrar a conexão na interface (Admin > Connections) com o mesmo id, tipo `Postgres`, host `postgres`, banco `Adventureworks`, usuário e senha do `.env`.

### 7. Executar a DAG

Na interface, localize `adventureworks_sales_dw`, ative-a (as DAGs nascem pausadas) e clique em **Trigger**. Por linha de comando:

```bash
docker compose exec airflow-scheduler airflow dags unpause adventureworks_sales_dw
docker compose exec airflow-scheduler airflow dags trigger adventureworks_sales_dw
docker compose exec airflow-scheduler airflow dags list-runs adventureworks_sales_dw
```

Os logs das tasks ficam em `logs/dag_id=adventureworks_sales_dw/` e na interface (quantidade extraída, linhas afetadas, validações e watermark antes/depois).

### 8. Executar os KPIs e a validação

```bash
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/03_kpis.sql
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/04_validation.sql
```

Para salvar a saída: acrescente `> resultados_kpis.txt` ao comando.

### 9. Parar o ambiente

```bash
docker compose down        # para os containers; os dados ficam no volume postgres-db-volume
docker compose down -v     # apaga também o volume (AdventureWorks e DW precisam ser recarregados)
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

Para executar, abra o `psql` do container (`docker compose exec postgres psql -U airflow -d Adventureworks`) e cole os comandos. Consultas para conferir antes e depois de cada execução:

```sql
SELECT * FROM dw.etl_control;                                  -- watermark e itens processados
SELECT COUNT(*) FROM dw.fact_sales;                            -- total na fato
SELECT * FROM dw.fact_sales WHERE sales_order_detail_id = 1;   -- item alterado (sem duplicata)
SELECT * FROM dw.dim_product WHERE product_id = 897;           -- nome atualizado
SELECT * FROM stg.sales_incremental;                           -- o que a última execução processou
```

Uma quarta execução, sem novas alterações, volta a processar 0 itens.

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
| Diagrama do Star Schema | `docs/star_schema.puml` (renderizar em plantuml.com ou extensão PlantUML) |
| Código da DAG | `dags/adventureworks_sales_dw.py` |
| Infraestrutura | `docker-compose.yml`, `docker/postgres-init/`, `.env.example` |
| Scripts de criação do DW | `sql/01_create_dw.sql`, `sql/02_create_staging.sql` |
| SQL dos indicadores | `sql/03_kpis.sql` |
| Consultas de validação | `sql/04_validation.sql` |
| Verificação da fonte | `sql/00_validate_source.sql` |
| Dicionário de dados e granularidade | `docs/dicionario_dados.md` |
| Estratégia incremental, tasks, dependências e justificativas | `docs/documentacao_tecnica.md` |
| Execuções reais no Airflow, logs, resultados dos KPIs, watermarks | `docs/evidencias_artigo.md` |
