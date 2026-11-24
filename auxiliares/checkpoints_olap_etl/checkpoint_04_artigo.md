# Checkpoint 04 — artigo revisado e renderizado

- Data: 23/11/2026, 21h10 (America/Sao_Paulo, UTC−3).
- Branch: `feat/marco18-finalizacao-olap-etl`. Base integrada: `7f73d11`. Commit técnico anterior: `b11bbfb`.
- Commit deste checkpoint: `git log -1 -- auxiliares/checkpoints_olap_etl/checkpoint_04_artigo.md`.

## Objetivo

Deixar o artigo fiel à versão final da ETL, com evidências atuais, dentro do modelo institucional e do limite de páginas, e conferi-lo renderizado.

## Arquivos alterados

| Arquivo | Mudança |
|---|---|
| `docs/artigo_olap_etl_adventureworks.docx` | Texto, tabela de execuções, três figuras novas, um quadro com trecho de SQL e acabamento. SHA-256 antes `9bc934df…da4501`; depois `365f0ebfc1cb8b540cf2ac5509c565aefd6dde222e10f661155efaf47682e22f` |
| `auxiliares/capturas/olap_etl/artigo_paginas_renderizadas.jpg` | Folha com as dez páginas renderizadas pelo Word |
| `auxiliares/README.md`, `auxiliares/checkpoints_olap_etl/` | Índices, este checkpoint e pendências |

Continua existindo um único artigo. Nenhum arquivo de execução mudou; PBIX e materiais do Marco 17 inalterados.

## Norma usada

O modelo `templateArtigodocx.docx` (Revista de Extensão UniSales), localizado neste computador, fora do repositório. O artigo foi conferido contra ele item a item:

| Regra do modelo | Situação |
|---|---|
| A4; margens 3 cm (superior e esquerda) e 2 cm (inferior e direita) | Atende |
| Arial 12, espaçamento simples, 6 pt depois, justificado, sem recuo | Atende |
| Título em negrito e caixa alta; título em inglês em itálico; autor sem negrito, com filiação em nota | Atende |
| Resumo em parágrafo único com no máximo 150 palavras; 3 a 5 palavras-chave | 148 palavras; cinco palavras-chave |
| Abstract e keywords | 139 palavras |
| Seções: introdução, revisão, metodologia, resultados e discussão, considerações finais, referências | Atende |
| Ilustrações com título acima, fonte abaixo, título em 12 e fonte em 10, sem ponto final, logo após a primeira menção | Atende nas quatro figuras, dois quadros e duas tabelas |
| Texto de tabelas e quadros em tamanho 10; tabela para números e quadro para texto | Atende |
| Referências em ordem alfabética, alinhadas à esquerda, com linha em branco entre elas | Atende; nove referências, todas citadas |
| Mínimo de 5 e máximo de 10 páginas | **10 páginas** |

Em 23/11 o guia geral de normalização da instituição ainda não tinha sido relido item a item. Isso foi feito em 24/11 e está na seção “Atualização de 24/11/2026”, no fim deste arquivo.

## O que mudou no conteúdo

1. **Resumo e abstract**: descrevem a extração nova (janela de um dia e descarte do que já está idêntico no DW).
2. **3.2**: registra que o modelo está em DBML e foi conferido com o catálogo. A fonte da Figura 1 deixou de citar a ferramenta, para valer também depois que o aluno trocar a imagem pela exportação do dbdiagram.io.
3. **3.3**: sem menção a marcos internos; explica por que comparar só por “maior que” perde registros; novo **Quadro 2** com o trecho resumido do SQL da extração; **Figura 2** (grafo com as seis tasks em sucesso) e **Figura 3** (log da extração) refeitas com a versão final.
4. **4.1**: **Tabela 1** refeita com as oito execuções de 23/11/2026 da pilha de teste, incluindo data igual à marca, alteração de dimensão, falha de validação e recuperação. O texto diz que é um ambiente de teste reconstruído a partir do repositório.
5. **4.2**: data dos indicadores atualizada; nova **Figura 4**, o script dos indicadores executado no DBeaver.
6. **4.3**: decisão técnica explicada com o achado dos dois valores de data (60.398 e 60.919 itens) e limites reescritos conforme o contrato do checkpoint 02.
7. **Acabamento**: itálico uniformizado nos termos estrangeiros, inclusive em seis parágrafos que o haviam perdido em edições anteriores; referência do Airflow no mesmo padrão das demais; data de acesso da referência do repositório atualizada; tabelas presas à própria fonte na quebra de página; duas linhas em branco duplicadas retiradas.

## O que saiu do texto

Registro do que foi removido, para o aluno decidir se quer algo de volta (o histórico Git guarda a versão anterior):

- A Tabela 1 antiga, com as oito execuções de 09/10 e 26/10/2026, e o parágrafo que as descrevia.
- As menções a “Marco 10” e “Marco 11” e a frase sobre o teste do agendador naquele marco.
- A descrição da comparação estrita com a marca.
- Em 3.3, o exemplo do produto renomeado (continua em 4.1) e a oração sobre scripts reexecutáveis (a frase sobre inicialização idempotente ficou).
- Em 3.4, a lista dos indicadores foi encurtada e a frase sobre o dashboard perdeu “conferidas sem divergência”.
- Em 4.3, “o cron diário foi configurado no Marco 10”.

Nenhuma referência bibliográfica, número de indicador ou resultado foi retirado.

## Números conferidos

Recalculados em 23/11/2026 no banco da pilha de teste, depois da execução 8, com consultas de leitura. Todos iguais aos do texto: subtotal do OLTP US$ 109.846.381,40 e receita do DW US$ 109.846.381,39; 3.830 pedidos e ticket de US$ 8.251,94 em 2023; 14.244 e US$ 3.065,98 em 2024; crescimento de 172,10% (Europa), 100,87% (Pacífico) e 13,92% (América do Norte); América do Norte com 67,31% em 2024 e 72,24% no período; vestuário e acessórios em 74,82% dos pedidos e 3,09% da receita; 635 lojas, 3,32% dos compradores e 73,27% da receita; desconto de 0,48%. As tabelas de clientes e de lojas têm, cada uma, uma única data de modificação.

## Verificações do arquivo

| Verificação | Resultado |
|---|---|
| Validação do XML contra o esquema do formato | Aprovada |
| Abertura e exportação para PDF no Microsoft Word | 10 páginas; 3.526 palavras |
| Conversão independente no LibreOffice | 10 páginas |
| Leitura de cada uma das dez páginas renderizadas | Feita; figuras e log legíveis, tabelas inteiras na página, sem texto cortado |
| Busca por “Marco”, “PlantUML”, “estrita” e pela data antiga | Nenhuma ocorrência |
| Ensaio de folga | Com uma frase a mais antes da Tabela 1, uma versão intermediária passava a 11 páginas; o texto foi reorganizado para fluir sem blocos empurrados e a última página ficou com cerca de 17 cm livres |

## Limites

- A paginação foi conferida no Word e no LibreOffice deste computador. Outra versão do Word ou outra fonte instalada pode mover linhas.
- A Figura 1 ainda é a anterior. A troca pela exportação do dbdiagram.io depende do login do aluno; depois dela é preciso conferir de novo o total de páginas.
- As execuções e a captura do DBeaver vêm da pilha de teste, e o texto diz isso.
- A leitura crítica final do texto e a conferência de nome, e-mail e instituição na nota de rodapé cabem ao aluno.

## Estado dos 22 pontos

Ponto 14 (artigo no padrão institucional): **comprovado** quanto a conteúdo, modelo, limite de páginas e renderização; resta a figura do dbdiagram.io e a revisão final do aluno. Demais pontos como no checkpoint 03.

## Próximos passos

Checkpoint 05: guia de estudo e defesa, matriz consolidada dos 22 pontos, regressão final e homologação.

## Riscos e critério de avanço

- Risco: o aluno editar o artigo e ultrapassar dez páginas. Mitigação: folga na última página e aviso em `pendencias.md`.
- Critério: artigo coerente com a DAG final, números conferidos, dez páginas renderizadas e lidas, arquivos protegidos inalterados. **GO** para o checkpoint 05.

## Atualização de 24/11/2026

Depois da homologação, as regras gerais de apresentação do guia institucional (*Guia de elaboração e normalização de trabalhos acadêmicos e de pesquisa*, 6ª edição, 2024, seção 1.2) foram lidas e comparadas com o artigo. O que já atendia: papel, margens, fonte, parágrafos, títulos de seção, ilustrações com borda, título acima e fonte abaixo, tabelas abertas nas laterais e quadros fechados. O que foi ajustado:

| Regra do guia | Ajuste |
|---|---|
| Número de página em Arial, tamanho 10 | Estava em Calibri 11; corrigido no rodapé |
| Texto de quadro em tamanho 10 | O trecho de SQL do Quadro 2 passou de 9 para 10; a fonte de largura fixa foi mantida para preservar o alinhamento do código |
| Forma completa antes da sigla | “*Database Markup Language* (DBML)” e “Tempo Universal Coordenado (UTC)”; “sem ler CSVs” virou “sem ler arquivos” |
| Expressões em língua estrangeira em itálico | Itálico também em *script*, *log* e *metadatabase* |

Outros acabamentos da mesma revisão:

- Cada referência fica inteira na mesma página.
- O Quadro 2 mostra a primeira das três condições de coerência (`gross_amount = order_qty * unit_price`), na ordem em que aparecem no código.
- O parágrafo que descreve as tasks, em 3.3, perdeu uma linha para dar folga à página mais cheia: saíram “resolvidos” (nomes de produto, cliente e território) e a enumeração “de bruto, desconto e líquido”, que virou “cálculos financeiros incoerentes”.
- Uma frase em 4.1 informa que as datas da marca na Tabela 1 seguem o relógio do banco, em UTC.

Estado depois da revisão:

| Item | Valor |
|---|---|
| SHA-256 do artigo | `e6a6cea66f1e25317826018d1de52ec2cfe6b20f93e77dfacbc7242dba02827c` |
| Páginas | 10 no Word e 10 no LibreOffice |
| Palavras | 3.535; resumo com 148 e abstract com 139 |
| Validação do XML contra o esquema | Aprovada |
| Folga | Cerca de 1 cm na página 5, a mais cheia; cerca de 14 cm livres na última página |
| Leitura das páginas renderizadas | Refeita nas dez páginas; folha atualizada em `auxiliares/capturas/olap_etl/artigo_paginas_renderizadas.jpg` |

Dois pontos do guia ficaram como estavam, por decisão registrada: as referências não usam os sinais `<` e `>` em volta dos endereços, como no exemplo mais recente do modelo do artigo e na norma atual da ABNT; e, entre uma ilustração e um título de seção, há uma linha em branco, não duas. O guia cita “Aluno” e “Orientador” na estrutura do artigo de conclusão de curso; este trabalho de disciplina lista só o aluno, e incluir o professor é decisão do aluno.
