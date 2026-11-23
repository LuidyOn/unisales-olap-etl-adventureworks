# Pendências do Marco 18

Lista única e atual. Itens resolvidos saem daqui e ficam registrados no checkpoint correspondente.

## Dependem do aluno

| Pendência | Por quê | Como resolver |
|---|---|---|
| Publicar a `main` | A `origin/main` está em `ec5c475`; a `main` local já contém o Marco 17 (`7f73d11`). O envio da `main` não foi autorizado nesta etapa. | No GitHub Desktop, selecionar `main` e usar **Push origin**; ou `git push origin main`. |
| Apagar a branch remota `feat/marco17-redesign-dashboard` | Só é seguro depois que a `origin/main` contiver `7f73d11`. | Depois do item anterior: `git push origin --delete feat/marco17-redesign-dashboard`. |
| Acesso do professor ao repositório | O repositório é privado; acesso anônimo retornava 404 na auditoria do Marco 14. | Convidar o professor como colaborador ou decidir a visibilidade, depois de revisar o histórico. |
| Estudo e defesa oral de cerca de cinco minutos | Compreensão e ensaio não são verificáveis por teste. | Usar o guia de estudo que será preparado no checkpoint 05. |
| Envio ao AVA | Decisão e ação do aluno. | Após a homologação final. |

## Bloqueios técnicos

Nenhum até o checkpoint 00.

## Próximos passos do desenvolvimento

1. Diagnóstico do estado atual e plano técnico (checkpoint 01).
2. Decisão e testes da extração incremental (checkpoint 02).
3. Evidências reais, DBeaver e diagrama (checkpoint 03).
4. Artigo (checkpoint 04).
5. Guia de estudo, regressão e homologação (checkpoint 05).
