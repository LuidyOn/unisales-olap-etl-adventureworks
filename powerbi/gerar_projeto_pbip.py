"""
Gera o projeto Power BI (PBIP) do dashboard a partir de definições em Python:

    powerbi/dashboard_adventureworks_b3.pbip
    powerbi/dashboard_adventureworks_b3.SemanticModel/   (modelo semântico em TMDL)
    powerbi/dashboard_adventureworks_b3.Report/          (relatório em PBIR)

Formatos oficiais: PBIP (Power BI Project), TMDL (Tabular Model Definition Language)
e PBIR (Power BI enhanced report format). Os identificadores (lineageTag, nomes de
páginas e visuais) são determinísticos (uuid5), portanto regenerar não altera o que
não mudou. Atenção: o Power BI Desktop reescreve os arquivos ao salvar; depois de
editar o projeto no Desktop, não execute este gerador sem transportar as alterações.

Uso:  python powerbi/gerar_projeto_pbip.py
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NOME = "dashboard_adventureworks_b3"
PASTA_MODELO = RAIZ / f"{NOME}.SemanticModel"
PASTA_RELATORIO = RAIZ / f"{NOME}.Report"
NAMESPACE = uuid.UUID("6f2c1d2e-3a4b-4c5d-8e9f-0a1b2c3d4e5f")


def tag(*partes: str) -> str:
    """lineageTag/identificador determinístico."""
    return str(uuid.uuid5(NAMESPACE, "|".join(partes)))


def escrever(caminho: Path, conteudo: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(conteudo, encoding="utf-8", newline="\n")


# =============================================================================
# 1. Modelo semântico (TMDL)
# =============================================================================

# tipo lógico -> (dataType TMDL, tipo M, formatString padrão, anotação de data)
TIPOS = {
    "int":      ("int64", "Int64.Type", "0", None),
    "money":    ("decimal", "Currency.Type", "#,0.00", None),
    "double":   ("double", "type number", "#,0.00", None),
    "pct":      ("double", "type number", "0.00", None),
    "text":     ("string", "type text", None, None),
    "date":     ("dateTime", "type date", "Short Date", "Date"),
    "datetime": ("dateTime", "type datetime", "General Date", "DateTime"),
}

# Tabelas: (nome no modelo, banco (parâmetro M), objeto no PostgreSQL, colunas, opções)
# Coluna: (nome, tipo lógico, opções) - opções: hidden, key, sort=<coluna>, none (summarizeBy none), sum
TABELAS = [
    {
        "nome": "dim_date", "banco": "PostgresBancoAdventureWorks", "objeto": "dim_date", "data": True,
        "colunas": [
            ("date_key", "int", {"hidden": True}), ("full_date", "date", {"key": True}),
            ("day", "int", {}), ("month", "int", {}), ("month_name", "text", {"sort": "month"}),
            ("quarter", "int", {}), ("year", "int", {}),
        ],
        "calculadas": [("AnoMes", "string", 'FORMAT ( [full_date], "yyyy-MM" )')],
    },
    {
        "nome": "dim_product", "banco": "PostgresBancoAdventureWorks", "objeto": "dim_product",
        "colunas": [
            ("product_key", "int", {"hidden": True}), ("product_id", "int", {}),
            ("product_name", "text", {}), ("subcategory_name", "text", {}), ("category_name", "text", {}),
        ],
    },
    {
        "nome": "dim_customer", "banco": "PostgresBancoAdventureWorks", "objeto": "dim_customer",
        "colunas": [
            ("customer_key", "int", {"hidden": True}), ("customer_id", "int", {}),
            ("customer_name", "text", {}), ("customer_type", "text", {}),
        ],
    },
    {
        "nome": "dim_territory", "banco": "PostgresBancoAdventureWorks", "objeto": "dim_territory",
        "colunas": [
            ("territory_key", "int", {"hidden": True}), ("territory_id", "int", {}),
            ("territory_name", "text", {}), ("country_region_code", "text", {}), ("territory_group", "text", {}),
        ],
    },
    {
        "nome": "fact_sales", "banco": "PostgresBancoAdventureWorks", "objeto": "fact_sales",
        "colunas": [
            ("sales_order_detail_id", "int", {"hidden": True}), ("sales_order_id", "int", {"none": True}),
            ("date_key", "int", {"hidden": True}), ("product_key", "int", {"hidden": True}),
            ("customer_key", "int", {"hidden": True}), ("territory_key", "int", {"hidden": True}),
            ("order_qty", "int", {"sum": True}), ("unit_price", "money", {"none": True}),
            ("unit_price_discount", "pct", {"none": True}), ("gross_amount", "money", {"sum": True}),
            ("discount_amount", "money", {"sum": True}), ("net_amount", "money", {"sum": True}),
            ("source_modified_at", "datetime", {"hidden": True}),
        ],
    },
    {
        "nome": "etl_control_aw", "banco": "PostgresBancoAdventureWorks", "objeto": "etl_control",
        "colunas": [
            ("process_name", "text", {}), ("last_successful_modified_at", "datetime", {}),
            ("last_run_at", "datetime", {}), ("last_rows_processed", "int", {"none": True}),
        ],
    },
    {
        "nome": "dim_empresa", "banco": "PostgresBancoB3", "objeto": "dim_empresa",
        "colunas": [
            ("empresa_key", "int", {"hidden": True}), ("ticker", "text", {}),
            ("nome", "text", {}), ("setor", "text", {}), ("cd_cvm", "text", {}),
        ],
    },
    {
        "nome": "dim_data", "banco": "PostgresBancoB3", "objeto": "dim_data", "data": True,
        "colunas": [
            ("data_key", "int", {"hidden": True}), ("data", "date", {"key": True}),
            ("dia", "int", {}), ("mes", "int", {}), ("nome_mes", "text", {"sort": "mes"}),
            ("trimestre", "int", {}), ("ano", "int", {}),
        ],
    },
    {
        "nome": "fact_financeiro_anual", "banco": "PostgresBancoB3", "objeto": "fact_financeiro_anual",
        "colunas": [
            ("empresa_key", "int", {"hidden": True}), ("data_key", "int", {"hidden": True}),
            ("exercicio", "int", {"none": True}), ("dt_refer", "date", {}), ("versao", "int", {"none": True}),
            ("receita_liquida", "double", {"sum": True}), ("resultado_operacional", "double", {"sum": True}),
            ("lucro_liquido", "double", {"sum": True}), ("ativo_total", "double", {"sum": True}),
            ("passivo_circulante", "double", {"sum": True}), ("passivo_nao_circulante", "double", {"sum": True}),
            ("patrimonio_liquido", "double", {"sum": True}),
            ("fonte_arquivo", "text", {}), ("data_coleta", "datetime", {"hidden": True}),
        ],
    },
    {
        "nome": "fact_cotacao_diaria", "banco": "PostgresBancoB3", "objeto": "fact_cotacao_diaria",
        "colunas": [
            ("empresa_key", "int", {"hidden": True}), ("data_key", "int", {"hidden": True}),
            ("fechamento_ajustado", "double", {"none": True}), ("data_coleta", "datetime", {"hidden": True}),
        ],
    },
    {
        "nome": "vw_indicadores_anuais", "banco": "PostgresBancoB3", "objeto": "vw_indicadores_anuais",
        "colunas": [
            ("ticker", "text", {}), ("nome", "text", {}), ("setor", "text", {}), ("exercicio", "int", {"none": True}),
            ("roe_pct", "pct", {"none": True}), ("roa_pct", "pct", {"none": True}),
            ("margem_liquida_pct", "pct", {"none": True}), ("margem_operacional_pct", "pct", {"none": True}),
            ("endividamento_geral_pct", "pct", {"none": True}), ("receita_liquida_mi", "double", {"none": True}),
            ("lucro_liquido_mi", "double", {"none": True}), ("crescimento_receita_pct", "pct", {"none": True}),
            ("crescimento_lucro_pct", "pct", {"none": True}), ("variacao_lucro_mi", "double", {"none": True}),
            ("variacao_cotacao_ano_pct", "pct", {"none": True}),
        ],
    },
    {
        "nome": "etl_control_b3", "banco": "PostgresBancoB3", "objeto": "etl_control",
        "colunas": [
            ("process_name", "text", {}), ("chave", "text", {}), ("ultima_data_pregao", "date", {}),
            ("versao_arquivo_fonte", "text", {}), ("last_run_at", "datetime", {}),
            ("last_rows_processed", "int", {"none": True}),
        ],
    },
]

# Relacionamentos: (tabela/coluna do lado N, tabela/coluna do lado 1)
RELACIONAMENTOS = [
    ("fact_sales.date_key", "dim_date.date_key"),
    ("fact_sales.product_key", "dim_product.product_key"),
    ("fact_sales.customer_key", "dim_customer.customer_key"),
    ("fact_sales.territory_key", "dim_territory.territory_key"),
    ("fact_financeiro_anual.empresa_key", "dim_empresa.empresa_key"),
    ("fact_financeiro_anual.data_key", "dim_data.data_key"),
    ("fact_cotacao_diaria.empresa_key", "dim_empresa.empresa_key"),
    ("fact_cotacao_diaria.data_key", "dim_data.data_key"),
    ("vw_indicadores_anuais.ticker", "dim_empresa.ticker"),
]

# Medidas: (tabela, nome, expressão DAX, formatString, pasta, descrição, opções)
MEDIDAS = [
    # ---- Domínio 1: AdventureWorks (KPIs 01 a 10 em medidas distintas) ----
    ("fact_sales", "Receita Líquida", "SUM ( fact_sales[net_amount] )", "#,0.00", "01 Indicadores",
     "KPI 01 - soma de net_amount (moeda do AdventureWorks)."),
    ("fact_sales", "Total de Pedidos", "DISTINCTCOUNT ( fact_sales[sales_order_id] )", "#,0", "01 Indicadores",
     "KPI 02 - contagem distinta de pedidos (um pedido tem vários itens)."),
    ("fact_sales", "Itens Vendidos", "SUM ( fact_sales[order_qty] )", "#,0", "01 Indicadores",
     "KPI 03 - unidades vendidas."),
    ("fact_sales", "Ticket Médio", "DIVIDE ( [Receita Líquida], [Total de Pedidos] )", "#,0.00", "01 Indicadores",
     "KPI 04 - receita líquida por pedido."),
    ("fact_sales", "Desconto Total", "SUM ( fact_sales[discount_amount] )", "#,0.00", "01 Indicadores",
     "KPI 05 - desconto concedido."),
    ("fact_sales", "Clientes Distintos", "DISTINCTCOUNT ( fact_sales[customer_key] )", "#,0", "01 Indicadores",
     "KPI 06 - clientes com pelo menos um pedido."),
    ("fact_sales", "Receita Ano Anterior",
     "VAR AnoAtual = MAX ( dim_date[year] )\nRETURN\n    CALCULATE ( [Receita Líquida], REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual - 1 )",
     "#,0.00", "02 Apoio", "Receita do ano-calendário anterior ao ano no contexto (dim_date não é calendário contínuo)."),
    ("fact_sales", "Crescimento Anual da Receita",
     "VAR Anterior = [Receita Ano Anterior]\nRETURN\n    IF ( Anterior > 0, DIVIDE ( [Receita Líquida], Anterior ) - 1 )",
     "0.00%", "01 Indicadores", "KPI 07 (evolução temporal) - receita do ano / receita do ano anterior - 1; 2022 e 2025 são anos parciais."),
    ("fact_sales", "Participação na Receita (Categoria)",
     "DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_product[category_name] ) ) )",
     "0.00%", "01 Indicadores", "KPI 08 - participação da categoria na receita das categorias visíveis."),
    ("fact_sales", "Participação na Receita (Território)",
     "DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_territory[territory_name] ) ) )",
     "0.00%", "01 Indicadores", "KPI 09 - participação do território na receita dos territórios visíveis."),
    ("fact_sales", "Receita Top 5 Produtos",
     "IF (\n    RANKX ( ALLSELECTED ( dim_product[product_name] ), [Receita Líquida],, DESC ) <= 5,\n    [Receita Líquida]\n)",
     "#,0.00", "01 Indicadores", "KPI 10 - receita apenas dos cinco produtos de maior receita (demais ficam vazios)."),
    ("fact_sales", "Participação dos Top 5 Produtos",
     "DIVIDE (\n    SUMX ( TOPN ( 5, ALLSELECTED ( dim_product[product_name] ), [Receita Líquida], DESC ), [Receita Líquida] ),\n    CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_product[product_name] ) )\n)",
     "0.00%", "01 Indicadores", "KPI 10 - participação dos cinco maiores produtos na receita."),
    ("fact_sales", "Receita Bruta", "SUM ( fact_sales[gross_amount] )", "#,0.00", "02 Apoio", "Receita antes dos descontos."),
    ("fact_sales", "Taxa de Desconto", "DIVIDE ( [Desconto Total], [Receita Bruta] )", "0.00%", "02 Apoio",
     "Desconto total / receita bruta."),
    ("fact_sales", "Itens por Pedido", "DIVIDE ( [Itens Vendidos], [Total de Pedidos] )", "#,0.00", "02 Apoio",
     "Unidades por pedido."),
    ("etl_control_aw", "Última Carga AdventureWorks", "MAX ( etl_control_aw[last_run_at] )", "dd/mm/yyyy hh:nn", "03 Controle",
     "Data/hora da última execução bem-sucedida da DAG adventureworks_sales_dw."),
    # ---- Domínio 2: B3 ----
    ("fact_financeiro_anual", "Receita Líquida (R$ mi)", "SUM ( fact_financeiro_anual[receita_liquida] )", "#,0.00", "01 Indicadores",
     "KPI 06 B3 - conta 3.01 em R$ milhões."),
    ("fact_financeiro_anual", "Lucro Líquido (R$ mi)", "SUM ( fact_financeiro_anual[lucro_liquido] )", "#,0.00", "01 Indicadores",
     "KPI 07 B3 - conta 3.11 em R$ milhões."),
    ("fact_financeiro_anual", "Resultado Operacional (R$ mi)", "SUM ( fact_financeiro_anual[resultado_operacional] )", "#,0.00", "02 Apoio",
     "Conta 3.05 em R$ milhões."),
    ("fact_financeiro_anual", "Ativo Total (R$ mi)", "SUM ( fact_financeiro_anual[ativo_total] )", "#,0.00", "02 Apoio", "Conta 1."),
    ("fact_financeiro_anual", "Patrimônio Líquido (R$ mi)", "SUM ( fact_financeiro_anual[patrimonio_liquido] )", "#,0.00", "02 Apoio", "Conta 2.03."),
    ("fact_financeiro_anual", "Passivo Total (R$ mi)",
     "SUM ( fact_financeiro_anual[passivo_circulante] ) + SUM ( fact_financeiro_anual[passivo_nao_circulante] )",
     "#,0.00", "02 Apoio", "Contas 2.01 + 2.02."),
    ("fact_financeiro_anual", "Contexto Unitário",
     "HASONEVALUE ( dim_empresa[ticker] ) && HASONEVALUE ( fact_financeiro_anual[exercicio] )",
     None, "02 Apoio", "Verdadeiro com uma empresa e um exercício no contexto; protege as razões.", {"hidden": True}),
    ("fact_financeiro_anual", "ROE", "IF ( [Contexto Unitário], DIVIDE ( [Lucro Líquido (R$ mi)], [Patrimônio Líquido (R$ mi)] ) )",
     "0.00%", "01 Indicadores", "KPI 01 B3 - lucro líquido / patrimônio líquido."),
    ("fact_financeiro_anual", "ROA", "IF ( [Contexto Unitário], DIVIDE ( [Lucro Líquido (R$ mi)], [Ativo Total (R$ mi)] ) )",
     "0.00%", "01 Indicadores", "KPI 02 B3 - lucro líquido / ativo total."),
    ("fact_financeiro_anual", "Margem Líquida", "IF ( [Contexto Unitário], DIVIDE ( [Lucro Líquido (R$ mi)], [Receita Líquida (R$ mi)] ) )",
     "0.00%", "01 Indicadores", "KPI 03 B3 - lucro líquido / receita líquida."),
    ("fact_financeiro_anual", "Margem Operacional",
     "IF ( [Contexto Unitário], DIVIDE ( [Resultado Operacional (R$ mi)], [Receita Líquida (R$ mi)] ) )",
     "0.00%", "01 Indicadores", "KPI 04 B3 - resultado operacional / receita líquida."),
    ("fact_financeiro_anual", "Endividamento Geral",
     "IF ( [Contexto Unitário], DIVIDE ( [Passivo Total (R$ mi)], [Ativo Total (R$ mi)] ) )",
     "0.00%", "01 Indicadores", "KPI 05 B3 - passivo total / ativo total."),
    ("fact_financeiro_anual", "Receita Exercício Anterior (R$ mi)",
     "VAR Ex = MAX ( fact_financeiro_anual[exercicio] )\nRETURN\n    CALCULATE ( [Receita Líquida (R$ mi)], REMOVEFILTERS ( dim_data ), fact_financeiro_anual[exercicio] = Ex - 1 )",
     "#,0.00", "02 Apoio", "Receita do exercício imediatamente anterior."),
    ("fact_financeiro_anual", "Crescimento da Receita",
     "VAR Anterior = [Receita Exercício Anterior (R$ mi)]\nRETURN\n    IF ( [Contexto Unitário] && Anterior > 0, DIVIDE ( [Receita Líquida (R$ mi)], Anterior ) - 1 )",
     "0.00%", "01 Indicadores", "KPI 08 B3 - receita / receita anterior - 1; vazio sem exercício anterior ou base <= 0."),
    ("fact_financeiro_anual", "Lucro Exercício Anterior (R$ mi)",
     "VAR Ex = MAX ( fact_financeiro_anual[exercicio] )\nRETURN\n    CALCULATE ( [Lucro Líquido (R$ mi)], REMOVEFILTERS ( dim_data ), fact_financeiro_anual[exercicio] = Ex - 1 )",
     "#,0.00", "02 Apoio", "Lucro do exercício imediatamente anterior."),
    ("fact_financeiro_anual", "Crescimento do Lucro",
     "VAR Anterior = [Lucro Exercício Anterior (R$ mi)]\nRETURN\n    IF ( [Contexto Unitário] && Anterior > 0, DIVIDE ( [Lucro Líquido (R$ mi)], Anterior ) - 1 )",
     "0.00%", "01 Indicadores", "KPI 09 B3 - lucro / lucro anterior - 1; vazio com base <= 0."),
    ("fact_financeiro_anual", "Variação do Lucro (R$ mi)",
     "VAR Anterior = [Lucro Exercício Anterior (R$ mi)]\nRETURN\n    IF ( [Contexto Unitário] && NOT ISBLANK ( Anterior ), [Lucro Líquido (R$ mi)] - Anterior )",
     "#,0.00", "01 Indicadores", "Variação absoluta do lucro (cobre bases negativas)."),
    ("fact_cotacao_diaria", "Fechamento Ajustado (R$)", "SUM ( fact_cotacao_diaria[fechamento_ajustado] )", "#,0.00", "01 Indicadores",
     "Fechamento ajustado; um valor por empresa e dia."),
    ("fact_cotacao_diaria", "Fechamento Médio (R$)", "AVERAGE ( fact_cotacao_diaria[fechamento_ajustado] )", "#,0.00", "02 Apoio",
     "Média dos fechamentos no período filtrado."),
    ("fact_cotacao_diaria", "Primeiro Fechamento (R$)",
     "VAR PrimeiraData = MINX ( fact_cotacao_diaria, RELATED ( dim_data[data] ) )\nRETURN\n    CALCULATE ( SUM ( fact_cotacao_diaria[fechamento_ajustado] ), dim_data[data] = PrimeiraData )",
     "#,0.00", "02 Apoio", "Fechamento da primeira data com cotação no período."),
    ("fact_cotacao_diaria", "Último Fechamento (R$)",
     "VAR UltimaData = MAXX ( fact_cotacao_diaria, RELATED ( dim_data[data] ) )\nRETURN\n    CALCULATE ( SUM ( fact_cotacao_diaria[fechamento_ajustado] ), dim_data[data] = UltimaData )",
     "#,0.00", "02 Apoio", "Fechamento da última data com cotação no período."),
    ("fact_cotacao_diaria", "Variação da Cotação",
     "IF (\n    HASONEVALUE ( dim_empresa[ticker] ),\n    DIVIDE ( [Último Fechamento (R$)], [Primeiro Fechamento (R$)] ) - 1\n)",
     "0.00%", "01 Indicadores", "KPI 10 B3 - último / primeiro fechamento do período - 1 (uma empresa)."),
    ("fact_cotacao_diaria", "Pregões", "COUNTROWS ( fact_cotacao_diaria )", "#,0", "02 Apoio", "Pregões no período filtrado."),
    ("etl_control_b3", "Último Pregão Carregado", "MAX ( etl_control_b3[ultima_data_pregao] )", "dd/mm/yyyy", "03 Controle",
     "Último pregão carregado pela DAG b3_cotacoes_incremental."),
    ("etl_control_b3", "Última Carga B3", "MAX ( etl_control_b3[last_run_at] )", "dd/mm/yyyy hh:nn", "03 Controle",
     "Última execução bem-sucedida das DAGs do domínio B3."),
]

PARAMETROS = [
    ("PostgresServidor", "localhost:5432", "Servidor e porta do PostgreSQL do projeto"),
    ("PostgresBancoAdventureWorks", "Adventureworks", "Banco com o DW de vendas"),
    ("PostgresBancoB3", "b3", "Banco com o DW financeiro"),
]


def tmdl_coluna(tabela: str, nome: str, tipo: str, op: dict) -> str:
    data_type, _, fmt, anot_data = TIPOS[tipo]
    linhas = [f"\tcolumn {nome}", f"\t\tdataType: {data_type}"]
    if op.get("key"):
        linhas.append("\t\tisKey")
    if op.get("hidden"):
        linhas.append("\t\tisHidden")
    if fmt:
        linhas.append(f"\t\tformatString: {fmt}")
    linhas.append(f"\t\tlineageTag: {tag('col', tabela, nome)}")
    if op.get("sort"):
        linhas.append(f"\t\tsortByColumn: {op['sort']}")
    somar = op.get("sum") and not op.get("none")
    linhas.append(f"\t\tsummarizeBy: {'sum' if somar else 'none'}")
    linhas.append(f"\t\tsourceColumn: {nome}")
    linhas.append("")
    linhas.append(f"\t\tannotation SummarizationSetBy = {'Automatic' if somar else 'User'}")
    if anot_data:
        linhas.append("")
        linhas.append(f"\t\tannotation UnderlyingDateTimeDataType = {anot_data}")
    linhas.append("")
    return "\n".join(linhas)


def tmdl_coluna_calculada(tabela: str, nome: str, data_type: str, expressao: str) -> str:
    return "\n".join([
        f"\tcolumn {nome} = {expressao}",
        f"\t\tdataType: {data_type}",
        "\t\tisDataTypeInferred",
        f"\t\tlineageTag: {tag('calc', tabela, nome)}",
        "\t\tsummarizeBy: none",
        "",
        "\t\tannotation SummarizationSetBy = Automatic",
        "",
    ])


def tmdl_medida(tabela: str, nome: str, dax: str, fmt: str | None, pasta: str, descricao: str, op: dict | None = None) -> str:
    op = op or {}
    linhas = [f"\t/// {descricao}"]
    if "\n" in dax:
        linhas.append(f"\tmeasure '{nome}' =")
        linhas.extend("\t\t\t" + l for l in dax.split("\n"))
    else:
        linhas.append(f"\tmeasure '{nome}' = {dax}")
    if fmt:
        linhas.append(f"\t\tformatString: {fmt}")
    if op.get("hidden"):
        linhas.append("\t\tisHidden")
    linhas.append(f"\t\tdisplayFolder: {pasta}")
    linhas.append(f"\t\tlineageTag: {tag('measure', tabela, nome)}")
    linhas.append("")
    return "\n".join(linhas)


def tmdl_particao(t: dict) -> str:
    tipos_m = ", ".join(f'{{"{c}", {TIPOS[tipo][1]}}}' for c, tipo, _ in t["colunas"])
    m = [
        "let",
        f'    Fonte = PostgreSQL.Database({t["banco"]} , {{}}),'.replace(" , {}", ""),
    ]
    # expressão M explícita (sem credenciais): servidor e banco vêm dos parâmetros
    m = [
        "let",
        f"    Fonte = PostgreSQL.Database(PostgresServidor, {t['banco']}),",
        f'    Tabela = Fonte{{[Schema="dw",Item="{t["objeto"]}"]}}[Data],',
        f"    Tipos = Table.TransformColumnTypes(Tabela, {{{tipos_m}}})",
        "in",
        "    Tipos",
    ]
    linhas = [f"\tpartition {t['nome']} = m", "\t\tmode: import", "\t\tsource ="]
    linhas.extend("\t\t\t\t" + l for l in m)
    linhas.append("")
    linhas.append("\tannotation PBI_ResultType = Table")
    linhas.append("")
    return "\n".join(linhas)


def gerar_modelo() -> None:
    d = PASTA_MODELO / "definition"
    escrever(PASTA_MODELO / "definition.pbism", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0",
        "settings": {},
    }, indent=2, ensure_ascii=False) + "\n")
    escrever(d / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n\n")

    ordem = [p[0] for p in PARAMETROS] + [t["nome"] for t in TABELAS]
    modelo = [
        "model Model",
        "\tculture: pt-BR",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: pt-BR",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        f"\tannotation PBI_QueryOrder = {json.dumps(ordem, ensure_ascii=False)}",
        "",
        "\tannotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        '\tannotation PBI_ProTooling = ["DevMode"]',
        "",
    ]
    modelo.extend(f"ref table {t['nome']}" for t in TABELAS)
    modelo.append("")
    modelo.append("ref cultureInfo pt-BR")
    modelo.append("")
    escrever(d / "model.tmdl", "\n".join(modelo))

    escrever(d / "cultures" / "pt-BR.tmdl", "\n".join([
        "cultureInfo pt-BR",
        "",
        "\tlinguisticMetadata =",
        "\t\t\t{",
        '\t\t\t  "Version": "1.0.0",',
        '\t\t\t  "Language": "pt-BR"',
        "\t\t\t}",
        "\t\tcontentType: json",
        "",
    ]))

    exps = []
    for nome, valor, descricao in PARAMETROS:
        exps.append(f"/// {descricao}")
        exps.append(f'expression {nome} = "{valor}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]')
        exps.append(f"\tlineageTag: {tag('expr', nome)}")
        exps.append("")
        exps.append("\tannotation PBI_ResultType = Text")
        exps.append("")
    escrever(d / "expressions.tmdl", "\n".join(exps))

    rels = []
    for origem, destino in RELACIONAMENTOS:
        rels.append(f"relationship {tag('rel', origem, destino)}")
        rels.append(f"\tfromColumn: {origem}")
        rels.append(f"\ttoColumn: {destino}")
        rels.append("")
    escrever(d / "relationships.tmdl", "\n".join(rels))

    for t in TABELAS:
        partes = [f"table {t['nome']}", f"\tlineageTag: {tag('table', t['nome'])}"]
        if t.get("data"):
            partes.append("\tdataCategory: Time")
        partes.append("")
        for nome, tipo, op in t["colunas"]:
            partes.append(tmdl_coluna(t["nome"], nome, tipo, op))
        for nome, data_type, expressao in t.get("calculadas", []):
            partes.append(tmdl_coluna_calculada(t["nome"], nome, data_type, expressao))
        for m in MEDIDAS:
            if m[0] == t["nome"]:
                partes.append(tmdl_medida(*m))
        partes.append(tmdl_particao(t))
        escrever(d / "tables" / f"{t['nome']}.tmdl", "\n".join(partes))


# =============================================================================
# 2. Relatório (PBIR)
# =============================================================================

S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
SCHEMA_PAGE = S + "page/2.1.0/schema.json"
SCHEMA_VISUAL = S + "visualContainer/2.5.0/schema.json"
SCHEMA_REPORT = S + "report/3.1.0/schema.json"
LARGURA, ALTURA = 1280, 720


def col(tabela: str, coluna: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": coluna}}


def med(tabela: str, medida: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": medida}}


def ref(campo: dict) -> str:
    tipo = "Column" if "Column" in campo else "Measure"
    return f"{campo[tipo]['Expression']['SourceRef']['Entity']}.{campo[tipo]['Property']}"


def literal(valor: str) -> dict:
    return {"expr": {"Literal": {"Value": valor}}}


def visual(pagina: str, nome: str, tipo: str, x: int, y: int, w: int, h: int, papeis: dict,
           titulo: str | None = None, objects: dict | None = None, ordenar_por: dict | None = None,
           direcao: str = "Descending") -> dict:
    """Monta um visualContainer PBIR. papeis = {"Category": [campo, ...], "Y": [...], ...}"""
    v = {
        "$schema": SCHEMA_VISUAL,
        "name": tag("visual", pagina, nome)[:20],
        "position": {"x": x, "y": y, "z": 0, "height": h, "width": w},
        "visual": {
            "visualType": tipo,
            "query": {"queryState": {
                papel: {"projections": [{"field": campo, "queryRef": ref(campo)} for campo in campos]}
                for papel, campos in papeis.items()
            }},
            "drillFilterOtherVisuals": True,
        },
    }
    if ordenar_por:
        v["visual"]["query"]["sortDefinition"] = {"sort": [{"field": ordenar_por, "direction": direcao}], "isDefaultSort": False}
    if objects:
        v["visual"]["objects"] = objects
    if titulo:
        v["visual"]["visualContainerObjects"] = {"title": [{"properties": {"show": literal("true"), "text": literal(f"'{titulo}'")}}]}
    return v


def cartao(pagina, nome, x, y, medida, titulo, w=200, h=100):
    return visual(pagina, nome, "card", x, y, w, h, {"Values": [medida]}, titulo)


def segmentador(pagina, nome, x, y, campo, titulo, w=200, h=100, unico=False, lista=False):
    objs = {}
    if not lista:
        objs["data"] = [{"properties": {"mode": literal("'Dropdown'")}}]
    if unico:
        objs["selection"] = [{"properties": {"singleSelect": literal("true")}}]
    return visual(pagina, nome, "slicer", x, y, w, h, {"Values": [campo]}, titulo, objects=objs or None)


# ---- Campos ----------------------------------------------------------------
FS, DD, DP, DC, DT = "fact_sales", "dim_date", "dim_product", "dim_customer", "dim_territory"
FF, FC, DE, DA = "fact_financeiro_anual", "fact_cotacao_diaria", "dim_empresa", "dim_data"


def pagina_1():
    p = "visao_comercial"; vs = []
    for i, (m, t) in enumerate([("Receita Líquida", "Receita líquida"), ("Total de Pedidos", "Pedidos"), ("Itens Vendidos", "Itens vendidos"),
                                ("Ticket Médio", "Ticket médio"), ("Desconto Total", "Desconto total"), ("Clientes Distintos", "Clientes distintos")]):
        vs.append(cartao(p, f"card{i}", 20 + i * 210, 20, med(FS, m), t))
    vs.append(segmentador(p, "sl_ano", 20, 140, col(DD, "year"), "Ano"))
    vs.append(segmentador(p, "sl_grupo", 240, 140, col(DT, "territory_group"), "Grupo de territórios"))
    vs.append(segmentador(p, "sl_tipo", 460, 140, col(DC, "customer_type"), "Tipo de cliente"))
    vs.append(cartao(p, "card_cresc", 680, 140, med(FS, "Crescimento Anual da Receita"), "Crescimento anual da receita (ano selecionado)", w=280, h=120))
    vs.append(cartao(p, "card_carga", 980, 140, med("etl_control_aw", "Última Carga AdventureWorks"), "Última carga do DW", w=280, h=120))
    vs.append(visual(p, "linha_receita", "lineChart", 20, 280, 760, 420,
                     {"Category": [col(DD, "AnoMes")], "Y": [med(FS, "Receita Líquida")]}, "Receita líquida por mês (KPI 07)"))
    vs.append(visual(p, "col_pedidos", "columnChart", 800, 280, 460, 420,
                     {"Category": [col(DD, "year")], "Y": [med(FS, "Total de Pedidos")]}, "Pedidos por ano"))
    return "Visão comercial (AdventureWorks)", p, vs


def pagina_2():
    p = "produtos_categorias"; vs = []
    vs.append(segmentador(p, "sl_ano", 20, 20, col(DD, "year"), "Ano"))
    vs.append(cartao(p, "card_top5", 240, 20, med(FS, "Participação dos Top 5 Produtos"), "Participação dos 5 maiores produtos (KPI 10)", w=300))
    vs.append(cartao(p, "card_desc", 560, 20, med(FS, "Taxa de Desconto"), "Taxa média de desconto"))
    vs.append(cartao(p, "card_itens", 780, 20, med(FS, "Itens por Pedido"), "Itens por pedido"))
    vs.append(visual(p, "bar_categoria", "barChart", 20, 140, 600, 260,
                     {"Category": [col(DP, "category_name")], "Y": [med(FS, "Receita Líquida")]},
                     "Receita por categoria (KPI 08)", ordenar_por=med(FS, "Receita Líquida")))
    vs.append(visual(p, "bar_top5", "barChart", 640, 140, 620, 260,
                     {"Category": [col(DP, "product_name")], "Y": [med(FS, "Receita Top 5 Produtos")]},
                     "Top 5 produtos por receita (KPI 10)", ordenar_por=med(FS, "Receita Top 5 Produtos")))
    vs.append(visual(p, "matriz_sub", "pivotTable", 20, 420, 1240, 280,
                     {"Rows": [col(DP, "category_name"), col(DP, "subcategory_name")],
                      "Values": [med(FS, "Receita Líquida"), med(FS, "Participação na Receita (Categoria)"), med(FS, "Itens Vendidos"), med(FS, "Taxa de Desconto")]},
                     "Categorias e subcategorias"))
    return "Produtos e categorias (AdventureWorks)", p, vs


def pagina_3():
    p = "territorios_clientes"; vs = []
    vs.append(segmentador(p, "sl_ano", 20, 20, col(DD, "year"), "Ano"))
    vs.append(segmentador(p, "sl_grupo", 240, 20, col(DT, "territory_group"), "Grupo de territórios"))
    vs.append(visual(p, "bar_territorio", "barChart", 20, 140, 620, 300,
                     {"Category": [col(DT, "territory_name")], "Y": [med(FS, "Receita Líquida")]},
                     "Receita por território (KPI 09)", ordenar_por=med(FS, "Receita Líquida")))
    vs.append(visual(p, "matriz_grupo", "pivotTable", 660, 140, 600, 300,
                     {"Rows": [col(DT, "territory_group")], "Columns": [col(DD, "year")], "Values": [med(FS, "Receita Líquida")]},
                     "Receita por grupo de territórios e ano"))
    vs.append(visual(p, "rosca_tipo", "donutChart", 20, 460, 400, 240,
                     {"Category": [col(DC, "customer_type")], "Y": [med(FS, "Receita Líquida")]}, "Receita por tipo de cliente"))
    vs.append(visual(p, "tabela_tipo", "tableEx", 440, 460, 820, 240,
                     {"Values": [col(DC, "customer_type"), med(FS, "Total de Pedidos"), med(FS, "Clientes Distintos"), med(FS, "Ticket Médio"), med(FS, "Participação na Receita (Território)")]},
                     "Pedidos, clientes e ticket por tipo de cliente"))
    return "Territórios e clientes (AdventureWorks)", p, vs


def pagina_4():
    p = "panorama_b3"; vs = []
    vs.append(segmentador(p, "sl_exercicio", 20, 20, col(FF, "exercicio"), "Exercício", unico=True))
    vs.append(segmentador(p, "sl_setor", 240, 20, col(DE, "setor"), "Setor", w=300))
    vs.append(visual(p, "bar_roe", "barChart", 20, 140, 400, 260, {"Category": [col(DE, "ticker")], "Y": [med(FF, "ROE")]},
                     "ROE por empresa (KPI 01)", ordenar_por=med(FF, "ROE")))
    vs.append(visual(p, "bar_endiv", "barChart", 440, 140, 400, 260, {"Category": [col(DE, "ticker")], "Y": [med(FF, "Endividamento Geral")]},
                     "Endividamento geral por empresa (KPI 05)", ordenar_por=med(FF, "Endividamento Geral")))
    vs.append(visual(p, "bar_margens", "clusteredBarChart", 860, 140, 400, 260,
                     {"Category": [col(DE, "ticker")], "Y": [med(FF, "Margem Líquida"), med(FF, "Margem Operacional")]}, "Margens por empresa (KPIs 03 e 04)"))
    vs.append(visual(p, "matriz_ind", "pivotTable", 20, 420, 1240, 280,
                     {"Rows": [col(DE, "ticker")],
                      "Values": [med(FF, "ROE"), med(FF, "ROA"), med(FF, "Margem Líquida"), med(FF, "Margem Operacional"), med(FF, "Endividamento Geral"),
                                 med(FF, "Receita Líquida (R$ mi)"), med(FF, "Lucro Líquido (R$ mi)")]},
                     "Indicadores do exercício selecionado"))
    return "Panorama financeiro (B3)", p, vs


def pagina_5():
    p = "evolucao_b3"; vs = []
    vs.append(segmentador(p, "sl_empresa", 20, 20, col(DE, "ticker"), "Empresa", unico=True))
    vs.append(visual(p, "col_receita_lucro", "clusteredColumnChart", 20, 140, 620, 280,
                     {"Category": [col(FF, "exercicio")], "Y": [med(FF, "Receita Líquida (R$ mi)"), med(FF, "Lucro Líquido (R$ mi)")]},
                     "Receita e lucro por exercício (KPIs 06 e 07, R$ milhões)"))
    vs.append(visual(p, "col_crescimento", "clusteredColumnChart", 660, 140, 600, 280,
                     {"Category": [col(FF, "exercicio")], "Y": [med(FF, "Crescimento da Receita"), med(FF, "Crescimento do Lucro")]},
                     "Crescimento anual da receita e do lucro (KPIs 08 e 09)"))
    vs.append(visual(p, "tabela_ind", "tableEx", 20, 440, 1240, 260,
                     {"Values": [col(FF, "exercicio"), med(FF, "ROE"), med(FF, "ROA"), med(FF, "Margem Líquida"), med(FF, "Margem Operacional"),
                                 med(FF, "Endividamento Geral"), med(FF, "Variação do Lucro (R$ mi)")]},
                     "Indicadores por exercício da empresa selecionada"))
    return "Evolução financeira (B3)", p, vs


def pagina_6():
    p = "cotacoes_b3"; vs = []
    vs.append(segmentador(p, "sl_empresa", 20, 20, col(DE, "ticker"), "Empresa", unico=True))
    vs.append(segmentador(p, "sl_data", 240, 20, col(DA, "data"), "Período", w=400, lista=True))
    for i, (m, t) in enumerate([("Primeiro Fechamento (R$)", "Primeiro fechamento"), ("Último Fechamento (R$)", "Último fechamento"),
                                ("Variação da Cotação", "Variação no período (KPI 10)"), ("Pregões", "Pregões")]):
        vs.append(cartao(p, f"card{i}", 660 + i * 155, 20, med(FC, m), t, w=145))
    vs.append(visual(p, "linha_cotacao", "lineChart", 20, 140, 1240, 300,
                     {"Category": [col(DA, "data")], "Y": [med(FC, "Fechamento Ajustado (R$)")]}, "Fechamento ajustado (R$)"))
    vs.append(visual(p, "tabela_ano", "tableEx", 20, 460, 1240, 240,
                     {"Values": [col(DA, "ano"), med(FC, "Primeiro Fechamento (R$)"), med(FC, "Último Fechamento (R$)"), med(FC, "Variação da Cotação"), med(FC, "Pregões")]},
                     "Variação da cotação por ano-calendário"))
    return "Cotações (B3)", p, vs


def pagina_7():
    p = "sobre_dados"; vs = []
    vs.append(cartao(p, "card_aw", 20, 20, med("etl_control_aw", "Última Carga AdventureWorks"), "Última carga AdventureWorks", w=400, h=120))
    vs.append(cartao(p, "card_b3", 440, 20, med("etl_control_b3", "Última Carga B3"), "Última carga B3", w=400, h=120))
    vs.append(cartao(p, "card_pregao", 860, 20, med("etl_control_b3", "Último Pregão Carregado"), "Último pregão carregado", w=400, h=120))
    vs.append(visual(p, "tabela_ctrl_b3", "tableEx", 20, 160, 1240, 260,
                     {"Values": [col("etl_control_b3", "process_name"), col("etl_control_b3", "chave"), col("etl_control_b3", "ultima_data_pregao"),
                                 col("etl_control_b3", "versao_arquivo_fonte"), col("etl_control_b3", "last_run_at"), col("etl_control_b3", "last_rows_processed")]},
                     "Controle incremental do domínio B3 (dw.etl_control)"))
    vs.append(visual(p, "tabela_ctrl_aw", "tableEx", 20, 440, 1240, 260,
                     {"Values": [col("etl_control_aw", "process_name"), col("etl_control_aw", "last_successful_modified_at"),
                                 col("etl_control_aw", "last_run_at"), col("etl_control_aw", "last_rows_processed")]},
                     "Controle incremental do AdventureWorks (dw.etl_control)"))
    return "Sobre os dados", p, vs


def gerar_relatorio() -> None:
    d = PASTA_RELATORIO / "definition"
    escrever(PASTA_RELATORIO / "definition.pbir", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}},
    }, indent=2, ensure_ascii=False) + "\n")
    escrever(d / "version.json", json.dumps({"$schema": S + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"}, indent=2) + "\n")
    escrever(d / "report.json", json.dumps({
        "$schema": SCHEMA_REPORT,
        "themeCollection": {"baseTheme": {
            "name": "CY24SU10",
            "reportVersionAtImport": {"visual": "2.5.0", "page": "2.1.0", "report": "3.1.0"},
            "type": "SharedResources",
        }},
        "settings": {"useStylableVisualContainerHeader": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    }, indent=2, ensure_ascii=False) + "\n")
    escrever(PASTA_RELATORIO / "StaticResources" / "SharedResources" / "BaseThemes" / "CY24SU10.json", json.dumps({
        "name": "CY24SU10",
        "dataColors": ["#118DFF", "#12239E", "#E66C37", "#6B007B", "#E044A7", "#744EC2", "#D9B300", "#D64550"],
    }, indent=2) + "\n")
    paginas = [pagina_1(), pagina_2(), pagina_3(), pagina_4(), pagina_5(), pagina_6(), pagina_7()]
    nomes = []
    for titulo, p, visuais in paginas:
        nome = tag("page", p)[:20]
        nomes.append(nome)
        escrever(d / "pages" / nome / "page.json", json.dumps({
            "$schema": SCHEMA_PAGE, "name": nome, "displayName": titulo, "displayOption": "FitToPage",
            "height": ALTURA, "width": LARGURA,
        }, indent=2, ensure_ascii=False) + "\n")
        for v in visuais:
            escrever(d / "pages" / nome / "visuals" / v["name"] / "visual.json", json.dumps(v, indent=2, ensure_ascii=False) + "\n")
    escrever(d / "pages" / "pages.json", json.dumps({
        "$schema": S + "pagesMetadata/1.0.0/schema.json", "pageOrder": nomes, "activePageName": nomes[0],
    }, indent=2) + "\n")


def gerar_pbip() -> None:
    escrever(RAIZ / f"{NOME}.pbip", json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NOME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }, indent=2) + "\n")


if __name__ == "__main__":
    gerar_modelo()
    gerar_relatorio()
    gerar_pbip()
    print(f"Projeto PBIP gerado em {RAIZ / (NOME + '.pbip')}")
