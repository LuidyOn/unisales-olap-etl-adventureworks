# Checkpoint 01 — diagnóstico e plano técnico

- Data: 23/11/2026, 19h30 (America/Sao_Paulo, UTC−3).
- Branch: `feat/marco18-finalizacao-olap-etl`. Base integrada: `7f73d11`. Commit técnico anterior: `8d86dce` (checkpoint 00).
- Este checkpoint só registra leitura e decisões. Nenhum arquivo de execução foi alterado nele.

## Objetivo

Conhecer o estado real do projeto e do ambiente antes de alterar a ETL, e decidir como fechar o ponto 10 (incrementalidade).

## O que foi lido

`README.md`, `.env.example`, `.gitignore`, `docker-compose.yml`, `dags/adventureworks_sales_dw.py`, `sql/00` a `04`, os três arquivos de `scripts/`, o texto e a estrutura de `docs/artigo_olap_etl_adventureworks.docx`, `auxiliares/auditoria_marco14.md`, `auxiliares/documentacao/` (matriz do Marco 11, dicionário e indicadores) e `auxiliares/fontes_de_edicao/star_schema.dbml`.

## Ambiente encontrado neste computador

- Os contêineres do projeto (`unisales-etl`) estavam parados havia duas semanas e não foram iniciados. O volume `unisales-etl_postgres-db-volume` é de 09/10/2026. Logo, os runs de 21 e 22/11 citados na auditoria do Marco 14 aconteceram em outra máquina; o ambiente real local é anterior a eles e ficou intacto.
- O Docker Desktop foi iniciado para os testes; nada do ambiente real subiu sozinho.
- Imagens `apache/airflow:3.3.1` e `postgres:16-alpine` já estavam em cache. A VM do Docker tem cerca de 4 GB; a pilha de teste usou perto de 0,9 GB.
- `data/adventureworks` local contém o ZIP e o `install.sql` com os SHA-256 fixados no preparador.

## Materiais institucionais e enunciado

| Material | Situação |
|---|---|
| Template do artigo (`templateArtigodocx.docx`) | Localizado neste computador, fora do repositório |
| Guia institucional de normalização (6ª edição, 2024, PDF) | Localizado neste computador, fora do repositório |
| Banco de questões da disciplina (PDF de 3 páginas) | Localizado; são perguntas conceituais, úteis para o guia de estudo |
| Slides de aula (PDF de 40 páginas) | Localizados; mostram o dbdiagram.io na prática de modelagem |
| Enunciado formal do trabalho | **Não localizado neste computador** |

Sem o enunciado original, a referência é o resumo registrado em 26/10/2026 no histórico do repositório (`docs/conformidade_academica.md`, primeira versão, commit `da3971e`), que lista 14 requisitos do trabalho de OLAP e ETL: origem AdventureWorks OLTP; análise do modelo operacional; dez indicadores; DW em PostgreSQL; Star Schema; fatos, dimensões e granularidade justificados; ETL incremental; orquestração com Airflow; processamento de novos ou modificados sem recarga integral; dez KPIs em SQL; DDL, scripts, diagrama, dicionário e documentação; evidências reais; artigo de até dez páginas; repositório GitHub disponível. Em caso de divergência prevalece o texto do professor.

## Leitura dos pontos abertos

| Ponto | Estado no Marco 14 | Diagnóstico | O que será feito |
|---|---|---|---|
| 10 Incremental | Parcial | Comparação estrita com a marca perde registros com data igual à marca e transações confirmadas com atraso | Correção mínima e testes em isolamento (checkpoint 02) |
| 13 DBeaver | Parcial | DBeaver não está instalado neste computador | Verificar instalação possível sem privilégios; senão, roteiro e pendência (checkpoint 03) |
| 14 Artigo institucional | Parcial | Texto cita marcos internos do projeto, não tem trecho de SQL e a Figura 1 é PlantUML | Revisão factual e normalização pelo template e pelo guia (checkpoint 04) |
| 16 Evidências reais | Parcial | Faltam capturas de staging, DW e KPIs em cliente SQL e da interface do Airflow atual | Capturas reais, com a origem identificada (checkpoint 03) |
| 20 Defesa de cerca de cinco minutos | Pendente | Não há roteiro; o guia de estudo antigo saiu da árvore | Um único guia de estudo em `auxiliares/` (checkpoint 05); o ensaio é do aluno |
| 21 Autoria e compreensão | Parcial | Não verificável por teste | Guia simples; a compreensão é do aluno |

Os outros 16 pontos seguem comprovados no Marco 14 e serão reconferidos na homologação.

## Achado que orienta a decisão do ponto 10

A data de modificação composta de cada item é o maior `modifieddate` entre nove tabelas. Na origem recém-carregada ela tem **apenas dois valores**, porque todos os clientes e todas as lojas têm a mesma data de carga:

| Data composta | Itens |
|---|---|
| 2025-09-11 11:15:07.263 (clientes do tipo Pessoa) | 60.398 |
| 2025-09-11 11:15:07.497 (clientes do tipo Loja), igual à marca após a carga inicial | 60.919 |

Consequências medidas no banco de teste:

- Trocar `>` por `>=` reextrairia 60.919 itens em toda execução.
- Uma janela de releitura por data, sozinha, reextrairia os 121.317 itens em toda execução.

Por isso a solução não pode depender só de datas: precisa comparar conteúdo.

## Decisão levada ao checkpoint 02

Manter a extração temporal pela marca d'água, recuar o limite em um dia (um ciclo do agendamento diário) e **descartar os itens que já estão idênticos no DW** com `EXCEPT`. A marca passa a ser a maior data já carregada na fato e nunca regride.

Alternativas avaliadas e descartadas:

| Alternativa | Motivo |
|---|---|
| `>=` no lugar de `>` | Não cobre commit tardio e reextrai 60.919 itens por execução nesta base |
| Janela de releitura só por data | Reextrai a base inteira nesta base e não distingue lido de alterado |
| Comparar toda a origem com o DW em toda execução | Cobre mais casos, mas abandona a extração temporal pedida no trabalho; fica como procedimento de recuperação, com a marca zerada |
| Gatilhos, decodificação lógica, filas | Complexidade não exigida |

## Observações sobre o artigo

Página A4 com margens de 3 cm (superior e esquerda) e 2 cm (inferior e direita), como no guia. Três tabelas nativas e três imagens incorporadas. A URL do repositório aparece no texto e nas referências. Pontos a tratar no checkpoint 04: menções a “Marco 10” e “Marco 11”, descrição da comparação estrita, que deixará de valer, ausência de trecho de SQL, fonte da Figura 1 e acabamento do Quadro 1 e das Tabelas 1 e 2.

## Próximos passos

1. Checkpoint 02: aplicar a mudança em cópia isolada, ensaiar os cenários obrigatórios e só então levar para a branch.
2. Checkpoints 03 a 05 conforme a ordem do `README.md` desta pasta.

## Riscos e critério de avanço

- Risco: a comparação por conteúdo marcar como diferentes linhas iguais por diferença de tipo ou arredondamento. Mitigação: cenário sem alteração deve extrair zero.
- Critério: plano definido e ambiente de teste isolado disponível. **GO** para o checkpoint 02.
