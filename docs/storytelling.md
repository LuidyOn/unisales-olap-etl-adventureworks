# Data storytelling — roteiro da apresentação do dashboard

Roteiro da apresentação e da arguição individual do Trabalho B, entregue com o arquivo `powerbi/dashboard_adventureworks.pbix` (não há artigo neste trabalho). Cada seção segue uma página do dashboard e traz a pergunta de negócio, o que os dados mostram, a interpretação possível, uma decisão que a empresa poderia tomar e o limite do que a base permite afirmar. Ao final estão a ordem da apresentação e as perguntas prováveis.

**Sobre a base.** A AdventureWorks é uma fabricante de bicicletas e acessórios **fictícia**, criada pela Microsoft para demonstração. Os números são reais dentro da base, mas não descrevem uma empresa existente; por isso as decisões abaixo são hipóteses de gestão. O Data Warehouse cobre 31.465 pedidos e 121.317 itens vendidos entre 30/05/2022 e 29/06/2025, em dez territórios de três grupos (North America, Europe e Pacific). Os valores estão em dólares. Todos os números foram obtidos por consultas SQL ao DW e conferidos contra as medidas do Power BI em 26/10/2026 (`docs/indicadores.md`, seção 5).

**Cuidados de leitura.**

- Os anos de 2022 (desde 30/05) e 2025 (até 29/06) são parciais.
- O DW não tem custo dos produtos: receita e participação na receita não indicam lucro.
- A base não informa campanhas, canais de venda, preços de concorrentes nem dados de mercado; por isso nenhuma frase abaixo afirma causa.

## A história em uma frase

A AdventureWorks cresceu 38,18% em 2024, puxada pela Europa e pelo Pacífico e por um salto no número de pedidos de pessoas físicas. Ainda assim, a receita continua concentrada em poucas lojas revendedoras, em bicicletas e em uma única linha de produto.

## 1. Qual é o tamanho do negócio? (página 1)

- **Indicadores:** KPIs 01, 02, 03 e 06 (cartões da página 1), KPI 04 (página 2) e KPI 05 (página 3).
- **O que os dados mostram:** receita líquida de 109.846.381,39 em 31.465 pedidos, 274.914 itens vendidos, ticket médio de 3.491,07 por pedido, 527.507,93 de desconto concedido e 19.119 clientes compradores.
- **Interpretação:** um pedido médio tem quase nove itens (274.914 ÷ 31.465) e vale cerca de 3,5 mil dólares, mas essa média mistura dois públicos muito diferentes (seção 6).
- **Decisão possível:** usar os cartões como painel de acompanhamento mensal, sempre lidos junto com os filtros de tipo de cliente e território.
- **Limitação:** médias gerais escondem a diferença entre lojas e pessoas físicas.

## 2. Como as vendas evoluíram? (páginas 1 e 2)

- **Indicadores:** KPI 07 (crescimento anual), receita mensal, pedidos e ticket médio por ano, sazonalidade.
- **O que os dados mostram:**
  - A receita foi de 31.604.921,94 em 2023 para 43.671.889,49 em 2024: **crescimento de 38,18%**, a única comparação entre dois anos completos.
  - Os pedidos passaram de 3.830 para 14.244 e o ticket médio caiu de 8.251,94 para 3.065,98. Em 2025 (até 29/06) foram 11.699 pedidos com ticket de 1.710,28.
  - De janeiro a maio, 2025 somou 19.961.026,81, contra 13.629.568,64 no mesmo período de 2024 (+46,45%). Com junho incluído, a alta cai para 7,04%, porque junho de 2025 teve 905 pedidos de 52,48 em média, todos de pessoas físicas e só de acessórios e vestuário.
  - Os meses mais fortes dos anos completos foram junho, julho e setembro em 2023 e junho, julho e outubro em 2024 (junho de 2024: 5.063.798,38).
- **Interpretação:** o crescimento veio de volume. A empresa passou a vender muito mais pedidos, de valor menor. O último mês da base é atípico e não deve ser lido como queda de vendas.
- **Decisão possível:** planejar estoque e logística para os picos de junho e julho e de setembro e outubro, e acompanhar pedidos e ticket médio separadamente, já que se moveram em direções opostas.
- **Limitação:** a base não informa o motivo do aumento de pedidos (campanha, novo canal ou mudança de cadastro não são observáveis).

## 3. De onde veio o crescimento de 2024? (páginas 2 e 4, com o segmentador de ano)

- **Indicadores:** KPI 07 filtrado por grupo de territórios e tipo de cliente; KPI 09 por ano.
- **O que os dados mostram:**
  - Por grupo, de 2023 para 2024: **Europe +172,10%** (3.685.501,14 para 10.028.432,39), **Pacific +100,87%** (2.114.048,37 para 4.246.450,55) e **North America +13,92%** (25.805.372,43 para 29.397.006,55).
  - A participação da América do Norte na receita do ano caiu de 81,65% para 67,31%; a da Europa subiu de 11,66% para 22,96%.
  - Por tipo de cliente: a receita de pessoas físicas cresceu 69,20% e o número de pedidos delas 362,04%; nas lojas, a receita cresceu 30,35% e os pedidos 46,20%.
- **Interpretação:** a América do Norte continua sendo o maior mercado, mas o crescimento de 2024 veio principalmente da Europa e do Pacífico e das vendas para pessoas físicas.
- **Decisão possível:** reforçar a operação (estoque, entrega e atendimento) nos mercados que mais cresceram e definir metas por grupo de territórios, em vez de uma meta única.
- **Limitação:** crescimento relativo alto parte de uma base menor; mesmo em 2024, a Europa faturou cerca de um terço do que faturou a América do Norte.

## 4. Quais produtos e categorias concentram a receita? (página 3)

- **Indicadores:** KPI 08 (participação da categoria), KPI 10 (participação dos 5 maiores produtos), matriz de categorias e subcategorias.
- **O que os dados mostram:**
  - Bicicletas respondem por **86,17%** da receita, componentes por 10,74%, vestuário por 1,93% e acessórios por 1,16%.
  - A participação das bicicletas caiu de 94,63% (2022) para 85,91% (2023) e 83,15% (2024), e voltou a 87,00% no primeiro semestre de 2025.
  - Os cinco produtos de maior receita são todos variações da **Mountain-200** (preta e prata, tamanhos 38, 42 e 46) e somam **17,28%** da receita total, ou 20,05% da receita de bicicletas.
  - Vestuário e acessórios aparecem em 74,82% dos pedidos, mas somam só 3,09% da receita.
- **Interpretação:** a receita depende de uma categoria e, dentro dela, de uma linha de produto. Vestuário e acessórios são frequentes nos pedidos, mas de valor baixo.
- **Decisão possível:** proteger a disponibilidade da linha Mountain-200, acompanhar essa dependência como risco e testar vestuário e acessórios como venda complementar à bicicleta.
- **Limitação:** sem custo e margem, não é possível dizer se as bicicletas são também as mais lucrativas.

## 5. Como varia o desempenho entre os territórios? (página 4)

- **Indicadores:** KPI 09 (participação do território), receita, pedidos, ticket médio e clientes por território.
- **O que os dados mostram:**
  - Southwest lidera com **22,02%** da receita (24.184.609,60), seguido de Canada (14,89%) e Northwest (14,64%); Germany tem a menor participação (4,47%).
  - Por grupo, a América do Norte concentra 72,24% da receita do período, a Europa 18,06% e o Pacífico 9,70%.
  - Há dois perfis de território. Central, Southeast e Northeast têm poucos pedidos (de 352 a 486) com ticket acima de 16 mil dólares. Australia, Germany, United Kingdom e France têm milhares de pedidos com ticket abaixo de 3 mil.
- **Interpretação:** o perfil de cliente muda de território para território: onde predominam lojas revendedoras, os pedidos são poucos e grandes; onde predominam pessoas físicas, são muitos e pequenos.
- **Decisão possível:** tratar os territórios de perfil revendedor com gestão de contas e os de perfil varejo com ações de volume e recompra.
- **Limitação:** a base não traz população, número de lojas ou investimento por território, então não mede potencial de mercado.

## 6. Quem compra? (página 4)

- **Indicadores:** KPI 06 (clientes), KPI 02 e KPI 04 por tipo de cliente.
- **O que os dados mostram:**
  - As **635 lojas** (3,32% dos clientes) geraram 3.806 pedidos e **73,27%** da receita (80.487.704,17), com ticket médio de 21.147,58 e cerca de 6 pedidos por loja.
  - As **18.484 pessoas físicas** geraram 27.659 pedidos e 26,73% da receita (29.358.677,22), com ticket de 1.061,45 e 1,5 pedido por pessoa.
- **Interpretação:** a receita depende de poucos clientes empresariais que compram com frequência; a base de pessoas é ampla, mas de valor individual baixo.
- **Decisão possível:** criar um programa de relacionamento e retenção para as lojas, em que a perda de poucos clientes teria grande impacto, e ações de recompra para pessoas físicas.
- **Limitação:** o DW não guarda dados demográficos nem o histórico de atendimento dos clientes.

## 7. Como os descontos se relacionam com o faturamento? (página 3)

- **Indicadores:** KPI 05 (desconto total) e taxa de desconto (desconto ÷ receita bruta).
- **O que os dados mostram:**
  - O desconto total foi de 527.507,93, apenas **0,48%** da receita bruta de 110.373.889,31; só 2,71% dos itens tiveram desconto.
  - As bicicletas concentram 93,77% do valor descontado. A maior taxa é a do vestuário (0,98%) e a menor a dos componentes (0,04%).
  - Por ano, a taxa foi de 0,59% em 2023, 0,68% em 2024 e 0,18% em 2025.
- **Interpretação:** descontos são raros e pequenos. O ano de maior crescimento teve a maior taxa de desconto, mas a diferença é pequena e não permite atribuir o crescimento aos descontos.
- **Decisão possível:** manter a política atual e, se descontos forem usados como alavanca, aplicá-los em teste controlado, medindo pedidos e ticket antes e depois.
- **Limitação:** o DW registra o desconto aplicado ao item, não o motivo nem a existência de promoções.

## 8. Roteiro da defesa individual

### 8.1 Sequência sugerida (cerca de 10 minutos)

Antes de começar, abra o `.pbix`: ele já traz os dados e não precisa do banco nem do Docker. Não clique em Atualizar durante a apresentação.

1. **Problema e base (1 min).** Uma empresa precisa acompanhar vendas; a base é a AdventureWorks, fictícia, de 2022 a 2025.
2. **Arquitetura (2 min).** AdventureWorks OLTP no PostgreSQL → DAG `adventureworks_sales_dw` no Airflow (incremental, com watermark) → Data Warehouse em Star Schema → consultas SQL e Power BI. O dashboard lê o mesmo DW que o ETL alimenta.
3. **Os dez KPIs (2 min).** Seis medem "quanto" (receita, pedidos, itens, ticket, desconto, clientes) e quatro medem "como" e "onde" (crescimento, mix de categorias, territórios, concentração em produtos). Cada um responde a uma pergunta diferente.
4. **A história no dashboard (4 min).** Página 1: tamanho e evolução. Página 2: crescimento de 38,18% e mudança de perfil dos pedidos. Página 3: dependência de bicicletas e da Mountain-200. Página 4: lojas versus pessoas físicas e crescimento da Europa e do Pacífico.
5. **Decisões e limites (1 min).** Retenção das lojas, operação nos mercados que cresceram e acompanhamento da dependência de produto, lembrando que a base é fictícia e sem custo.

### 8.2 Por que cada tipo de visual

| Visual | Onde | Motivo |
|--------|------|--------|
| Cartões (no máximo quatro por página) | KPIs 01, 02, 03 e 06 na página 1; 07 e 04 na página 2; 10, 05 e a taxa de desconto na página 3 | um número por indicador, lido de relance, com o número do KPI no título |
| Linha | receita mensal (página 1) e sazonalidade (página 2) | evolução no tempo; na sazonalidade, uma linha por ano permite comparar os mesmos meses |
| Colunas | receita por ano (página 1), com drill-down para trimestre e mês | totais anuais comparáveis, com detalhe sob demanda |
| Tabela | crescimento anual (página 2) e tabelas da página 4 | mostra junto o valor e a regra (meses com venda), e números exatos |
| Colunas e linha combinadas | pedidos e ticket por ano (página 2) | duas grandezas de escalas diferentes que se movem em direções opostas |
| Barras horizontais | KPIs 08 e 09 (com drill-down), os 5 produtos de maior receita e a receita por tipo de cliente | ranking com nomes longos legíveis, ordenado do maior para o menor |
| Matriz | categorias e subcategorias (página 3) | permite expandir da categoria para a subcategoria |

Não há gráfico de pizza nem de rosca: a disciplina não os aceita, e comparar comprimentos de barras é mais preciso que comparar ângulos. A antiga pizza de tipo de cliente virou barras horizontais.

### 8.3 Interatividade

- **Filtros globais.** Ano, grupo de territórios e tipo de cliente ficam na barra lateral, na mesma posição em todas as páginas, e são sincronizados: a seleção feita numa página vale para as outras.
- **Filtro local.** A categoria aparece só na página 3, sob o rótulo "Filtro só desta página".
- **Limpar e navegar.** O botão "Limpar todos os filtros" volta tudo para "Todos". A navegação da barra lateral troca de página, e a página atual fica em azul. No modo de edição do Desktop, botões pedem Ctrl+clique.
- **Drill-down e drill-up.** Use as setas do cabeçalho do visual: ano → trimestre → mês (páginas 1 e 2), categoria → subcategoria → produto (KPI 08) e grupo → território (KPI 09).
- **Filtragem cruzada.** Clicar numa barra filtra ou destaca os demais visuais da página. Por exemplo, ao clicar em "Bikes" no KPI 08, os cartões e a matriz passam a considerar só bicicletas.
- **Cartão do KPI 07.** Ele sempre mostra 2024 × 2023, o único par de anos completos, e por isso ignora o filtro de ano. Os filtros de grupo e de tipo de cliente valem para ele.
- **Coluna "O que os dados mostram".** Em cada página ela resume três leituras do período completo, uma decisão possível, o limite da análise e como interagir. É um roteiro pronto para a fala.
- A matriz da página 3 expande cada categoria em subcategorias.

### 8.4 Perguntas prováveis e respostas curtas

- **Por que o crescimento só aparece em 2024?** Porque 2022 e 2025 são anos parciais; comparar um ano parcial com um completo mediria cobertura, não crescimento.
- **Por que participação em vez de receita por categoria?** A receita por categoria seria o KPI 01 dividido em grupos. A participação mostra a composição, que é outra pergunta, e continua exibindo a receita no mesmo visual.
- **Os números do Power BI batem com o SQL?** Sim. As medidas foram consultadas no motor do Power BI Desktop e comparadas com o SQL: 66 comparações, nenhuma divergência.
- **Como o dashboard é atualizado?** O Airflow atualiza o DW. O Power BI, em modo Importação, relê o DW quando o arquivo é atualizado no Desktop.
- **Por que o ticket médio caiu se a receita subiu?** Porque o número de pedidos de pessoas físicas, de valor baixo, cresceu muito mais que o de lojas.
- **Receita maior significa lucro maior?** Não necessariamente; o DW não tem custo dos produtos.
- **Por que usar o DW do Trabalho A?** Porque ele é o Data Warehouse do AdventureWorks construído e mantido pelo ETL incremental, e o professor autorizou esse uso, assim como os mesmos 10 KPIs nos dois trabalhos. O dashboard é a camada de apresentação da mesma arquitetura: origem, ETL, DW e visualização.
- **O arquivo funciona sem o banco?** Sim. O modelo usa o modo Importação: os dados ficam dentro do `.pbix`. O banco só é necessário para atualizar os dados.
- **Onde está o KPI 10?** Na página 3, no primeiro cartão ("KPI 10 · 5 maiores produtos", 17,28%), ao lado das barras dos cinco produtos que o compõem.
- **Por que não há pizza?** A disciplina não aceita pizza e rosca, e barras permitem comparar valores com mais precisão. A comparação entre lojas e pessoas físicas está em barras na página 4.
- **De onde vêm as cores e o logotipo?** Da marca Salesiano Dom Bosco: azul e vermelho amostrados do logotipo fornecido. O azul é usado nos dados e o vermelho só como acento.
