# Checkpoint 07 — Refinamento do artigo

Revisão de 29/11/2026 na branch `feat/marco18-finalizacao-olap-etl`, a partir do commit publicado `22bb49a77e81800474337db0cc0d552dd73506b1`. A homologação técnica permanece registrada no [checkpoint 06](checkpoint_06_homologacao_pc_pessoal.md).

## Contato e revisão visual

- O [DOCX](../../docs/artigo_olap_etl_adventureworks.docx) recebeu o novo endereço em `word/footnotes.xml`. A autoria, a afiliação e a referência sobrescrita ¹ foram preservadas. Nenhuma outra parte do pacote DOCX mudou nesta revisão.
- A nova exportação do LibreOffice mantém dez páginas A4. A comparação com o PDF aprovado encontrou alteração visual só na linha do e-mail da página 1. As páginas 2–10 coincidem pixel a pixel, com o Quadro 1 na página 4, as Figuras 2 e 3 e o Quadro 2 na 5, as Tabelas 1 e 2 nas páginas 6 e 7, a Figura 4 na 8 e o endereço escrito e clicável do GitHub na última página. O PDF fica na saída local de revisão.
- A busca estruturada no conteúdo versionável examinou textos, metadados e os membros ZIP dos documentos e do PBIX. A inspeção das 102 imagens versionadas encontrou o contato anterior nas miniaturas do artigo. A [folha de conferência](../capturas/olap_etl/artigo_paginas_renderizadas.jpg) foi refeita a partir das dez páginas renderizadas desta revisão. O original produzido no Word foi preservado em `%LOCALAPPDATA%/AdventureWorks/salvaguarda-marco20/artigo_paginas_renderizadas_word_marco18.jpg` e no commit base. A configuração Git efetiva e os metadados de autor ou committer dos 64 commits alcançáveis no início continham o e-mail anterior. A identidade e o histórico foram preservados.
- A formatação da nota segue o documento e o guia aplicados no Marco 18. [Guia institucional UniSales](https://unisales.br/wp-content/uploads/2024/07/NOVO-GUIA-DE-ELABORACAO-E-NORMALIZACAO-DE-TRABALHOS-ACADEMICOS-E-DE-PESQUISA-29.05.pdf)

## Figura 1 no Marco 20

A permissão de origem salva no navegador do Codex recusou o acesso ao dbdiagram.io. A Figura 1 original de PlantUML e sua fonte permaneceram provisoriamente. O [DBML](../fontes_de_edicao/star_schema.dbml) foi reconferido com o DDL em cinco tabelas, 34 colunas e quatro relações, além das chaves e dos tipos. O catálogo real já foi conferido no Marco 19. A captura aprovada chegou para o adendo abaixo.

## Objetos aprovados e fontes para estudo

| Elemento | Formato e origem conferidos |
|---|---|
| Quadro 1, Tabelas 1 e 2 | Objetos nativos `w:tbl` no DOCX, com 7 × 4, 9 × 5 e 11 × 4 células incluindo os cabeçalhos. Conteúdo confrontado com as três abas do [XLSX de apoio](../fontes_de_edicao/tabelas_artigo_olap_etl.xlsx). O DOCX não tem planilha OLE incorporada. A operação histórica de inserção não pode ser determinada pelo arquivo. |
| Quadro 2 | Tabela nativa de uma célula, com texto editável. Resumo de [`SQL_EXTRACT`](../../dags/adventureworks_sales_dw.py#L40-L104). Junções e `GREATEST` nas linhas 60–72, inserção e projeção nas linhas 74–86, corte e `EXCEPT` nas linhas 87–103. A [task](../../dags/adventureworks_sales_dw.py#L277-L291) calcula e passa `lower_bound`. As marcações `[...]` indicam omissões. |
| Figura 2 | Grafo das seis tarefas em sucesso da execução 7 isolada. [Captura correspondente](../capturas/olap_etl/airflow_grafo_execucao7.png). |
| Figura 3 | Log de `extract_incremental` da execução 7 isolada, com três itens extraídos. [Captura correspondente](../capturas/olap_etl/airflow_log_extracao_execucao7.png). |
| Figura 4 | Tela do DBeaver em pilha isolada, com o resultado do KPI por território. A imagem incorporada coincide byte a byte com [esta captura](../capturas/olap_etl/dbeaver_kpi09_territorios.png). |

As Figuras 2 e 3 correspondem visualmente às capturas da execução 7. As versões incorporadas estão em outro enquadramento e resolução. A prova da execução local continua no texto do artigo e no checkpoint 06.

Para o estudo, o guia ainda usa a expressão “a base não tem custos”. O Marco 19 confirmou `production.product.standardcost` na origem. O artigo já registra a limitação do DW, que não carrega custos.

## Continuidade

A avaliação será por arguição sobre o artigo e o código no GitHub. O roteiro de cinco minutos fica como apoio opcional. O estudante ainda fará a leitura final, estudará o código, aprovará a integração da branch e confirmará o acesso do professor antes do envio ao AVA. [Pendências](pendencias.md)

DAG, SQL, PBIX, PBIP e XLSX de apoio preservados byte a byte. Os auxiliares permanecem versionados. SHA-256 do PBIX `15332d154825937e392de72e3c317a73c90d6bdeb7fc033d3bcc2d8f7acb663c`. SHA-256 da DAG `d6736df6f3e8595d302d67599e94cf7b07e43e42cba8b348f52a59e07d9644df`.

## Adendo do Marco 20.1 — Figura 1 definitiva

Em 29/11/2026, a Figura 1 foi substituída pela [captura original do dbdiagram.io](../capturas/olap_etl/figura1_dbdiagram.png), fornecida e aprovada pelo estudante. O PNG tem 1.209 × 806 pixels. Seus bytes foram preservados no arquivo versionado e na imagem incorporada ao DOCX. SHA-256 `ff89f845939ffd833fb09b9a14ff15ab986b75e8979a58a886716a9c18caec0b`.

A imagem mostra `dw.fact_sales` ao centro, quatro dimensões, 34 colunas e quatro relações conferidas com o [DBML](../fontes_de_edicao/star_schema.dbml). A fonte identifica elaboração própria e captura de tela do dbdiagram.io. A figura foi centralizada em 13,83 × 9,22 cm, com a altura anterior. No ensaio a 16 cm de largura, a Figura 3 passou para a página 6.

A renderização final manteve dez páginas A4. A comparação com o PDF aprovado encontrou diferenças só na Figura 1 e na fonte, na página 4. O Quadro 1 e a transição para a página 5 ficaram na mesma posição. Os demais componentes do DOCX, incluindo as Figuras 2 a 4 e a nota ¹ com o contato atualizado, permaneceram idênticos. A revisão pessoal e o estudo para a arguição seguem com o estudante. [Pendências](pendencias.md)
