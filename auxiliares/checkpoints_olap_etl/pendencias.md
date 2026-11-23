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
| Atualizar o ambiente real com a DAG nova | O ambiente real ainda executa a DAG anterior. | Depois de revisar a branch, atualizar o checkout usado pelo Docker e deixar a próxima execução rodar; com o DW íntegro ela não regrava nada. |
| Confirmar o enunciado formal | O texto original não está neste computador; a referência usada é o resumo de 26/10/2026 preservado no histórico. | Conferir no AVA se há exigência além das registradas no checkpoint 01. |

## Bloqueios técnicos

Nenhum até o checkpoint 02.

## Próximos passos do desenvolvimento

1. Evidências reais, DBeaver e diagrama (checkpoint 03).
2. Artigo (checkpoint 04).
3. Guia de estudo, regressão e homologação (checkpoint 05).
