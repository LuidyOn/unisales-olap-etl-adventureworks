# Pendências da homologação do OLAP e ETL

Estado em 29/11/2026 após o [checkpoint 07](checkpoint_07_refinamento_final_artigo.md). Entrega prevista para 01/12/2026 às 18h, horário de São Paulo.

## Antes da entrega

| Ação | Estado e como resolver |
|---|---|
| Revisar o artigo e os dados de autoria | O contato foi atualizado na nota da página 1, mantendo a referência ¹ e as dez páginas. O estudante faz a revisão final com a Figura 1 atualizada e confere o formato do AVA. |
| Finalizar a Figura 1 | Falta a imagem do dbdiagram.io. Uma permissão salva bloqueou a navegação pelo Codex. O estudante pode liberar o domínio ou enviar o arquivo exportado. Abrir [o editor](https://dbdiagram.io/home), colar o [DBML conferido](../fontes_de_edicao/star_schema.dbml), posicionar a fato no centro e exportar PNG ou capturar o diagrama legível. Usar a conta própria se o site exigir login. Substituir só a imagem, ajustar para até 16 × 9,2 cm, identificar a fonte como dbdiagram.io e revisar a paginação. |
| Integrar e publicar a `main` | Aguardar a aprovação do estudante sobre a branch `feat/marco18-finalizacao-olap-etl`. No Marco 19, `main` local e remota foram observadas em `ec5c475`. |
| Confirmar acesso do professor | O link do artigo retornou 404 em consulta anônima. O Git autenticado confirmou o repositório. O estudante deve conceder e conferir o acesso do professor à versão integrada. |
| Enviar ao AVA | Ação do estudante após revisão, integração e confirmação do acesso. |

## Estudo para a arguição

- O professor vai selecionar trechos do artigo e do código no GitHub para o estudante explicar. O [guia existente](../guia_estudo_defesa.md) apoia o estudo. O roteiro de cinco minutos e a conferência em DBeaver e Airflow são opcionais. A comprovação da execução real está no artigo e no [checkpoint 06](checkpoint_06_homologacao_pc_pessoal.md).

## Conferências complementares

- Confirmar no AVA o enunciado formal e os dois nomes adicionais de variáveis mencionados pelo professor. A referência disponível é a transcrição histórica dos 14 requisitos e a [matriz atual](../matriz_22_pontos.md).
- Acompanhar a pontualidade diária das 06h com a versão atual e o computador ligado. A execução manual já foi homologada, com seis tarefas concluídas. A execução agendada observada no histórico iniciou depois do horário nominal.
