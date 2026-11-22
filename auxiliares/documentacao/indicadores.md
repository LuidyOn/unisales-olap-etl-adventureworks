> Material de apoio preservado do Marco 11. Nao constitui nova verificacao dos 22 requisitos. Os resultados datados abaixo sao historicos. Caminhos de codigo sao relativos a raiz; veja o [README atual](../../README.md).

# Indicadores (KPIs) — rastreabilidade entre SQL e Power BI

Os dez indicadores do projeto são calculados de duas formas sobre o mesmo Data Warehouse (schema `dw` do banco `Adventureworks`): em SQL, no arquivo `sql/03_kpis.sql` (Trabalho A), e em DAX, nas medidas do modelo semântico do Power BI (Trabalho B). O professor autorizou usar os mesmos dez KPIs nos dois trabalhos. Cada indicador mede uma dimensão diferente do negócio de vendas. Os valores abaixo correspondem ao DW no estado da carga inicial (121.317 itens de pedido, de 30/05/2022 a 29/06/2025), conferidos originalmente em 26/10/2026 e novamente em 22/11/2026 nas duas linguagens.

Moeda: dólar (valores do AdventureWorks). Percentuais em %. A AdventureWorks é uma empresa fictícia criada pela Microsoft para demonstração; os resultados servem para exercitar a análise, não descrevem uma empresa real.

## 1. Matriz de rastreabilidade

| Nº | Nome | Objetivo de negócio | Fórmula | Tabelas e campos | Consulta SQL | Medida DAX | Unidade | Resultado validado | Visual no dashboard |
|----|------|---------------------|---------|------------------|--------------|------------|---------|--------------------|---------------------|
| 01 | Receita líquida total | Medir o faturamento depois dos descontos | soma de `net_amount` | `fact_sales.net_amount` | `sql/03_kpis.sql`, KPI 01 | `Receita Líquida` = `SUM ( fact_sales[net_amount] )` | dólar | 109.846.381,39 | Página 1, cartão "KPI 01 · Receita líquida"; receita por mês e por ano |
| 02 | Total de pedidos | Medir o volume de vendas em pedidos | contagem distinta de `sales_order_id` | `fact_sales.sales_order_id` | KPI 02 | `Total de Pedidos` = `DISTINCTCOUNT ( fact_sales[sales_order_id] )` | pedidos | 31.465 | Página 1, cartão "KPI 02 · Pedidos"; página 2, colunas de pedidos por ano |
| 03 | Itens vendidos | Medir o volume físico vendido | soma de `order_qty` | `fact_sales.order_qty` | KPI 03 | `Itens Vendidos` = `SUM ( fact_sales[order_qty] )` | unidades | 274.914 | Página 1, cartão "KPI 03 · Itens vendidos"; página 3, matriz |
| 04 | Ticket médio por pedido | Medir o valor médio de cada pedido | receita líquida ÷ pedidos | `fact_sales.net_amount`, `fact_sales.sales_order_id` | KPI 04 | `Ticket Médio` = `DIVIDE ( [Receita Líquida], [Total de Pedidos] )` | dólar por pedido | 3.491,07 | Página 2, cartão "KPI 04 · Ticket médio"; linha do gráfico de pedidos e ticket; página 4, tabelas |
| 05 | Desconto total concedido | Medir quanto a empresa abriu mão de receita em descontos | soma de `discount_amount` | `fact_sales.discount_amount` | KPI 05 | `Desconto Total` = `SUM ( fact_sales[discount_amount] )` | dólar | 527.507,93 | Página 3, cartão "KPI 05 · Desconto total" e cartão da taxa de desconto; matriz |
| 06 | Clientes compradores distintos | Medir o tamanho da base de clientes que comprou | contagem distinta de `customer_key` | `fact_sales.customer_key` | KPI 06 | `Clientes Distintos` = `DISTINCTCOUNT ( fact_sales[customer_key] )` | clientes | 19.119 | Página 1, cartão "KPI 06 · Clientes"; página 4, tabelas |
| 07 | Crescimento anual da receita | Medir a evolução do faturamento de um ano para o outro | (receita do ano ÷ receita do ano anterior − 1) × 100, somente entre dois anos completos (vendas nos 12 meses) | `fact_sales.net_amount`, `dim_date.year`, `dim_date.month` | KPI 07 | `Crescimento Anual da Receita` (seção 2) | % | 2024 × 2023: +38,18%; 2022, 2023 e 2025 sem comparação válida | Página 2, cartão "KPI 07 · Crescimento da receita em 2024 (× 2023)" e tabela ano a ano |
| 08 | Participação da categoria na receita | Mostrar a composição comercial (mix de produtos) | receita da categoria ÷ receita total × 100 | `fact_sales.net_amount`, `dim_product.category_name` | KPI 08 | `Participação na Receita (Categoria)` = `DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_product ) ) )` | % | Bikes 86,17%; Components 10,74%; Clothing 1,93%; Accessories 1,16% | Página 3, barras "KPI 08 · Participação na receita: categoria → subcategoria → produto" (drill-down) e matriz |
| 09 | Participação do território na receita | Comparar o desempenho geográfico | receita do território ÷ receita total × 100 | `fact_sales.net_amount`, `dim_territory.territory_name`, `dim_territory.territory_group` | KPI 09 | `Participação na Receita (Território)` = `DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_territory ) ) )` | % | Southwest 22,02% (maior); Germany 4,47% (menor); América do Norte 72,24% | Página 4, barras "KPI 09 · Participação na receita: grupo → território" (drill-down) e tabela dos dez territórios |
| 10 | Participação dos 5 maiores produtos | Medir a dependência da receita em poucos produtos | soma da receita dos 5 produtos de maior receita ÷ receita total × 100 | `fact_sales.net_amount`, `dim_product.product_name` | KPI 10 | `Participação dos 5 Maiores Produtos` (seção 2) | % | 17,28% (os cinco são variações da Mountain-200) | Página 3, primeiro cartão, "KPI 10 · 5 maiores produtos", e barras dos 5 produtos de maior receita |

Os KPIs 01 a 06 respondem a "quanto" (faturamento, pedidos, unidades, valor por pedido, descontos e clientes). Os KPIs 07 a 10 respondem a "como" e "onde" (crescimento no tempo, composição por produto, distribuição geográfica e concentração).

## 2. Medidas DAX mais longas

`Crescimento Anual da Receita` (KPI 07): compara o ano no contexto com o anterior e só devolve valor quando os dois anos têm vendas nos 12 meses. Sem um ano no contexto (por exemplo, sem filtro de ano), fica vazia.

```DAX
VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )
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
```

`Participação dos 5 Maiores Produtos` (KPI 10): ordena os produtos visíveis pela receita, soma os cinco primeiros e divide pela receita de todos os produtos visíveis.

```DAX
VAR Produtos = ALLSELECTED ( dim_product[product_name] )
VAR CincoMaiores = TOPN ( 5, Produtos, [Receita Líquida], DESC )
RETURN
    DIVIDE (
        SUMX ( CincoMaiores, [Receita Líquida] ),
        CALCULATE ( [Receita Líquida], Produtos )
    )
```

Medidas de apoio (não são KPIs; ajudam a ler os indicadores):

| Medida | Fórmula | Uso |
|--------|---------|-----|
| `Receita Ano Anterior` | receita do ano anterior ao ano no contexto | tabela do KPI 07 |
| `Meses com Venda` | meses do ano com vendas na base | tabela do KPI 07 (12 = ano completo) |
| `Receita Bruta` | `SUM ( fact_sales[gross_amount] )` | base da taxa de desconto |
| `Taxa de Desconto` | `DIVIDE ( [Desconto Total], [Receita Bruta] )` (0,48% no total) | página 3 |
| `Receita dos 5 Maiores Produtos` | receita apenas dos cinco produtos de maior receita | gráfico de barras do KPI 10 |
| `Última Carga do DW` | `MAX ( etl_control[last_run_at] )` | página 1 |

As 16 fórmulas autoritativas estão nos arquivos TMDL das tabelas `fact_sales` e `etl_control` em `auxiliares/fontes_de_edicao/powerbi/dashboard_adventureworks.SemanticModel/definition/tables/`. A lista DAX redundante foi movida para Auxiliares.

## 3. Regras de leitura

- **Filtros.** Os indicadores respeitam os segmentadores aplicáveis. A exceção é o cartão do KPI 07: fixa 2024 × 2023 e ignora o segmentador de ano, mantendo grupo de territórios e tipo de cliente. Categoria é um filtro local da página 3. As participações dos KPIs 08 e 09 usam como denominador a receita selecionada (`ALLSELECTED`): com grupo em "Europe", o KPI 09 mostra cada território dentro da Europa. Os textos laterais indicam que seus números se referem ao período completo sem filtros.
- **Anos parciais.** A base começa em 30/05/2022 e termina em 29/06/2025. Por isso o KPI 07 só compara anos completos (a única comparação válida é 2024 × 2023). Comparar 2023 com os oito meses com vendas de 2022, ou o primeiro semestre de 2025 com 2024 inteiro, mostraria diferença de cobertura e não crescimento.
- **Receita não é lucro.** O DW não tem custo dos produtos; os indicadores medem faturamento, não rentabilidade.

## 4. Mudança na definição dos KPIs 07 a 10

Na primeira versão do projeto (histórico preservado no Git e em Auxiliares), os KPIs 07 a 10 eram a própria receita líquida agrupada por mês, por categoria, por território e por produto (cinco maiores). Os quatro eram, portanto, a mesma medida do KPI 01 apenas segmentada. Para que cada KPI seja um indicador próprio, a definição passou a ser:

| Nº | Antes | Agora | O que mudou na consulta |
|----|-------|-------|-------------------------|
| 07 | Receita mensal | Crescimento anual da receita (anos completos) | a consulta agrupa por ano e calcula a variação; a série mensal continua no gráfico da página 1 |
| 08 | Receita por categoria | Participação da categoria na receita | a consulta mantém a receita por categoria e acrescenta a participação |
| 09 | Receita por território | Participação do território na receita | idem, por território |
| 10 | Top 5 produtos por receita | Participação dos 5 maiores produtos na receita | a consulta mantém os cinco produtos e acrescenta a participação individual e acumulada |

Os KPIs 01 a 06, a granularidade da fato e o ETL não mudaram. Os valores absolutos registrados antes (por exemplo, Bikes com 94.651.172,70 de receita e Southwest com 24.184.609,60) continuam corretos e aparecem como colunas de contexto nas mesmas consultas.

## 5. Conferência SQL × DAX

Em 26/10/2026, o modelo semântico do projeto foi carregado no motor do Power BI Desktop 2.157 em uma cópia de validação. Nessa cópia, as consultas ao PostgreSQL foram trocadas pelos mesmos dados do DW incorporados ao arquivo, porque o Desktop exige credenciais digitadas na interface. As medidas foram consultadas pela biblioteca ADOMD.NET e comparadas com o mesmo cálculo em SQL. Resultado: 66 comparações e nenhuma divergência. A conferência cobriu os dez KPIs, as medidas de apoio e casos com filtro:

- crescimento de 2024 por grupo de territórios: Europe +172,10%, Pacific +100,87%, North America +13,92%;
- participação das categorias somente em 2024;
- concentração dos cinco maiores produtos dentro da categoria Bikes: 20,05%;
- receita, pedidos, clientes e ticket médio por tipo de cliente.

Para conferir os dez indicadores, execute `sql/03_kpis.sql` no DW e compare com as medidas TMDL/PBIX no mesmo contexto de filtros. As consultas adicionais de montagem dos visuais foram preservadas em Auxiliares, fora da entrega principal.

## 6. Revalidações dos Marcos 10 e 11

Em 21/11/2026, foram executadas 51 comparações numéricas entre PostgreSQL e PBIX, sem divergências a duas casas. Em 22/11/2026, as mesmas 51 comparações foram reexecutadas com consultas novas ao banco e ao motor do PBIX de entrega: zero divergências; as 16 expressões DAX correspondem ao TMDL. Foram incluídos Europe no crescimento de 2024 (172,10%) e Bikes na concentração (20,05%).

O Marco 11 abriu o PBIX em um novo processo Desktop com PostgreSQL/Airflow parados, preservando dados, medidas e bytes do arquivo. Na UI, Europe passou da página 4 para a 2, mostrando 172,10%; Limpar todos os filtros restaurou 38,18%. Drills de produto, território e tempo foram exercitados com retorno. Os textos laterais são estáticos, identificados como período completo sem filtros; não acompanham o recorte. O registro completo dos testes fica em Auxiliares. A coleta histórica preservada no repositório é `auxiliares/verificacoes_marco11.json`, com data e limites explícitos.
