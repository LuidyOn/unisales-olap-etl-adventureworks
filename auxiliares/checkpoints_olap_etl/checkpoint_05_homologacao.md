# Checkpoint 05 — guia de estudo, regressão e homologação

- Data: 23/11/2026, 21h20 (America/Sao_Paulo, UTC−3).
- Branch: `feat/marco18-finalizacao-olap-etl`. Base integrada: `7f73d11`. Commit técnico anterior, já publicado e conferido por clone: `0c7e955f140777917ec6de01fb43cff08e0b9c91`.
- Commit deste checkpoint: `git log -1 -- auxiliares/checkpoints_olap_etl/checkpoint_05_homologacao.md`.

## Objetivo

Entregar o guia de estudo e a matriz dos 22 pontos, repetir as conferências finais e registrar o resultado da homologação.

## Arquivos desta etapa

| Arquivo | Conteúdo |
|---|---|
| [auxiliares/guia_estudo_defesa.md](../guia_estudo_defesa.md) | Guia único: explicação do projeto, roteiro de cerca de cinco minutos com marcações de tempo, preparo da demonstração, perguntas do projeto e perguntas conceituais da disciplina |
| [auxiliares/matriz_22_pontos.md](../matriz_22_pontos.md) | Estado, evidência e pendência de cada um dos 22 pontos |
| `auxiliares/README.md`, este checkpoint, índice e pendências | Atualizações |

## Regressão final

Nenhum arquivo de execução mudou depois dos testes. Por isso a bateria de 32 verificações (checkpoint 02), as oito execuções pelo Airflow e o ensaio de portabilidade (checkpoint 03) valem para o estado final. A prova é a igualdade dos identificadores Git entre o commit testado (`b669fce`) e o commit `0c7e955`:

| Caminho | Identificador (igual nos dois commits) |
|---|---|
| `dags/` | `628c33f4985e` |
| `sql/` | `9265d4c92691` |
| `scripts/` | `c34329bb4dae` |
| `docker/` | `d38333ab3ff0` |
| `docker-compose.yml` | `76d0ecc87a49` |
| `.env.example` | `c69421f3e271` |

Outras conferências:

| Conferência | Resultado |
|---|---|
| DAG e `sql/04_validation.sql` usados nos testes × arquivos da branch | Idênticos byte a byte |
| `lambda`, `yield` e comentários em `dags/` e `scripts/`; comentários em `sql/` e `docker/` | Nenhum |
| `git diff --check` de `7f73d11` até o commit anterior | Limpo |
| Arquivos alterados desde `7f73d11` | 40 em `0c7e955`: DAG, `sql/04_validation.sql`, `README.md`, artigo e arquivos em `auxiliares/` |
| Busca de segredos, antes da limpeza | 15 valores locais (5 do `.env` real e 10 das pilhas de teste) e cinco padrões de chave ou token, em 296 arquivos rastreados e 47 blobs introduzidos pela branch, inclusive dentro do DOCX e do PBIX: zero ocorrências |
| Busca de segredos, ao final | Os 5 valores do `.env` real e os mesmos padrões, em 298 arquivos rastreados, neste checkpoint e em 50 blobs da branch: zero ocorrências. Os segredos das pilhas de teste foram destruídos com elas |
| Arquivos de agente, `.env`, logs ou configurações de ferramenta rastreados | Nenhum |
| Mensagens dos commits da branch | Convencionais, em português, sem coautoria ou crédito de ferramenta; identidade Git inalterada |

## Clone final de conferência

Clone novo e autenticado da branch publicada, em pasta temporária, depois removido:

| Item | Resultado |
|---|---|
| Commit do clone | `0c7e955f140777917ec6de01fb43cff08e0b9c91`, igual ao local e ao `git ls-remote` |
| Arquivos rastreados | 298 |
| PBIX | SHA-256 `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c` |
| Artigo | SHA-256 `365f0ebfc1cb8b540cf2ac5509c565aefd6dde222e10f661155efaf47682e22f` |
| Árvores protegidas | `powerbi` `72e90a67d5c4`; `auxiliares/fontes_de_edicao/powerbi` `9dcb1eb2f1a7`; `auxiliares/fontes_de_edicao/design_marco17` `9a54e95ead31`; `auxiliares/capturas/marco17` `aa4dbb9f556c` — iguais às do checkpoint 00 |
| `.env` e `data/` | Ausentes, como esperado |
| `docker compose config --quiet` com `.env` copiado do exemplo | Sem erros |
| `7f73d11` ancestral do commit | Sim |

O ensaio completo de portabilidade (subir os serviços, carregar a origem e executar a DAG a partir de um clone sem `auxiliares/`) foi feito no checkpoint 03, sobre os mesmos arquivos de execução.

## Estado do Git

| Referência | Estado |
|---|---|
| `origin/feat/marco18-finalizacao-olap-etl` | Publicada; recebe este checkpoint como último commit |
| `main` local | `7f73d11`, com o Marco 17 integrado por avanço direto; 7 commits à frente da remota |
| `origin/main` | `ec5c475`; **não** foi alterada nesta etapa |
| `feat/marco17-redesign-dashboard` local | Removida com `git branch -d`, depois de integrada |
| `origin/feat/marco17-redesign-dashboard` | Preservada em `7f73d11`, até a `main` remota conter esse commit |

Sem merge da nova branch na `main`, sem pull request, sem force push, sem reescrita de histórico e sem mudança de visibilidade.

## Matriz dos 22 pontos

Em [matriz_22_pontos.md](../matriz_22_pontos.md): 20 comprovados (quatro com ressalva: 9, 11, 13 e 14) e 2 que dependem do aluno (20 e 21).

## Ambiente ao final

- Pilhas de teste `aw-m18-iso` e `aw-m18-port` removidas com seus volumes e redes. Contêineres, volume e rede do projeto real (`unisales-etl`) intactos e parados, como estavam.
- Docker Desktop encerrado, como estava no início.
- Removidos: a cópia portátil do DBeaver, a pasta `%APPDATA%\DBeaverData` que ele criou, os dois clones de teste e as bibliotecas temporárias.
- Mantido fora do repositório, em `%LOCALAPPDATA%\Temp\aw_m18\salvaguarda`, o bundle Git feito antes da integração. Pode ser apagado depois que a `main` for publicada.
- O ambiente real deste computador não foi iniciado. A execução pontual das 06h com a DAG nova não foi observada; fica para o ambiente do aluno.

## Resultado da homologação

**GO técnico.** A ETL final está testada, reproduzida a partir de um clone limpo e publicada na branch, com contrato e limites declarados.

**GO acadêmico condicionado** às ações do aluno listadas em [pendencias.md](pendencias.md). As que afetam diretamente a entrega: trocar a Figura 1 pela exportação do dbdiagram.io, ler o artigo, dar acesso ao professor, publicar a `main`, estudar e ensaiar a defesa e enviar ao AVA.

## Como continuar em outro computador

1. `git clone https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git` e `git switch feat/marco18-finalizacao-olap-etl`.
2. Ler este checkpoint e `pendencias.md`.
3. Conferir o PBIX: `sha256sum powerbi/dashboard_adventureworks.pbix`.
4. Seguir o `README.md` para subir o ambiente; `.env` e `data/` são locais.
5. Estudar com `auxiliares/guia_estudo_defesa.md`.

## Riscos

- O ambiente real do aluno ainda não executou a DAG nova.
- As evidências novas são de pilha de teste e estão identificadas assim no artigo.
- A paginação do artigo foi conferida neste computador; qualquer edição pede nova conferência do limite de dez páginas.
- O enunciado formal não estava disponível; se houver exigência não registrada, a matriz precisa ser revista.

## Adendo de 24/11/2026

Depois da homologação, o artigo recebeu ajustes de normalização pelo guia institucional. O detalhe está na seção “Atualização de 24/11/2026” do [checkpoint 04](checkpoint_04_artigo.md). Nenhum arquivo de execução mudou e nenhum serviço foi iniciado.

A conferência foi repetida em clone novo e autenticado da branch, depois removido:

| Item | Resultado |
|---|---|
| Commit do clone | `302b94b0f008fc8b83c94fb896b191659415b2bd`, igual ao local e ao `git ls-remote` |
| Arquivos rastreados | 299 |
| Artigo | SHA-256 `e6a6cea66f1e25317826018d1de52ec2cfe6b20f93e77dfacbc7242dba02827c`; 10 páginas no Word e no LibreOffice |
| PBIX | SHA-256 `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c` |
| `dags/`, `sql/`, `scripts/`, `docker/`, `docker-compose.yml`, `.env.example` | Iguais aos do commit testado `b669fce` |
| Árvores e arquivos protegidos do Marco 17 | Iguais aos do checkpoint 00 |
| `git diff --check` desde `7f73d11` | Limpo; 41 arquivos alterados |
| Commits da branch | 12, todos com a identidade Git do aluno, sem coautoria nem crédito de ferramenta |
| `.env` e `data/` | Ausentes do clone |

O resultado da homologação não muda: **GO técnico** e **GO acadêmico condicionado**.
