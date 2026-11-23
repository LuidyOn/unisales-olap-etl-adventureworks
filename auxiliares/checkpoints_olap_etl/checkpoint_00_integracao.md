# Checkpoint 00 — integração do Marco 17 e nova branch

- Data: 23/11/2026, 19h (America/Sao_Paulo, UTC−3).
- Branch de trabalho: `feat/marco18-finalizacao-olap-etl`.
- Base integrada: `7f73d118bd595e222db115ffd2ed421cbc8876ac` (versão final aprovada do Marco 17).
- Commit deste checkpoint: o que introduz este arquivo; consultar com `git log -1 -- auxiliares/checkpoints_olap_etl/checkpoint_00_integracao.md`.

## Objetivo

Levar a versão aprovada do dashboard para a `main` local, proteger o PBIX e abrir a branch em que todo o Marco 18 será desenvolvido.

## Estado encontrado

| Item | Valor verificado |
|---|---|
| Raiz e remoto | Repositório `unisales-olap-etl-adventureworks`; `origin` em `https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git` |
| Identidade Git | A já configurada no ambiente; sem assinatura criptográfica configurada; nada foi alterado |
| Branch inicial | `feat/marco17-redesign-dashboard` em `7f73d11`, árvore limpa, igual à remota (0 à frente, 0 atrás) |
| `git ls-remote --heads origin` | `feat/marco17-redesign-dashboard` = `7f73d11…`; `main` = `ec5c4755…` |
| `main` local antes | `ec5c475`, igual a `origin/main`; ancestral de `7f73d11` (7 commits de diferença) |
| Worktrees e stash | Um único worktree; nenhum stash |

## O que foi feito

1. `git fetch origin --prune` e `git ls-remote --heads --tags origin`: remoto conferido, sem divergência.
2. Bundle de segurança das duas branches criado fora do Git e validado com `git bundle verify`.
3. `git checkout main` e `git merge --ff-only feat/marco17-redesign-dashboard`: avanço direto, sem commit de merge e sem conflito.
4. `git merge-base --is-ancestor 7f73d11 main`: verdadeiro.
5. `git checkout -b feat/marco18-finalizacao-olap-etl` a partir da `main` integrada. Não havia branch local ou remota com esse nome.
6. `git branch -d feat/marco17-redesign-dashboard`: removida somente a branch local, já integrada. A remota foi preservada.

Nada foi enviado para a `main` remota. Nenhum reset, rebase, force push ou alteração de identidade.

## Arquivos protegidos

Conferidos na `main` integrada e na nova branch, idênticos ao commit aprovado:

| Caminho | Identificador |
|---|---|
| `powerbi/dashboard_adventureworks.pbix` | 2.904.719 bytes; SHA-256 `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c`; blob Git `103b3bc6` |
| `powerbi/` | árvore Git `72e90a67d5c41ec390df96c87f443583051bf3b9` |
| `auxiliares/fontes_de_edicao/powerbi/` | árvore Git `9dcb1eb2f1a73b7ddbc96a242173237d7d2ee233` |
| `auxiliares/fontes_de_edicao/design_marco17/` | árvore Git `9a54e95ead317724e2f2ac4e5bbd40796a475d34` |
| `auxiliares/capturas/marco17/` | árvore Git `aa4dbb9f556ceef8f20baca949077daab987c045` |
| `auxiliares/auditoria_marco17.md` | blob Git `a25b59cd` |
| `auxiliares/verificacoes_marco17.json` | blob Git `6faccff5` |
| `auxiliares/consultas_marco17.json` | blob Git `0b8fbcfa` |

Para repetir a conferência em qualquer commit: `git rev-parse HEAD:powerbi` e os demais caminhos devem devolver os mesmos identificadores.

## Estado das tarefas e dos 22 pontos

Somente a integração foi feita. A matriz dos 22 pontos continua a da [auditoria do Marco 14](../auditoria_marco14.md): 16 comprovados, cinco parciais (10, 13, 14, 16 e 21) e um pendente (20). Nenhum ponto foi reavaliado neste checkpoint.

## Ambiente (sem segredos)

- Windows 11, sem privilégios de administrador; Git, Python 3.14, Docker Desktop (parado na coleta), Word e LibreOffice disponíveis. DBeaver não foi localizado nos caminhos usuais.
- Portas 5433 (PostgreSQL do projeto) e 8080 (Airflow) fechadas na coleta, porque o Docker estava parado. Nenhum serviço foi iniciado neste checkpoint.
- `.env` local presente e ignorado pelo Git; `data/` local presente e ignorada.
- 25,7 GB livres em disco; 7,7 GB de memória, o que recomenda um conjunto de contêineres por vez.

## Pendências manuais

- Publicar a `main`: a `origin/main` continua em `ec5c475` e a `main` local está 7 commits à frente. A nova branch remota contém toda a base aprovada.
- A branch remota `feat/marco17-redesign-dashboard` só deve ser apagada depois que a `origin/main` contiver `7f73d11`.

## Próximos passos

1. Checkpoint 01: ler DAG, SQL, Compose, scripts, README, artigo e auditorias; atualizar a leitura dos 22 pontos e fechar o plano técnico.
2. Checkpoint 02: reproduzir em banco descartável os dois limites confirmados no Marco 14 (data igual à marca e commit tardio) e decidir a correção mínima da extração incremental.

## Riscos e critério de avanço

- Risco: confundir a `main` local integrada com a `main` remota ainda antiga. Mitigação: este registro e `pendencias.md`.
- Critério para seguir: PBIX com o hash aprovado, `7f73d11` ancestral da branch de trabalho e nova branch publicada. **GO** para o checkpoint 01.
