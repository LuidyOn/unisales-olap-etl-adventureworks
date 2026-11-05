# Documentação Técnica — Data Warehouse de Vendas AdventureWorks (OLAP e ETL)

**Disciplina:** OLAP e ETL — Centro Universitário Salesiano
**Autor:** Luiz Gabriel de Oliveira Ferreira — Matrícula 6924106557
**Repositório:** `unisales-olap-etl-adventureworks`

Este documento reúne as decisões técnicas do projeto e serve de base para o artigo do Trabalho A e para a apresentação. Os artefatos citados estão em `sql/`, `dags/` e `docs/`.

## 1. Contexto: o AdventureWorks OLTP

AdventureWorks é a base de exemplo da Microsoft que simula uma fabricante de bicicletas e acessórios. É um banco **OLTP** (*On-Line Transaction Processing*): normalizado, com dezenas de tabelas distribuídas em schemas (`sales`, `production`, `person`, `humanresources`, `purchasing`) e otimizado para registrar transações (pedidos, produtos, clientes), não para consultas analíticas agregadas.

Neste projeto os **dados são os originais da Microsoft**: os CSVs do pacote `AdventureWorks-oltp-install-script.zip`, publicado no repositório `sql-server-samples`. A estrutura das tabelas vem do `install.sql` do projeto AdventureWorks-for-Postgres, que adapta o banco ao PostgreSQL. Nessa versão, schemas, tabelas e colunas ficam em letras minúsculas (`sales.salesorderheader`, `modifieddate`).

O script `scripts/prepare_adventureworks.py` baixa os dois arquivos e extrai os CSVs. Em seguida, ajusta apenas o formato de alguns deles para o `COPY` do PostgreSQL, sem alterar os dados: troca separadores e terminadores de registro, duplica aspas, remove a marca BOM e caracteres nulos e prefixa valores binários em hexadecimal. É o mesmo ajuste feito pelo `update_csvs.rb` do projeto original, reescrito em Python para não exigir Ruby. A origem é, portanto, o AdventureWorks OLTP da Microsoft carregado em PostgreSQL, e não uma cópia do arquivo de banco do SQL Server. Uma característica essencial para o ETL: **todas as tabelas possuem a coluna `modifieddate`**, que registra a última alteração de cada linha.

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

O diagrama está em `docs/star_schema.dbml`, no formato do dbdiagram.io recomendado pelo professor. Para gerar a figura, abra https://dbdiagram.io, cole o arquivo no editor e exporte em PNG. A figura `docs/prints/00_star_schema.png` mostra o mesmo modelo. Estrutura:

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
| Sem SCD tipo 2 nem ferramentas extras no ETL | Fora do escopo do trabalho; mantém o projeto mínimo e didático. O dashboard é entregue no Trabalho B, sobre este mesmo DW (seção 21). |

## 17. Relação dos 10 indicadores (`sql/03_kpis.sql`)

| Nº | Indicador | Cálculo | Tabelas |
|----|-----------|---------|---------|
| 01 | Receita líquida total | `SUM(net_amount)` | `fact_sales` |
| 02 | Total de pedidos | `COUNT(DISTINCT sales_order_id)` | `fact_sales` |
| 03 | Quantidade total de itens vendidos | `SUM(order_qty)` | `fact_sales` |
| 04 | Ticket médio por pedido | `SUM(net_amount) / COUNT(DISTINCT sales_order_id)` | `fact_sales` |
| 05 | Desconto total concedido | `SUM(discount_amount)` | `fact_sales` |
| 06 | Clientes compradores distintos | `COUNT(DISTINCT customer_key)` | `fact_sales` |
| 07 | Crescimento anual da receita | (receita do ano / receita do ano anterior − 1) × 100, somente entre dois anos com vendas nos 12 meses | `fact_sales` + `dim_date` |
| 08 | Participação da categoria na receita | receita da categoria / receita total × 100 | `fact_sales` + `dim_product` |
| 09 | Participação do território na receita | receita do território / receita total × 100 | `fact_sales` + `dim_territory` |
| 10 | Participação dos 5 maiores produtos na receita | receita dos 5 produtos de maior receita / receita total × 100 | `fact_sales` + `dim_product` |

Todos são consultas SQL simples sobre o Star Schema, sem stored procedures. Na primeira versão, os KPIs 07 a 10 eram a receita líquida agrupada por mês, categoria, território e produto, isto é, a mesma medida do KPI 01 segmentada. Eles foram redefinidos para que cada um meça uma dimensão própria do negócio (crescimento, composição, distribuição geográfica e concentração). As consultas continuam mostrando a receita absoluta de cada grupo como coluna de contexto. A matriz completa (objetivo, tabelas, SQL, DAX, unidade, resultado e visual do dashboard) está em `docs/indicadores.md`.

## 18. Como os indicadores permitem observar padrões

Os KPIs 01 a 06 dão o tamanho do negócio; os KPIs 07 a 10 revelam padrões:

- **Evolução das vendas ao longo do tempo (KPI 07 e série mensal):** a receita cresceu 38,18% de 2023 para 2024, com muito mais pedidos (3.830 para 14.244) e ticket médio menor (8.251,94 para 3.065,98). Junho e julho foram os meses mais fortes nos dois anos completos, seguidos de setembro (2023) e outubro (2024).
- **Categorias com maior receita (KPI 08):** bicicletas respondem por 86,17% da receita; componentes por 10,74%; vestuário e acessórios por cerca de 3%.
- **Diferenças entre territórios (KPI 09):** Southwest lidera com 22,02%; a América do Norte concentra 72,24% da receita, mas em 2024 a Europa (+172,10%) e o Pacífico (+100,87%) cresceram muito mais que ela (+13,92%).
- **Produtos com maior participação nas vendas (KPI 10):** os cinco produtos de maior receita, todos da linha Mountain-200, somam 17,28% da receita.

A análise completa, com decisões possíveis e limitações, está em `docs/storytelling.md`; os valores das execuções reais estão em `docs/evidencias_artigo.md`.

## 19. Infraestrutura de execução (Docker Compose)

O ambiente reaproveita o `docker-compose.yml` da disciplina (repositório do professor, pasta `aula.etl.2`):

- Apache Airflow 3.3.1 com `LocalExecutor`, em serviços separados (`airflow-init`, `airflow-apiserver`, `airflow-scheduler`, `airflow-dag-processor`, `airflow-triggerer`);
- PostgreSQL 16 (`postgres:16-alpine`);
- limites de memória por serviço, para execução em computador pessoal.

Os serviços do Airflow usam a imagem oficial `apache/airflow:3.3.1`, a mesma da disciplina. Ela já inclui o provider PostgreSQL (7.0.1) e o `pandas`, e o projeto não precisa de nenhum pacote adicional. Adaptações feitas para o projeto:

| Adaptação | Motivo |
|-----------|--------|
| Montagem de `./sql` em `/opt/airflow/sql` (Airflow) e `/sql` (PostgreSQL) | A task `prepare_staging` lê os scripts 01 e 02 pela pasta irmã de `dags/`; o `psql` do container executa os scripts de validação e KPIs |
| `docker/postgres-init/01_create_databases.sql` | Cria o banco `Adventureworks` (OLTP + DW) na primeira inicialização; o banco `airflow` guarda os metadados |
| Variável `AIRFLOW_CONN_ADVENTUREWORKS_DB` montada a partir de `POSTGRES_USER`/`POSTGRES_PASSWORD` | Conexão `adventureworks_db` sem senha no código nem cadastro manual |
| `AIRFLOW__LOGGING__LOGGING_LEVEL=INFO` (padrão da disciplina: WARNING) | As mensagens de quantidade extraída, linhas afetadas, validações e watermark são emitidas em nível INFO |
| `AIRFLOW__CORE__DEFAULT_TIMEZONE=America/Sao_Paulo` | Horários da interface no fuso local; os logs das tasks continuam em UTC |
| PostgreSQL publicado em `127.0.0.1:5433` e Airflow em `127.0.0.1:8080` | Acesso apenas pelo próprio computador. A porta 5433 evita conflito com um PostgreSQL local na porta padrão 5432 e pode ser trocada por `POSTGRES_PORT` no `.env` |
| Montagem de `./data` em `/data` (PostgreSQL) | Permite carregar os CSVs do AdventureWorks com `\copy` dentro do container |

O `PostgresHook` é instanciado com `log_sql=False` para que o log das tasks não repita o texto completo de cada comando SQL.

## 20. Execução real no Airflow

A DAG foi executada no ambiente Docker descrito acima em 09/10/2026, reproduzindo o cenário de demonstração: carga inicial (121.317 itens), execução sem alterações (0 itens), execução após alterações de teste na origem (4 itens: 1 alterado, 1 novo e 2 do produto renomeado) e nova execução sem alterações (0 itens). Os `run_id`, durações, trechos de log, capturas de tela da interface, resultados dos 10 indicadores e da validação estão em `docs/evidencias_artigo.md`.

Em 26/10/2026, com a imagem oficial do Airflow, a DAG foi executada mais três vezes sobre o mesmo DW:

- execução 6, sem alterações: 0 itens;
- execução 7, depois de atualizar apenas a data de modificação de um item na origem: 1 item reprocessado, a fato continuou com 121.317 linhas e os KPIs não mudaram;
- execução 8, sem alterações: 0 itens.

O watermark avançou somente na execução 7. Detalhes na seção 11 de `docs/evidencias_artigo.md`.

## 21. Consumo do Data Warehouse pelo Power BI

O dashboard do Trabalho B lê este mesmo DW:

- **Tabelas.** Ele importa `dw.dim_date`, `dw.dim_product`, `dw.dim_customer`, `dw.dim_territory`, `dw.fact_sales` e `dw.etl_control` do banco `Adventureworks`. Servidor e banco são parâmetros do modelo, e nenhuma credencial fica no projeto.
- **Modelo.** O modelo semântico repete o Star Schema (quatro relacionamentos 1:N, filtro em direção única da dimensão para a fato) e acrescenta duas colunas calculadas de exibição em `dim_date`: `AnoMes` e `NomeMes`.
- **Medidas.** As dez medidas DAX dos KPIs reproduzem as consultas de `sql/03_kpis.sql`. A conferência das medidas no motor do Power BI Desktop não encontrou divergência em relação ao SQL (`docs/indicadores.md`, seção 5).
- **Atualização.** O Power BI usa o modo Importação: uma carga nova feita pelo Airflow aparece no dashboard depois de uma atualização no Desktop.

O professor autorizou o uso deste mesmo DW e dos mesmos 10 KPIs no Trabalho B (`docs/conformidade_academica.md`). O dashboard é entregue como arquivo `.pbix` com os dados já importados, que abre sem conexão com o banco. Detalhes do modelo, das páginas e das validações estão em `powerbi/README.md`.

## 22. Como reproduzir os testes de incrementalidade

Os testes abaixo foram executados em 09/10/2026 (execuções 1 a 4) e estão registrados em `docs/evidencias_artigo.md`. Para repeti-los, abra o `psql` do container (`docker compose exec postgres psql -U airflow -d Adventureworks`) e dispare a DAG entre um passo e outro (`docker compose exec airflow-scheduler airflow dags trigger adventureworks_sales_dw`).

1. **Carga inicial.** Com `dw.etl_control.last_successful_modified_at` vazio, a DAG carrega todos os itens (121.317 no pacote atual) e grava como watermark o maior `source_modified_at` processado.
2. **Sem alterações.** A execução seguinte registra `0 itens extraídos` no log de `extract_incremental` e mantém o watermark.
3. **Com alterações.** Depois dos comandos abaixo, a DAG processa somente os itens impactados: 1 item alterado, 1 item novo e os 2 itens do produto renomeado, ou seja, **4 itens**. A fato passa a ter 121.318 linhas.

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

4. **De novo sem alterações.** A execução seguinte volta a processar 0 itens.

Consultas para conferir cada passo: `SELECT * FROM dw.etl_control;`, `SELECT COUNT(*) FROM dw.fact_sales;` e `SELECT * FROM stg.sales_incremental;`.

**Teste sem efeito nos números.** Atualizar só a data de modificação de um item (`UPDATE sales.salesorderdetail SET modifieddate = NOW() WHERE salesorderdetailid = 1;`) faz a execução seguinte processar 1 item sem mudar quantidades, valores ou KPIs. Esse teste foi feito em 26/10/2026 (execução 7) e já avançou o watermark. Não é preciso repeti-lo.

**Reset da demonstração.** Para voltar ao estado do pacote original do AdventureWorks e refazer a carga inicial do zero:

```sql
DELETE FROM sales.salesorderdetail WHERE salesorderdetailid > 121317;
UPDATE sales.salesorderdetail SET orderqty = 1, modifieddate = '2022-05-30 00:00:00' WHERE salesorderdetailid = 1;
UPDATE production.product SET name = 'LL Touring Frame - Blue, 58', modifieddate = '2025-02-07 10:01:36.827' WHERE productid = 897;
DROP SCHEMA dw CASCADE;
DROP SCHEMA stg CASCADE;
```

A próxima execução da DAG recria o DW e faz a carga inicial. Como o watermark não detecta exclusões na origem, o reset recria o DW em vez de apenas voltar o watermark.

**Sem Docker.** A DAG também roda em uma instalação local do Airflow 3.3.1 (Linux, macOS ou WSL2):

- instale `requirements.txt` com o arquivo de constraints oficial do Airflow;
- aponte `AIRFLOW__CORE__DAGS_FOLDER` para a pasta `dags/`, deixando `sql/` ao lado dela;
- defina `AIRFLOW_CONN_ADVENTUREWORKS_DB` com a URI do PostgreSQL.
