# AdventureWorks — Data Warehouse e dashboard

Luiz Gabriel de Oliveira Ferreira · RA 6924106557 · Centro Universitário Salesiano.

AdventureWorks OLTP no PostgreSQL → staging `stg` → Star Schema em `dw` → dez KPIs SQL e Power BI. O banco `Adventureworks` contém origem e dados analíticos; o banco `airflow` contém os metadados de execução. A ETL recorrente lê nove tabelas do banco, sem ler CSVs.

## Arquivos

| Caminho | Finalidade |
|---|---|
| `dags/adventureworks_sales_dw.py` | DAG incremental, carga e validações |
| `sql/00_validate_source.sql` | Conferência das nove tabelas de origem |
| `sql/01_create_dw.sql`, `sql/02_create_staging.sql` | Criação idempotente do DW, controle e staging |
| `sql/03_kpis.sql`, `sql/04_validation.sql` | Dez indicadores e conferência de integridade |
| `scripts/prepare_adventureworks.py` | Download e preparação inicial da origem |
| `scripts/configure_airflow_connection.py` | Cadastro da conexão usada pela DAG |
| `docker-compose.yml`, `docker/postgres-init/` | Serviços, volumes e criação inicial do banco |
| [Artigo OLAP/ETL](docs/artigo_olap_etl_adventureworks.docx) | Artigo editável com diagrama e evidências incorporados |
| [Dashboard](powerbi/dashboard_adventureworks.pbix) | Quatro páginas com modelo, visuais e dados incorporados |
| [Auxiliares](auxiliares/README.md) | PBIP editável, DBML, evidências históricas e verificações transportáveis |
| [Licenças do bootstrap](scripts/LICENCAS_BOOTSTRAP.txt) | Atribuições e avisos dos insumos públicos e da adaptação do preparador |

`auxiliares/` é versionada e acompanha o clone, mas não participa da execução. Pode ser retirada da entrega após a edição; removê-la num commit futuro não apaga seu conteúdo do histórico do Git.

## Preparar o ambiente

Requisitos: Git, Docker Desktop em execução e PowerShell. Power BI Desktop abre e edita o dashboard. O preparo abaixo usa o Python da imagem `apache/airflow:3.3.1`, que contém o provider PostgreSQL 7.0.1; Python local é opcional. O banco usa `postgres:16-alpine`.

Num PC novo, faça o clone, copie `.env.example` para `.env` e preencha as duas senhas e as três chaves antes de iniciar. `.env` e volumes Docker não acompanham o Git. Para senha PostgreSQL e segredos API/JWT, use valores aleatórios hexadecimais, evitando caracteres reservados na URL SQLAlchemy. Gere Fernet com o comando abaixo; os módulos `base64` e `secrets` são da biblioteca padrão. Preserve `.env` local e a chave Fernet usada no volume existente.

| Parâmetros | Papel |
|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Usuário, senha e banco de metadados; banco padrão `airflow` |
| `POSTGRES_PORT`, `AIRFLOW_PORT` | Portas externas 5433 e 8080, somente em 127.0.0.1 |
| `AIRFLOW_FERNET_KEY`, `AIRFLOW_API_SECRET_KEY`, `AIRFLOW_JWT_SECRET` | Criptografia de conexões, sessão/API e assinatura de tokens |
| `_AIRFLOW_WWW_USER_USERNAME`, `_AIRFLOW_WWW_USER_PASSWORD` | Administrador inicial |
| `AIRFLOW_UID`, `AIRFLOW_LOAD_EXAMPLES`, `AIRFLOW_LOGGING_LEVEL` | UID 50000, exemplos desativados e logs INFO |
| `AIRFLOW_PARALLELISM`, `AIRFLOW_MAX_ACTIVE_TASKS_PER_DAG` | Paralelismo global 4 e padrão por DAG 2; a DAG limita runs/tasks a 1 |
| `AIRFLOW_TIMEZONE`, `_PIP_ADDITIONAL_REQUIREMENTS` | São Paulo e pacotes extras vazios |

Na raiz do projeto:

~~~powershell
Copy-Item .env.example .env
docker run --rm --entrypoint python apache/airflow:3.3.1 -c 'import base64,secrets; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())'
~~~

Depois de configurar os valores:

~~~powershell
docker compose config --quiet
docker compose up airflow-init
docker compose up -d
docker compose ps
~~~

A inicialização migra os metadados, cadastra `adventureworks_db` e cria o administrador. A conexão interna usa `postgres:5432`, banco `Adventureworks` e credenciais do ambiente. Confira-a em [Airflow](http://localhost:8080), Admin → Connections.

**Somente em banco novo e vazio**, prepare e importe a origem:

~~~powershell
docker compose run --rm --no-deps --entrypoint python airflow-init /opt/airflow/scripts/prepare_adventureworks.py
docker compose exec -T postgres sh -c 'cd /data/adventureworks && psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f install.sql'
~~~

O [pacote Microsoft](https://github.com/microsoft/sql-server-samples/releases/tag/adventureworks) fornece 69 CSVs para o bootstrap OLTP. O [instalador PostgreSQL fixado](https://github.com/lorint/AdventureWorks-for-Postgres/blob/b474991f0df1c4bf55ca4735eb0254ca0709eed2/install.sql) carrega 68 tabelas e não usa `AWBuildVersion.csv`. O preparador confere SHA-256 do ZIP e do instalador e adapta 15 CSVs; constantes e URLs ficam no próprio script, sem depender de auxiliares. O inventário completo está em [dados_bootstrap.json](auxiliares/dados_bootstrap.json).

Os downloads ficam em `data/adventureworks`, fora do Git. Não repita o instalador sobre uma origem existente. Computadores novos precisam de internet para baixar imagens e insumos públicos, sem depender dos CSVs desta máquina. Se usar Python local e houver erro de certificados, utilize o comando Docker acima, mantendo a verificação TLS ativa.

## Executar e conferir

Valide a origem e ative a DAG:

~~~powershell
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f /sql/00_validate_source.sql'
docker compose exec -T airflow-scheduler airflow dags unpause adventureworks_sales_dw
~~~

Agendamento diário às 06h em `America/Sao_Paulo`, com `catchup=False`, `max_active_runs=1` e `max_active_tasks=1`. Ao ativar, o scheduler pode executar o horário elegível mais recente. Computador e Docker precisam permanecer ligados. Disparo manual:

~~~powershell
docker compose exec -T airflow-scheduler airflow dags trigger adventureworks_sales_dw
~~~

Seis tasks: preparação → extração → dimensões → fato → validação → watermark. A interface mostra grafo, estados e logs. Confira integridade e indicadores:

~~~powershell
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f /sql/04_validation.sql'
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f /sql/03_kpis.sql'
~~~

As dez consultas seguem a ordem dos aliases. No DBeaver, use PostgreSQL, `localhost:5433`, banco `Adventureworks` e credenciais de `.env`.

## Modelo e indicadores

`dw.fact_sales` tem **uma linha por item de pedido**, identificada por `sales_order_detail_id`; pedidos usam contagem distinta de `sales_order_id`. Quatro FKs ligam data, produto, cliente e território. Produto, cliente e território têm chaves substitutas e naturais únicas; data usa AAAAMMDD. Tipos e restrições estão no DDL.

A staging é esvaziada no início do run. `source_modified_at` é o maior `modifieddate` entre as nove tabelas de origem. A extração lê os itens modificados a partir de um dia antes do watermark e descarta os que já estão idênticos no DW; ficam na staging só os itens novos ou alterados. A margem de um dia, igual ao intervalo do agendamento, cobre registros com a mesma data da marca e transações confirmadas com atraso. UPSERT preserva chaves e evita duplicatas. Cinco verificações conferem staging/fato, dimensões, duplicatas e cálculos. A marca avança somente após sucesso, para a maior data já carregada na fato, e nunca regride. `dw.etl_control` guarda marca, horário e quantidade do último lote.

| KPI | Definição |
|---|---|
| 01 | Receita líquida: soma de bruto menos desconto |
| 02 | Pedidos distintos |
| 03 | Soma das quantidades vendidas |
| 04 | Ticket: receita líquida ÷ pedidos |
| 05 | Soma dos descontos concedidos |
| 06 | Clientes compradores distintos |
| 07 | Crescimento anual entre anos com vendas nos 12 meses |
| 08 | Participação da categoria na receita |
| 09 | Participação do território na receita |
| 10 | Receita dos cinco maiores produtos ÷ receita total |

Bruto = quantidade × preço; desconto = bruto × fração, arredondado a quatro casas; líquido = bruto − desconto. A base cobre 30/05/2022 a 29/06/2025; 2022 e 2025 são parciais, e a comparação anual completa é 2024/2023. Receita não representa lucro; não há custos.

## Power BI e persistência

Abra `powerbi/dashboard_adventureworks.pbix` diretamente no Desktop. Ele contém seis tabelas em Importação e permite visualização/edição sem PostgreSQL ou PBIP. As quatro páginas são visão executiva, evolução, produtos/categorias e territórios/clientes.

Ano, grupo e tipo de cliente sincronizam entre páginas; categoria é local da página 3. O cartão KPI 07 e a sazonalidade fixam 2023/2024 e ignoram Ano, respeitando Grupo e Tipo. Participações e TOP 5 usam o universo selecionado; o ranking desempata por nome. A narrativa lateral é fixa da base completa e está identificada em todas as páginas. O histórico mensal tem a hierarquia mês/ano → data real: botão direito no ponto → Fazer drill down abre os dias desse mês; ↑ no topo do gráfico retorna, preservando os segmentadores externos. O título identifica o período. Clique comum seleciona o ponto e filtra outros visuais. Pedidos e ticket têm escalas separadas.

“Limpar segmentadores” limpa os filtros dos segmentadores desta página, incluindo os gerais sincronizados. Seleções de barras são desfeitas clicando novamente nelas; o drill detalha somente o próprio gráfico, com ↑ para retornar. No modo de edição do Desktop, os botões de navegação/limpeza usam Ctrl+clique; suas ações foram testadas selecionando a opção e usando Ctrl+Enter. O aviso laranja junto ao navegador distingue edição e leitura. Os segmentadores permitem marcar múltiplos valores sem Ctrl.

O [Marco 15](auxiliares/auditoria_marco15.md) registra auditoria dos dez KPIs, 338 comparações SQL/DAX, testes reais e cinco capturas finais. O PBIX foi salvo pelo Desktop 2.159.883.0 e reaberto numa cópia idêntica com os serviços do projeto parados, sem atualizar dados. A carga incorporada preservada é de 26/10/2026 18:19 UTC; a data no cartão não consulta o servidor ao vivo. A entrega ao AVA é o PBIX com dados, não o PBIP editável.

O [Marco 16 v2.0](auxiliares/auditoria_marco16.md) corrige o drill mensal/diário, renova os quatro fundos e registra 321 comparações numéricas DAX, os testes reais de interação e a reabertura offline de uma cópia idêntica. As 16 medidas anteriores foram preservadas; foi acrescentado um título dinâmico de navegação. As fontes PBIP e os SVGs estão versionados em `auxiliares/`. A revisão estética e a publicação deste marco aguardam o usuário.

O [Marco 17](auxiliares/auditoria_marco17.md) redesenha as quatro páginas em 1600 × 900 com hierarquia editorial: receita dominante na abertura, crescimento da receita ao lado da queda do ticket, protagonismo de Bikes e contraste entre Loja e Pessoa. As 17 medidas anteriores foram preservadas e seis medidas auxiliares de apresentação foram acrescentadas, sem substituir os dez KPIs. O PBIX foi salvo pelo Desktop 2.159.1231.0 e uma cópia idêntica foi reaberta com PostgreSQL e Airflow indisponíveis: 52 consultas DAX e 572 valores numéricos sem divergências, além dos testes de filtros, sincronização e drill. A avaliação estética final e a publicação deste marco cabem ao usuário.

Para importar dados novos, faça uma cópia do PBIX, inicie o banco e use Atualizar. Parâmetros: `PostgresServidor=localhost:5433`, `PostgresBanco=Adventureworks`; informe credenciais se solicitado. Confira seis tabelas, quatro páginas e indicadores antes de salvar. Nenhuma atualização é necessária para abrir a entrega.

Pare com `docker compose stop` e retome com `docker compose up -d`. Dados e logs persistem em `unisales-etl_postgres-db-volume` e `unisales-etl_airflow-logs`. Preserve os volumes. A operação e a entrega não dependem de diretórios auxiliares externos.

## Limites

A carga não detecta exclusões físicas nem mudanças sem `modifieddate` atualizado, e deixa fora as alterações com data igual ou anterior ao limite de um dia antes da marca. A última consulta de `sql/04_validation.sql` reconcilia origem e fato e mostra itens ausentes, sobrando ou com medidas diferentes. Para recuperar, zere a marca e execute a DAG: ela compara toda a origem com o DW e regrava apenas o que difere.

~~~powershell
'UPDATE dw.etl_control SET last_successful_modified_at = NULL;' | docker compose exec -T postgres sh -c 'psql -U "$POSTGRES_USER" -d Adventureworks'
docker compose exec -T airflow-scheduler airflow dags trigger adventureworks_sales_dw
~~~

Dimensões são tipo 1. Tasks usam transações separadas: uma falha pode deixar gravações parciais, sem avanço da marca; reexecute a DAG inteira, sem sobrepor runs ou limpar tasks antigas durante outra carga. Os cenários ensaiados em banco descartável, incluindo data igual à marca e commit tardio, estão em [auxiliares/testes_olap_etl](auxiliares/testes_olap_etl/README.md). A execução manual no computador pessoal, com zero itens extraídos e validação dos dez KPIs, está no [checkpoint 06](auxiliares/checkpoints_olap_etl/checkpoint_06_homologacao_pc_pessoal.md).
