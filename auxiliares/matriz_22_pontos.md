# Matriz consolidada dos 22 pontos — Marco 18

Situação em 24/11/2026, na branch `feat/marco18-finalizacao-olap-etl`. A lista dos pontos, a classe de cada um e o estado anterior vêm da [auditoria do Marco 14](auditoria_marco14.md). As linhas citadas valem para os arquivos desta branch.

**Comprovado** quer dizer implementado e verificado no alcance indicado. Não quer dizer que o aluno já estudou ou apresentou. As evidências de execução desta etapa vêm de pilhas de teste isoladas, reconstruídas a partir do repositório, e não do ambiente real do aluno.

| Nº | Ponto (classe) | Marco 14 | Agora | Evidência | Decisão ou pendência |
|---|---|---|---|---|---|
| 1 | Conexão do Airflow (exigência) | Comprovado | Comprovado | `scripts/configure_airflow_connection.py:9-18`; `dags/adventureworks_sales_dw.py:18`; captura `airflow_conexao.png`; cadastro refeito em banco novo no clone de portabilidade | Sem pendência |
| 2 | Parâmetros do `.env` (exigência) | Comprovado nos elementos identificados | Igual | `.env.example:1-21`; `docker-compose.yml:8-22`; `README.md:31-39`; clone de portabilidade subiu só com `.env` gerado do exemplo | Dois nomes citados pelo professor continuam não identificados; confirmar no enunciado |
| 3 | Segurança (exigência) | Comprovado no alcance da busca | Igual | `.gitignore:1-3` e `:10-11`; busca dos valores secretos locais (ambiente real e pilhas de teste) e de cinco padrões de chave em todos os arquivos rastreados e em todos os blobs introduzidos pela branch, inclusive dentro do DOCX e do PBIX: zero ocorrências, com contagens no [checkpoint 05](checkpoints_olap_etl/checkpoint_05_homologacao.md); capturas sem senha | A busca não é garantia universal |
| 4 | Metadatabase do Airflow (exigência) | Comprovado | Comprovado | `docker-compose.yml:13`; migração e oito execuções registradas em banco novo; captura `airflow_runs.png` | Sem pendência |
| 5 | PostgreSQL com separação lógica (exigência) | Comprovado | Comprovado | `docker/postgres-init/01_create_databases.sql:1`; `sql/01_create_dw.sql:1`; `sql/02_create_staging.sql:1`; captura `dbeaver_esquema_dw.png` | OLTP e DW no mesmo banco, em schemas distintos; limite declarado no artigo |
| 6 | Origem recorrente relacional (exigência) | Comprovado | Comprovado | `dags/adventureworks_sales_dw.py:64-72` lê nove tabelas; CSV só no preparo inicial (`scripts/prepare_adventureworks.py:101-105`) | Sem pendência |
| 7 | Responsabilidades distintas (exigência) | Comprovado | Comprovado | Seis tasks em `dags/adventureworks_sales_dw.py:269-332`, encadeadas em `:335-342`; captura `airflow_grafo_execucao7.png` | Sem pendência |
| 8 | Inicialização (orientação) | Comprovado para a solução adotada | Igual | `sql/01_create_dw.sql` com `IF NOT EXISTS`; `sql/02_create_staging.sql:30`; DDL reaplicado nas oito execuções sem erro | Sem pendência |
| 9 | Agendamento (exigência) | Comprovado na configuração e em duas datas | Igual, com nova execução criada pelo agendador | `dags/adventureworks_sales_dw.py:260-264`; capturas `airflow_dag_visao_geral.png`, `airflow_detalhes.png` e `airflow_runs.png` | A execução agendada desta etapa rodou na ativação da DAG, não às 06h; a execução pontual registrada é a de 22/11/2026, no ambiente real, com a extração anterior. Acompanhar vários dias depende do aluno |
| 10 | Carga incremental (exigência) | **Parcial** | **Comprovado no contrato declarado** | `dags/adventureworks_sales_dw.py:30`, `:86-103`, `:238-246`, `:281-290`; `sql/04_validation.sql:42-48`; 32 de 32 verificações em `testes_olap_etl/resultados_incremental.json`; oito execuções reais em `capturas/olap_etl/execucoes_23-11-2026.txt` | Limites expostos: exclusão física, mudança sem `modifieddate` e alteração com data mais de um dia anterior à marca. Não é captura completa de mudanças |
| 11 | Star Schema; dbdiagram.io é orientação (exigência) | Comprovado estruturalmente | Igual, com DBML reconferido | `sql/01_create_dw.sql:44-63`; `fontes_de_edicao/star_schema.dbml` conferido com o catálogo: 5 tabelas, 34 colunas, 4 chaves estrangeiras, zero divergências; captura `dbeaver_diagrama_dw.png` | **Exportação do dbdiagram.io pendente**: o site exige login do aluno |
| 12 | Dez KPIs distintos (exigência) | Comprovado | Comprovado | `sql/03_kpis.sql:1`, `:4`, `:7`, `:10`, `:13`, `:16`, `:19`, `:43`, `:51`, `:61`; valores de referência reproduzidos em banco novo e depois das oito execuções | Sem pendência |
| 13 | Demonstração no DBeaver (preferência) | **Parcial** | **Comprovado em pilha de teste** | Nove capturas `dbeaver_*.png` do DBeaver 26.2.5 portátil: origem, staging, fato, controle, schema, diagrama e KPIs | Demonstração no computador do aluno pendente (roteiro no guia) |
| 14 | Artigo no padrão institucional (exigência) | **Parcial** | **Comprovado** em conteúdo, modelo, limite de páginas e renderização | `docs/artigo_olap_etl_adventureworks.docx`, conferido com o modelo do artigo e com as regras gerais do guia institucional; dez páginas no Word e no LibreOffice; resumo com 148 palavras; `capturas/olap_etl/artigo_paginas_renderizadas.jpg`; [checkpoint 04](checkpoints_olap_etl/checkpoint_04_artigo.md) | Trocar a Figura 1 pela exportação do dbdiagram.io e ler o texto final |
| 15 | Explicar o conteúdo real (exigência) | Comprovado tecnicamente | Igual, com textos atualizados | `README.md:94-98` e `:133-142`; artigo, seções 3.3 e 4.3; números do artigo recalculados | Sem pendência técnica |
| 16 | Evidências reais (exigência) | **Parcial** | **Comprovado** | 21 capturas e o registro textual em `capturas/olap_etl/`; [checkpoint 03](checkpoints_olap_etl/checkpoint_03_evidencias.md) | As evidências são de pilha de teste e estão identificadas assim |
| 17 | Simplicidade; sem `lambda` e `yield` (orientação) | Comprovado | Comprovado | Busca nos três módulos Python de execução: zero ocorrências | Sem pendência |
| 18 | Comentários (orientação) | Comprovado | Comprovado | Busca por linhas de comentário em `dags/`, `scripts/`, `sql/` e `docker/`: zero | Sem pendência |
| 19 | Parâmetros explicáveis (orientação) | Comprovado | Comprovado | `docker-compose.yml:8-21`; `README.md:31-39`; `dags/adventureworks_sales_dw.py:260-264`; `RECHECK_WINDOW` em `:30` explicado no README e no artigo | Sem pendência |
| 20 | Defesa de cerca de cinco minutos (exigência futura) | **Pendente** | **Roteiro pronto; ensaio pendente** | [guia_estudo_defesa.md](guia_estudo_defesa.md), seção 7 | Estudo e ensaio são do aluno |
| 21 | Autoria e compreensão (exigência) | Parcial | Parcial | Código curto e sem abstrações extras; guia de estudo com perguntas e respostas | Não verificável por teste; depende do aluno |
| 22 | Caminho percorrido verdadeiro (orientação) | Comprovado | Comprovado | Checkpoints 00 a 05, `pendencias.md` e limites declarados no artigo, no README e nesta matriz | Sem pendência |

## Resumo

- **Comprovados: 20.** Quatro deles com ressalva registrada na última coluna: 9 (pontualidade diária não reobservada), 11 (exportação do dbdiagram.io), 13 (demonstração no ambiente do aluno) e 14 (Figura 1 e leitura final).
- **Dependem do aluno: 2.** O ponto 20 tem roteiro, mas não ensaio; o ponto 21 não é verificável por teste.
- **Mudaram de estado nesta etapa:** 10, 13, 14, 16 e 20.

Nenhum ponto foi tratado como não aplicável para esconder pendência.
