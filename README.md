# AdventureWorks — Data Warehouse e dashboard

Luiz Gabriel de Oliveira Ferreira · RA 6924106557 · Centro Universitário Salesiano.

AdventureWorks OLTP no PostgreSQL → `stg` → Star Schema em `dw` → dez KPIs SQL e Power BI. O banco `airflow` guarda metadados; o banco `Adventureworks` guarda origem, staging e DW. Ambos usam o mesmo PostgreSQL 16. A imagem oficial contém Airflow 3.3.1 e provider PostgreSQL 7.0.1.

## Instalar e executar

Use Docker Desktop em execução e PowerShell na raiz do repositório. Python prepara a origem; Power BI Desktop abre o dashboard.

1. Copie `.env.example` para `.env`. Troque as duas senhas e as três chaves. Gere a senha PostgreSQL e os segredos da API/JWT com `secrets.token_hex(24)` ou `secrets.token_hex(32)`, evitando caracteres reservados na URL do metadatabase. Gere Fernet com `base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()`. Não publique `.env`.
2. Confira a configuração e inicie:

```powershell
docker compose config --quiet
docker compose up airflow-init
docker compose up -d
docker compose ps
```

`airflow-init` migra os metadados, cadastra/atualiza `adventureworks_db` e cria o administrador se necessário. Credenciais vêm de `.env`. Não se usa `AIRFLOW_CONN_ADVENTUREWORKS_DB` para ocultar/sobrepor o cadastro.

3. **Somente num banco novo e vazio**, prepare e importe a origem:

```powershell
python scripts/prepare_adventureworks.py
docker compose exec -T postgres sh -c 'cd /data/adventureworks && psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f install.sql'
```

Se a origem já existe, não repita o instalador. Em qualquer caso, confira-a:

```powershell
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d Adventureworks -f /sql/00_validate_source.sql'
```

O pacote Microsoft é usado apenas na preparação inicial. **A DAG recorrente extrai de nove tabelas do PostgreSQL, sem ler CSVs.**

4. Abra [Airflow](http://localhost:8080), confira `Admin → Connections → adventureworks_db` e a DAG `adventureworks_sales_dw`. Depois de validar a origem, ative:

```powershell
docker compose exec -T airflow-scheduler airflow dags unpause adventureworks_sales_dw
```

Cron `0 6 * * *`, às 06h de São Paulo, `catchup=False`, uma execução e uma task por vez. Ao ativar, o scheduler pode disparar o horário elegível mais recente. Uma execução manual adicional usa `airflow dags trigger adventureworks_sales_dw` no mesmo serviço.

```text
prepare_staging → extract_incremental → load_dimensions
→ load_fact_sales → validate_load → update_watermark
```

5. No **DBeaver**, conecte ao PostgreSQL em `localhost:5433`, banco `Adventureworks`, com as credenciais de `.env`. Execute `sql/04_validation.sql` e as dez consultas de `sql/03_kpis.sql`. O procedimento está na [documentação técnica](docs/documentacao_tecnica.md).
6. Pare com `docker compose stop`; retome com `docker compose up -d`. Preserve `unisales-etl_postgres-db-volume`. As portas são publicadas somente em `127.0.0.1`; o PostgreSQL de outros projetos na porta 5432 não é alterado.

## Entregas e fontes

| Caminho | Finalidade |
|---|---|
| `docs/artigo_olap_etl_adventureworks.docx` | Artigo de OLAP/ETL; nove páginas renderizadas e revistas no Marco 11 |
| `powerbi/dashboard_adventureworks.pbix` | Dashboard com dados incorporados; quatro páginas, dez KPIs, identidade Salesiano e narrativa lateral |
| `powerbi/dashboard_adventureworks.pbip` e suas duas pastas | Fonte editável; preserve todos os arquivos internos |
| `powerbi/README.md` | Validações, filtros e cuidados com atualização |
| `docs/star_schema.dbml`, `docs/prints/` | Diagrama-fonte e evidências; a figura atual da estrela ainda é PlantUML |
| `docs/dicionario_dados.md`, `docs/indicadores.md` | Dicionário e definição dos KPIs |
| `docs/documentacao_tecnica.md` | Conexões, variáveis, tarefas, incrementalidade e DBeaver |
| `docs/conformidade_academica.md` | Matriz dos 22 reforços do professor |
| `docs/validacao.json` | Resultados compactos da última validação, com data, comandos e limites |

O professor dispensou apresentação/defesa do Dashboard e artigo separado, conforme informação do aluno. A defesa de OLAP/ETL permanece prevista. O artigo mantém o [link real do repositório](https://github.com/LuidyOn/unisales-olap-etl-adventureworks); a consulta sem autenticação retornou 404 em 22/11/2026. Confirme o acesso do professor antes da entrega; a visibilidade não foi alterada.

## Estrutura e limites

Esta raiz continua sendo o **Projeto**, sem mover `.git`, o Compose ou o PBIP. `config/`, `plugins/`, `logs/` e `data/` são montagens; dados e logs locais ficam fora do Git.

A reorganização do Marco 11 retirou 15 arquivos rastreados e os provisórios dos Marcos 10/11 de `logs/`. A entrega passou de 152 para 140 arquivos rastreados, incluindo duas capturas atuais do Airflow e um registro compacto de validação. Relatórios internos, inventários extensos, capturas repetidas, prévias do artigo e materiais opcionais de geração/conferência estão em `../Auxiliares/AdventureWorks_Marco11_2026-11-22/`, com manifesto e cópias verificadas. Essa pasta não está no GitHub: transporte-a junto com o projeto quando precisar desses auxiliares.

O PBIP e seus 95 componentes/recursos são a fonte editável do dashboard e permanecem completos. A geração antiga foi preservada em Auxiliares com seus recursos; ela não participa do runtime nem é necessária para editar o PBIP no Desktop. As medidas ficam nos arquivos TMDL, sem uma segunda lista DAX no projeto.

Evidências essenciais em `docs/prints/`: `00_star_schema.png` e `03_dag_grafo.png` são fontes das figuras do artigo; os logs `06` a `10` registram testes históricos de carga/zero/alteração/watermark. As imagens `marco10_powerbi_*` preservadas mostram as quatro páginas e interações reais de 21/11/2026; `marco10_powerbi_offline.png` mostra a visão executiva. `airflow_conexao.jpg` e `airflow_agendamento.jpg` registram a UI conferida em 22/11/2026. Testes atuais e pendências estão em `docs/validacao.json` e na matriz de conformidade.

O watermark não cobre exclusões físicas, mudanças sem `modifieddate` atualizado nem datas iguais/anteriores à marca global. Dimensões são tipo 1. Tasks usam transações separadas; uma falha pode deixar cargas parciais, embora a marca não avance. Reexecute a DAG inteira sem sobrepor runs ou limpar tasks antigas durante outra carga. O Power BI é Importação e só muda após atualizar e salvar no Desktop.

Validação atual: uma nova DAG run completa, cinco verificações sem erro, 121.317 itens na fato, 51 comparações SQL × DAX sem divergência a duas casas e abertura nova do PBIX com PostgreSQL parado. O PBIX não foi salvo nem atualizado. A narrativa lateral continua uma análise estática do período completo, identificada no próprio painel; filtros e drills alteram os visuais.

Pendências: exportação real do diagrama pelo dbdiagram.io, acabamento institucional final do artigo, demonstração no DBeaver, observação de disparos automáticos em dias distintos e revisão/ensaio do aluno. Combinações de filtros e interações não foram testadas exaustivamente. O relatório distingue configuração de testes reais.
