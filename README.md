# Data Warehouse e Dashboard AdventureWorks

**Autor:** Luiz Gabriel de Oliveira Ferreira
**RA:** 6924106557
**Instituição:** Centro Universitário Salesiano

Este repositório reúne dois trabalhos individuais que usam a mesma base. O professor autorizou o uso do mesmo Data Warehouse e dos mesmos 10 indicadores nos dois.

| Trabalho | O que é entregue no AVA | Prazo |
|----------|-------------------------|-------|
| **A — OLAP e ETL** | artigo acadêmico `docs/artigo_olap_etl_adventureworks.docx`, no template do Salesiano (9 páginas), com o link deste repositório ao final | 01/12/2026, 18h |
| **B — Dashboard Analítico** | arquivo `powerbi/dashboard_adventureworks.pbix`, com os dados já importados, e apresentação individual | 25/11/2026, 18h |

## Como o projeto funciona

```
AdventureWorks OLTP (dados originais da Microsoft no PostgreSQL, banco Adventureworks)
   |
   |  DAG adventureworks_sales_dw no Apache Airflow (carga incremental por watermark)
   |  prepare_staging > extract_incremental > load_dimensions > load_fact_sales > validate_load > update_watermark
   v
Data Warehouse em Star Schema (mesmo banco, schema dw): fact_sales + 4 dimensões
   |
   |-- sql/03_kpis.sql ..................... 10 KPIs em SQL (Trabalho A)
   `-- powerbi/dashboard_adventureworks ..... os mesmos 10 KPIs no Power BI (Trabalho B)
```

1. **Origem:** o AdventureWorks é a base de vendas fictícia da Microsoft, carregada no PostgreSQL.
2. **ETL:** a cada execução, a DAG copia para uma área de staging só os itens de pedido novos ou alterados desde a última carga, atualiza as dimensões e a fato e, depois de validar, guarda a nova marca d'água (watermark).
3. **DW:** a tabela fato tem um registro por item de pedido, ligado às dimensões de data, produto, cliente e território.
4. **Indicadores:** os 10 KPIs são consultas SQL sobre o DW e medidas DAX no Power BI, com os mesmos resultados.

Tudo roda em Docker Compose: PostgreSQL 16 e Apache Airflow 3.3.1 (imagem oficial).

## Pastas e arquivos

| Caminho | Para que serve |
|---------|----------------|
| `docker-compose.yml`, `.env.example` | sobem o PostgreSQL e o Airflow; o `.env` (não versionado) guarda senhas e a porta |
| `docker/postgres-init/01_create_databases.sql` | cria o banco `Adventureworks` na primeira inicialização |
| `scripts/prepare_adventureworks.py` | baixa os dados originais do AdventureWorks e ajusta os CSVs para o PostgreSQL |
| `dags/adventureworks_sales_dw.py` | a DAG do ETL incremental (seis tasks, SQL dentro do arquivo) |
| `sql/00_validate_source.sql` | confere a origem antes do ETL |
| `sql/01_create_dw.sql`, `sql/02_create_staging.sql` | criam o Star Schema, a tabela de controle e a staging |
| `sql/03_kpis.sql` | os 10 indicadores |
| `sql/04_validation.sql` | conferências do DW depois da carga |
| `powerbi/` | dashboard: projeto Power BI, gerador do projeto, medidas DAX e conferência SQL (ver `powerbi/README.md`) |
| `docs/` | documentação, evidências e material de estudo (lista abaixo) |
| `config/`, `plugins/`, `logs/`, `data/` | pastas montadas nos containers do Airflow; `logs/` e `data/` não são versionados |

## Requisitos

- Docker Desktop (no Windows, com WSL2) e cerca de 4 GB livres.
- Python 3.10 ou superior, só para o script de preparação do AdventureWorks.
- Power BI Desktop (Windows), para o dashboard.

## Como executar

**1. Configurar.** Copie `.env.example` para `.env` e troque as senhas e os três segredos do Airflow. Para gerar os segredos:

```bash
python -c "import secrets, base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())"   # AIRFLOW_FERNET_KEY
python -c "import secrets; print(secrets.token_urlsafe(48))"                                                # demais segredos
```

O PostgreSQL fica em `localhost:5433`, porque a porta padrão 5432 costuma estar ocupada por outro PostgreSQL instalado no computador. Para usar outra porta, mude `POSTGRES_PORT` no `.env` e o parâmetro `PostgresServidor` no Power BI.

**2. Subir o ambiente.**

```bash
docker compose up airflow-init      # uma vez: prepara o banco do Airflow e cria o usuário admin
docker compose up -d                # sobe o PostgreSQL e o Airflow
docker compose ps                   # os serviços devem ficar "healthy"/"Up"
```

A interface do Airflow fica em `http://localhost:8080`, com o usuário e a senha do `.env`.

**3. Carregar a origem e executar o ETL.**

```bash
python scripts/prepare_adventureworks.py
docker compose exec postgres sh -c "cd /data/adventureworks && psql -U airflow -d Adventureworks -f install.sql"
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/00_validate_source.sql
docker compose exec airflow-scheduler airflow dags unpause adventureworks_sales_dw
docker compose exec airflow-scheduler airflow dags trigger adventureworks_sales_dw
```

**4. Conferir o DW e calcular os KPIs.**

```bash
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/04_validation.sql
docker compose exec postgres psql -U airflow -d Adventureworks -f /sql/03_kpis.sql
```

No Git Bash, prefixe os comandos `docker compose exec` com `MSYS_NO_PATHCONV=1`, porque ele converte caminhos iniciados por `/`. O teste de incrementalidade passo a passo e o reset da demonstração estão em `docs/documentacao_tecnica.md`, seção 22.

**5. Parar.** `docker compose down` para os containers e mantém os dados. `docker compose down -v` apaga também os dados.

## Dashboard Power BI

O arquivo de entrega é `powerbi/dashboard_adventureworks.pbix`. Ele guarda os dados importados e abre sem o banco: basta o Power BI Desktop. Desde 05/11/2026 ele traz a identidade visual do Salesiano: logotipo, barra lateral com navegação e filtros, fundos de página desenhados sob os gráficos, no máximo quatro cartões por página e nenhum gráfico de pizza. O `.pbix` e o projeto `powerbi/dashboard_adventureworks.pbip` têm o mesmo relatório e o mesmo modelo.

Para gerá-lo de novo, com o ambiente no ar, abra o `.pbip` no Power BI Desktop e clique em Atualizar. Informe o usuário e a senha do PostgreSQL e confirme a conexão sem criptografia, porque o PostgreSQL local não usa SSL. Depois, salve como `powerbi/dashboard_adventureworks.pbix`, com o tipo `.pbix`. O passo a passo, com o teste sem conexão, está em `powerbi/README.md`.

## Situação e limitações

**Validado:**

- ETL incremental executado 8 vezes no Airflow (carga inicial, execuções sem alterações e com alterações);
- DW com 121.317 itens, igual à origem, sem linhas órfãs ou duplicadas;
- os 10 KPIs em SQL;
- as medidas do Power BI, iguais ao SQL;
- as quatro páginas do dashboard exibidas com dados no Power BI Desktop;
- o `.pbix` de entrega com o novo layout (05/11/2026), aberto com o PostgreSQL desligado: dados importados, 10 KPIs iguais ao SQL e as quatro páginas exibidas;
- o artigo do Trabalho A no template do Salesiano, com 9 páginas na contagem do Word.

**Falta:**

- revisar o artigo e conferir o e-mail da nota de rodapé;
- exportar a figura do Star Schema no dbdiagram.io e trocar a Figura 1 do artigo, hoje desenhada com PlantUML a partir do mesmo modelo;
- testar no Power BI Desktop os cliques: drill-down, filtros, navegação e o botão de limpar filtros;
- tornar o repositório público.

**Limitações conhecidas:**

- a base é fictícia e vai de 30/05/2022 a 29/06/2025, com 2022 e 2025 incompletos;
- exclusões na origem não são detectadas pelo watermark;
- as dimensões guardam só a versão atual de cada registro;
- o DW não tem custo dos produtos, então os indicadores medem receita, não lucro;
- o dashboard em modo Importação só mostra uma carga nova depois de atualizado no Desktop.

## Documentação

| Documento | Conteúdo |
|-----------|----------|
| `docs/guia_de_estudo.md` | **comece por aqui**: o projeto explicado arquivo por arquivo, conceitos e perguntas da arguição |
| `docs/artigo_olap_etl_adventureworks.docx` | o artigo do Trabalho A, editável, montado sobre o template oficial do Salesiano |
| `docs/conformidade_academica.md` | requisitos dos dois trabalhos, decisões do professor e o que falta |
| `docs/documentacao_tecnica.md` | decisões técnicas, estratégia incremental, tasks, testes e infraestrutura |
| `docs/dicionario_dados.md` | todas as tabelas e colunas do DW e da staging |
| `docs/star_schema.dbml` | diagrama do Star Schema para o dbdiagram.io |
| `docs/indicadores.md` | os 10 KPIs: fórmula, SQL, DAX, resultado e visual |
| `docs/evidencias_artigo.md` | execuções reais, logs, resultados e material para o artigo |
| `docs/storytelling.md` | roteiro da apresentação do dashboard |
| `powerbi/README.md` | modelo, páginas, validações e como gerar o `.pbix` |
