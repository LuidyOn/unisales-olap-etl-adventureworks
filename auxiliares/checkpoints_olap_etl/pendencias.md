# Pendências da homologação do OLAP e ETL

Estado em 29/11/2026 após o [checkpoint 06](checkpoint_06_homologacao_pc_pessoal.md). Entrega prevista para 01/12/2026 às 18h, horário de São Paulo.

## Antes da entrega

| Ação | Estado e como resolver |
|---|---|
| Revisar o artigo e os dados de autoria | As dez páginas já foram conferidas no LibreOffice. O estudante faz a leitura final, confirma a nota de rodapé e o e-mail e confere o formato exigido no AVA. |
| Finalizar a Figura 1 | Falta a imagem do dbdiagram.io. A autorização de origem da ferramenta bloqueou a página. Abrir [o editor](https://dbdiagram.io/home), colar o [DBML conferido](../fontes_de_edicao/star_schema.dbml), posicionar a fato no centro e exportar PNG ou capturar o diagrama legível. Usar a conta própria se o site exigir login. Substituir só a imagem, ajustar para até 16 × 9,2 cm, identificar a fonte como dbdiagram.io e revisar a paginação. |
| Integrar e publicar a `main` | Aguardar a aprovação do estudante sobre a branch `feat/marco18-finalizacao-olap-etl`. No Marco 19, `main` local e remota foram observadas em `ec5c475`. |
| Confirmar acesso do professor | O link do artigo retornou 404 em consulta anônima. O Git autenticado confirmou o repositório. O estudante deve conceder e conferir o acesso do professor à versão integrada. |
| Enviar ao AVA | Ação do estudante após revisão, integração e confirmação do acesso. |

## Antes da defesa

- Estudar e ensaiar a explicação de cerca de cinco minutos com o [guia existente](../guia_estudo_defesa.md). O roteiro está pronto.
- Abrir o DBeaver Community e repetir a conferência deste computador em `localhost:5433`, banco `Adventureworks`, com os valores locais do `.env`. Executar `sql/03_kpis.sql` e `sql/04_validation.sql` em leitura. O checkpoint registra o bloqueio gráfico e a validação via `psql`.
- Se a interface do Airflow estiver disponível, abrir a execução `marco19_pc_pessoal_20261128_222827`, conferir e capturar as seis tarefas, o log de extração, a validação e a conexão com os segredos protegidos. As evidências gráficas atuais vêm dos testes isolados. Os logs e resultados do PC estão sintetizados no checkpoint.

## Conferências complementares

- Confirmar no AVA o enunciado formal e os dois nomes adicionais de variáveis mencionados pelo professor. A referência disponível é a transcrição histórica dos 14 requisitos e a [matriz atual](../matriz_22_pontos.md).
- Acompanhar a pontualidade diária das 06h com a versão atual e o computador ligado. A execução manual já foi homologada, com seis tarefas concluídas. A execução agendada observada no histórico iniciou depois do horário nominal.
- Se houver Excel disponível na máquina de revisão, abrir o [XLSX](../fontes_de_edicao/tabelas_artigo_olap_etl.xlsx) e conferir a exibição nativa. A fonte já foi conferida no runtime de planilhas e lida no Calc.
