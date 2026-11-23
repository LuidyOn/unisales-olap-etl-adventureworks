# Checkpoint 03 — evidências reais, DBeaver e diagrama

- Data: 23/11/2026, 20h50 (America/Sao_Paulo, UTC−3).
- Branch: `feat/marco18-finalizacao-olap-etl`. Base integrada: `7f73d11`. Commit técnico anterior: `b669fce`.
- Commit deste checkpoint: `git log -1 -- auxiliares/checkpoints_olap_etl/checkpoint_03_evidencias.md`.

## Objetivo

Produzir evidências reais da versão final da ETL (Airflow, staging, DW e KPIs), usar o DBeaver como cliente SQL, validar o modelo em DBML e tentar a figura no dbdiagram.io.

## Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `auxiliares/capturas/olap_etl/` | 21 capturas reais (12 do Airflow, 9 do DBeaver) e o registro textual das oito execuções |
| `auxiliares/README.md` | Uma linha para a nova pasta |
| `auxiliares/checkpoints_olap_etl/` | Este checkpoint, índice e pendências |

Nenhum arquivo de execução mudou: `git diff b669fce -- dags sql scripts docker docker-compose.yml .env.example` não retorna nada. PBIX e materiais do Marco 17 continuam com os identificadores do checkpoint 00.

## De onde vêm as evidências

Tudo foi produzido em **pilha de teste isolada**, não no ambiente real do aluno: clone novo e autenticado da branch (commit `b669fce`), **com a pasta `auxiliares/` apagada da cópia**, projeto Docker `aw-m18-port`, portas 5545 e 8182, banco e volumes novos, `.env` gerado de `.env.example`. A pilha anterior (`aw-m18-iso`) foi parada antes.

Esse clone serviu também de ensaio de portabilidade, seguindo o README passo a passo:

| Passo do README | Resultado |
|---|---|
| `docker compose config --quiet` | Sem erros |
| `docker compose up airflow-init` | 34 s; metadados migrados, conexão `adventureworks_db` cadastrada, administrador criado |
| `docker compose up -d` | 31 s; PostgreSQL e API `healthy`, scheduler, dag-processor e triggerer ativos |
| Preparador da origem | ZIP da Microsoft e `install.sql` baixados com SHA-256 conferido; 69 CSVs extraídos, 15 ajustados |
| `install.sql` | 17 s; 68 tabelas |
| `sql/00_validate_source.sql` | Nove tabelas; 31.465 pedidos; 121.317 itens; 30/05/2022 a 29/06/2025 |
| `airflow dags unpause` | O scheduler criou e executou a carga inicial |
| `sql/04_validation.sql` e `sql/03_kpis.sql` | Integridade zerada e os dez KPIs iguais à referência |

Do clone ao DW carregado foram cerca de quatro minutos, com as imagens Docker já em cache.

## Oito execuções pelo Airflow

Todas em 23/11/2026, pela interface e pelo scheduler reais da pilha de teste. Alterações feitas só no banco descartável.

| Nº | Tipo | Situação | Itens na staging | Resultado |
|---|---|---|---|---|
| 1 | Agendada | Carga inicial, sem marca | 121.317 | Sucesso; marca `2025-09-11 11:15:07.497` |
| 2 | Manual | Nenhuma alteração | 0 | Sucesso; marca mantida |
| 3 | Manual | Quantidade de um item alterada, com data **igual** à marca | 1 | Sucesso; fato atualizada; marca mantida |
| 4 | Manual | Nome de um produto alterado | 5 | Sucesso; dimensão atualizada com a mesma chave substituta; marca avança |
| 5 | Manual | Linha antiga da fato adulterada de propósito | 0 | **Falha** em `validate_load`; `update_watermark` não roda; marca não avança |
| 6 | Manual | Recuperação com a marca zerada (comando do README) | 1 | Sucesso; linha regravada; marca restabelecida |
| 7 | Manual | Quantidade de três itens alterada, com data nova | 3 | Sucesso; marca avança |
| 8 | Manual | Valores originais restaurados na origem | 9 | Sucesso; `sql/03_kpis.sql` devolve saída idêntica à da execução 1 |

A execução 1 é `scheduled__2026-11-23T09:00:00+00:00`: o horário elegível das 06h, criado pelo scheduler quando a DAG foi ativada às 19h51. Não é prova de pontualidade. A execução pontual às 06h00 registrada na auditoria do Marco 14 (22/11) é do ambiente real, com a versão anterior da extração; o agendamento não mudou desde então.

O resultado da execução 8 mostra que, depois de sete cargas incrementais com alterações, falha e recuperação, o DW volta a produzir exatamente os números de uma carga completa.

## Capturas e o que cada uma mostra

Pasta [auxiliares/capturas/olap_etl](../capturas/olap_etl).

| Arquivo | Mostra |
|---|---|
| `airflow_dag_visao_geral.png` | DAG ativa, agendamento `0 6 * * *`, próxima execução 24/11 06h, etiquetas, oito execuções (uma falha) |
| `airflow_detalhes.png` | Fuso America/Sao_Paulo, arquivo da DAG, limites de uma execução e uma task por vez |
| `airflow_grade.png` | Oito execuções × seis tasks; na quinta, validação vermelha e marca não executada |
| `airflow_runs.png` | Lista das execuções com tipo (agendada ou manual), estado, início e duração |
| `airflow_grafo_execucao7.png` | Grafo linear das seis tasks, todas em sucesso |
| `airflow_grafo_execucao5_falha.png` | Mesmo grafo na execução com falha: `validate_load` falhou, `update_watermark` bloqueada |
| `airflow_conexao.png` | Conexão `adventureworks_db`: tipo postgres, host `postgres`, porta 5432; nenhuma senha exibida |
| `airflow_log_extracao_execucao1.png` | Log da carga inicial: toda a origem comparada; 121.317 itens |
| `airflow_log_extracao_execucao7.png` | Log do lote: marca atual, limite de um dia antes e 3 itens extraídos |
| `airflow_log_marca_execucao7.png` | Log da marca: valor anterior e novo |
| `airflow_log_validacao_execucao5.png` | Log da falha: uma linha com cálculo incoerente e erro da validação |
| `airflow_log_extracao_execucao6.png` | Log da recuperação: toda a origem comparada; 1 item regravado |
| `dbeaver_origem_lote.png` | Origem (OLTP): os três itens do lote com quantidade e data novas |
| `dbeaver_staging_lote.png` | Staging com a amostra real do lote da execução 7 |
| `dbeaver_fato_lote.png` | Fato depois da carga: quantidade, valores e data atualizados |
| `dbeaver_controle.png` | `dw.etl_control` depois da execução 7 |
| `dbeaver_esquema_dw.png` | Schema `dw` com as seis tabelas e a estimativa de linhas |
| `dbeaver_diagrama_dw.png` | Diagrama gerado pelo DBeaver a partir do catálogo: fato ligada às quatro dimensões |
| `dbeaver_kpi07_crescimento.png`, `dbeaver_kpi09_territorios.png`, `dbeaver_kpi10_produtos.png` | `sql/03_kpis.sql` executado no DBeaver depois da execução 8, com os valores da referência |
| `execucoes_23-11-2026.txt` | Saídas do `psql` e mensagens dos logs das oito execuções, antes e depois de cada uma |

Como foram feitas: as do Airflow, com o navegador Edge instalado, sem janela, acessando a interface real; as do DBeaver, capturando a janela real do programa, com recorte apenas da moldura. Nenhum número, texto ou elemento foi editado ou montado. Horários da interface em São Paulo; dos logs textuais, em UTC.

## DBeaver

- Usado o pacote portátil oficial `dbeaver-ce-26.2.5-windows-x86_64.zip`, baixado de `github.com/dbeaver/dbeaver/releases` (126.280.946 bytes, SHA-256 `6d137b716061ddd9d1b160ef47a23ab4755d0d393d427809e9a352a351abde4a`). Sem instalador, sem elevação e sem tela de aceite de licença. Extraído em pasta temporária, com workspace próprio.
- No assistente inicial: tema claro, recursos opcionais desligados, **sem** envio de estatísticas e sem banco de exemplo.
- O driver PostgreSQL (JDBC 42.7.14) foi baixado pelo próprio DBeaver, no diálogo padrão.
- Conexão: `localhost:5545`, banco `Adventureworks`, usuário da pilha de teste.
- O programa exibiu algumas vezes um erro interno dele mesmo (“Workbench Auto-Save Job”), ligado ao painel opcional desligado. Não afeta as consultas nem aparece nas capturas.

O ponto 13 fica comprovado na pilha de teste. Abrir o DBeaver no próprio computador e conectar em `localhost:5433` continua sendo tarefa do aluno; o roteiro estará no guia do checkpoint 05.

## Diagrama

- `auxiliares/fontes_de_edicao/star_schema.dbml` foi comparado com o catálogo real do schema `dw`: 5 tabelas, 34 colunas (nome, ordem, tipo, nulidade, PK e UNIQUE) e 4 chaves estrangeiras (nome, colunas e destino), **zero divergências**. `dw.etl_control` fica fora do DBML por decisão registrada no próprio arquivo.
- No dbdiagram.io, sem login, o editor aceitou o DBML sem erros e desenhou as cinco tabelas com as quatro relações. **A exportação exige login** (“Please login to export your diagram”). Não houve tentativa de autenticação e nenhuma imagem do site foi guardada. A exportação é pendência do aluno.
- A Figura 1 do artigo continua sendo a anterior até essa exportação.

## Estado dos 22 pontos

| Ponto | Antes | Agora |
|---|---|---|
| 13 DBeaver | Parcial | Comprovado em pilha de teste; demonstração no computador do aluno pendente |
| 16 Evidências reais | Parcial | Comprovado com evidências atuais da versão final, identificadas como pilha de teste |
| 11 Star Schema e dbdiagram | Comprovado estruturalmente | Igual; DBML revalidado; exportação do dbdiagram.io pendente do aluno |
| 10 Incremental | Comprovado no contrato declarado (checkpoint 02) | Igual, agora também com execuções reais do Airflow para data igual à marca, dimensão, falha e recuperação |

Pontos 14, 20 e 21 seguem como no checkpoint 01.

## Ambiente ao final deste checkpoint

- Pilha `aw-m18-port` ligada, para a conferência dos números do artigo no checkpoint 04. Pilha `aw-m18-iso` parada. Ambiente real parado e intacto.
- O DBeaver criou a pasta `%APPDATA%\DBeaverData` (configuração e driver). Ela e as pastas temporárias serão removidas no fechamento; se a remoção não for possível, ficará registrada em `pendencias.md`.

## Próximos passos

1. Checkpoint 04: artigo — nova descrição da extração, execuções desta etapa, trecho de SQL, figuras atuais e normalização.
2. Checkpoint 05: guia de estudo, matriz dos 22 pontos, regressão e homologação.

## Riscos e critério de avanço

- As evidências são de uma pilha de teste; o artigo precisa dizer isso com clareza.
- Sem a exportação do dbdiagram.io, a figura pedida pelo professor depende de uma ação curta do aluno.
- Critério: portabilidade reproduzida, execuções coerentes com o contrato, KPIs iguais à referência, capturas sem segredos e arquivos protegidos inalterados. **GO** para o checkpoint 04.
