# Preparação dos modelos para o Power BI

Este documento descreve como conectar o Power BI Desktop aos dois Data Warehouses do projeto, quais tabelas importar, como relacioná-las e quais medidas reproduzem os indicadores calculados em SQL. O dashboard existe como projeto Power BI (PBIP) em `powerbi/dashboard_adventureworks_b3.pbip`, gerado por `powerbi/gerar_projeto_pbip.py` a partir destas definições (no projeto, as tabelas `dw.etl_control` dos dois bancos recebem os nomes `etl_control_aw` e `etl_control_b3`); o arquivo `.pbix` ainda não foi gerado (estado e validações em `powerbi/README.md`, seção 0). O roteiro completo de construção (páginas, visuais, segmentadores, formatação e conferência) está em `powerbi/README.md`; as medidas definitivas, prontas para colar, estão em `powerbi/medidas_adventureworks.dax` e `powerbi/medidas_b3.dax`, e as consultas de conferência em `powerbi/conferencia_*.sql`. Em caso de diferença entre este documento e esses arquivos, prevalecem os arquivos da pasta `powerbi/`.

## 1. Conexão

| Item | Valor |
|------|-------|
| Conector | Power BI Desktop > Obter dados > Banco de dados PostgreSQL |
| Servidor | `localhost:5432` (a porta é publicada apenas para o próprio computador; os containers precisam estar no ar: `docker compose up -d`) |
| Bancos | `Adventureworks` (Trabalho B obrigatório) e `b3` (análise adicional) |
| Usuário e senha | `POSTGRES_USER` e `POSTGRES_PASSWORD` do arquivo `.env` |
| Modo | **Importação**. Os volumes são pequenos (121 mil itens de venda; 4,7 mil cotações; 15 demonstrações), o que dispensa DirectQuery e gateway |
| Criptografia | O PostgreSQL do compose não usa SSL; se o Power BI recusar a conexão, desmarque "Criptografar conexões" nas configurações da fonte de dados |

Atualizar os dados no Power BI Desktop (Página Inicial > Atualizar) reimporta as tabelas do PostgreSQL. **A atualização automática feita pelo Airflow atualiza o PostgreSQL, não o modelo importado**: o `.pbix` só reflete os dados novos depois de uma atualização manual no Desktop (ou de uma atualização agendada no serviço Power BI, que exigiria um gateway e está fora do escopo).

## 2. Domínio 1 — AdventureWorks (banco `Adventureworks`, schema `dw`)

### Tabelas a importar

| Tabela | Papel | Linhas na carga real |
|--------|-------|---------------------:|
| `dw.dim_date` | Dimensão de tempo (marcar como tabela de datas pela coluna `full_date`; desativar data/hora automática) | 1.124 |
| `dw.dim_product` | Produto, subcategoria e categoria | 266 |
| `dw.dim_customer` | Cliente e tipo (`Pessoa`/`Loja`) | 19.119 |
| `dw.dim_territory` | Território, país e grupo | 10 |
| `dw.fact_sales` | Fato: um item de pedido por linha | 121.317 |
| `dw.etl_control` (opcional) | Data da última carga, para um cartão "dados atualizados em" | 1 |

Não importar `stg.sales_incremental` (staging transitória).

### Relacionamentos (todos 1:N, filtro em direção única da dimensão para a fato)

| Dimensão (lado 1) | Fato (lado N) |
|-------------------|---------------|
| `dim_date[date_key]` | `fact_sales[date_key]` |
| `dim_product[product_key]` | `fact_sales[product_key]` |
| `dim_customer[customer_key]` | `fact_sales[customer_key]` |
| `dim_territory[territory_key]` | `fact_sales[territory_key]` |

Hierarquia de datas sugerida: `year` > `quarter` > `month_name` (ordenar `month_name` pela coluna `month`).

### Medidas (DAX) que reproduzem `sql/03_kpis.sql`

```DAX
Receita Líquida = SUM ( fact_sales[net_amount] )
Total de Pedidos = DISTINCTCOUNT ( fact_sales[sales_order_id] )
Itens Vendidos = SUM ( fact_sales[order_qty] )
Ticket Médio = DIVIDE ( [Receita Líquida], [Total de Pedidos] )
Desconto Total = SUM ( fact_sales[discount_amount] )
Clientes Distintos = DISTINCTCOUNT ( fact_sales[customer_key] )
```

Os indicadores 7 a 10 são a medida `[Receita Líquida]` segmentada por `dim_date` (ano e mês), `dim_product[category_name]`, `dim_territory` e por produto com filtro "N principais = 5" no visual.

Valores de conferência obtidos na carga real (ver `docs/evidencias_artigo.md`): receita líquida 109.846.381,39; 31.465 pedidos; 274.914 itens; ticket médio 3.491,07; desconto 527.507,93; 19.119 clientes.

## 3. Domínio 2 — B3 (banco `b3`, schema `dw`)

### Tabelas a importar

| Tabela | Papel | Linhas na carga real |
|--------|-------|---------------------:|
| `dw.dim_empresa` | Cinco empresas (ticker, nome, setor, código CVM) | 5 |
| `dw.dim_data` | Calendário (marcar como tabela de datas pela coluna `data`) | 946 |
| `dw.fact_financeiro_anual` | Uma empresa por exercício (contas da DFP em R$ milhões) | 15 |
| `dw.fact_cotacao_diaria` | Uma empresa por pregão (fechamento ajustado) | 4.715 |
| `dw.vw_indicadores_anuais` | View com os dez indicadores por empresa e exercício, já calculados em SQL | 15 |
| `dw.etl_control` (opcional) | Última carga por ticker/arquivo | 9 |

Não importar `stg.cotacao` nem `stg.financeiro_anual`.

### Relacionamentos

| Lado 1 | Lado N | Observação |
|--------|--------|------------|
| `dim_empresa[empresa_key]` | `fact_financeiro_anual[empresa_key]` | 1:N, direção única |
| `dim_empresa[empresa_key]` | `fact_cotacao_diaria[empresa_key]` | 1:N, direção única |
| `dim_data[data_key]` | `fact_financeiro_anual[data_key]` | data de referência 31/12 do exercício |
| `dim_data[data_key]` | `fact_cotacao_diaria[data_key]` | data do pregão |
| `dim_empresa[ticker]` | `vw_indicadores_anuais[ticker]` | 1:N, direção única (a view é consultada por empresa e exercício) |

As duas fatos têm granularidades diferentes e não se relacionam entre si; o filtro por empresa e por ano chega às duas pelas dimensões compartilhadas. Um segmentador de ano baseado em `dim_data[ano]` filtra simultaneamente o exercício (31/12) e os pregões do ano.

### Medidas (DAX)

Indicadores anuais: a forma mais simples e fiel ao SQL é usar as colunas de `dw.vw_indicadores_anuais` (`roe_pct`, `roa_pct`, `margem_liquida_pct`, `margem_operacional_pct`, `endividamento_geral_pct`, `receita_liquida_mi`, `lucro_liquido_mi`, `crescimento_receita_pct`, `crescimento_lucro_pct`, `variacao_cotacao_ano_pct`) em cartões e matrizes com uma empresa e um exercício no contexto, por exemplo:

```DAX
ROE (%) = DIVIDE ( SELECTEDVALUE ( vw_indicadores_anuais[roe_pct] ), 100 )
```

Alternativa calculada sobre a fato (equivale às fórmulas de `sql/b3/03_kpis.sql`; válida quando há uma única empresa e exercício no contexto):

```DAX
Receita Líquida (R$ mi) = SUM ( fact_financeiro_anual[receita_liquida] )
Lucro Líquido (R$ mi) = SUM ( fact_financeiro_anual[lucro_liquido] )
ROE (%) = DIVIDE ( SUM ( fact_financeiro_anual[lucro_liquido] ), SUM ( fact_financeiro_anual[patrimonio_liquido] ) )
ROA (%) = DIVIDE ( SUM ( fact_financeiro_anual[lucro_liquido] ), SUM ( fact_financeiro_anual[ativo_total] ) )
Margem Líquida (%) = DIVIDE ( SUM ( fact_financeiro_anual[lucro_liquido] ), SUM ( fact_financeiro_anual[receita_liquida] ) )
Margem Operacional (%) = DIVIDE ( SUM ( fact_financeiro_anual[resultado_operacional] ), SUM ( fact_financeiro_anual[receita_liquida] ) )
Endividamento Geral (%) =
    DIVIDE (
        SUM ( fact_financeiro_anual[passivo_circulante] ) + SUM ( fact_financeiro_anual[passivo_nao_circulante] ),
        SUM ( fact_financeiro_anual[ativo_total] )
    )
Crescimento da Receita (%) =
    VAR Atual = SUM ( fact_financeiro_anual[receita_liquida] )
    VAR Anterior =
        CALCULATE (
            SUM ( fact_financeiro_anual[receita_liquida] ),
            fact_financeiro_anual[exercicio] = MAX ( fact_financeiro_anual[exercicio] ) - 1,
            REMOVEFILTERS ( dim_data )
        )
    RETURN IF ( Anterior > 0, DIVIDE ( Atual, Anterior ) - 1 )
```

O crescimento do lucro segue o mesmo padrão com `lucro_liquido` e devolve vazio quando a base é zero ou negativa, como no SQL. Variação da cotação no período selecionado (uma empresa no contexto):

```DAX
Variação da Cotação =
    VAR PrimeiraData = MINX ( fact_cotacao_diaria, RELATED ( dim_data[data] ) )
    VAR UltimaData = MAXX ( fact_cotacao_diaria, RELATED ( dim_data[data] ) )
    VAR Primeiro = CALCULATE ( SUM ( fact_cotacao_diaria[fechamento_ajustado] ), dim_data[data] = PrimeiraData )
    VAR Ultimo = CALCULATE ( SUM ( fact_cotacao_diaria[fechamento_ajustado] ), dim_data[data] = UltimaData )
    RETURN IF ( HASONEVALUE ( dim_empresa[ticker] ), DIVIDE ( Ultimo, Primeiro ) - 1 )
```

As datas inicial e final são tomadas das linhas da fato (primeira e última data com cotação), e não de `dim_data`, porque a dimensão também contém as datas de referência 31/12, que podem não ser pregões.

Os percentuais devem ser formatados como porcentagem (as medidas acima já são frações). Razões como ROE não devem ser somadas entre empresas; use `HASONEVALUE ( dim_empresa[ticker] )` como proteção nos cartões.

Valores de conferência da carga real: ver `docs/evidencias_b3.md`, seção 6 (por exemplo, ROE PETR4 2025 = 26,49%; variação da cotação MGLU3 2025 = +50,38%).

## 4. Comportamento das datas e limitações

- `dim_date` (AdventureWorks) contém apenas datas com venda; `dim_data` (B3) contém os pregões e as datas de referência 31/12. Nenhuma das duas é um calendário contínuo; para séries contínuas no Power BI, crie uma tabela calendário com `CALENDAR` relacionada à dimensão ou ative a hierarquia de datas sobre `full_date`/`data`.
- Nomes de mês: em inglês no AdventureWorks (`month_name`) e em português no B3 (`nome_mes`); ordene pelo número do mês.
- Cotações ajustadas mudam retroativamente quando há proventos; o DW reconfere os últimos 30 dias a cada execução e pode ser recarregado por completo com o parâmetro `recarga_completa` da DAG.
- O ano corrente (2026) só terá demonstração anual quando a CVM publicar a DFP de 31/12/2026; até lá, os indicadores anuais vão até 2025 e as cotações até o último pregão carregado.
- Crescimentos anuais ficam vazios sem exercício anterior ou com base zero/negativa; a variação absoluta do lucro (`variacao_lucro_mi`) cobre esses casos.
- São cinco empresas; o modelo não representa o índice Ibovespa.

## 5. Como atualizar os dados

1. Garantir que os containers estão no ar (`docker compose up -d`).
2. O AdventureWorks é atualizado pela DAG `adventureworks_sales_dw` (disparo manual); o domínio B3 pelas DAGs `b3_cotacoes_incremental` (dias úteis às 19h) e `b3_financeiro_incremental` (segundas-feiras às 7h), que precisam estar despausadas.
3. No Power BI Desktop, usar Atualizar; conferir a data da última carga em `dw.etl_control` de cada banco.
