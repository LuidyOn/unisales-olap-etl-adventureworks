# Dicionário de Dados — Data Warehouse de Vendas (AdventureWorks)

Este documento descreve todas as tabelas criadas pelo projeto no PostgreSQL:

| Schema | Tabela | Papel |
|--------|--------|-------|
| `dw` | `dim_date`, `dim_product`, `dim_customer`, `dim_territory` | Dimensões do Star Schema |
| `dw` | `fact_sales` | Tabela fato |
| `dw` | `etl_control` | Controle do ETL incremental (watermark) |
| `stg` | `sales_incremental` | Staging da execução incremental atual |

Os scripts de criação estão em `sql/01_create_dw.sql` (schema `dw`) e `sql/02_create_staging.sql` (schema `stg`).
Convenções: nomes em inglês e `snake_case`; `*_key` são chaves substitutas (surrogate keys) geradas no DW; `*_id` são as chaves naturais vindas do AdventureWorks.

## Granularidade da tabela fato

> **A granularidade da tabela `fact_sales` corresponde a um item de um pedido de venda do AdventureWorks.**

Cada registro de `sales.salesorderdetail` (uma linha de produto dentro de um pedido) origina exatamente um registro de `fact_sales`. Um pedido com cinco produtos diferentes gera cinco linhas na fato, todas com o mesmo `sales_order_id`. Por isso, medidas por pedido (ex.: total de pedidos) usam `COUNT(DISTINCT sales_order_id)`.

---

## dw.dim_date

**Finalidade:** dimensão de tempo. Permite agrupar as vendas por dia, mês, trimestre e ano. Contém uma linha para cada data em que houve pedido (as datas são inseridas conforme aparecem na carga).

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `date_key` | INTEGER | PK | Chave "inteligente" no formato AAAAMMDD derivada da data do pedido (ex.: `20240315`). |
| `full_date` | DATE | UNIQUE | Data do pedido (`sales.salesorderheader.orderdate`). |
| `day` | SMALLINT | | Dia do mês (1 a 31). |
| `month` | SMALLINT | | Número do mês (1 a 12). |
| `month_name` | VARCHAR(20) | | Nome do mês em inglês, gerado pelo PostgreSQL (`January`, `February`, ...). |
| `quarter` | SMALLINT | | Trimestre (1 a 4). |
| `year` | SMALLINT | | Ano com quatro dígitos. |

## dw.dim_product

**Finalidade:** dimensão de produto. No OLTP a hierarquia produto → subcategoria → categoria está em três tabelas; no DW ela é "achatada" em uma única dimensão, o que mantém o modelo estrela e simplifica as consultas.

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `product_key` | SERIAL | PK | Chave substituta gerada automaticamente no DW. |
| `product_id` | INTEGER | UNIQUE (chave natural) | `production.product.productid`. Usada no UPSERT. |
| `product_name` | VARCHAR(100) | | Nome do produto (`production.product.name`). |
| `subcategory_name` | VARCHAR(100) | | Nome da subcategoria (`production.productsubcategory.name`). Pode ser nulo para produtos sem subcategoria. |
| `category_name` | VARCHAR(100) | | Nome da categoria (`production.productcategory.name`): Bikes, Components, Clothing ou Accessories. |

## dw.dim_customer

**Finalidade:** dimensão de cliente. No OLTP o cliente (`sales.customer`) aponta para uma pessoa (`person.person`) e/ou para uma loja (`sales.store`); o DW resolve o nome e classifica o tipo de cliente.

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `customer_key` | SERIAL | PK | Chave substituta gerada no DW. |
| `customer_id` | INTEGER | UNIQUE (chave natural) | `sales.customer.customerid`. Usada no UPSERT. |
| `customer_name` | VARCHAR(150) | | Nome da loja (`sales.store.name`) quando o cliente está vinculado a uma loja; caso contrário, nome e sobrenome da pessoa (`person.person.firstname` + `lastname`). |
| `customer_type` | VARCHAR(10) | | `Loja` quando `sales.customer.storeid` está preenchido; `Pessoa` nos demais casos. |

## dw.dim_territory

**Finalidade:** dimensão geográfica. Território de vendas do pedido (`sales.salesorderheader.territoryid`).

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `territory_key` | SERIAL | PK | Chave substituta gerada no DW. |
| `territory_id` | INTEGER | UNIQUE (chave natural) | `sales.salesterritory.territoryid`. Usada no UPSERT. |
| `territory_name` | VARCHAR(50) | | Nome do território (ex.: Northwest, Canada, France). |
| `country_region_code` | VARCHAR(3) | | Código do país/região (ex.: US, CA, FR, DE, AU, GB). |
| `territory_group` | VARCHAR(50) | | Grupo continental (`sales.salesterritory."group"`): North America, Europe ou Pacific. |

## dw.fact_sales

**Finalidade:** tabela fato de vendas. Uma linha por item de pedido, com as chaves das quatro dimensões e as medidas financeiras.

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `sales_order_detail_id` | INTEGER | PK (chave natural) | `sales.salesorderdetail.salesorderdetailid`. Identifica o item e permite o UPSERT sem duplicatas. |
| `sales_order_id` | INTEGER | | Número do pedido (`salesorderid`). Repetido em todos os itens do mesmo pedido. |
| `date_key` | INTEGER | FK → `dim_date` | Data do pedido. |
| `product_key` | INTEGER | FK → `dim_product` | Produto vendido. |
| `customer_key` | INTEGER | FK → `dim_customer` | Cliente do pedido. |
| `territory_key` | INTEGER | FK → `dim_territory` | Território do pedido. |
| `order_qty` | SMALLINT | | Quantidade vendida do item (`orderqty`). |
| `unit_price` | NUMERIC(19,4) | | Preço unitário praticado (`unitprice`). |
| `unit_price_discount` | NUMERIC(5,4) | | Fração de desconto aplicada ao item (`unitpricediscount`; 0.02 = 2%). |
| `gross_amount` | NUMERIC(19,4) | | Valor bruto = `order_qty * unit_price`. |
| `discount_amount` | NUMERIC(19,4) | | Desconto concedido = `gross_amount * unit_price_discount` (arredondado a 4 casas). |
| `net_amount` | NUMERIC(19,4) | | Receita líquida = `gross_amount - discount_amount`. Equivale ao `LineTotal` do AdventureWorks. |
| `source_modified_at` | TIMESTAMP | | Maior `modifieddate` entre as tabelas de origem envolvidas no item. É a base do watermark. |

## dw.etl_control

**Finalidade:** guardar o ponto de controle (watermark) do ETL incremental. Possui uma linha por processo; neste projeto, apenas `adventureworks_sales_dw`.

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `process_name` | VARCHAR(50) | PK | Nome do processo/DAG (`adventureworks_sales_dw`). |
| `last_successful_modified_at` | TIMESTAMP | | Watermark: maior `source_modified_at` carregado com sucesso. `NULL` indica que a carga inicial ainda não ocorreu. |
| `last_run_at` | TIMESTAMP | | Data/hora da última execução bem-sucedida. |
| `last_rows_processed` | INTEGER | | Quantidade de itens processados na última execução (evidência da incrementalidade). |

## stg.sales_incremental

**Finalidade:** área de staging. Recebe somente os itens novos ou alterados da execução atual, já com os atributos das dimensões resolvidos (joins feitos no OLTP). É esvaziada (`TRUNCATE`) no início de cada execução.

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `sales_order_detail_id` | INTEGER | Identificador do item (`salesorderdetailid`). |
| `sales_order_id` | INTEGER | Número do pedido. |
| `order_date` | DATE | Data do pedido (alimenta `dim_date`). |
| `product_id`, `product_name`, `subcategory_name`, `category_name` | INTEGER, VARCHAR | Atributos que alimentam `dim_product`. |
| `customer_id`, `customer_name`, `customer_type` | INTEGER, VARCHAR | Atributos que alimentam `dim_customer`. |
| `territory_id`, `territory_name`, `country_region_code`, `territory_group` | INTEGER, VARCHAR | Atributos que alimentam `dim_territory`. |
| `order_qty`, `unit_price`, `unit_price_discount` | SMALLINT, NUMERIC | Medidas de origem da fato (os valores calculados são derivados na carga da fato). |
| `source_modified_at` | TIMESTAMP | `GREATEST` dos `modifieddate` das tabelas de origem; usado no filtro incremental e no novo watermark. |

## Mapeamento OLTP → DW (resumo)

| Tabela OLTP (AdventureWorks) | Uso no DW |
|------------------------------|-----------|
| `sales.salesorderdetail` | Grão da `fact_sales`; `order_qty`, `unit_price`, `unit_price_discount`. |
| `sales.salesorderheader` | `sales_order_id`, data do pedido (`dim_date`), cliente e território do pedido. |
| `production.product`, `production.productsubcategory`, `production.productcategory` | `dim_product`. |
| `sales.customer`, `person.person`, `sales.store` | `dim_customer`. |
| `sales.salesterritory` | `dim_territory`. |
| `modifieddate` de todas as tabelas acima | `source_modified_at` (controle incremental). |

---

# Domínio 2 — DW financeiro das empresas da B3 (banco `b3`)

Scripts: `sql/b3/01_create_dw.sql` (schema `dw`) e `sql/b3/02_create_staging.sql` (schema `stg`). Valores das demonstrações em R$ milhões; cotações em R$ por ação.

## Granularidades

> **`fact_financeiro_anual`: uma empresa por exercício financeiro anual** (DFP consolidada de 31/12, última versão entregue à CVM).
> **`fact_cotacao_diaria`: uma empresa por data de negociação** (fechamento ajustado; não há linhas em dias sem pregão).

## dw.dim_empresa

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `empresa_key` | SERIAL | PK | Chave substituta. |
| `ticker` | VARCHAR(10) | UNIQUE | Código de negociação na B3 (VALE3, PETR4, VIVT3, SMFT3, MGLU3). |
| `nome` | VARCHAR(100) | | Nome da empresa. |
| `setor` | VARCHAR(100) | | Setor de atuação. |
| `cd_cvm` | VARCHAR(6) | UNIQUE | Código da companhia aberta na CVM (`CD_CVM`, seis dígitos). |

## dw.dim_data

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `data_key` | INTEGER | PK | Chave inteligente AAAAMMDD. |
| `data` | DATE | UNIQUE | Data (pregão ou 31/12 de referência). |
| `dia`, `mes`, `trimestre`, `ano` | SMALLINT | | Partes da data. |
| `nome_mes` | VARCHAR(20) | | Nome do mês em português. |

## dw.fact_financeiro_anual

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `empresa_key` | INTEGER | PK, FK → `dim_empresa` | Empresa. |
| `exercicio` | SMALLINT | PK | Ano do exercício social. |
| `data_key` | INTEGER | FK → `dim_data` | Data de referência (31/12 do exercício). |
| `dt_refer` | DATE | | `DT_REFER` da DFP (sempre 31/12 do exercício). |
| `versao` | SMALLINT | | `VERSAO` da DFP na CVM; retificações geram versões maiores. |
| `receita_liquida` | NUMERIC(18,6) | | Conta 3.01 — Receita de venda de bens e/ou serviços. |
| `resultado_operacional` | NUMERIC(18,6) | | Conta 3.05 — Resultado antes do resultado financeiro e dos tributos. |
| `lucro_liquido` | NUMERIC(18,6) | | Conta 3.11 — Lucro/prejuízo consolidado do período. |
| `ativo_total` | NUMERIC(18,6) | | Conta 1 — Ativo total. |
| `passivo_circulante` | NUMERIC(18,6) | | Conta 2.01 — Passivo circulante. |
| `passivo_nao_circulante` | NUMERIC(18,6) | | Conta 2.02 — Passivo não circulante. |
| `patrimonio_liquido` | NUMERIC(18,6) | | Conta 2.03 — Patrimônio líquido consolidado. |
| `fonte_arquivo` | VARCHAR(60) | | Arquivo da CVM de origem (ex.: `dfp_cia_aberta_2024.zip`). |
| `data_coleta` | TIMESTAMP | | Data/hora local em que o ETL coletou o dado. |

## dw.fact_cotacao_diaria

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `empresa_key` | INTEGER | PK, FK → `dim_empresa` | Empresa. |
| `data_key` | INTEGER | PK, FK → `dim_data` | Data do pregão. |
| `fechamento_ajustado` | NUMERIC(14,6) | CHECK > 0 | Fechamento ajustado por proventos e desdobramentos (yfinance, `auto_adjust=True`). |
| `data_coleta` | TIMESTAMP | | Data/hora local da coleta. |

## dw.etl_control

| Coluna | Tipo | Chave | Descrição |
|--------|------|-------|-----------|
| `process_name` | VARCHAR(50) | PK | `b3_cotacoes_incremental` ou `b3_financeiro_incremental`. |
| `chave` | VARCHAR(20) | PK | Ticker (cotações) ou ano do arquivo DFP (demonstrações). |
| `ultima_data_pregao` | DATE | | Cotações: último pregão carregado com sucesso (watermark). |
| `versao_arquivo_fonte` | VARCHAR(120) | | Demonstrações: `Last-Modified|ETag|tamanho` do arquivo da CVM na última carga. |
| `last_run_at` | TIMESTAMP | | Última execução bem-sucedida que tocou a chave. |
| `last_rows_processed` | INTEGER | | Linhas processadas nessa execução. |

## dw.vw_indicadores_anuais (view)

Uma linha por empresa e exercício com `ticker`, `nome`, `setor`, `exercicio` e os dez indicadores: `roe_pct`, `roa_pct`, `margem_liquida_pct`, `margem_operacional_pct`, `endividamento_geral_pct`, `receita_liquida_mi`, `lucro_liquido_mi`, `crescimento_receita_pct`, `crescimento_lucro_pct` (mais `variacao_lucro_mi`) e `variacao_cotacao_ano_pct`. Percentuais em %, valores em R$ milhões; NULL quando o indicador não é calculável.

## stg.cotacao e stg.financeiro_anual

Staging transitória de cada DAG (esvaziada no início da execução). `stg.cotacao`: `ticker`, `data_pregao`, `fechamento_ajustado`, `data_coleta`. `stg.financeiro_anual`: `ticker`, `cd_cvm`, `exercicio`, `dt_refer`, `versao`, as sete medidas, `fonte_arquivo`, `data_coleta`.
