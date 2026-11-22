# Arquitetura e operação do AdventureWorks

## Origem, schemas e conexão

`scripts/prepare_adventureworks.py` prepara o pacote público AdventureWorks OLTP da Microsoft. O `install.sql` do AdventureWorks for Postgres cria a origem somente na instalação inicial de banco vazio. A DAG usa `PostgresHook(postgres_conn_id="adventureworks_db")` e `INSERT … SELECT` de nove tabelas: `sales.salesorderdetail`, `sales.salesorderheader`, `production.product`, `production.productsubcategory`, `production.productcategory`, `sales.customer`, `person.person`, `sales.store` e `sales.salesterritory`. Nenhum CSV é lido pela DAG.

Um serviço PostgreSQL 16 atende a `airflow` (padrão de `POSTGRES_DB`, metadados) e `Adventureworks` (origem e schemas `stg`/`dw`). `dag_run`, `task_instance` e `connection` pertencem ao metadatabase; `dw.etl_control` controla a carga de negócio e não substitui os metadados do Airflow.

`scripts/configure_airflow_connection.py`, chamado por `airflow-init` após a migração, cria/atualiza uma conexão `adventureworks_db`, tipo `postgres`, host `postgres`, porta 5432 e banco `Adventureworks`. Credenciais vêm do ambiente; a senha é criptografada com Fernet. Não há `AIRFLOW_CONN_ADVENTUREWORKS_DB` no Compose. Em 22/11/2026, o cadastro foi conferido em `Admin → Connections` e capturado em `prints/airflow_conexao.jpg`. O botão de teste de conexão da UI estava desabilitado; a conectividade foi comprovada pelas tasks reais, sem mudar essa configuração.

As publicações são `127.0.0.1:5433` para PostgreSQL e `127.0.0.1:8080` para Airflow. `postgres:5432` é o endereço interno; `localhost:5433` atende DBeaver/Power BI no computador. Não altere a porta 5432 de outro projeto.

## Variáveis de `.env.example`

| Variável | Função e padrão |
|---|---|
| `POSTGRES_USER` | Usuário PostgreSQL usado nas conexões; exemplo `airflow` |
| `POSTGRES_PASSWORD` | Senha local; valor aleatório hexadecimal evita caracteres reservados na URL SQLAlchemy |
| `POSTGRES_DB` | Banco de metadados, exemplo `airflow`, distinto de `Adventureworks` |
| `POSTGRES_PORT` | Porta publicada, 5433 |
| `AIRFLOW_UID` | UID do processo no container, 50000; não é usuário PostgreSQL |
| `AIRFLOW_PORT` | Porta publicada da interface, 8080 |
| `AIRFLOW_LOAD_EXAMPLES` | `false`, sem DAGs de exemplo |
| `AIRFLOW_LOGGING_LEVEL` | `INFO`, inclui contagens e watermark nos logs |
| `AIRFLOW_PARALLELISM` | 4 tasks simultâneas no executor global |
| `AIRFLOW_MAX_ACTIVE_TASKS_PER_DAG` | Padrão global de 2; esta DAG define 1 |
| `AIRFLOW_TIMEZONE` | Fuso padrão `America/Sao_Paulo`; a DAG também o declara |
| `AIRFLOW_FERNET_KEY` | Criptografa as senhas; preserve-a para ler conexões existentes |
| `AIRFLOW_API_SECRET_KEY` | Segredo da API/sessão |
| `AIRFLOW_JWT_SECRET` | Assinatura de tokens de execução |
| `_AIRFLOW_WWW_USER_USERNAME` | Administrador inicial, exemplo `admin` |
| `_AIRFLOW_WWW_USER_PASSWORD` | Senha do administrador, distinta da senha PostgreSQL |
| `_PIP_ADDITIONAL_REQUIREMENTS` | Vazio; a imagem inclui Airflow 3.3.1 e provider PostgreSQL 7.0.1 |

Os dois elementos adicionais não anotados do professor não foram identificados; nenhuma variável foi inventada. `.env`, caches, dados, logs e travas de documentos são ignorados. Os exemplos não contêm credenciais reais.

## Seis tarefas e agendamento

| Task | Responsabilidade |
|---|---|
| `prepare_staging` | Scripts 01/02: criação idempotente e `TRUNCATE` da staging |
| `extract_incremental` | Lê a marca e extrai do banco os itens posteriores a ela |
| `load_dimensions` | UPSERT das quatro dimensões |
| `load_fact_sales` | Resolve chaves, calcula valores e faz UPSERT por item de pedido |
| `validate_load` | Cinco consultas; resultado não zero provoca falha |
| `update_watermark` | Após validação, grava máximo processado, horário e quantidade |

As dependências usam `>>` e `all_success`. Uma DAG basta; uma inicialização separada `@once` não é necessária para scripts idempotentes. FTP e dez minutos foram exemplos, sem obrigação de implementar.

Cron `0 6 * * *`, diário às 06h de São Paulo, suficiente para a base acadêmica estável. `catchup=False` evita recuperar todo o período desde `start_date`. `max_active_runs=1` impede sobreposição na staging compartilhada; `max_active_tasks=1` torna a DAG serial. `LocalExecutor` e paralelismo global 4 não liberam duas execuções desta DAG. Não houve teste de estresse concorrente. Não limpe tasks antigas durante outro run.

No Marco 10, a ativação gerou um run `scheduled` para o horário elegível mais recente, com 121.317 itens; o manual seguinte processou zero. Os dois foram executados em 21/11/2026 no fuso local. Em 22/11, o run manual `marco11_validacao_20261122` concluiu as seis tasks entre 00:34:27 e 00:34:53, novamente com zero itens. O metadatabase contém três runs e 18 instâncias de tasks com sucesso. A UI confirmou DAG ativa e próximo horário às 06h de 22/11 (`prints/airflow_agendamento.jpg`). Isso comprova um disparo automático após ativação e duas reexecuções manuais, sem observar ainda disparos regulares em vários dias. O ambiente precisa permanecer ligado para os próximos horários.

## Incrementalidade e integridade

Grão: **um item de pedido por linha**, PK `dw.fact_sales.sales_order_detail_id`. Há quatro FKs para dimensões. Produto, cliente e território têm chaves substitutas e naturais únicas; `dim_date.date_key` deriva de AAAAMMDD.

`source_modified_at` é o `GREATEST` dos nove `modifieddate`. Alterações em produto/classificação/cliente/território posteriores à marca também selecionam os itens associados. A comparação é estrita `>`; na primeira carga usa 1900 se a marca for nula. A data do pedido não é o watermark.

UPSERT atualiza sem duplicatas e preserva chaves substitutas. Dimensões são tipo 1. Bruto = quantidade × preço; desconto arredondado a quatro casas; líquido = bruto − desconto. As fórmulas não mudaram.

As cinco validações cobrem itens da staging ausentes na fato; pedido, data, identificadores naturais das dimensões e valores divergentes; FKs sem dimensão; PK duplicada; e coerência de bruto/desconto/líquido. No Marco 11, a segunda consulta passou a resolver as quatro dimensões para comparar a fato com a staging. A quinta passou a conferir também `ROUND(order_qty * unit_price * unit_price_discount, 4)`. Seis inconsistências em cópias temporárias passaram de zero detectadas antes para seis depois da correção. `sql/04_validation.sql` também confere a fórmula do desconto. Não há reconciliação de todas as colunas descritivas com toda a origem. A staging contém o último lote e pode estar vazia depois de um run sem mudanças.

O watermark só avança após validação. As tasks têm transações separadas: dimensões/fatos podem permanecer gravados após uma falha. Reexecute a DAG inteira com a marca anterior. Não há retries automáticos configurados; repetir isoladamente a extração sobre staging preenchida pode acumular linhas.

Limites: exclusões físicas, mudanças sem atualizar `modifieddate`, datas retroativas/iguais à marca global e transações tardias com datas ultrapassadas. Inserção/alteração/renomeação foram novamente testadas em 22/11/2026 em **cópias temporárias de sessão**, com o SQL real redirecionado para `pg_temp` e rollback final: carga inicial 121.317, sem alterações zero, lote alterado quatro e nova extração zero. A repetição do UPSERT preservou contagem/receita e a chave do produto. Nenhuma tabela original foi alterada por esses testes. Isso testa a lógica SQL; não simula falha injetada no scheduler. A coleta compacta vigente é `validacao.json`; scripts e resultados completos foram movidos para Auxiliares, fora do Git.

## DBeaver e defesa de aproximadamente cinco minutos

1. Conecte em PostgreSQL, `localhost:5433`, banco `Adventureworks`, credenciais de `.env`.
2. Mostre origem, `stg.sales_incremental`, `dw.fact_sales` e quatro dimensões. Staging vazia após zero itens é esperada.
3. Abra `sql/04_validation.sql` na conexão e execute as oito consultas: fato 121.317, dimensões 1.124/266/19.119/10 e zero órfãos/duplicatas/incoerências.
4. Abra `sql/03_kpis.sql`: dez consultas independentes na ordem dos KPIs, identificadas pelos aliases. Execute a seleção para uma consulta ou o script para todas.
5. No Airflow, mostre conexão, grafo, run agendado e logs de extração/validação/watermark. No código, navegue do decorator às seis funções e ao SQL. Não use pgAdmin na defesa.

Resultados SQL vieram do driver PostgreSQL no container. **Não houve teste de interface nem captura no DBeaver.** O aplicativo não foi localizado nas instalações consultadas; isso não exclui uma cópia portátil. Faça essa conferência no computador da defesa sem alterar a origem. Não houve ensaio oral nem avaliação da compreensão do aluno nesta sessão; a navegação acima é apenas operacional, não uma defesa preparada.
