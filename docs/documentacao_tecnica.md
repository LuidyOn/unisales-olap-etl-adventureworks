# Documentação Técnica — Data Warehouse de Vendas AdventureWorks (OLAP e ETL)

**Disciplina:** OLAP e ETL — UniSales
**Autor:** Luiz Gabriel de Oliveira Ferreira — Matrícula 6924106557
**Repositório:** `unisales-olap-etl-adventureworks`

Este documento reúne as decisões técnicas do projeto e serve de base para o artigo e para a apresentação. Os artefatos citados estão em `sql/`, `dags/` e `docs/`.

## 1. Contexto: o AdventureWorks OLTP

AdventureWorks é a base de exemplo da Microsoft que simula uma fabricante de bicicletas e acessórios. É um banco **OLTP** (*On-Line Transaction Processing*): normalizado, com dezenas de tabelas distribuídas em schemas (`sales`, `production`, `person`, `humanresources`, `purchasing`) e otimizado para registrar transações (pedidos, produtos, clientes), não para consultas analíticas agregadas.

Neste projeto a base é usada na versão para PostgreSQL ("AdventureWorks-for-Postgres"), na qual schemas, tabelas e colunas ficam em letras minúsculas (`sales.salesorderheader`, `modifieddate`). Uma característica essencial para o ETL: **todas as tabelas possuem a coluna `modifieddate`**, que registra a última alteração de cada linha.

Análise das tabelas do domínio de vendas usadas pelo ETL:

| Tabela OLTP | Linhas (referência) | Papel | Colunas utilizadas |
|-------------|--------------------:|-------|--------------------|
| `sales.salesorderheader` | 31.465 | Cabeçalho do pedido | `salesorderid`, `orderdate`, `customerid`, `territoryid`, `modifieddate` |
| `sales.salesorderdetail` | 121.317 | Item do pedido | `salesorderdetailid`, `salesorderid`, `productid`, `orderqty`, `unitprice`, `unitpricediscount`, `modifieddate` |
| `sales.customer` | 19.820 | Cliente (pessoa e/ou loja) | `customerid`, `personid`, `storeid`, `modifieddate` |
| `person.person` | 19.972 | Dados da pessoa | `businessentityid`, `firstname`, `lastname`, `modifieddate` |
| `sales.store` | 701 | Dados da loja | `businessentityid`, `name`, `modifieddate` |
| `sales.salesterritory` | 10 | Território de vendas | `territoryid`, `name`, `countryregioncode`, `"group"`, `modifieddate` |
| `production.product` | 504 | Produto | `productid`, `name`, `productsubcategoryid`, `modifieddate` |
| `production.productsubcategory` | 37 | Subcategoria | `productsubcategoryid`, `productcategoryid`, `name`, `modifieddate` |
| `production.productcategory` | 4 | Categoria | `productcategoryid`, `name`, `modifieddate` |

Observações relevantes da análise do OLTP:

- O relacionamento pedido → item é 1:N; o item (`salesorderdetail`) é a menor unidade de venda.
- O cliente pode ser uma pessoa (`personid`), uma loja (`storeid`) ou uma pessoa vinculada a uma loja (ambos preenchidos). Não existem clientes sem os dois.
- A hierarquia produto → subcategoria → categoria está normalizada em três tabelas.
- Na versão PostgreSQL a coluna calculada `LineTotal` do SQL Server não existe como coluna física; os valores financeiros são calculados no ETL.
- `salesorderdetailid` é único em toda a tabela (gerado por sequência), o que permite usá-lo como chave natural da fato.
- Todos os pedidos possuem território e cliente preenchidos.
- O pacote atual do AdventureWorks distribuído pela Microsoft cobre pedidos de 30/05/2022 a 29/06/2025 (pacotes antigos cobrem 2011 a 2014). O ETL não depende do período.

## 2. Domínio escolhido: vendas

O trabalho modela **apenas o domínio de vendas**: itens de pedidos de venda com seus produtos, clientes, territórios e datas. É o menor domínio que permite demonstrar todos os conceitos exigidos (Star Schema, granularidade, ETL incremental, indicadores) sem modelar o banco inteiro. Compras, produção, recursos humanos e estoque ficam fora do escopo.

## 3. Diferença entre o OLTP de origem e o DW criado

| Aspecto | OLTP (AdventureWorks) | DW (schema `dw`) |
|---------|-----------------------|------------------|
| Objetivo | Registrar transações | Analisar vendas agregadas |
| Modelo | Normalizado (muitas tabelas, joins longos) | Star Schema (1 fato + 4 dimensões) |
| Produto | 3 tabelas (produto, subcategoria, categoria) | 1 dimensão com a hierarquia "achatada" |
| Cliente | 3 tabelas (customer, person, store) | 1 dimensão com nome e tipo resolvidos |
| Data | Coluna `orderdate` no pedido | Dimensão `dim_date` com dia, mês, trimestre e ano |
| Chaves | Naturais (`productid`, `customerid`) | Substitutas (`product_key`, `customer_key`) + naturais para UPSERT |
| Valores | `unitprice`, `unitpricediscount`, `orderqty` | Medidas já calculadas (`gross_amount`, `discount_amount`, `net_amount`) |
| Atualização | Contínua, linha a linha | Carga periódica incremental (watermark) |

Por simplicidade, o DW é criado **no mesmo banco PostgreSQL** do AdventureWorks, em schemas separados (`dw` e `stg`). Isso permite que a extração seja um único `INSERT ... SELECT` em SQL, sem conexão entre bancos. Em um cenário corporativo o DW ficaria em outro servidor e a extração usaria uma ferramenta de integração ou `dblink`/FDW, sem mudar a lógica aqui apresentada.

## 4. Star Schema utilizado

O diagrama está em `docs/star_schema.puml` (PlantUML). Estrutura:

```
        dim_date                 dim_product
              \                   /
               \                 /
                >  fact_sales   <
               /                 \
              /                   \
      dim_customer              dim_territory
```

- As quatro dimensões se ligam **diretamente** à `fact_sales` por chave estrangeira.
- Não há tabelas intermediárias entre dimensões (não é snowflake): subcategoria e categoria são colunas de `dim_product`; pessoa e loja são resolvidas em `dim_customer`.
- Cada dimensão tem uma chave substituta (`*_key`) e a chave natural do OLTP (`*_id`) com restrição `UNIQUE`, usada no UPSERT.

## 5. Granularidade

> **A granularidade da tabela `fact_sales` corresponde a um item de um pedido de venda do AdventureWorks.**

Cada registro de `sales.salesorderdetail` origina, conceitualmente, um registro da `fact_sales`. Consequências:

- Um pedido com N produtos gera N linhas na fato, com o mesmo `sales_order_id`.
- Indicadores por pedido usam `COUNT(DISTINCT sales_order_id)`.
- A carga inicial gera exatamente o número de itens do OLTP (121.317 no AdventureWorks de referência), o que é verificado em `sql/04_validation.sql`.

## 6. Dimensões

| Dimensão | Chave | Atributos | Origem |
|----------|-------|-----------|--------|
| `dim_date` | `date_key` (AAAAMMDD) | `full_date`, `day`, `month`, `month_name`, `quarter`, `year` | `salesorderheader.orderdate` |
| `dim_product` | `product_key` | `product_id`, `product_name`, `subcategory_name`, `category_name` | `product` + `productsubcategory` + `productcategory` |
| `dim_customer` | `customer_key` | `customer_id`, `customer_name`, `customer_type` (`Pessoa`/`Loja`) | `customer` + `person` + `store` |
| `dim_territory` | `territory_key` | `territory_id`, `territory_name`, `country_region_code`, `territory_group` | `salesterritory` |

Regras de derivação:

- `customer_type = 'Loja'` quando `sales.customer.storeid` está preenchido; caso contrário `'Pessoa'`. O nome é o da loja, quando houver, senão `firstname || ' ' || lastname` da pessoa.
- `dim_date` recebe apenas as datas em que houve pedido (inseridas conforme aparecem na staging). `month_name` é gerado pelo PostgreSQL em inglês (`TO_CHAR(..., 'FMMonth')`).
- Os atributos descritivos são sobrescritos a cada reprocessamento (ver seção 11); o histórico de versões não é mantido (não há SCD tipo 2, fora do escopo).

O detalhamento coluna a coluna está em `docs/dicionario_dados.md`.

## 7. Tabela fato

`fact_sales` guarda, por item de pedido:

| Grupo | Colunas |
|-------|---------|
| Identificação | `sales_order_detail_id` (PK, chave natural), `sales_order_id` |
| Chaves das dimensões | `date_key`, `product_key`, `customer_key`, `territory_key` (FKs) |
| Medidas de origem | `order_qty`, `unit_price`, `unit_price_discount` |
| Medidas calculadas | `gross_amount`, `discount_amount`, `net_amount` |
| Controle | `source_modified_at` |

Cálculos (feitos na task `load_fact_sales`):

```
gross_amount    = order_qty * unit_price
discount_amount = ROUND(gross_amount * unit_price_discount, 4)
net_amount      = gross_amount - discount_amount
```

`unit_price_discount` no AdventureWorks é uma fração (0.02 = 2%), e `net_amount` equivale ao `LineTotal` original (`UnitPrice * (1 - UnitPriceDiscount) * OrderQty`). O arredondamento explícito do desconto a 4 casas garante que `net_amount = gross_amount - discount_amount` seja exato na fato, o que é verificado na validação. Na carga executada pelo Airflow (ver `docs/evidencias_artigo.md`), a soma de `net_amount` (109.846.381,39) reproduziu a soma dos subtotais dos pedidos do OLTP (109.846.381,40) com diferença de um centavo, decorrente de arredondamento.

## 8. Estratégia de ETL incremental

Resumo: **na primeira execução são processados os registros existentes. Nas execuções seguintes, o sistema compara o `modifieddate` dos dados de origem com o último watermark salvo e processa apenas registros novos ou alterados.**

Passos de cada execução:

1. Consultar o último watermark bem-sucedido em `dw.etl_control`.
2. Selecionar no OLTP somente os itens cujo `source_modified_at` é maior que o watermark.
3. Carregar esses itens em `stg.sales_incremental`.
4. Inserir/atualizar as dimensões a partir da staging (UPSERT).
5. Inserir/atualizar a `fact_sales` a partir da staging (UPSERT).
6. Validar a carga.
7. Somente após sucesso, gravar o novo watermark.

Definição de `source_modified_at`: como um item de venda depende de várias tabelas com datas de modificação diferentes, usa-se a regra simples e explícita

```sql
GREATEST(sod.modifieddate, soh.modifieddate,
         p.modifieddate, psc.modifieddate, pc.modifieddate,
         c.modifieddate, pe.modifieddate, s.modifieddate,
         st.modifieddate)
```

Assim, uma alteração no item, no pedido, no produto (ou sua categoria), no cliente (ou sua pessoa/loja) ou no território faz o item ser reprocessado, e a dimensão correspondente é atualizada pelo UPSERT. É a forma mais simples de manter fato e dimensões coerentes sem CDC, triggers ou ferramentas externas. O custo é que uma alteração em um produto reprocessa todos os itens daquele produto ("registros realmente impactados pela estratégia"); com o volume do AdventureWorks isso leva poucos segundos.

Limitações assumidas (fora do escopo): exclusões físicas no OLTP não são detectadas; alterações feitas sem atualizar `modifieddate` não são detectadas; não há histórico de versões nas dimensões.

## 9. Watermark

A tabela `dw.etl_control` guarda uma linha por processo:

| Coluna | Uso |
|--------|-----|
| `process_name` | `adventureworks_sales_dw` (nome da DAG) |
| `last_successful_modified_at` | Watermark: maior `source_modified_at` carregado com sucesso; `NULL` antes da carga inicial |
| `last_run_at` | Data/hora da última execução bem-sucedida |
| `last_rows_processed` | Itens processados na última execução |

Comportamento esperado na demonstração:

| Execução | Situação | Itens processados | Watermark |
|----------|----------|-------------------|-----------|
| 1 | `last_successful_modified_at` é NULL | Todos (121.317 na base de referência) | Passa a ser o maior `source_modified_at` carregado |
| 2 | Nenhuma alteração na origem | 0 | Mantido |
| 3 | Após inserir/alterar registros de teste | Somente os itens novos/alterados e os impactados | Avança para a nova data máxima |

Quando a staging fica vazia, `update_watermark` mantém o valor anterior (`COALESCE`). A comparação é estrita (`>`), e a nova marca é o máximo do conjunto efetivamente carregado, portanto nenhum registro fica "entre" dois watermarks.

## 10. Staging

`stg.sales_incremental` é uma única tabela transitória:

- É esvaziada (`TRUNCATE`) no início de cada execução, em `prepare_staging`.
- Recebe apenas os itens da execução atual, já com os joins do OLTP resolvidos (nome do produto, categoria, cliente, território).
- Alimenta tanto as dimensões quanto a fato, o que deixa o fluxo linear e fácil de inspecionar: basta consultar a staging para ver exatamente o que a execução processou.

```
AdventureWorks OLTP  →  extract_incremental  →  stg.sales_incremental  →  load_dimensions  →  load_fact_sales
```

## 11. UPSERT

Todas as cargas usam `INSERT ... ON CONFLICT ... DO UPDATE` do PostgreSQL:

| Tabela | Conflito em | Ação |
|--------|-------------|------|
| `dim_date` | `date_key` | `DO NOTHING` (atributos de data nunca mudam) |
| `dim_product` | `product_id` | Atualiza nome, subcategoria e categoria |
| `dim_customer` | `customer_id` | Atualiza nome e tipo |
| `dim_territory` | `territory_id` | Atualiza nome, país e grupo |
| `fact_sales` | `sales_order_detail_id` | Atualiza chaves, medidas e `source_modified_at` |

Efeitos: uma alteração na origem atualiza a linha existente em vez de duplicá-la; uma reexecução da DAG com os mesmos dados não cria duplicatas (idempotência); a chave substituta das dimensões é preservada nas atualizações, então a fato não precisa ser recarregada quando só um atributo descritivo muda.

## 12. Fluxo da DAG

DAG `adventureworks_sales_dw` (`dags/adventureworks_sales_dw.py`), execução manual (`schedule=None`) para a demonstração:

```
prepare_staging >> extract_incremental >> load_dimensions >> load_fact_sales >> validate_load >> update_watermark
```

Implementação: TaskFlow API (`@dag`/`@task`), uma função Python por task, cada uma executando SQL via `PostgresHook` na conexão `adventureworks_db`. A senha não está no código: a conexão é cadastrada na interface do Airflow ou na variável de ambiente `AIRFLOW_CONN_ADVENTUREWORKS_DB`. O SQL do ETL fica no próprio arquivo da DAG, como constantes, para facilitar a leitura e a apresentação.

## 13. Descrição de cada task

| Task | Responsabilidade | SQL executado | Log gerado |
|------|------------------|---------------|------------|
| `prepare_staging` | Garantir que o DW existe e limpar a staging | `sql/01_create_dw.sql` (idempotente) e `sql/02_create_staging.sql` (cria e `TRUNCATE`) | Scripts executados |
| `extract_incremental` | Ler o watermark e copiar do OLTP para a staging só os itens com `source_modified_at > watermark` | `SQL_GET_WATERMARK`, `SQL_EXTRACT` | Watermark usado e quantidade extraída |
| `load_dimensions` | UPSERT de `dim_date`, `dim_product`, `dim_customer`, `dim_territory` a partir da staging | `SQL_LOAD_DIM_*` | Linhas afetadas por dimensão |
| `load_fact_sales` | Calcular as medidas e fazer UPSERT da fato, buscando as chaves substitutas nas dimensões | `SQL_LOAD_FACT_SALES` | Linhas afetadas |
| `validate_load` | Executar cinco verificações; qualquer resultado diferente de zero lança exceção | `SQL_VALIDATIONS` | Resultado de cada verificação e total da fato |
| `update_watermark` | Gravar o maior `source_modified_at` da staging como novo watermark, além de `last_run_at` e `last_rows_processed` | `SQL_UPDATE_WATERMARK` | Watermark antes e depois |

A decisão de executar `01_create_dw.sql` dentro de `prepare_staging` é uma pequena alteração em relação ao fluxo original: como o script é idempotente, isso torna a DAG autossuficiente (funciona mesmo se o DW ainda não tiver sido criado manualmente) sem acrescentar tasks.

Verificações de `validate_load`:

1. Itens da staging ausentes na fato.
2. Itens da staging cujos valores diferem dos gravados na fato (prova de que o UPSERT atualizou).
3. Linhas da fato sem dimensão correspondente.
4. `sales_order_detail_id` duplicado na fato.
5. Linhas com cálculo financeiro incoerente (`gross ≠ qty × price` ou `net ≠ gross − discount`).

## 14. Dependências

As dependências são lineares e explícitas no código (`>>`). Cada task só inicia se a anterior terminar com sucesso (regra padrão `all_success` do Airflow):

- `extract_incremental` depende de `prepare_staging`, pois a staging precisa existir e estar vazia.
- `load_dimensions` depende de `extract_incremental`, pois lê a staging.
- `load_fact_sales` depende de `load_dimensions`, pois precisa das chaves substitutas já existentes.
- `validate_load` depende de `load_fact_sales`.
- `update_watermark` depende de `validate_load`: o watermark só avança após carga e validação bem-sucedidas.

## 15. Tratamento de falhas

- Se qualquer task falhar, as seguintes não executam e o watermark **não** é atualizado. Na próxima execução os mesmos itens são extraídos novamente (o watermark antigo continua valendo).
- Cada carga é um único comando SQL, portanto atômica: em caso de erro no meio da carga da fato, nada é gravado parcialmente.
- Como as cargas são UPSERT, reprocessar os mesmos itens após uma falha não gera duplicatas.
- As dimensões carregadas antes de uma falha na fato permanecem no DW; isso é inofensivo, pois serão apenas atualizadas na reexecução.
- Os logs do Airflow registram quantos itens foram extraídos, quantas linhas cada carga afetou e o resultado de cada validação.

## 16. Justificativas das decisões de modelagem

| Decisão | Justificativa |
|---------|---------------|
| Apenas o domínio de vendas | Menor escopo que cobre todos os requisitos; evita modelar 68 tabelas. |
| Star Schema com 4 dimensões | Modelo pedido no trabalho; joins curtos e consultas simples para os indicadores. |
| Grão = item de pedido | É a menor unidade de venda; permite calcular todos os KPIs (por pedido, produto, cliente, território, tempo) sem perda de detalhe. |
| Hierarquia de produto achatada em `dim_product` | Evita snowflake; categoria e subcategoria são apenas atributos descritivos. |
| Cliente com `customer_type` (`Pessoa`/`Loja`) | Resolve, de forma simples, a estrutura pessoa/loja do OLTP em um único atributo analítico. |
| Chaves substitutas + chave natural `UNIQUE` | Padrão de DW; a chave natural permite o UPSERT e a substituta isola a fato de mudanças no OLTP. |
| `date_key` AAAAMMDD | Legível, ordenável e fácil de derivar da data. |
| Medidas calculadas na carga | Os KPIs viram `SUM` simples e o cálculo financeiro é feito uma única vez, com validação. |
| DW no mesmo banco (schemas `dw`/`stg`) | ETL 100% em SQL, sem transferência de dados entre bancos; suficiente para o objetivo acadêmico. |
| Incremental por watermark com `GREATEST` de `modifieddate` | Simples de explicar, usa apenas colunas que o AdventureWorks já possui e mantém dimensões e fato sincronizadas. |
| Uma única staging | Torna visível o que cada execução processou, sem múltiplas camadas. |
| Uma DAG com seis tasks lineares | Cada task tem uma responsabilidade clara; a ordem reflete o fluxo ETL. |
| Sem SCD tipo 2, dashboard ou ferramentas extras | Fora do escopo do trabalho; mantém o projeto mínimo e didático. |

## 17. Relação dos 10 indicadores (`sql/03_kpis.sql`)

| Nº | Indicador | Cálculo | Tabelas |
|----|-----------|---------|---------|
| 01 | Receita líquida total | `SUM(net_amount)` | `fact_sales` |
| 02 | Total de pedidos | `COUNT(DISTINCT sales_order_id)` | `fact_sales` |
| 03 | Quantidade total de itens vendidos | `SUM(order_qty)` | `fact_sales` |
| 04 | Ticket médio por pedido | `SUM(net_amount) / COUNT(DISTINCT sales_order_id)` | `fact_sales` |
| 05 | Desconto total concedido | `SUM(discount_amount)` | `fact_sales` |
| 06 | Clientes compradores distintos | `COUNT(DISTINCT customer_key)` | `fact_sales` |
| 07 | Receita mensal | `SUM(net_amount)` agrupado por `year`, `month` | `fact_sales` + `dim_date` |
| 08 | Receita por categoria de produto | `SUM(net_amount)` agrupado por `category_name` | `fact_sales` + `dim_product` |
| 09 | Receita por território | `SUM(net_amount)` agrupado por território, país e grupo | `fact_sales` + `dim_territory` |
| 10 | Top 5 produtos por receita | `SUM(net_amount)` por produto, ordem decrescente, `LIMIT 5` | `fact_sales` + `dim_product` |

Todos são consultas SQL simples sobre o Star Schema, sem stored procedures.

## 18. Como os indicadores permitem observar padrões

Os indicadores 7 a 10 são os que revelam padrões (os indicadores 1 a 6 são totais de contexto):

- **Evolução das vendas ao longo do tempo (KPI 07):** a receita por ano/mês mostra a tendência de crescimento entre os anos, a sazonalidade dentro de cada ano e meses atípicos (por exemplo, o último mês da base, que contém poucos dias de vendas).
- **Categorias com maior receita (KPI 08):** evidencia a concentração da receita na categoria *Bikes*, seguida de *Components*, com *Clothing* e *Accessories* muito menores.
- **Diferenças entre territórios (KPI 09):** compara mercados; a América do Norte (em especial Southwest, Canada e Northwest) concentra a maior parte da receita, seguida por Austrália e Europa.
- **Produtos com maior participação nas vendas (KPI 10):** identifica os modelos que mais geram receita (bicicletas da linha Mountain e Road), base para análises de portfólio.

Os valores efetivos devem ser coletados na execução real e registrados em `docs/evidencias_artigo.md` para uso no artigo.

## 19. Infraestrutura de execução (Docker Compose)

O ambiente de execução reaproveita o `docker-compose.yml` da disciplina (repositório do professor, pasta `aula.etl.2`): Apache Airflow 3.3.1 com `LocalExecutor` em serviços separados (`airflow-init`, `airflow-apiserver`, `airflow-scheduler`, `airflow-dag-processor`, `airflow-triggerer`) e PostgreSQL 16 (`postgres:16-alpine`), com limites de memória por serviço para execução em computador pessoal. Adaptações feitas para o projeto:

| Adaptação | Motivo |
|-----------|--------|
| Montagem de `./sql` em `/opt/airflow/sql` (Airflow) e `/sql` (PostgreSQL) | A task `prepare_staging` lê os scripts 01/02 pela pasta irmã de `dags/`; o `psql` do container executa os scripts de validação e KPIs |
| `docker/postgres-init/01_create_databases.sql` | Cria os bancos `Adventureworks` (OLTP + DW) e `b3` (domínio financeiro) na primeira inicialização; o banco `airflow` guarda os metadados |
| Variável `AIRFLOW_CONN_ADVENTUREWORKS_DB` montada a partir de `POSTGRES_USER`/`POSTGRES_PASSWORD` | Conexão `adventureworks_db` sem senha no código nem cadastro manual |
| `AIRFLOW__LOGGING__LOGGING_LEVEL=INFO` (padrão da disciplina: WARNING) | As mensagens de quantidade extraída, linhas afetadas, validações e watermark são emitidas em nível INFO |
| `AIRFLOW__CORE__DEFAULT_TIMEZONE=America/Sao_Paulo` | Interface e agendamentos no fuso local (necessário ao domínio financeiro, com cargas após o pregão) |
| Montagem de `./data` em `/data` (PostgreSQL) | Permite carregar os CSVs do AdventureWorks com `\copy` dentro do container |

A imagem oficial já inclui o provider PostgreSQL (7.0.1) e o `pandas`; nenhum pacote adicional foi necessário para o domínio AdventureWorks. O `PostgresHook` é instanciado com `log_sql=False` para que o log das tasks não repita o texto completo de cada comando SQL.

## 20. Execução real no Airflow

A DAG foi executada no ambiente Docker descrito acima em 09/10/2026, reproduzindo o cenário de demonstração: carga inicial (121.317 itens), execução sem alterações (0 itens), execução após alterações de teste na origem (4 itens: 1 alterado, 1 novo e 2 do produto renomeado) e nova execução sem alterações (0 itens). Os `run_id`, durações, trechos de log, capturas de tela da interface, resultados dos 10 indicadores e da validação estão em `docs/evidencias_artigo.md`.

## 21. Domínio 2: empresas brasileiras da B3

O segundo domínio, implementado para a análise adicional do Trabalho B, cobre cinco companhias abertas: Vale (VALE3), Petrobras (PETR4), Vivo (VIVT3), Smart Fit (SMFT3) e Magazine Luiza (MGLU3). Duas fontes reais são usadas:

| Fonte | Conteúdo | Acesso |
|-------|----------|--------|
| Portal de Dados Abertos da CVM | Demonstrações Financeiras Padronizadas (DFP) consolidadas, um arquivo ZIP por ano (`dfp_cia_aberta_AAAA.zip`) com DRE, balanço patrimonial ativo (BPA) e passivo (BPP) | HTTP, sem autenticação |
| Yahoo Finance | Cotações diárias de fechamento ajustadas por proventos e desdobramentos | biblioteca `yfinance` (`auto_adjust=True`) |

As regras de extração reaproveitam o `src/etl.py` do projeto Dashboard Analítico P1 (seleção de 31/12, maior versão, `ORDEM_EXERC = ÚLTIMO`, conferência de código e descrição das contas, conversão de escala para R$ milhões, fórmulas dos indicadores). O domínio fica isolado no banco `b3` (schemas `dw` e `stg`), com conexão própria (`b3_db`), e não altera nada do AdventureWorks. A única dependência extra, `yfinance`, é instalada na imagem derivada `docker/airflow/Dockerfile`, construída uma vez com `docker compose build`.

## 22. Modelo dimensional financeiro

Star Schema com duas tabelas fato de granularidades diferentes, que compartilham as dimensões (`docs/star_schema_b3.puml`, imagem em `docs/prints/b3_00_star_schema.png`):

| Tabela | Granularidade | Chave |
|--------|---------------|-------|
| `dw.dim_empresa` | uma linha por empresa (ticker, nome, setor, código CVM) | `empresa_key`; `ticker` e `cd_cvm` únicos |
| `dw.dim_data` | uma linha por data (pregões e datas de referência 31/12) | `data_key` AAAAMMDD |
| `dw.fact_financeiro_anual` | **uma empresa por exercício anual** (DFP consolidada de 31/12) | PK (`empresa_key`, `exercicio`) |
| `dw.fact_cotacao_diaria` | **uma empresa por data de negociação** | PK (`empresa_key`, `data_key`) |

Demonstrações anuais e cotações diárias nunca são misturadas na mesma fato. Cada medida da fato anual corresponde a uma conta da CVM (3.01 receita, 3.05 resultado antes do resultado financeiro e dos tributos, 3.11 lucro/prejuízo consolidado, 1 ativo total, 2.01 passivo circulante, 2.02 passivo não circulante, 2.03 patrimônio líquido), em R$ milhões, e a linha guarda `versao` (versão da DFP), `fonte_arquivo` e `data_coleta`, o que preserva a rastreabilidade até o arquivo da CVM. O passivo total não é armazenado: é calculado como 2.01 + 2.02 nos indicadores. `fact_cotacao_diaria` guarda apenas o fechamento ajustado e a data de coleta; volume e outros campos não são necessários aos indicadores. A view `dw.vw_indicadores_anuais` entrega os dez indicadores por empresa e exercício para o Power BI, com as mesmas fórmulas de `sql/b3/03_kpis.sql`. `dw.etl_control` guarda o controle incremental das duas DAGs.

## 23. Extração e regras de seleção

**CVM.** Para cada ano desde 2023 até o ano corrente, a DAG consulta os cabeçalhos HTTP do arquivo (`Last-Modified`, `ETag` e tamanho). Arquivos novos ou alterados são baixados para `data/cvm/` (pasta não versionada) e os CSVs consolidados de DRE, BPA e BPP são lidos em blocos de 100 mil linhas, guardando só as linhas dos cinco códigos CVM (pico de memória medido: 199 MB). Para cada empresa, usa-se a demonstração com `DT_REFER = AAAA-12-31`, a maior `VERSAO` e `ORDEM_EXERC = ÚLTIMO`; a descrição de cada conta é conferida contra a esperada, a moeda deve ser real e a escala (unidade, mil ou milhão) é convertida para R$ milhões. Empresa que ainda não entregou a DFP do exercício é apenas registrada no log e ignorada; estrutura inesperada (coluna, conta ou descrição) interrompe a carga. O ZIP é removido após o processamento.

**Yahoo Finance.** `yfinance.download("<ticker>.SA", start, end, auto_adjust=True)` devolve os fechamentos ajustados; a série é validada (sem datas repetidas, sem fim de semana, preços positivos, datas dentro da janela pedida) antes de ir para a staging. Resposta vazia ou sem a coluna `Close` é tratada como resposta inválida da fonte (erro), diferente de "nenhum dado novo" (série devolvida, mas sem pregão posterior ao último carregado).

## 24. Incrementalidade do domínio financeiro

**Cotações (`b3_cotacoes_incremental`).** `dw.etl_control` guarda, por ticker, o último pregão carregado com sucesso. Cada execução consulta da data (último pregão − `dias_reconferencia`, padrão 30) até hoje, grava na `stg.cotacao` e faz `INSERT ... ON CONFLICT (empresa_key, data_key) DO UPDATE ... WHERE fechamento_ajustado IS DISTINCT FROM EXCLUDED.fechamento_ajustado`, de modo que linhas iguais não são tocadas. Antes do UPSERT a staging é comparada com a fato para registrar no log quantas cotações serão inseridas, atualizadas e mantidas. A janela de reconferência captura revisões recentes da série ajustada; como proventos alteram todo o histórico ajustado, o parâmetro `recarga_completa=true` refaz a série desde 2023. Em feriados ou fins de semana não há pregão novo e a execução termina com zero inserções. Erros de conexão e respostas inválidas lançam exceção, a DAG falha e o controle não avança.

**Demonstrações (`b3_financeiro_incremental`).** O controle guarda, por ano de arquivo, a versão publicada (`Last-Modified|ETag|tamanho`) na última carga bem-sucedida. Um arquivo só é baixado quando essa versão muda (ou quando `forcar_reprocessamento=true`); dentro dele, a maior `VERSAO` de cada empresa é usada, o que incorpora retificações. O UPSERT por (empresa, exercício) compara versão e as sete medidas (`IS DISTINCT FROM`) e atualiza somente o que mudou. O arquivo do ano corrente é verificado a cada execução; enquanto não contiver DFPs de 31/12 das cinco empresas, gera zero linhas, e o exercício em andamento nunca é tratado como anual. Não há CDC nem histórico de versões: cada linha reflete a última versão publicada, com `versao` e `data_coleta` registrados.

## 25. DAGs e agendamentos do domínio financeiro

| DAG | Agendamento | Tasks (em ordem) | Parâmetros |
|-----|-------------|------------------|------------|
| `b3_cotacoes_incremental` | `0 19 * * 1-5` (dias úteis às 19h, America/Sao_Paulo) | `prepare_structures` → `extract_cotacoes` → `load_cotacoes` → `validate_load` → `update_control` | `dias_reconferencia` (30), `recarga_completa` (false) |
| `b3_financeiro_incremental` | `0 7 * * 1` (segundas-feiras às 7h) | `prepare_structures` → `check_cvm_updates` → `extract_financeiro` → `load_financeiro` → `validate_load` → `update_control` | `forcar_reprocessamento` (false) |

Ambas usam a TaskFlow API, `catchup=False`, `max_active_runs=1` (uma execução por vez, pois cada DAG esvazia a própria staging no início) e o fuso definido no `start_date` com `pendulum`. As responsabilidades: `prepare_structures` executa os scripts idempotentes `sql/b3/01_create_dw.sql` e `02_create_staging.sql` e esvazia a staging da DAG; a extração grava na staging; a carga faz o UPSERT de `dim_data` e da fato e registra inseridas/atualizadas/inalteradas; a validação executa consultas que devem devolver zero; o controle só é atualizado na última task. As DAGs nascem pausadas (configuração da disciplina); ao despausar, o scheduler cria imediatamente a execução agendada mais recente, que funciona como carga inicial. O código compartilhado (empresas, funções de extração e validação) fica no pacote `dags/b3/`, excluído da descoberta de DAGs por `dags/.airflowignore`.

## 26. Validações e tratamento de falhas

| DAG | Verificações da task `validate_load` (todas devem devolver 0) |
|-----|--------------------------------------------------------------|
| cotações | tickers da staging sem cadastro; cotações da staging ausentes ou diferentes na fato; linhas da fato sem dimensão; cotações não positivas, futuras ou em fim de semana |
| demonstrações | tickers sem cadastro; demonstrações da staging ausentes ou diferentes na fato (versão e valores); linhas sem dimensão; data de referência fora de 31/12 ou exercício futuro; denominadores zerados (receita, ativo ou patrimônio líquido) |

Além disso, as cargas verificam que o número de linhas afetadas pelo UPSERT é igual a inseridas + atualizadas, e as funções de extração validam a resposta das fontes antes de gravar na staging. Qualquer falha interrompe a DAG antes de `update_control`, de modo que a próxima execução repete a janela ou o arquivo pendente; como as cargas são UPSERT, a repetição não gera duplicatas. Os logs registram o horário local de início e fim, as quantidades consultadas, inseridas, atualizadas e inalteradas, os arquivos e versões da CVM e o resultado de cada validação, sem expor credenciais.

## 27. Os dez indicadores financeiros (`sql/b3/03_kpis.sql`)

| Nº | Indicador | Fórmula | Unidade | Regras |
|----|-----------|---------|---------|--------|
| 01 | ROE | lucro líquido / patrimônio líquido × 100 | % | `NULLIF` no denominador |
| 02 | ROA | lucro líquido / ativo total × 100 | % | idem |
| 03 | Margem líquida | lucro líquido / receita líquida × 100 | % | idem |
| 04 | Margem operacional | resultado antes do resultado financeiro e dos tributos / receita líquida × 100 | % | idem |
| 05 | Endividamento geral | (passivo circulante + passivo não circulante) / ativo total × 100 | % | idem |
| 06 | Receita líquida anual | conta 3.01 | R$ milhões | valor absoluto |
| 07 | Lucro líquido anual | conta 3.11 | R$ milhões | valor absoluto |
| 08 | Crescimento anual da receita | (receita do ano / receita do ano anterior − 1) × 100 | % | NULL sem exercício imediatamente anterior ou com base ≤ 0 |
| 09 | Crescimento anual do lucro | (lucro do ano / lucro do ano anterior − 1) × 100 | % | NULL com base ≤ 0 (prejuízo); a variação absoluta em R$ milhões é informada |
| 10 | Variação da cotação ajustada no período | (último fechamento / primeiro fechamento − 1) × 100 | % | por ano-calendário e para um período editável |

Os indicadores 1 a 9 são calculados por empresa e exercício (grão da fato anual) e podem ser agrupados por empresa, setor e ano; o indicador 10 usa a série diária e aceita qualquer período. Datas de demonstração (31/12 do exercício), de pregão e de coleta são colunas distintas.

## 28. Delimitações do domínio financeiro

- Apenas demonstrações anuais (DFP). As ITRs trimestrais não foram incluídas para não ampliar o modelo; o indicador anual nunca é comparado com trimestres.
- Apenas demonstrações consolidadas; nunca se misturam consolidadas e individuais.
- Cinco empresas; o conjunto não representa o Ibovespa.
- Cotações ajustadas mudam retroativamente com proventos; a janela de reconferência cobre revisões recentes e a recarga completa cobre o histórico.
- Coletas feitas durante o pregão capturam o preço corrente do dia, que é revisado na execução seguinte (por isso o agendamento é às 19h).
- Exclusões de linhas na fonte não são detectadas (mesma limitação do AdventureWorks).

## 29. Execução real do domínio financeiro

As DAGs foram executadas no ambiente Docker em 09/10/2026: carga inicial de 15 demonstrações (2023 a 2025, com o arquivo de 2026 verificado e ainda sem DFP anual) e de 4.715 cotações (943 por empresa, de 02/01/2023 a 09/10/2026); execuções sem alterações com zero inserções; retificação simulada com uma linha atualizada; alteração legítima com uma cotação inserida e correções registradas; falhas de validação provocadas que interromperam as DAGs sem avançar o controle; e os dez indicadores executados. Logs, `run_id`, contagens, capturas de tela e resultados estão em `docs/evidencias_b3.md`.
