# Evidências das Execuções Reais — Trabalho A (OLAP e ETL)

Este documento registra evidências produzidas em execuções reais do projeto, para uso no artigo e na apresentação. Nada aqui foi estimado: os valores vêm dos logs do Airflow, de consultas ao PostgreSQL e de capturas de tela da interface.

**Ambiente da coleta (09/10/2026):** Windows 11, Docker Desktop 29.8.1, `docker-compose.yml` deste repositório (Apache Airflow 3.3.1, LocalExecutor, PostgreSQL 16-alpine), AdventureWorks carregado a partir do pacote atual da Microsoft com o `install.sql` do projeto AdventureWorks-for-Postgres. Os horários dos logs estão em UTC; a interface exibe o fuso America/Sao_Paulo (UTC-3).

## 1. Star Schema

- Fonte: `docs/star_schema.dbml`, no formato do dbdiagram.io, recomendado pelo professor. Foi conferida contra o catálogo do PostgreSQL em 04/11/2026, sem divergência (seção 11.5).
- Imagem: `docs/prints/00_star_schema.png`, gerada em 09/10/2026 com PlantUML a partir do mesmo modelo (fato ao centro, quatro dimensões ligadas por chave estrangeira, nota de granularidade). Para o artigo, exporte a figura do dbdiagram.io e salve-a com o mesmo nome.

## 2. DAG no Airflow

| Print | Conteúdo |
|-------|----------|
| `docs/prints/01_lista_dags.png` | Lista de DAGs com `adventureworks_sales_dw` ativa e a última execução com sucesso |
| `docs/prints/02_dag_visao_geral.png` | Visão geral da DAG: grade das execuções e gráfico de duração das 4 execuções da demonstração |
| `docs/prints/03_dag_grafo.png` | Grafo da DAG: `prepare_staging → extract_incremental → load_dimensions → load_fact_sales → validate_load → update_watermark` |
| `docs/prints/04_execucoes.png` | Lista das execuções com estado, tipo (manual), horário e duração |

## 3. Execuções bem-sucedidas

| Print | Conteúdo |
|-------|----------|
| `docs/prints/05_execucao1.png` | Execução 1 (carga inicial) com as seis tasks em sucesso |
| `docs/prints/06_execucao1_log_extract.png` | Log de `extract_incremental` na execução 1: "Watermark inexistente: carga inicial" e "121317 itens extraídos" |
| `docs/prints/10_execucao1_log_watermark.png` | Log de `update_watermark` na execução 1: "Watermark: antes = None \| depois = 2025-09-11 11:15:07.497000" |
| `docs/prints/07_execucao2_log_extract.png` | Log de `extract_incremental` na execução 2: "0 itens extraídos" |
| `docs/prints/08_execucao3_log_extract.png` | Log de `extract_incremental` na execução 3: "4 itens extraídos" |
| `docs/prints/09_execucao3_log_watermark.png` | Log de `update_watermark` na execução 3: watermark avançando para 2026-10-09 17:35:27.956550 |

## 4. Resumo das execuções da demonstração

| Execução | `run_id` | Início (UTC) | Duração | Itens processados | Watermark antes → depois |
|----------|----------|--------------|---------|-------------------|--------------------------|
| 1 — carga inicial | `manual__2026-10-09T17:31:20.730614+00:00` | 17:31:20 | 49,978 s | 121.317 | NULL → 2025-09-11 11:15:07.497 |
| 2 — sem alterações | `manual__2026-10-09T17:35:08.494280+00:00` | 17:35:08 | 15,141 s | 0 | inalterado |
| 3 — após alterações de teste | `manual__2026-10-09T17:35:30.498005+00:00` | 17:35:30 | 6,675 s | 4 | 2025-09-11 11:15:07.497 → 2026-10-09 17:35:27.956550 |
| 4 — sem alterações | `manual__2026-10-09T17:35:47.596280+00:00` | 17:35:47 | 6,320 s | 0 | inalterado |
| 5 — carga inicial após reset | `manual__2026-10-09T17:45:12.036269+00:00` | 17:45:12 | 27 s | 121.317 | NULL → 2025-09-11 11:15:07.497 |

A execução 5 ocorreu depois do "Reset da demonstração" descrito no README (restauração dos registros de teste na origem e recriação dos schemas `dw` e `stg`), com a versão final da DAG, e deixou o DW no estado da carga inicial.

### 4.1 Execução 1 — carga inicial (trechos do log)

```
prepare_staging     Script 01_create_dw.sql executado. / Script 02_create_staging.sql executado.
extract_incremental Watermark inexistente: carga inicial (todos os itens).
                    Rows affected: 121317
                    121317 itens extraídos para stg.sales_incremental.
load_dimensions     dim_date: 1124 | dim_product: 266 | dim_customer: 19119 | dim_territory: 10 linhas inseridas/atualizadas.
load_fact_sales     fact_sales: 121317 linhas inseridas/atualizadas.
validate_load       cinco validações com resultado 0; "Carga validada. fact_sales possui 121317 registros."
update_watermark    Watermark: antes = None | depois = 2025-09-11 11:15:07.497000
```

Estado do DW após a execução 1 (`SELECT ... FROM dw.etl_control` e contagens):

| Item | Valor |
|------|-------|
| `last_successful_modified_at` | 2025-09-11 11:15:07.497 |
| `last_run_at` | 2026-10-09 17:32:09 (UTC) |
| `last_rows_processed` | 121.317 |
| `dw.fact_sales` | 121.317 linhas |
| `dw.dim_date` / `dim_product` / `dim_customer` / `dim_territory` | 1.124 / 266 / 19.119 / 10 linhas |

### 4.2 Execução 2 — sem alterações na origem

```
extract_incremental Watermark atual: 2025-09-11 11:15:07.497000. Extraindo itens modificados depois dele.
                    0 itens extraídos para stg.sales_incremental.
load_dimensions     0 linhas em todas as dimensões
load_fact_sales     fact_sales: 0 linhas inseridas/atualizadas.
validate_load       cinco validações com resultado 0; fact_sales possui 121317 registros.
update_watermark    Watermark: antes = 2025-09-11 11:15:07.497000 | depois = 2025-09-11 11:15:07.497000
```

`dw.etl_control` após a execução: `last_rows_processed = 0`, watermark inalterado, `fact_sales` com 121.317 linhas.

### 4.3 Execução 3 — após alterações de teste na origem

Alterações aplicadas antes da execução (comandos do README, seção "Como testar a incrementalidade"): item 1 com `orderqty` alterado, item novo 121318 inserido no pedido 43659 e produto 897 renomeado para "LL Touring Frame - Blue, 58 (teste)", todos com `modifieddate = NOW()`.

```
extract_incremental Watermark atual: 2025-09-11 11:15:07.497000. Extraindo itens modificados depois dele.
                    4 itens extraídos para stg.sales_incremental.
load_dimensions     dim_date: 0 | dim_product: 2 | dim_customer: 3 | dim_territory: 3 linhas inseridas/atualizadas.
load_fact_sales     fact_sales: 4 linhas inseridas/atualizadas.
validate_load       cinco validações com resultado 0; fact_sales possui 121318 registros.
update_watermark    Watermark: antes = 2025-09-11 11:15:07.497000 | depois = 2026-10-09 17:35:27.956550
```

Conteúdo de `stg.sales_incremental` ao final da execução (exatamente os itens impactados):

| `sales_order_detail_id` | `product_id` | `order_qty` | `source_modified_at` |
|------------------------:|-------------:|------------:|----------------------|
| 1 | 776 | 2 | 2026-10-09 17:35:27.894221 |
| 41781 | 897 | 1 | 2026-10-09 17:35:27.956550 |
| 42912 | 897 | 3 | 2026-10-09 17:35:27.956550 |
| 121318 | 776 | 2 | 2026-10-09 17:35:27.933073 |

Verificações no DW: `dw.dim_product` com `product_id = 897` passou a exibir "LL Touring Frame - Blue, 58 (teste)"; `dw.fact_sales` com `sales_order_detail_id` 1 ficou com `order_qty = 2` e `net_amount = 4049,9880` (sem duplicata) e o item 121318 foi inserido com os mesmos valores; `last_rows_processed = 4`; total de 121.318 linhas na fato.

### 4.4 Execução 4 — sem alterações

```
extract_incremental Watermark atual: 2026-10-09 17:35:27.956550. Extraindo itens modificados depois dele.
                    0 itens extraídos para stg.sales_incremental.
update_watermark    Watermark: antes = 2026-10-09 17:35:27.956550 | depois = 2026-10-09 17:35:27.956550
```

## 5. Resultado dos 10 indicadores (`sql/03_kpis.sql`)

Executados com `docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/03_kpis.sql` após a execução 1, com o DW no estado da carga inicial (121.317 itens; o mesmo estado da execução 5). Os KPIs 07 a 10 desta seção estão na definição original (receita segmentada por mês, categoria, território e produto); os valores continuam corretos e aparecem como contexto nas consultas atuais. A definição atual desses quatro indicadores e os resultados conferidos em 26/10/2026 estão na seção 11.

| KPI | Indicador | Resultado |
|-----|-----------|-----------|
| 01 | Receita líquida total | 109.846.381,39 |
| 02 | Total de pedidos | 31.465 |
| 03 | Quantidade total de itens vendidos | 274.914 |
| 04 | Ticket médio por pedido | 3.491,07 |
| 05 | Desconto total concedido | 527.507,93 |
| 06 | Clientes compradores distintos | 19.119 |

KPI 07 — Receita mensal (ano, mês, receita líquida):

| Ano | Mês | Receita líquida | | Ano | Mês | Receita líquida |
|-----|-----|----------------:|-|-----|-----|----------------:|
| 2022 | 5 (May) | 517.737,44 | | 2024 | 1 (January) | 2.087.872,46 |
| 2022 | 6 (June) | 2.001.278,97 | | 2024 | 2 (February) | 2.343.260,23 |
| 2022 | 7 (July) | 1.668.510,50 | | 2024 | 3 (March) | 3.407.037,41 |
| 2022 | 8 (August) | 1.326.138,11 | | 2024 | 4 (April) | 2.533.057,41 |
| 2022 | 9 (September) | 2.836.409,61 | | 2024 | 5 (May) | 3.258.341,13 |
| 2022 | 10 (October) | 2.269.438,23 | | 2024 | 6 (June) | 5.063.798,38 |
| 2022 | 11 (November) | 1.437.342,53 | | 2024 | 7 (July) | 4.918.580,18 |
| 2022 | 12 (December) | 2.504.196,21 | | 2024 | 8 (August) | 3.325.296,10 |
| 2023 | 1 (January) | 2.076.791,61 | | 2024 | 9 (September) | 4.539.828,99 |
| 2023 | 2 (February) | 1.449.883,20 | | 2024 | 10 (October) | 4.820.725,33 |
| 2023 | 3 (March) | 2.975.748,24 | | 2024 | 11 (November) | 3.291.238,29 |
| 2023 | 4 (April) | 1.634.600,80 | | 2024 | 12 (December) | 4.082.853,58 |
| 2023 | 5 (May) | 3.074.602,81 | | 2025 | 1 (January) | 4.276.427,72 |
| 2023 | 6 (June) | 4.099.354,36 | | 2025 | 2 (February) | 3.565.879,32 |
| 2023 | 7 (July) | 3.417.953,87 | | 2025 | 3 (March) | 4.987.901,53 |
| 2023 | 8 (August) | 2.175.637,22 | | 2025 | 4 (April) | 5.222.758,74 |
| 2023 | 9 (September) | 3.454.151,94 | | 2025 | 5 (May) | 1.908.059,49 |
| 2023 | 10 (October) | 2.544.091,11 | | 2025 | 6 (June) | 47.491,55 |
| 2023 | 11 (November) | 1.872.701,98 | | | | |
| 2023 | 12 (December) | 2.829.404,82 | | | | |

Totais anuais (soma dos valores mensais acima): 2022 (maio a dezembro) 14.561.051,60; 2023: 31.604.921,96; 2024: 43.671.889,49; 2025 (janeiro a junho): 20.008.518,35.

KPI 08 — Receita por categoria de produto:

| Categoria | Receita líquida | Participação |
|-----------|----------------:|-------------:|
| Bikes | 94.651.172,70 | 86,2% |
| Components | 11.802.593,29 | 10,7% |
| Clothing | 2.120.542,52 | 1,9% |
| Accessories | 1.272.072,88 | 1,2% |

KPI 09 — Receita por território:

| Território | País | Grupo | Receita líquida |
|------------|------|-------|----------------:|
| Southwest | US | North America | 24.184.609,60 |
| Canada | CA | North America | 16.355.770,45 |
| Northwest | US | North America | 16.084.942,55 |
| Australia | AU | Pacific | 10.655.335,96 |
| Central | US | North America | 7.909.009,01 |
| Southeast | US | North America | 7.879.655,07 |
| United Kingdom | GB | Europe | 7.670.721,04 |
| France | FR | Europe | 7.251.555,65 |
| Northeast | US | North America | 6.939.374,48 |
| Germany | DE | Europe | 4.915.407,59 |

Por grupo (soma dos territórios): North America 79.353.361,16 (72,2%); Europe 19.837.684,28 (18,1%); Pacific 10.655.335,96 (9,7%).

KPI 10 — Top 5 produtos por receita:

| Produto | Categoria | Receita líquida |
|---------|-----------|----------------:|
| Mountain-200 Black, 38 | Bikes | 4.400.592,80 |
| Mountain-200 Black, 42 | Bikes | 4.009.494,76 |
| Mountain-200 Silver, 38 | Bikes | 3.693.678,03 |
| Mountain-200 Silver, 42 | Bikes | 3.438.478,86 |
| Mountain-200 Silver, 46 | Bikes | 3.434.256,94 |

Os cinco produtos somam 18.976.501,39 (17,3% da receita líquida total).

## 6. Validação (`sql/04_validation.sql`)

Executada após a execução 1 (DW no estado da carga inicial):

| Verificação | Resultado | Esperado |
|-------------|-----------|----------|
| Registros da `fact_sales` | 121.317 | igual ao total de itens do OLTP |
| Registros das dimensões | dim_date 1.124; dim_product 266; dim_customer 19.119; dim_territory 10 | > 0 em todas |
| Fato sem dimensão correspondente | 0 / 0 / 0 / 0 | 0 em todas as colunas |
| Duplicidade de `sales_order_detail_id` | nenhuma linha | nenhuma linha |
| Intervalo de datas carregado | 2022-05-30 a 2025-06-29 (1.124 dias com venda) | igual ao intervalo do OLTP |
| Cálculo financeiro incoerente | 0 | 0 |
| Último watermark salvo | 2025-09-11 11:15:07.497; 121.317 itens processados | — |
| Itens origem x DW | 121.317 x 121.317 | iguais |

Conferência adicional: a soma de `net_amount` (109.846.381,39) reproduz a soma de `subtotal` dos pedidos no OLTP (109.846.381,40), com diferença de um centavo decorrente de arredondamento.

## 7. Registros processados e watermarks (fonte: `dw.etl_control` e logs)

| Execução | Registros processados | Watermark antes | Watermark depois |
|----------|----------------------:|-----------------|------------------|
| 1 (carga inicial) | 121.317 | NULL | 2025-09-11 11:15:07.497 |
| 2 (sem alterações) | 0 | 2025-09-11 11:15:07.497 | 2025-09-11 11:15:07.497 |
| 3 (após teste) | 4 | 2025-09-11 11:15:07.497 | 2026-10-09 17:35:27.956550 |
| 4 (sem alterações) | 0 | 2026-10-09 17:35:27.956550 | 2026-10-09 17:35:27.956550 |

## 8. Repositório GitHub

- Remote configurado no clone local: `https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git`.
- Em 09/10/2026 a página `https://github.com/LuidyOn/unisales-olap-etl-adventureworks` respondeu 404 sem autenticação, ou seja, o repositório ainda não está público. Em 26/10/2026 e em 04/11/2026 a página continuava respondendo 404 sem autenticação. Pendência: tornar o repositório público e conferir o endereço antes de citá-lo no artigo.

## 9. Padrões observados nos indicadores

Observações factuais extraídas dos resultados acima (KPIs 07 a 10), para discussão no artigo:

- **Evolução no tempo (KPI 07):** a receita anual cresce de 31,6 milhões em 2023 para 43,7 milhões em 2024 (alta de 38%), e o primeiro semestre de 2025 (20,0 milhões) já supera o mesmo período de 2024 (18,7 milhões, soma de janeiro a junho). Os maiores meses de cada ano concentram-se no fim do primeiro semestre e no início do segundo (junho e julho) e entre setembro e outubro. Junho de 2025, último mês da base, tem 905 pedidos, todos de pessoas físicas e somente de acessórios e vestuário (ticket médio de 52,48), por isso a receita do mês é residual.
- **Categorias (KPI 08):** a receita é concentrada em bicicletas (86,2%); componentes respondem por 10,7%, e vestuário e acessórios juntos por cerca de 3%.
- **Territórios (KPI 09):** a América do Norte concentra 72,2% da receita, com Southwest, Canada e Northwest como os três maiores mercados; a Europa responde por 18,1% e a Austrália por 9,7%. O menor território, Germany, fatura cerca de um quinto do Southwest.
- **Produtos (KPI 10):** os cinco produtos de maior receita são variações do mesmo modelo de bicicleta (Mountain-200, cores Black e Silver, tamanhos 38, 42 e 46) e somam 17,3% da receita total, o que indica dependência de uma única linha de produto.

## 10. Pendências desta seção

- Tornar o repositório público e conferir o endereço antes de incluí-lo no artigo.
- Exportar a figura do Star Schema no dbdiagram.io.

## 11. Revalidação de 26/10/2026

Nova rodada de execuções reais, feita depois da revisão da infraestrutura e da redefinição dos KPIs 07 a 10 (`docs/indicadores.md`, seção 4).

**Ambiente:**

- Docker Desktop 29.8.1 e `docker-compose.yml` deste repositório.
- Serviços do Airflow com a imagem oficial `apache/airflow:3.3.1`, sem pacotes adicionais.
- PostgreSQL 16.15 (`postgres:16-alpine`), com os dados preservados no volume `postgres-db-volume`.
- Nesta sessão a porta 5432 do computador estava ocupada por outro serviço local. O PostgreSQL foi publicado em `127.0.0.1:5433` pela variável `POSTGRES_PORT`, sem efeito na comunicação interna dos containers.
- `docker compose config` validou o arquivo. O Airflow listou a DAG `adventureworks_sales_dw` sem erros de importação.

**Estado do DW antes das execuções:**

- `dw.fact_sales` e `sales.salesorderdetail` com 121.317 itens cada.
- Watermark em 2025-09-11 11:15:07.497 e última execução em 2026-10-09 17:45:39 (UTC), a execução 5.

### 11.1 Execuções 6 a 8

| Execução | `run_id` | Início (UTC) | Duração | Itens processados | Watermark antes → depois |
|----------|----------|--------------|---------|-------------------|--------------------------|
| 6 — sem alterações | `manual__2026-10-26T18:16:38.375791+00:00` | 18:16:38 | 39,371 s | 0 | 2025-09-11 11:15:07.497 → inalterado |
| 7 — após alterar a data de modificação do item 1 | `manual__2026-10-26T18:18:23.850835+00:00` | 18:18:25 | 19,198 s | 1 | 2025-09-11 11:15:07.497 → 2026-10-26 18:17:53.057646 |
| 8 — sem alterações | `manual__2026-10-26T18:19:27.488944+00:00` | 18:19:27 | 27,379 s | 0 | 2026-10-26 18:17:53.057646 → inalterado |

Nas três execuções, as seis tasks terminaram com sucesso e as cinco validações de `validate_load` retornaram 0.

**Alteração de teste da execução 7.** O comando abaixo altera apenas a data de modificação do item 1. Quantidade (1), preço (2.024,9940) e desconto (0) ficaram iguais, de modo que o teste exercita a incrementalidade sem mudar nenhum valor de negócio:

```sql
UPDATE sales.salesorderdetail SET modifieddate = NOW() WHERE salesorderdetailid = 1;
-- modifieddate = 2026-10-26 18:17:53.057646
```

Trechos do log da execução 7:

```
extract_incremental Watermark atual: 2025-09-11 11:15:07.497000. Extraindo itens modificados depois dele.
                    1 itens extraídos para stg.sales_incremental.
load_dimensions     dim_date: 0 | dim_product: 1 | dim_customer: 1 | dim_territory: 1 linhas inseridas/atualizadas.
load_fact_sales     fact_sales: 1 linhas inseridas/atualizadas.
validate_load       cinco validações com resultado 0; "Carga validada. fact_sales possui 121317 registros."
update_watermark    Watermark: antes = 2025-09-11 11:15:07.497000 | depois = 2026-10-26 18:17:53.057646
```

Depois da execução 7:

- a staging tinha só o item 1 (produto 776, quantidade 1);
- na fato, o item 1 manteve `order_qty = 1` e `net_amount = 2024,9940` e passou a ter `source_modified_at = 2026-10-26 18:17:53.057646`;
- a fato continuou com 121.317 linhas, sem duplicata;
- a receita líquida total continuou 109.846.381,39.

A execução 8 extraiu 0 itens e manteve o watermark.

### 11.2 Validação e chaves

`sql/04_validation.sql` após a execução 8:

- 121.317 registros na fato e o mesmo número de itens na origem;
- dimensões com 1.124, 266, 19.119 e 10 linhas;
- 0 linhas da fato sem dimensão;
- nenhuma duplicidade;
- datas de 2022-05-30 a 2025-06-29;
- 0 linhas com cálculo incoerente;
- watermark 2026-10-26 18:17:53.057646 e última execução 2026-10-26 18:19:54 (UTC), com 0 itens.

Restrições do schema `dw` conferidas no catálogo do PostgreSQL:

- chaves primárias nas cinco tabelas do modelo e em `etl_control`;
- `UNIQUE` nas chaves naturais das dimensões;
- quatro chaves estrangeiras da fato: `fk_fact_sales_date`, `fk_fact_sales_product`, `fk_fact_sales_customer` e `fk_fact_sales_territory`.

### 11.3 Os 10 KPIs na definição atual (`sql/03_kpis.sql`)

| KPI | Indicador | Resultado |
|-----|-----------|-----------|
| 01 | Receita líquida total | 109.846.381,39 |
| 02 | Total de pedidos | 31.465 |
| 03 | Itens vendidos | 274.914 |
| 04 | Ticket médio por pedido | 3.491,07 |
| 05 | Desconto total concedido | 527.507,93 |
| 06 | Clientes compradores distintos | 19.119 |
| 07 | Crescimento anual da receita | 2024 × 2023: +38,18% (2022: 8 meses com venda; 2025: 6 meses; sem comparação válida) |
| 08 | Participação da categoria na receita | Bikes 86,17%; Components 10,74%; Clothing 1,93%; Accessories 1,16% |
| 09 | Participação do território na receita | Southwest 22,02%; Canada 14,89%; Northwest 14,64%; Australia 9,70%; Central 7,20%; Southeast 7,17%; United Kingdom 6,98%; France 6,60%; Northeast 6,32%; Germany 4,47% |
| 10 | Participação dos 5 maiores produtos | 17,28% (Mountain-200 Black 38 e 42; Silver 38, 42 e 46) |

Receita por ano usada no KPI 07, calculada diretamente sobre a fato:

| Ano | Meses com venda | Receita líquida |
|-----|-----------------|-----------------|
| 2022 | 8 | 14.561.051,59 |
| 2023 | 12 | 31.604.921,94 |
| 2024 | 12 | 43.671.889,49 |
| 2025 | 6 | 20.008.518,36 |

Os totais anuais da seção 5 diferem destes em um ou dois centavos porque foram somados a partir dos valores mensais já arredondados.

### 11.4 Dashboard Power BI

- **Conferência.** As 16 medidas do modelo semântico foram conferidas contra o SQL no motor do Power BI Desktop 2.157: 66 comparações sem divergência (`docs/indicadores.md`, seção 5).
- **Capturas.** As quatro páginas foram exibidas no Desktop com os dados do DW e capturadas em `docs/prints/dashboard_1_visao_executiva.png`, `dashboard_2_evolucao_vendas.png`, `dashboard_3_produtos_categorias.png` e `dashboard_4_territorios_clientes.png`. Em 05/11/2026 as capturas foram refeitas com o layout novo, com identidade Salesiano (seção 11.6).
- **Como foi feito.** As capturas vêm de uma cópia de validação do projeto em que as consultas ao PostgreSQL foram trocadas pelos mesmos dados do DW incorporados ao arquivo, porque o Desktop só se conecta ao PostgreSQL depois que usuário e senha são digitados na interface. Relatório, medidas e dados são os mesmos do projeto. Procedimento completo em `powerbi/README.md`, seção 6.

### 11.5 Conferência de 04/11/2026

Somente leitura: nesta data não houve carga nova nem alteração na origem.

- **Ambiente.** Os containers voltaram a subir com o Docker Desktop. O PostgreSQL ficou em `127.0.0.1:5433`, que passou a ser a porta padrão do projeto, porque a 5432 do computador é usada por outro PostgreSQL. A conexão a partir do Windows com o usuário do `.env` funcionou, e o servidor informa SSL desligado.
- **DW.** `sql/04_validation.sql` repetiu os resultados da seção 11.2:
  - 121.317 itens na fato e na origem;
  - 0 linhas órfãs, nenhuma duplicidade e 0 cálculos incoerentes;
  - watermark em 2026-10-26 18:17:53.057646 e última execução em 2026-10-26 18:19:54 (UTC).
- **KPIs.** `sql/03_kpis.sql` repetiu exatamente os valores da seção 11.3.
- **Airflow.** Sem erros de importação; a DAG `adventureworks_sales_dw` com as seis tasks; nenhuma execução de DAG depois de 26/10/2026.
- **Diagrama.** `docs/star_schema.dbml` foi lido pelo parser de DBML e comparado ao catálogo do PostgreSQL. Tabelas, colunas, tipos, obrigatoriedade, chaves primárias, chaves únicas e as quatro chaves estrangeiras coincidiram, sem divergência.

### 11.6 Conferência de 05/11/2026

Somente leitura: só o PostgreSQL do projeto foi ligado (em `127.0.0.1:5433`), sem o Airflow e sem carga nova. Depois, o PostgreSQL foi parado de novo.

- **KPIs.** `sql/03_kpis.sql` repetiu exatamente os valores da seção 11.3.
- **Validação.** `sql/04_validation.sql` repetiu a seção 11.2:
  - 121.317 itens na fato e na origem;
  - 0 linhas órfãs, nenhuma duplicidade e 0 cálculos incoerentes;
  - watermark em 2026-10-26 18:17:53.057646.
- **Insights.** Consultas auxiliares conferiram os números usados no artigo e na coluna "O que os dados mostram" do dashboard:
  - pedidos e ticket médio por ano;
  - crescimento de 2024 por grupo de territórios;
  - lojas e pessoas físicas;
  - descontos;
  - pedidos de junho de 2025: 905 pedidos, só de pessoas físicas e só de acessórios e vestuário.
- **Dashboard.** O `.pbix` com o layout novo foi aberto com o PostgreSQL desligado. Os 10 KPIs consultados no motor do Power BI saíram iguais ao SQL. As quatro capturas `docs/prints/dashboard_*.png` foram refeitas (detalhes em `powerbi/README.md`, seção 6).

## 12. Material para o artigo de OLAP e ETL

O artigo é a entrega do Trabalho A: `docs/artigo_olap_etl_adventureworks.docx`, montado sobre o template oficial do Salesiano (`templateArtigodocx.docx`). Tem 9 páginas na contagem do Word e o link do repositório ao final. A tabela indica de onde veio o conteúdo de cada parte:

| Parte do artigo | O que dizer | Onde está |
|-----------------|-------------|-----------|
| Introdução | Bancos transacionais (OLTP) são feitos para registrar operações, não para análise. Objetivo: construir um DW de vendas em Star Schema, com carga incremental orquestrada pelo Airflow, e 10 indicadores em SQL | `docs/documentacao_tecnica.md`, seções 1 a 3 |
| Dados de origem | AdventureWorks OLTP com os dados originais da Microsoft, carregado em PostgreSQL; 9 tabelas de vendas; 31.465 pedidos e 121.317 itens, de 30/05/2022 a 29/06/2025 | `docs/documentacao_tecnica.md`, seção 1; `sql/00_validate_source.sql` |
| Modelo dimensional | Star Schema com `fact_sales` e quatro dimensões; granularidade de um item de pedido por linha; medidas calculadas na carga | figura do dbdiagram.io gerada de `docs/star_schema.dbml`; `docs/documentacao_tecnica.md`, seções 4 a 7; `docs/dicionario_dados.md` |
| ETL incremental | `modifieddate` das 9 tabelas reunido por `GREATEST`, comparado ao watermark; staging transitória; UPSERT; validação antes de avançar o watermark | `docs/documentacao_tecnica.md`, seções 8 a 15 |
| Orquestração | DAG com seis tasks lineares e o papel de cada uma | `docs/documentacao_tecnica.md`, seções 12 a 14; `docs/prints/03_dag_grafo.png` |
| Resultados da ETL | execuções 1 a 8: 121.317 itens na carga inicial, 0 sem alterações, 4 e 1 itens após alterações, sem duplicatas | seções 4 e 11 deste documento; prints 05 a 10 |
| Indicadores | os 10 KPIs, com fórmula e resultado; padrões observados | `docs/indicadores.md`; seções 9 e 11.3 deste documento |
| Considerações finais | o que foi demonstrado e as limitações | itens abaixo |
| Link | `https://github.com/LuidyOn/unisales-olap-etl-adventureworks` | o repositório precisa estar público |

**O que os resultados permitem afirmar:**

- **Carga inicial completa.** Ela levou à fato os 121.317 itens da origem, sem linhas órfãs nem duplicatas.
- **Incrementalidade.** As execuções sem alteração na origem processaram 0 itens. As execuções após alterações processaram apenas os itens afetados (4 e 1), atualizando linhas existentes em vez de duplicá-las.
- **Watermark seguro.** O watermark só avança depois da validação da carga, então uma falha não perde registros.
- **Indicadores.** Os 10 KPIs mostram crescimento de 38,18% da receita em 2024, concentração em bicicletas (86,17% da receita) e na linha Mountain-200 (17,28% em cinco produtos), e 72,24% da receita na América do Norte.

**Limitações para declarar:**

- exclusões na origem não são detectadas;
- as dimensões não guardam histórico de versões;
- a base é fictícia, com 2022 e 2025 incompletos;
- OLTP e DW ficam no mesmo banco, por simplicidade.

**Figuras disponíveis.** Star Schema (exportar do dbdiagram.io), grafo da DAG (`03_dag_grafo.png`) e logs das execuções 1 a 3 (`06` a `10`). Para caber em cerca de dez páginas, duas ou três figuras bastam.

**Fontes técnicas efetivamente usadas no projeto:**

- repositório `microsoft/sql-server-samples` (dados do AdventureWorks);
- projeto `lorint/AdventureWorks-for-Postgres` (estrutura no PostgreSQL);
- documentação do Apache Airflow 3.3.1;
- documentação do PostgreSQL 16 (`INSERT ... ON CONFLICT`);
- dbdiagram.io.

As referências do artigo seguem o Guia de Elaboração e Normalização do Centro Universitário Salesiano (6. ed., 2024) e o sistema autor-data.

- **Livros e artigo.** Inmon (2005), Kimball e Ross (2013), Kimball e Caserta (2004) e Chaudhuri e Dayal (1997).
- **Documentação técnica.** Airflow, PostgreSQL e Microsoft Learn, com endereço e data de acesso.
- **Projeto AdventureWorks for Postgres.** Entra pelo título, porque o repositório não mostra o nome completo do autor.

No artigo:

- **Figura 1.** É a imagem do Star Schema desenhada com PlantUML a partir do mesmo modelo do DBML. Fica até ser substituída pela exportação do dbdiagram.io.
- **Figuras 2 e 3.** São recortes das capturas reais `03_dag_grafo.png` e `08_execucao3_log_extract.png`.
