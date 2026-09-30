# Demonstração de Competência — OLAP e ETL: Data Warehouse AdventureWorks

**Autor:** Luiz Gabriel de Oliveira Ferreira
**Matrícula:** 6924106557
**Disciplina:** OLAP e ETL — UniSales

## Objetivo

Construir, a partir do banco transacional AdventureWorks (OLTP), um Data Warehouse em **Star Schema** no PostgreSQL para o domínio de **vendas**, carregado por um **ETL incremental** orquestrado pelo **Apache Airflow**, e calcular **10 indicadores** em SQL.

## Arquitetura resumida

```
AdventureWorks OLTP (PostgreSQL: sales, production, person)
        |
        |  extract_incremental  (SQL; só itens com modifieddate > watermark)
        v
stg.sales_incremental  (staging da execução atual)
        |
        |  load_dimensions (UPSERT)      load_fact_sales (UPSERT)
        v                                v
dw.dim_date, dw.dim_product,   ---->   dw.fact_sales
dw.dim_customer, dw.dim_territory
        |
        v
validate_load  -->  update_watermark (dw.etl_control)
```

O DW fica no **mesmo banco PostgreSQL** do AdventureWorks, em schemas separados (`dw` e `stg`), o que permite fazer todo o ETL em SQL.

## Tecnologias

- PostgreSQL (origem OLTP e Data Warehouse)
- Apache Airflow 3 (orquestração; execução local com `airflow standalone`)
- Provider `apache-airflow-providers-postgres` (`PostgresHook`)
- SQL puro para extração, carga, validação e indicadores (sem pandas, sem Spark)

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
|-- docs/
|   |-- star_schema.puml             # diagrama do Star Schema (PlantUML)
|   |-- dicionario_dados.md          # dicionário de dados
|   |-- documentacao_tecnica.md      # documentação técnica completa
|   `-- evidencias_artigo.md         # checklist de evidências para o artigo
|-- .env.example
|-- .gitignore
|-- requirements.txt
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

## Configuração

### 1. PostgreSQL com o AdventureWorks

Premissa: AdventureWorks carregado com o script [AdventureWorks-for-Postgres](https://github.com/lorint/AdventureWorks-for-Postgres) (nomes em minúsculas: `sales.salesorderheader`, `modifieddate`, ...). Resumo do procedimento descrito naquele repositório:

```bash
git clone https://github.com/lorint/AdventureWorks-for-Postgres
cd AdventureWorks-for-Postgres
# baixar AdventureWorks-oltp-install-script.zip (Microsoft) e extrair os CSVs nesta pasta
ruby update_csvs.rb
psql -U postgres -c 'CREATE DATABASE "Adventureworks";'
psql -U postgres -d Adventureworks < install.sql
```

### 2. Validar a fonte

```bash
psql -U postgres -d Adventureworks -f sql/00_validate_source.sql
```

Confirme que as 9 tabelas existem, as contagens estão preenchidas (121.317 itens de venda na base de referência) e a coluna `modifieddate` aparece nas 9 tabelas.

### 3. Criar o DW

```bash
psql -U postgres -d Adventureworks -f sql/01_create_dw.sql
psql -U postgres -d Adventureworks -f sql/02_create_staging.sql
```

Os scripts são idempotentes (podem ser executados novamente sem erro). A DAG também os executa na task `prepare_staging`.

### 4. Instalar o Airflow

O Airflow roda em Linux, macOS ou **WSL2** no Windows (Python 3.10 a 3.14).

```bash
python3 -m venv .venv && source .venv/bin/activate
AIRFLOW_VERSION=3.3.2
PYTHON_VERSION="$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
pip install -r requirements.txt \
  --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt"
```

### 5. Configurar variáveis e a conexão do Airflow

Copie `.env.example` para `.env`, ajuste os valores (nunca versione o `.env`) e carregue no terminal:

```bash
cp .env.example .env
set -a; source .env; set +a
```

A DAG usa a conexão de id **`adventureworks_db`**. Há duas formas de criá-la:

- **Variável de ambiente** (já prevista no `.env.example`):
  `AIRFLOW_CONN_ADVENTUREWORKS_DB=postgresql://usuario:senha@host:5432/Adventureworks`
- **Interface do Airflow** (Admin > Connections > +): Connection Id `adventureworks_db`, Connection Type `Postgres`, Host, Database `Adventureworks`, Login, Password, Port `5432`.

Se o PostgreSQL estiver no Windows e o Airflow no WSL2, use o IP do host Windows no lugar de `localhost` (ou ative o modo de rede *mirrored* do WSL).

### 6. Executar a DAG

```bash
export AIRFLOW__CORE__DAGS_FOLDER=/caminho/para/unisales-olap-etl-adventureworks/dags
airflow standalone
```

Abra `http://localhost:8080` (usuário `admin`; a senha é exibida no terminal e gravada em `$AIRFLOW_HOME/simple_auth_manager_passwords.json.generated`), localize a DAG `adventureworks_sales_dw` e clique em **Trigger**. Alternativa por linha de comando:

```bash
airflow dags trigger adventureworks_sales_dw
```

Acompanhe as tasks na visão *Graph* e os logs de cada task (quantidade extraída, linhas afetadas, validações e watermark antes/depois).

### 7. Executar os KPIs

```bash
psql -U postgres -d Adventureworks -f sql/03_kpis.sql
```

Para salvar a saída e usá-la no artigo: `psql -U postgres -d Adventureworks -f sql/03_kpis.sql > resultados_kpis.txt`.

### 8. Validar a carga

```bash
psql -U postgres -d Adventureworks -f sql/04_validation.sql
```

## Como testar a incrementalidade

1. **Execução 1 (carga inicial):** com `dw.etl_control.last_successful_modified_at = NULL`, dispare a DAG. Todos os itens são carregados (121.317 na base de referência) e o watermark passa a ser o maior `source_modified_at` processado.
2. **Execução 2 (sem alterações):** dispare a DAG novamente. O log de `extract_incremental` mostra `0 itens extraídos` e o watermark permanece igual.
3. **Execução 3 (após alterações de teste):** aplique as alterações abaixo na origem e dispare a DAG. Somente os itens impactados são processados: 1 item alterado + 1 item novo + os 2 itens do produto renomeado = **4 itens** (na base de referência), e `fact_sales` passa a ter 121.318 linhas.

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

Consultas para conferir antes e depois de cada execução:

```sql
SELECT * FROM dw.etl_control;                         -- watermark e itens processados
SELECT COUNT(*) FROM dw.fact_sales;                   -- total na fato
SELECT * FROM dw.fact_sales WHERE sales_order_detail_id = 1;   -- item alterado (sem duplicata)
SELECT * FROM dw.dim_product WHERE product_id = 897;  -- nome atualizado
SELECT * FROM stg.sales_incremental;                  -- exatamente o que a última execução processou
```

Uma quarta execução, sem novas alterações, volta a processar 0 itens.

## Onde encontrar cada evidência

| Evidência | Onde |
|-----------|------|
| Diagrama do Star Schema | `docs/star_schema.puml` (renderizar em plantuml.com ou extensão PlantUML) |
| Código da DAG | `dags/adventureworks_sales_dw.py` |
| Scripts de criação do DW | `sql/01_create_dw.sql`, `sql/02_create_staging.sql` |
| SQL dos indicadores | `sql/03_kpis.sql` |
| Consultas de validação | `sql/04_validation.sql` |
| Verificação da fonte | `sql/00_validate_source.sql` |
| Dicionário de dados e granularidade | `docs/dicionario_dados.md` |
| Estratégia incremental, tasks, dependências e justificativas | `docs/documentacao_tecnica.md` |
| Prints da DAG, logs, resultados dos KPIs, watermarks | `docs/evidencias_artigo.md` (checklist a preencher após a execução) |
