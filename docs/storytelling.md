# Data storytelling — roteiro de apresentação com resultados reais

Todos os números abaixo foram obtidos por consultas aos dois Data Warehouses em 09/10/2026 (`sql/03_kpis.sql`, `sql/b3/03_kpis.sql` e `powerbi/conferencia_*.sql`). As interpretações se limitam ao que os dados mostram; não há afirmações de causa que a base não comprove.

## Parte 1 — AdventureWorks (vendas)

**Contexto.** A AdventureWorks é uma fabricante fictícia de bicicletas e acessórios. O DW cobre 31.465 pedidos e 121.317 itens vendidos entre 30/05/2022 e 29/06/2025, em dez territórios de três continentes. Moeda: dólar (valores do AdventureWorks). Os anos de 2022 (maio a dezembro) e 2025 (janeiro a junho) são parciais.

### 1.1 Como evoluíram as vendas?

- **Indicadores:** receita líquida (KPI 01), total de pedidos (KPI 02), ticket médio (KPI 04), receita mensal (KPI 07).
- **Resultados:** a receita anual foi de 31,6 milhões em 2023 para 43,7 milhões em 2024 (+38,18%); o primeiro semestre de 2025 somou 20,0 milhões, acima dos 18,7 milhões de janeiro a junho de 2024. O número de pedidos saltou de 3.830 em 2023 para 14.244 em 2024, enquanto o ticket médio caiu de 8.251,94 para 3.065,98 e para 1.710,28 no primeiro semestre de 2025. Os meses mais fortes concentram-se em junho/julho e setembro/outubro (junho de 2024: 5,06 milhões; outubro de 2024: 4,82 milhões).
- **Interpretação:** o crescimento da receita veio acompanhado de uma mudança de perfil: muito mais pedidos, de valor unitário bem menor. Isso é coerente com a composição por tipo de cliente (item 1.4): pedidos de pessoas físicas são numerosos e pequenos, pedidos de lojas são poucos e grandes.
- **Decisões possíveis:** planejar estoque e logística para o padrão sazonal (picos no meio e no fim do segundo semestre) e tratar separadamente as metas de pedidos de lojas e de pessoas, já que o ticket médio geral deixou de representar qualquer um dos dois grupos.
- **Limitações:** anos parciais em 2022 e 2025; a base não informa canal de venda nem campanhas, então a causa do aumento de pedidos não pode ser afirmada.

### 1.2 Quais produtos e categorias geraram mais receita?

- **Indicadores:** receita por categoria (KPI 08), top 5 produtos (KPI 10).
- **Resultados:** bicicletas respondem por 86,17% da receita (94,65 milhões), componentes por 10,74%, vestuário por 1,93% e acessórios por 1,16%. Os cinco produtos de maior receita são variações do mesmo modelo (Mountain-200 nas cores Black e Silver, tamanhos 38, 42 e 46) e somam 17,28% da receita total; o primeiro deles, Mountain-200 Black 38, faturou 4,40 milhões.
- **Interpretação:** a receita é concentrada em uma categoria e, dentro dela, em uma linha de produto. Vestuário e acessórios têm participação marginal na receita, embora apareçam em muitos pedidos de baixo valor.
- **Decisões possíveis:** priorizar disponibilidade e margem da linha Mountain-200; avaliar se vestuário e acessórios devem ser tratados como itens complementares (venda cruzada) em vez de linhas de receita; acompanhar a dependência de uma única linha como risco.
- **Limitações:** o DW não contém custo nem margem por produto, então "maior receita" não significa "maior lucro".

### 1.3 Existem diferenças relevantes entre territórios?

- **Indicadores:** receita por território (KPI 09) e participação por grupo.
- **Resultados:** a América do Norte concentra 72,2% da receita (79,35 milhões), com Southwest (24,18 milhões), Canada (16,36 milhões) e Northwest (16,08 milhões) como os três maiores territórios; a Europa soma 18,1% (19,84 milhões) e a Austrália 9,7% (10,66 milhões). O ticket médio é de 4.926,33 na América do Norte, 2.330,01 na Europa e 1.557,11 no Pacífico. O menor território, Germany (4,92 milhões), fatura cerca de um quinto do Southwest.
- **Interpretação:** além de concentrar a receita, a América do Norte tem pedidos maiores, o que sugere maior peso de lojas nessa região; Europa e Pacífico têm pedidos menores e mais pulverizados.
- **Decisões possíveis:** manter a estratégia de lojas/distribuidores na América do Norte e investigar o potencial de crescimento na Europa, onde o ticket é menor; definir metas por território em vez de uma meta global.
- **Limitações:** a base não traz população, número de pontos de venda ou investimento por território, então diferenças de potencial de mercado não são mensuráveis aqui.

### 1.4 Como os descontos impactaram as vendas?

- **Indicadores:** desconto total (KPI 05), taxa de desconto (desconto / receita bruta), itens com desconto.
- **Resultados:** o desconto total foi de 527.507,93, apenas 0,48% da receita bruta de 110,37 milhões; só 2,71% dos itens tiveram desconto. Por categoria, a taxa é de 0,98% em vestuário, 0,52% em bicicletas e acessórios e 0,04% em componentes; em valor, 494.640,65 (94% do desconto) foram concedidos em bicicletas. Por ano, a taxa foi de 0,59% em 2023, 0,68% em 2024 e 0,18% no primeiro semestre de 2025.
- **Interpretação:** descontos são raros e pequenos na base; não há evidência de que a receita dependa de política de descontos. O ano de maior crescimento (2024) teve a maior taxa de desconto, mas a diferença é pequena e a base não permite atribuir o crescimento aos descontos.
- **Decisões possíveis:** manter a política atual e, se descontos forem usados como alavanca, concentrá-los nas categorias de baixa participação (vestuário e acessórios), medindo o efeito sobre itens por pedido.
- **Limitações:** o DW registra o desconto aplicado ao item, não a razão do desconto nem a existência de promoções sem desconto.

### 1.5 Clientes e pedidos: quem compra?

- **Indicadores:** clientes distintos (KPI 06), pedidos e ticket por tipo de cliente.
- **Resultados:** 19.119 clientes compraram no período. As 635 lojas geraram 3.806 pedidos e 73,27% da receita (80,49 milhões), com ticket médio de 21.147,58; as 18.484 pessoas geraram 27.659 pedidos e 26,73% da receita (29,36 milhões), com ticket médio de 1.061,45.
- **Interpretação:** o negócio é dominado por poucos clientes empresariais de alto valor; a base de pessoas é ampla, mas de valor individual baixo.
- **Decisões possíveis:** programa de relacionamento e metas de retenção para as 635 lojas (perda de poucas lojas tem impacto grande); para pessoas físicas, ações de aumento do valor por pedido (itens complementares) e de recompra.
- **Limitações:** o DW não guarda histórico de recompra por cliente além dos pedidos existentes, nem dados demográficos.

## Parte 2 — Empresas da B3 (análise fundamentalista)

**Contexto.** Cinco companhias abertas de setores distintos: Vale (mineração), Petrobras (petróleo e gás), Vivo (telecomunicações), Smart Fit (academias) e Magazine Luiza (varejo). Demonstrações anuais consolidadas da CVM de 2023 a 2025 (R$ milhões) e cotações ajustadas do Yahoo Finance de 02/01/2023 a 09/10/2026. Rentabilidade contábil e valorização das ações são medidas diferentes e são apresentadas separadamente.

### 2.1 Diferenças de rentabilidade (ROE e ROA)

- **Resultados 2025:** ROE de 26,49% na Petrobras, 11,31% na Smart Fit, 8,95% na Vivo, 6,25% na Vale e 1,81% na Magazine Luiza; ROA de 9,04%, 2,98%, 4,82%, 2,48% e 0,54%, respectivamente. Em 2023 a Petrobras (32,74%), a Smart Fit (20,49%) e a Vale (20,45%) tinham ROE bem mais alto; a Magazine Luiza teve ROE negativo (-10,19%).
- **Interpretação:** a Petrobras é a mais rentável sobre o patrimônio nos três exercícios; a Vale perdeu rentabilidade ano a ano (20,45% → 14,24% → 6,25%); a Vivo é a única com ROE crescente em todos os anos (7,24% → 7,96% → 8,95%); a Magazine Luiza saiu de prejuízo para lucros pequenos.
- **Limitações:** o ROE usa o patrimônio de encerramento (não a média do ano) e é sensível à estrutura de capital; não é uma recomendação de investimento.

### 2.2 Crescimento ou retração da receita

- **Resultados:** a Smart Fit cresceu 31,46% em 2024 e 29,77% em 2025; a Vivo 7,19% e 6,71%; a Magazine Luiza 3,45% e 1,75%; a Vale -0,99% e +3,68%; a Petrobras -4,13% e +1,37%.
- **Interpretação:** há dois ritmos: uma empresa em expansão acelerada (Smart Fit), uma de crescimento estável (Vivo) e três com receita praticamente estável em termos nominais. Como os valores são nominais, crescimentos abaixo da inflação indicam receita real estável ou em queda.

### 2.3 Evolução dos resultados (lucro líquido)

- **Resultados:** Petrobras 125.166 → 37.009 → 110.605 milhões (-70,43% e +198,86%); Vale 40.554 → 30.431 → 11.811 (-24,96% e -61,19%); Vivo 5.040 → 5.557 → 6.178 (+10,27% e +11,16%); Smart Fit 1.044 → 441 → 641 (-57,81% e +45,39%); Magazine Luiza -979 → 449 → 205 (variação de +1.427,82 milhões em 2024, crescimento percentual não calculável sobre base negativa; -54,40% em 2025).
- **Interpretação:** os lucros de Petrobras e Vale oscilam muito mais que a receita, o que indica forte influência de itens não operacionais ou de preços de commodities, que a base não detalha. A Vivo tem o resultado mais previsível.

### 2.4 Margens

- **Resultados 2025:** margem líquida de 22,23% (Petrobras), 10,37% (Vivo), 8,85% (Smart Fit), 5,53% (Vale) e 0,53% (Magazine Luiza); margem operacional de 29,27%, 16,54%, 23,45%, 14,97% e 4,96%. A margem operacional da Vale caiu de 31,37% (2023) para 14,97% (2025); a da Smart Fit ficou entre 22,64% e 24,62% nos três anos.
- **Interpretação:** a Smart Fit combina crescimento alto com margem operacional estável; a Vale mostra compressão de margem; o varejo (Magazine Luiza) opera com margens muito baixas, típicas do setor.

### 2.5 Endividamento

- **Resultados 2025:** endividamento geral de 73,66% (Smart Fit), 70,25% (Magazine Luiza), 65,87% (Petrobras), 60,32% (Vale) e 46,12% (Vivo). A Smart Fit subiu de 64,19% para 73,66% em dois anos; a Vivo é a menos alavancada, embora em alta leve (42,33% → 46,12%).
- **Interpretação:** o indicador é passivo total sobre ativo total (inclui obrigações operacionais, não só dívida financeira). O crescimento acelerado da Smart Fit vem acompanhado de mais alavancagem; a Vivo financia-se mais com capital próprio.

### 2.6 Comportamento das cotações

- **Resultados:** variação do fechamento ajustado por ano-calendário: MGLU3 -16,60% (2023), -66,10% (2024), +50,38% (2025) e +40,04% em 2026 até 09/10; PETR4 +110,38%, +17,38%, -6,66% e +94,18%; SMFT3 +108,62%, -29,77%, +46,27% e +10,84%; VALE3 -6,28%, -22,65%, +50,13% e -3,61%; VIVT3 +53,97%, -5,93%, +49,02% e -0,89%. No período completo (02/01/2023 a 09/10/2026): PETR4 +359,73%, SMFT3 +119,12%, VIVT3 +109,64%, VALE3 +4,72% e MGLU3 -44,79%.
- **Interpretação:** a valorização não acompanha a rentabilidade contábil de forma direta: a Magazine Luiza teve o maior ganho em 2025 (+50,38%) com o menor ROE do grupo, e a Vale valorizou 50,13% em 2025 enquanto o lucro caiu 61,19%. Preços refletem expectativas e fatores de mercado que não estão nas demonstrações.
- **Limitações:** preços ajustados por proventos; o ano de 2026 é parcial; variação de preço não é retorno total nem recomendação.

### 2.7 Diferenças entre setores

- **Resultados:** mineração e petróleo (Vale, Petrobras) têm receitas de centenas de bilhões e lucros voláteis; telecomunicações (Vivo) tem crescimento e margens estáveis e menor alavancagem; academias (Smart Fit) é a de maior crescimento e maior endividamento; varejo (Magazine Luiza) tem a menor margem e a menor rentabilidade.
- **Interpretação:** como cada empresa representa um setor, as diferenças observadas combinam efeito setorial e efeito da empresa; com uma empresa por setor não é possível separá-los.

## Parte 3 — Roteiro sugerido de apresentação

1. Abrir com a página comercial: evolução da receita e a mudança de perfil dos pedidos (1.1).
2. Mostrar a concentração em bicicletas e na linha Mountain-200 (1.2).
3. Comparar territórios e tipos de cliente (1.3 e 1.5) e fechar o bloco com a política de descontos (1.4).
4. Passar ao B3 pelo panorama de 2025 (2.1, 2.4, 2.5), depois a evolução de uma empresa (2.2, 2.3) e as cotações (2.6), destacando que rentabilidade e valorização são medidas distintas.
5. Encerrar com a página "Sobre os dados": fontes, datas de atualização e limitações.
