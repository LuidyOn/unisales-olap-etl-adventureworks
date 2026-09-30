# Evidências para o Artigo — Checklist

Use este arquivo para registrar as evidências da execução real do projeto. Os itens marcados como `[PENDENTE]` dependem da execução no seu ambiente; **não preencha com valores inventados**. Os "valores de referência" indicados foram obtidos em um teste local com o pacote atual do AdventureWorks (pedidos de 2022 a 2025) e servem apenas para conferência: se sua base for de outra versão (2011 a 2014), os números serão diferentes.

Sugestão de pasta para os prints: `docs/prints/` (crie ao coletar as imagens).

## 1. Star Schema

- [ ] Print do diagrama renderizado a partir de `docs/star_schema.puml` (plantuml.com ou extensão do VS Code).
- Arquivo: `[PENDENTE: docs/prints/star_schema.png]`

## 2. DAG no Airflow

- [ ] Print da DAG `adventureworks_sales_dw` na visão *Graph* (tasks: prepare_staging → extract_incremental → load_dimensions → load_fact_sales → validate_load → update_watermark).
- Arquivo: `[PENDENTE: docs/prints/dag_graph.png]`

## 3. Execução bem-sucedida

- [ ] Print da execução com todas as tasks em verde (*success*).
- [ ] Print do log da task `extract_incremental` mostrando o watermark usado e a quantidade de itens extraídos.
- [ ] Print do log da task `update_watermark` mostrando "Watermark: antes = ... | depois = ...".
- Arquivos: `[PENDENTE: docs/prints/run_success.png, log_extract.png, log_watermark.png]`

## 4. Demonstração da primeira carga (Execução 1)

| Item | Valor obtido | Referência |
|------|--------------|------------|
| Watermark antes (`SELECT * FROM dw.etl_control`) | `[PENDENTE]` | `NULL` |
| Itens extraídos para a staging (log de `extract_incremental`) | `[PENDENTE]` | 121.317 |
| Linhas em `dw.fact_sales` após a carga | `[PENDENTE]` | 121.317 |
| Linhas em `dw.dim_date` / `dim_product` / `dim_customer` / `dim_territory` | `[PENDENTE]` | 1.124 / 266 / 19.119 / 10 |
| Watermark depois | `[PENDENTE]` | maior `modifieddate` da origem |
| Duração da execução | `[PENDENTE]` | poucos segundos |

## 5. Demonstração da segunda carga incremental sem alterações (Execução 2)

| Item | Valor obtido | Referência |
|------|--------------|------------|
| Watermark antes | `[PENDENTE]` | igual ao "depois" da Execução 1 |
| Itens extraídos | `[PENDENTE]` | 0 |
| Linhas afetadas na fato | `[PENDENTE]` | 0 |
| Watermark depois | `[PENDENTE]` | inalterado |

## 6. Demonstração da carga incremental após alteração/inserção de teste (Execução 3)

Alterações aplicadas na origem (ver README, seção "Como testar a incrementalidade"): `[PENDENTE: descrever exatamente o que foi alterado/inserido]`

| Item | Valor obtido | Referência |
|------|--------------|------------|
| Watermark antes | `[PENDENTE]` | igual ao da Execução 2 |
| Itens extraídos | `[PENDENTE]` | 4 com o roteiro do README (1 item alterado + 1 item novo + 2 itens do produto renomeado) |
| Linhas em `dw.fact_sales` após a carga | `[PENDENTE]` | 121.318 |
| Item alterado refletido na fato (`SELECT ... WHERE sales_order_detail_id = 1`) | `[PENDENTE]` | `order_qty` atualizado, sem duplicata |
| Produto renomeado refletido em `dw.dim_product` | `[PENDENTE]` | nome com sufixo " (teste)" |
| Watermark depois | `[PENDENTE]` | data/hora da alteração de teste |

- [ ] Print do log de `extract_incremental` da Execução 3.
- [ ] Print de `SELECT * FROM dw.etl_control;` antes e depois.

## 7. Resultado dos 10 indicadores (`sql/03_kpis.sql`)

Execute `psql -d Adventureworks -f sql/03_kpis.sql` após a carga e registre:

| KPI | Indicador | Resultado |
|-----|-----------|-----------|
| 01 | Receita líquida total | `[PENDENTE]` |
| 02 | Total de pedidos | `[PENDENTE]` |
| 03 | Quantidade total de itens vendidos | `[PENDENTE]` |
| 04 | Ticket médio por pedido | `[PENDENTE]` |
| 05 | Desconto total concedido | `[PENDENTE]` |
| 06 | Clientes compradores distintos | `[PENDENTE]` |
| 07 | Receita mensal | `[PENDENTE: colar tabela ano/mês ou print]` |
| 08 | Receita por categoria de produto | `[PENDENTE: colar tabela]` |
| 09 | Receita por território | `[PENDENTE: colar tabela]` |
| 10 | Top 5 produtos por receita | `[PENDENTE: colar tabela]` |

- [ ] Print (ou saída em texto) de cada consulta.

## 8. Validação (`sql/04_validation.sql`)

| Verificação | Resultado | Esperado |
|-------------|-----------|----------|
| Registros da `fact_sales` | `[PENDENTE]` | igual ao total de itens do OLTP |
| Registros das dimensões | `[PENDENTE]` | > 0 em todas |
| Fato sem dimensão correspondente | `[PENDENTE]` | 0 em todas as colunas |
| Duplicidade de `sales_order_detail_id` | `[PENDENTE]` | nenhuma linha |
| Intervalo de datas carregado | `[PENDENTE]` | igual ao intervalo do OLTP |
| Cálculo financeiro incoerente | `[PENDENTE]` | 0 |
| Itens origem x DW | `[PENDENTE]` | iguais |

## 9. Quantidade de registros processados e watermarks

| Execução | Registros processados | Watermark antes | Watermark depois |
|----------|----------------------|-----------------|------------------|
| 1 (carga inicial) | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| 2 (sem alterações) | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |
| 3 (após teste) | `[PENDENTE]` | `[PENDENTE]` | `[PENDENTE]` |

Fonte: coluna `last_rows_processed` e `last_successful_modified_at` de `dw.etl_control`, e logs do Airflow.

## 10. URL final do GitHub

- Repositório: `[PENDENTE: https://github.com/<usuario>/unisales-olap-etl-adventureworks]`
- Commit/tag da versão entregue: `[PENDENTE]`

## 11. Observações e padrões encontrados nos indicadores

Preencher após analisar os resultados dos KPIs 07 a 10:

- Evolução das vendas ao longo do tempo (KPI 07): `[PENDENTE]`
- Categorias com maior receita (KPI 08): `[PENDENTE]`
- Diferenças entre territórios (KPI 09): `[PENDENTE]`
- Produtos com maior participação (KPI 10): `[PENDENTE]`
- Outras observações: `[PENDENTE]`
