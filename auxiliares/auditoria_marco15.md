# Marco 15 — KPIs, narrativa, design e homologação do dashboard

Coleta e edição em **22/11/2026**, fuso America/Sao_Paulo. Este relatório registra trabalho executado no Power BI Desktop **2.159.883.0**, consultas SQL somente de leitura, DAX no mecanismo local e conferências dos arquivos. O contrato acadêmico considerado é o enunciado transcrito no prompt fornecido pelo aluno; não houve acesso independente ao AVA nem redistribuição dos pontos da avaliação.

**Resultado:** o PBIX foi efetivamente alterado, salvo pelo Desktop e reaberto numa cópia idêntica com PostgreSQL e serviços Airflow parados. As quatro páginas e a exploração testada funcionaram com os dados incorporados. A entrega não depende do PBIP para abrir. O envio ao AVA continua sendo ação do aluno.

## A. Estado inicial e preservação

| Objeto | Estado encontrado |
|---|---|
| Git | `main`, HEAD `1f08aa813b06ee632f0cfaab908b1acbcbbdeaec`; árvore limpa; remoto `https://github.com/LuidyOn/unisales-olap-etl-adventureworks.git`; divergência 0/0 após fetch |
| PBIX inicial | 2.932.339 bytes; SHA-256 `8c5485f8923b35c928254469830630dcddb9c2a34c8ace6c94696492aa1c29dc` |
| Relatório | Quatro páginas 1280 × 720, ajuste à página; 67 visuais; nenhum oculto, pizza ou rosca |
| Modelo | Seis tabelas em Importação, quatro relacionamentos ativos muitos para um e filtro unidirecional; dez KPIs oficiais e seis medidas de apoio/controle |
| Editáveis | PBIP com 95 arquivos em `auxiliares/fontes_de_edicao/powerbi/`, sem cache versionado |
| Estrutura | 131 arquivos rastreados: 17 principais e 114 auxiliares |

O PBIX original e os editáveis foram copiados para área temporária antes da edição. O fluxo de trabalho partiu do PBIX com dados: o Desktop salvou um PBIP temporário com cache, as alterações externas foram aplicadas pelo **Desktop Bridge oficial**, e o Desktop gerou o novo PBIX. Não houve edição binária improvisada do PBIX.

DAG, scripts de bootstrap/conexão, cinco SQLs, Compose, inicialização PostgreSQL, arquivos de configuração versionados e artigo foram preservados por SHA-256: **15 arquivos funcionais fora do escopo permaneceram iguais**. O artigo mantém o SHA-256 `9bc934df683a6bb67e867e84525ae70ef83ea42812ed2a0e5140288123da4501`. As contagens e resumos de conteúdo das sete tabelas em DW/staging/controle também permaneceram iguais antes/depois. Nenhuma ETL foi disparada pelo agente.

## B. Auditoria dos dez KPIs

### Definições, perguntas e decisão

O grão da fato é **um item de pedido**, identificado por `sales_order_detail_id`: 121.317 linhas. Receita é o valor dos itens após desconto; não é lucro nem o total do cabeçalho acrescido de frete/impostos. Moeda de apresentação: US$. A coluna calculada mensal acrescentada ao modelo não muda esse grão.

As fórmulas SQL abaixo identificam as expressões de [sql/03_kpis.sql](../sql/03_kpis.sql). A consulta oficial é global. Nos testes segmentados foram aplicados os mesmos predicados de ano, produto, território e cliente às linhas do numerador e do universo de comparação. As medidas DAX reais estão reproduzidas no apêndice e nos TMDL versionados.

| Nº | Definição e pergunta de negócio | Fórmula SQL / DAX real | Decisão e diferença |
|---|---|---|---|
| 01 | Receita líquida dos itens selecionados. Qual é a escala das vendas? | SQL 1: `ROUND(SUM(net_amount),2)`; DAX `Receita Líquida = SUM(fact_sales[net_amount])` | **Manter.** Correta antes/depois. Título com US$ e série mensal inteira visível. Total US$ 109.846.381,39. |
| 02 | Pedidos distintos que contêm itens do recorte. Quantos pedidos geraram essa receita? | SQL 2: `COUNT(DISTINCT sales_order_id)`; DAX `Total de Pedidos = DISTINCTCOUNT(fact_sales[sales_order_id])` | **Manter.** 31.465 pedidos; não confundir com 121.317 linhas. Pedidos em recortes de produto não são somáveis entre categorias. |
| 03 | Soma das quantidades dos itens. Qual foi o volume vendido? | SQL 3: `SUM(order_qty)`; DAX `Itens Vendidos = SUM(fact_sales[order_qty])` | **Manter.** 274.914 unidades. Não mede número de SKUs nem valor econômico comparável entre produtos heterogêneos. |
| 04 | Receita do recorte por pedido distinto presente nele. Como varia o valor médio por pedido? | SQL 4: `ROUND(SUM(net_amount)/COUNT(DISTINCT sales_order_id),2)`; DAX `Ticket Médio = DIVIDE([Receita Líquida],[Total de Pedidos])` | **Manter/refinar apresentação.** US$ 3.491,07 global. A escala monetária foi separada da contagem de pedidos. Com filtro de produto, a medida representa a receita selecionada por pedido, não a cesta completa. |
| 05 | Descontos absolutos concedidos nos itens. Qual foi o valor da concessão comercial? | SQL 5: `ROUND(SUM(discount_amount),2)`; DAX `Desconto Total = SUM(fact_sales[discount_amount])` | **Manter como oficial.** US$ 527.507,93. A taxa efetiva foi preservada e identificada como apoio, sem substituição silenciosa. |
| 06 | Compradores distintos presentes na fato e no período. Qual é o alcance entre clientes compradores? | SQL 6: `COUNT(DISTINCT customer_key)`; DAX `Clientes Distintos = DISTINCTCOUNT(fact_sales[customer_key])` | **Manter.** 19.119. Não é a carteira inteira cadastrada; não somar compradores de anos ou categorias sobrepostos. |
| 07 | Receita de um ano completo dividida pela do anterior completo, menos 1. Como 2024 evoluiu sobre 2023? | SQL 7: CTEs `meses`/`receita`, `CASE` com 12 meses nos dois anos e `(r.receita_liquida/a.receita_liquida-1)*100`; DAX real usa `SELECTEDVALUE`, `REMOVEFILTERS(dim_date)` e teste de cobertura/denominador positivo | **Manter/refinar escopo.** +38,18%. Cartão e sazonalidade fixam 2024/2023, ignoram Ano e respeitam Grupo/Tipo. Anos parciais ficam sem crescimento anual. Pacific/Loja não tem comparação anterior válida: DAX fica vazio. |
| 08 | Receita da categoria/subcategoria/produto dividida pela receita do conjunto selecionado. Como se distribui o portfólio? | SQL 8: `SUM(f.net_amount)*100/SUM(SUM(f.net_amount)) OVER ()`; DAX `DIVIDE([Receita Líquida],CALCULATE([Receita Líquida],ALLSELECTED(dim_product)))` | **Manter/refinar interpretação.** Bikes 86,17% na base completa. Títulos/matriz indicam `% do recorte`; hierarquia preservada, sem apresentar 100% de uma categoria isolada como achado de concentração global. |
| 09 | Receita do território/grupo dividida pela receita dos territórios selecionados. Onde a receita se concentra? | SQL 9: divisão pelo total da janela; DAX `DIVIDE([Receita Líquida],CALCULATE([Receita Líquida],ALLSELECTED(dim_territory)))` | **Manter/refinar abertura.** Southwest 22,02% global. O gráfico abre nos dez territórios; Grupo → Território continua disponível. Europe selecionada gera distribuição interna, não uma barra inicial isolada de 100%. |
| 10 | Receita dos cinco produtos de maior receita dividida pela receita dos produtos selecionados. Quanto do faturamento depende dos líderes? | SQL 10: cinco primeiras linhas por receita; sua participação acumulada final equivale à concentração. DAX real usa `TOPN`, `ALLSELECTED(product_name)`, `SUMX` e `DIVIDE` | **Manter/refinar desempate.** 17,28% global. Cartão e ranking agora usam o mesmo TOP N: receita DESC, nome ASC. Até cinco produtos com receita visível. Os 266 nomes do modelo são distintos. |

### Pontuação crítica dos indicadores

Notas de 0 a 5, com 5 como melhor resultado: **U** utilidade gerencial; **N** não redundância; **R** relevância para AdventureWorks; **H** capacidade de contar uma história; **F** robustez aos filtros; **I** segurança de interpretação (5 = menor risco); **D** disponibilidade dos dados. São avaliações técnicas desta auditoria, não notas do professor nem uma alegação de conjunto ótimo universal.

| KPI | U | N | R | H | F | I | D | Justificativa e limite principal |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 01 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | Base financeira das análises; precisa explicitar moeda e diferença entre receita e lucro. |
| 02 | 5 | 4 | 5 | 5 | 4 | 4 | 5 | Explica volume de transações além de receita; contagem distinta não é aditiva entre produtos. |
| 03 | 4 | 4 | 5 | 4 | 5 | 4 | 5 | Mede unidades, dimensão diferente de pedidos; mistura itens de preços e naturezas diferentes. |
| 04 | 5 | 4 | 5 | 5 | 4 | 3 | 5 | Complementa pedidos e receita; média ponderada pelo conjunto de pedidos, sensível ao mix e ao recorte de produto. |
| 05 | 4 | 4 | 5 | 4 | 5 | 4 | 5 | Quantifica concessão em US$; sozinho não permite comparar intensidade entre carteiras de tamanhos diferentes. |
| 06 | 4 | 4 | 5 | 4 | 4 | 4 | 5 | Diferencia alcance e frequência; comprador distinto depende do período e não mede retenção. |
| 07 | 5 | 5 | 5 | 5 | 4 | 4 | 5 | Comparação anual útil com cobertura controlada; apenas um par de anos completos nesta base. |
| 08 | 5 | 5 | 5 | 5 | 4 | 3 | 5 | Expõe dependência de Bikes; denominador deve acompanhar o contexto, inclusive drill e seleção. |
| 09 | 5 | 5 | 5 | 5 | 4 | 3 | 5 | Expõe concentração geográfica; não informa participação de mercado ou potencial regional. |
| 10 | 4 | 5 | 5 | 5 | 4 | 4 | 5 | Acrescenta concentração em produtos à visão de categorias; ranking muda sob filtros e não demonstra risco de ruptura. |

**Desconto absoluto versus taxa efetiva:** o total mede US$ concedidos; `Taxa de Desconto = Desconto Total / Receita Bruta` mede intensidade relativa, 0,477928% global. Não é média simples das frações de desconto dos itens. A dupla responde perguntas diferentes; trocar o KPI 05 não trouxe ganho suficiente para romper a consistência com o SQL/artigo. Ficaram dez oficiais e a taxa como apoio explícito.

**Defesa dos denominadores 08/09/10:** sem filtros, os universos coincidem com a base completa. Com segmentadores ou seleção proveniente de outro visual, passam ao recorte externo correspondente. `ALLSELECTED` retira os agrupamentos de linha/coluna do visual e preserva o contexto selecionado; não é uma medida automática de percentual de cada pai da hierarquia. No próximo nível, deve-se interpretar o conjunto realmente selecionado, não presumir total geral. O drill foi restringido ao próprio visual para não alterar silenciosamente os cartões.

Exemplos efetivamente conferidos: em 2024/Europe/Loja, France 42,79%, United Kingdom 35,33% e Germany 21,88% somam o recorte; em Accessories, a categoria isolada vale 100%, Helmets representa 38,05% desse conjunto e o TOP 5 soma 65,01%. Ao selecionar Bikes na barra global, a barra de origem preserva sua comparação entre categorias, enquanto os demais visuais são filtrados para Bikes: a matriz passa a 100% e o cartão TOP 5 a 20,05%. Isso é mudança de universo, não erro nem novo insight global. Clicar novamente na barra desfaz a seleção.

O desempate do TOP 5 é preventivo: `TOPN` sem segunda ordenação pode incluir mais de cinco empatados, e `RANKX <= 5` não define necessariamente o mesmo conjunto. Não foi encontrada divergência nos onze recortes reais da bateria inicial; seus resultados financeiros foram preservados. Não foi inserida uma venda fictícia para provocar empate. O ranking agora usa exatamente a mesma expressão `TOPN` do cartão, com desempate determinístico.

Não foram incluídos lucro, margem, custo, estoque disponível, meta, devolução, previsão, conversão ou participação de mercado: o DW não fornece os dados necessários. Não houve importação de outro dataset.

## C. Auditoria da narrativa

Todos os textos laterais permanecem **fixos, da base completa**, com essa condição em destaque nas quatro páginas e também no cabeçalho. Os gráficos/cartões mostram o recorte selecionado, com a exceção temporal explícita do KPI 07/sazonalidade. Observações, sugestões condicionais, atenção e instrução de exploração foram separadas. A formulação dos achados foi encurtada e aumentada de 9–9,5 pt para 10,5 pt no corpo principal.

| Alegação/risco encontrado | Fonte e escopo verificados | Conclusão autorizada e correção |
|---|---|---|
| Escala do negócio | Soma/distintos na fato, sem filtros: US$ 109.846.381,3872; 31.465 pedidos; 274.914 unidades; 19.119 compradores | Apresentação arredondada para centavos ou milhões; não somar distinct counts de recortes. |
| Datas e anos parciais | `dim_date`: 30/05/2022 a 29/06/2025; 2022 com oito meses, 2025 com seis; 2023/2024 com doze | Anos parciais foram identificados no texto, subtítulo e barras neutras. Não se compara a queda de total anual entre coberturas diferentes. |
| Crescimento com menor ticket | 2023: US$ 31.604.921,94, 3.830 pedidos, ticket US$ 8.251,94; 2024: US$ 43.671.889,49, 14.244 pedidos, ticket US$ 3.065,98 | Coexistência observada e crescimento de 38,18%; não foi atribuída causa ao volume, ao mix ou ao desconto. |
| “Junho de 2025 não é queda” | Junho/2025 tem US$ 47.491,55, apenas Accessories/Clothing, e encerra a extração | Afirmação categórica retirada. O mês baixo exige cautela sobre cobertura, sem provar causa nem ausência de queda real. Não foi extrapolado o restante do ano. |
| “Reforçar estoque para junho e julho” | Junho é o maior mês de receita em 2023 e 2024; julho é terceiro em 2023 e segundo em 2024 | Mudou para investigar demanda/disponibilidade em fonte operacional antes de planejar capacidade ou estoque. Dois anos observados não constituem previsão confiável. |
| Bikes e líderes | Receita Bikes US$ 94.651.172,6987 = 86,166855% global; soma do TOP 5 = 17,275491% | Investigação de dependência do portfólio, sem inferir margem ou ruptura. “Todos Mountain-200” ficou apenas na narrativa global, não no subtítulo dinâmico do ranking. |
| Intensidade de desconto | US$ 527.507,9262 divididos pela receita bruta = 0,477928%; somas dos itens, sem filtros | 0,48% da receita **bruta**, não da líquida. Não foi anunciada relação causal entre desconto e crescimento. |
| Concentração regional | North America 72,240305% e Southwest 22,016756% na base completa | Sugere investigar concentração da receita; não mede população, investimento regional ou market share. |
| Loja versus Pessoa | 635 compradores Loja / 19.119 = 3,321303%; receita Loja US$ 80.487.704,1665 = 73,272968%; tickets US$ 21.147,58 / US$ 1.061,45 | Sugere investigar contas e segmentos; não implica lojas igualmente valiosas, lucro maior ou abandono de pessoas físicas. São compradores classificados como Loja na base. |
| Texto global versus gráfico filtrado | Teste real 2024/Europe/Loja e teste Accessories | Distinção de escopo visível; o texto não finge se recalcular. Não foi introduzida narrativa generativa nem uma síntese dinâmica instável. |

Os resultados numéricos, predicados SQL e consultas DAX adicionais dos testes estão em [verificacoes_marco15.json](verificacoes_marco15.json). As cifras editoriais foram confrontadas com SQL e DAX, não somente com textos históricos.

## D. Design e alterações reais por página

Identidade preservada: logomarca Salesiano real, Segoe UI, azul `#2857A4`/`#1B3C73`, vermelho `#ED3239` como acento e seleção de navegação, fundos claros e os quatro PNGs existentes. Não foram geradas imagens imitativas de dados nem acrescentados efeitos decorativos.

| Página | Implementação validada |
|---|---|
| 1. Visão executiva | Quatro cartões principais. Eixo mensal contínuo usa `dim_date.InicioMes`, primeiro dia de cada mês, com os **38 meses** na tela sem rolagem horizontal. Gráfico inferior mantém Ano → Trimestre → Mês. Barras de 2022/2025 em cinza e cobertura explícita. O drill foi testado em 2024, trimestre e meses, retorno e isolamento em relação aos cartões. |
| 2. Evolução das vendas | Cartão de crescimento com anos fixos e exceção ao filtro Ano declarada. A sazonalidade passou a filtrar **realmente só 2023 e 2024** e também ignora Ano. O antigo combo de pedidos/ticket foi substituído por dois gráficos de colunas, com contagem e US$/pedido separados. O ticket não usa unidade “Mi”. A tabela mostra cobertura, receita, receita anterior e variação, sem rolagem inicial. |
| 3. Produtos e categorias | Nome inequívoco do KPI 10, denominador no subtítulo, ranking dinâmico e desempate comum ao cartão. Taxa explicitamente rotulada “Apoio”. Categoria local identificada. Matriz reduzida de seis para cinco colunas visíveis ao retirar o desconto absoluto redundante; mantém receita, percentual, unidades, taxa e expansão de subcategoria. Rótulos de barras fora das barras, inclusive em Accessories. |
| 4. Territórios e clientes | Abre nos dez territórios, mantendo drill para grupos. Os dez nomes/valores e as duas linhas Loja/Pessoa ficam visíveis. Tabela territorial passou de sete para cinco colunas: território, receita, percentual do recorte, pedidos e ticket. Grupo duplicado e clientes duplicados foram retirados; a tabela de segmentos mantém compradores e ticket, com receita já no gráfico acima. |

A estrutura final tem **68 visuais**: 17, 17, 19 e 15 por página. Cartões principais, contando o apoio: **4, 2, 3 e 0**; existe ainda um cartão técnico de carga incorporada por página. Não há pizza, rosca, mapa artificial, gauge, visual oculto ou sobreposição de contêineres. O único visual novo é o gráfico separado do ticket, com função analítica definida.

Filtros gerais Ano/Grupo/Tipo permaneceram nas mesmas posições e sincronizados; Categoria ficou local. O botão passou a se chamar **“Limpar segmentadores”**, pois não desfaz seleção de pontos nem nível de drill. Sua ação foi testada com teclado no Desktop: selecionar o botão e Ctrl+Enter; o uso normal com mouse é Ctrl+clique. A navegação lateral também foi acionada por Ctrl+Enter depois de selecionar a opção. Clique em uma barra filtra explicitamente os demais visuais de dados; o drill detalha só o próprio gráfico. As comparações temporais fixas da página 2 não recebem seleção de pontos de outros gráficos.

Controles, indicadores e visuais de dados/narrativas têm texto alternativo: **55 objetos**. Todos os 68 objetos receberam ordem de tabulação única por página, priorizando navegação, segmentadores e recuperação. Os 13 restantes são títulos, rodapés e rótulos de seção; não foram fingidos 68 textos alternativos. A navegação completa com leitor de tela não foi homologada.

Pares de contraste calculados: texto `#1F2933`/branco **14,76:1**; cinza `#5B6675`/branco **5,83:1** e sobre `#EAF0F9` **5,09:1**; azul escuro sobre azul claro **9,45:1**; branco sobre azul principal **7,02:1**. Todos os pares normais examinados superam 4,5:1. O vermelho da marca é acento, não texto normal. Isso não é certificação integral de acessibilidade.

## E. Validações efetivamente executadas

### Integridade e equivalência

| Teste | Resultado e limite |
|---|---|
| SQL × DAX inicial | 312 comparações em onze recortes: todos, 2023, 2024, Loja, Pessoa, Europe, Pacific, Bikes, 2024/Europe/Loja, 2023/Pacific/Pessoa/Bikes e 2024/Components/Loja. Zero divergências no alcance testado. |
| Regressão depois da edição | Mesmos resultados, anos, partições e relacionamentos do modelo antes/depois; medidas TOP 5 refinadas preservaram os valores nesses casos. |
| Filtros externos DAX | `SUMMARIZECOLUMNS` com `TREATAS` conferiu territórios de 2024/Europe/Loja e os cinco Accessories; complementa a bateria inicial sob `CALCULATETABLE`, cujo uso isolado não prova toda semântica de `ALLSELECTED`. |
| Crescimento | Comparados os quatro anos/coberturas e cinco combinações Grupo/Tipo com comparação válida. Pacific/Loja foi verificado vazio por falta de comparação anterior válida; não foi apresentado crescimento infinito ou zero inventado. |
| Total de comparações | **338**, incluindo 26 adicionais: cinco crescimentos por segmento, dez valores/participações do TOP 5 Accessories, seis valores/participações territoriais externas, concentração Accessories e quatro anos. Zero divergências. Não foram somadas novamente as repetições offline para inflar esse número. |
| Precisão | Tolerância monetária 0,00005, pois o modelo usa moeda de quatro casas; razões até 1e-8. Apresentação em centavos pode arredondar, sem confundir erro de exibição com erro de cálculo. |
| Linhas/datas/modelo | Fato 121.317; data 1.124; produto 266; cliente 19.119; território 10; controle 1. Seis partições Import, quatro relacionamentos ativos. Colunas em estado Ready; `InicioMes` confere com YEAR/MONTH dos 1.124 dias. |
| Dados e conexões | Conexões e partições de origem mantidas; a hora incorporada continua **26/10/2026 18:19 UTC**. Não foi feita atualização de dados para aparentar frescor. O conteúdo de vendas foi confrontado com o DW atual; “Carga incorporada” não é um monitor ao vivo. |
| Correspondência PBIP/PBIX | As **75 definições JSON** do relatório dentro do PBIX coincidem semanticamente com o PBIP versionado. As 16 expressões DAX, metadados e resultados do PBIX reaberto coincidiram com o modelo de trabalho. |
| PBIX real | ZIP/CRC íntegro; `DataModel` presente com **2.840.491 bytes**. O Desktop atual gravou PBIR incorporado em `Report/definition/`, não o antigo `Report/Layout`; isso foi verificado sem exigir indevidamente a estrutura histórica. |

### Interação e aparência no Desktop

Foram executados: seleção Ano=2024; combinação Europe e Loja; mudança de página mantendo os três filtros; navegação pelas abas e pelo navegador lateral; limpeza dos gerais; Categoria=Accessories; TOP 5 recalculado; confirmação de que Categoria não afeta a página 1; limpeza local; seleção/deseleção de Bikes na barra; drill de tempo até mês e retorno; Categoria → Subcategoria → Produto e retorno; expansão/recolhimento da matriz; Território → Grupo → Território. Depois da correção do alcance do drill, o drill temporal foi repetido e os quatro cartões permaneceram globais.

Exemplo combinado realmente exibido: 2024/Europe/Loja = **US$ 6.322.513,15**, **295 pedidos**, ticket **US$ 21.432,25**, crescimento 2024/2023 de **210,76%** para esse Grupo/Tipo. Selecionar só Europe, antes de Loja, exibiu crescimento **172,10%**. Esses números não foram confundidos com os 38,18% globais da narrativa.

Inspeção em janela aproximadamente 1706 × 826/885, ajuste 84–86%, e maximizada 1920 × 1030, ajuste 103%. Durante o Performance Analyzer o ajuste chegou a 53% por causa do painel; isso é condição da medição, não tamanho recomendado de leitura. Não foi simulada uma homologação específica em 1366 × 768 nem em outro computador. Detalhes com muitas subcategorias/produtos podem ter rolagem no drill; as quatro páginas iniciais não exigem essa rolagem para sua tese principal.

### Desempenho medido

Uma coleta no Performance Analyzer do Desktop, com cache aquecido: página 1 por **Atualizar visuais** do painel (não atualização da fonte) e páginas 2–4 por navegação. Tempos de ciclo de vida dos visuais, que podem executar em paralelo:

| Página | Visuais coletados | Menor | Mediana | Maior |
|---|---:|---:|---:|---:|
| 1 | 17 | 347 ms | 450 ms | 893 ms |
| 2 | 17 | 191 ms | 477 ms | 1.221 ms |
| 3 | 19 | 218 ms | 572 ms | 1.077 ms |
| 4 | 15 | 262 ms | 539 ms | 1.014 ms |

Não se somam esses tempos como duração da página. Não houve benchmark anterior equivalente, teste de abertura fria ou de outro hardware: **não se alega ganho percentual de desempenho**. O JSON versionado guarda o resumo por visual; o log bruto/consultas internas ficou temporário.

### Prova offline e arquivo de entrega

Antes de parar serviços, zero runs/tasks ativos foram conferidos. Cinco serviços em execução foram registrados, parados sem remover volumes e a porta 127.0.0.1:5433 foi testada indisponível. O PBIX final foi copiado byte a byte e aberto em **outra instância do Desktop**, sem Atualizar e sem solicitar credenciais.

As quatro páginas foram vistas na GUI, os 312 casos e consultas DAX adicionais repetidos no modelo reaberto, e os resultados/16 medidas/seis partições/quatro relacionamentos permaneceram iguais. Na GUI offline foram testados Bikes, Accessories (TOP 5 65,01%), limpar, abas e navegação lateral. A cópia de homologação foi fechada **sem salvar os estados de teste**. O arquivo final não recebeu esses filtros.

Os cinco serviços voltaram a executar; PostgreSQL, API e scheduler ficaram saudáveis. A conexão Airflow foi conferida novamente: tipo/host/porta/banco esperados e credenciais correspondentes ao ambiente, sem expô-las; zero runs ativos. `docker compose start` também executou `airflow-init` como dependência e esta encerrou com êxito. A reexecução dessa dependência foi registrada; os arquivos ETL não foram editados e os resumos das sete tabelas analíticas continuaram iguais.

- Entrega: [powerbi/dashboard_adventureworks.pbix](../powerbi/dashboard_adventureworks.pbix).
- Tamanho: **2.948.885 bytes**.
- SHA-256: **`8ecfc19d76e6f622ad1080a255ff1e3a9d0b9616bee5dafd1c3c1c9a3435f76b`**.
- Abertura salva: página 1, segmentadores gerais Todos, Categoria Todos, níveis iniciais de exploração restaurados.
- Evidências reais: [página 1](capturas/marco15/pagina_1.png), [página 2](capturas/marco15/pagina_2.png), [página 3](capturas/marco15/pagina_3.png), [página 4](capturas/marco15/pagina_4.png), [Accessories offline](capturas/marco15/recorte_accessories.png).

As capturas foram produzidas pelo Desktop Bridge oficial e confrontadas com a GUI. Uma captura ampliada inicial omitiu um cabeçalho de texto da página 2; foi substituída pela recaptura da página já ativa, confirmada em escala 1 e 1,5. Não houve desenho de gráficos falsos ou retoque para inventar evidência.

### Esquemas e alcance da validação

Antes da aplicação externa, os arquivos PBIR foram validados com os esquemas oficiais disponíveis da Microsoft. Ao salvar nativamente, o Desktop atualizou dez visuais para **visualContainer 2.14.0**; esse endereço e o correspondente no repositório oficial retornaram HTTP 404 na coleta. As 75 definições passaram na validação estrutural disponível, usando 2.12 para a estrutura compatível desses dez, com normalização do identificador **somente na memória do validador**. Os arquivos mantêm a versão nativa 2.14. O salvamento nativo também atualizou `definition.pbism` de 4.0 para 4.2 e o nível de compatibilidade do modelo de 1567 para 1606, além de reordenar medidas/metadados nos TMDL. Não foi feito downgrade artificial; recomenda-se Desktop atualizado no computador de avaliação.

Portanto: **65 arquivos com seus esquemas disponíveis; dez com conferência de compatibilidade estrutural 2.12 e aceitação/renderização pelo Desktop, sem alegar validação integral contra um esquema 2.14 indisponível**. Todas as páginas e cálculos foram efetivamente abertos, aplicados e salvos. A indisponibilidade pública do esquema não foi disfarçada como aprovação integral de contrato.

### Avaliação antes/depois, 0–5

Avaliação técnica fundamentada na inspeção e nos testes, sem substituir a nota acadêmica. “Não medido” não foi convertido em zero nem numa melhoria fictícia.

| Critério | Antes | Depois | Fundamento e limite |
|---|---:|---:|---|
| Relevância dos KPIs | 4,5 | 4,5 | Conjunto preservado; apoio ao desconto melhora contexto, sem fabricar ganho por trocar indicador. |
| Integridade analítica/apresentação | 3,5 | 4,5 | Cálculos já corretos nos recortes iniciais; séries parciais indevidas, escala do combo e regra de desempate foram corrigidas. Contextos não testados não são prova universal. |
| Storytelling sem locução | 3,0 | 4,5 | Retiradas afirmações categóricas/causais, sugestões condicionais, escopo fixo inequívoco; texto continua global, não dinâmico. |
| Hierarquia visual | 4,0 | 4,5 | Quatro teses preservadas; separação das escalas, títulos mais curtos, apoio identificado. |
| Legibilidade | 3,0 | 4,0 | Série inteira, fontes maiores, tabelas simplificadas e dez territórios visíveis; detalhes extensos em drill ainda podem rolar. |
| Consistência | 4,0 | 4,5 | Mesmos filtros, grade, cores e seções; exceções temporais explícitas. |
| Interatividade | 3,5 | 4,5 | Filtros, recuperação, navegação e hierarquias testados; drill isolado evita propagação inesperada. Limpar não restaura drill/seleções, como o nome/ajuda informam. |
| Desempenho | Não medido | 4,0 | Coleta real até 1,221 s por visual com cache aquecido; sem comparação anterior e sem promessa sobre outro hardware. |
| Acessibilidade | 3,0 | 4,0 | Contraste, 55 textos alternativos e ordem de tabulação; leitor de tela não testado. |
| Portabilidade offline | Não homologada neste marco antes da edição | 5,0 no ambiente testado | PBIX reaberto em nova instância com dados/serviços indisponíveis, filtros e navegação funcionais; outro PC/versão não testado. |

## F. Git, estrutura e pendências

Mudanças limitadas ao PBIX, fontes de edição Power BI e documentação/evidências deste marco. Os novos auxiliares são este relatório, o JSON de verificações, cinco capturas e o visual separado do ticket dentro do PBIP. **139 arquivos finais**, sendo 17 principais e 122 auxiliares; o PBIP passa a 96 arquivos. A árvore completa está no [README dos auxiliares](README.md).

DLLs, executáveis, geradores de edição, cópias temporárias de PBIX, cache `.abf`, `.pbi`, configurações locais, log bruto de desempenho e bibliotecas de validação não entram no Git. O inventário de portabilidade do Marco 13 continua histórico: seus hashes descrevem aquela coleta, não a versão evoluída do PBIP no Marco 15.

Revisão de segurança antes dos commits: 139 arquivos e 259 conteúdos, incluindo entradas ZIP de PBIX/DOCX, examinados contra os cinco valores secretos locais em UTF-8/UTF-16 e padrões de tokens GitHub/chaves privadas; zero ocorrências. `.env`, dados locais e caches não estão na árvore de entrega. Não é garantia universal de ausência de qualquer segredo; o histórico já publicado não foi reescaneado neste marco.

Commit técnico do dashboard: `2838bb908efcef833f8d9c01e57d5259a85d6d7f` — 82 arquivos, incluindo PBIX e fontes correspondentes.

Os commits e a confirmação posterior ao push são informados na resposta de entrega, obtidos depois de criá-los; não se inseriu um SHA autorreferente inventado. O push só é feito após revisão dos arquivos/segredos e conferência da sincronização de `main`, sem force e sem alterar a visibilidade do repositório.

| Estado | Item e ação exata |
|---|---|
| **Executado e validado** | Alterações das quatro páginas; dez KPIs; DAX/SQL nos casos descritos; salvamento PBIX pelo Desktop; correspondência PBIP/PBIX; prova offline; restauração dos serviços. |
| **Implementado, validação específica limitada** | Textos alternativos/ordem de tabulação: não foi feita homologação com leitor de tela. PBIR 2.14: limite do esquema público descrito acima. Não são apresentados como testes integrais concluídos. |
| **Manual — entrega acadêmica** | No AVA, anexar **o PBIX de `powerbi/` com o hash acima** até 25/11/2026, 18h; conferir o comprovante. Nenhum envio ao AVA foi realizado pelo agente. Não há artigo nem defesa oral exigidos para este trabalho de dashboard. |
| **Manual — se usado outro ambiente** | Abrir uma cópia no computador de avaliação, preferencialmente Power BI Desktop atualizado. Arquivos salvos em versão atual não têm compatibilidade retroativa garantida; outro PC/versão antiga não foi testado. Não clicar Atualizar para simplesmente avaliar os dados incorporados. |
| **Opcional, não bloqueia esta entrega** | Homologar leitor de tela e medir abertura fria/outro hardware, caso esse grau de validação seja necessário. Os detalhes muito extensos continuam disponíveis por drill/rolagem. |
| **Fora deste marco** | Acabamento do artigo OLAP, diagrama/DBeaver e pendências dos 22 requisitos continuam no Marco 14; não foram iniciados nem considerados resolvidos por esta auditoria visual. |

## G. Aptidão para o AVA

**O PBIX está apto para envio ao AVA no alcance homologado:** dados presentes, quatro páginas em português, identidade Salesiano, dez KPIs oficiais, apoio identificado, nenhuma pizza/rosca, narrativa com escopo/limites, filtros e hierarquias funcionais. Não há edição manual do relatório necessária para corrigir um bloqueio encontrado. O aluno ainda precisa realizar a submissão e pode conferir o arquivo em outro computador; isso não foi alegado como já feito.

## Referências aplicadas

Pesquisa em fontes primárias; inspiração e regras foram aplicadas ao dataset existente, sem copiar um template nem importar dados de exemplos externos.

- [Microsoft: princípios de design](https://learn.microsoft.com/en-us/power-bi/create-reports/service-dashboards-design-tips): hierarquia, densidade, escalas e leitura inicial.
- [Microsoft: acessibilidade na criação](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-accessibility-creating-reports): contraste, texto alternativo e tabulação.
- [Microsoft: segmentadores](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-slicers) e [botão de limpar](https://learn.microsoft.com/en-us/power-bi/create-reports/buttons-apply-all-clear-all-slicers): sincronização e alcance da recuperação.
- [Microsoft: eixos](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-customize-x-axis-and-y-axis): eixo contínuo e unidades.
- [Microsoft: PBIP](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [edição externa](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-external-editing) e [Desktop Bridge](https://learn.microsoft.com/en-us/power-bi/developer/agentic/power-bi-desktop-bridge-overview): fluxo seguro entre definição editável e PBIX com dados.
- [Microsoft: Performance Analyzer](https://learn.microsoft.com/en-us/power-bi/create-reports/performance-analyzer): coleta real, distinta da atualização da origem.
- [SQLBI: ALL e ALLSELECTED](https://www.sqlbi.com/articles/all-vs-allselected-vs-allexcept-vs-removefilters/): interpretação dos denominadores sob contexto.
- [IBCS/SUCCESS](https://www.ibcs.com/IBCS/) e [NN/g: heurísticas de usabilidade](https://www.nngroup.com/articles/ten-usability-heuristics/): mensagem explícita, consistência, simplicidade e recuperação.

## Apêndice — medidas DAX reais da versão entregue

As definições abaixo são extraídas dos TMDL finais; não são pseudocódigo. As dez primeiras pertencem à pasta de KPIs; as demais são apoio/controle.

```dax
Receita Líquida = SUM ( fact_sales[net_amount] )

Total de Pedidos = DISTINCTCOUNT ( fact_sales[sales_order_id] )

Itens Vendidos = SUM ( fact_sales[order_qty] )

Ticket Médio = DIVIDE ( [Receita Líquida], [Total de Pedidos] )

Desconto Total = SUM ( fact_sales[discount_amount] )

Clientes Distintos = DISTINCTCOUNT ( fact_sales[customer_key] )

Crescimento Anual da Receita = VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )
VAR MesesAno =
    CALCULATE ( DISTINCTCOUNT ( dim_date[month] ), REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual )
VAR MesesAnoAnterior =
    CALCULATE ( DISTINCTCOUNT ( dim_date[month] ), REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual - 1 )
VAR ReceitaAno =
    CALCULATE ( [Receita Líquida], REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual )
VAR ReceitaAnoAnterior =
    CALCULATE ( [Receita Líquida], REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual - 1 )
RETURN
    IF (
        MesesAno = 12 && MesesAnoAnterior = 12 && ReceitaAnoAnterior > 0,
        DIVIDE ( ReceitaAno, ReceitaAnoAnterior ) - 1
    )

Participação na Receita (Categoria) = DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_product ) ) )

Participação na Receita (Território) = DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_territory ) ) )

Participação dos 5 Maiores Produtos = VAR Produtos = ALLSELECTED ( dim_product[product_name] )
VAR CincoMaiores = TOPN ( 5, Produtos, [Receita Líquida], DESC, dim_product[product_name], ASC )
RETURN
    DIVIDE (
        SUMX ( CincoMaiores, [Receita Líquida] ),
        CALCULATE ( [Receita Líquida], Produtos )
    )

Receita Ano Anterior = VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )
RETURN
    CALCULATE ( [Receita Líquida], REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual - 1 )

Meses com Venda = VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )
RETURN
    CALCULATE ( DISTINCTCOUNT ( dim_date[month] ), REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual )

Receita Bruta = SUM ( fact_sales[gross_amount] )

Taxa de Desconto = DIVIDE ( [Desconto Total], [Receita Bruta] )

Receita dos 5 Maiores Produtos = VAR Produtos = ALLSELECTED ( dim_product[product_name] )
VAR CincoMaiores = TOPN ( 5, Produtos, [Receita Líquida], DESC, dim_product[product_name], ASC )
RETURN
    IF (
        CONTAINS ( CincoMaiores, dim_product[product_name], SELECTEDVALUE ( dim_product[product_name] ) ),
        [Receita Líquida]
    )

Última Carga do DW = MAX ( etl_control[last_run_at] )
```
