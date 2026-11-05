"""
Gera o projeto Power BI (PBIP) do dashboard de vendas AdventureWorks:

    powerbi/dashboard_adventureworks.pbip
    powerbi/dashboard_adventureworks.SemanticModel/   modelo semântico (TMDL)
    powerbi/dashboard_adventureworks.Report/          relatório (PBIR), tema e fundos das páginas
    powerbi/medidas_adventureworks.dax                lista legível das medidas

Formatos oficiais da Microsoft: PBIP (Power BI Project), TMDL (Tabular Model
Definition Language) e PBIR (formato de relatório em pastas). Os identificadores
são determinísticos (uuid5): gerar de novo produz os mesmos arquivos.

Identidade visual Salesiano: azul #2857A4 e vermelho #ED3239, amostrados do
logotipo fornecido pelo aluno. O logotipo fica em
StaticResources/RegisteredResources/logo_salesiano_dom_bosco.png, recortado só nas
margens transparentes, sem redimensionar. Os fundos das páginas (PNG) são desenhados
por este gerador a partir das MESMAS coordenadas dos visuais; por isso os painéis
do fundo coincidem com os gráficos. Para desenhá-los o gerador usa a biblioteca
Pillow:  python -m pip install pillow

Proteção contra sobrescrita: o Power BI Desktop reescreve estes arquivos quando o
projeto é salvo. Se algum arquivo existente for diferente do que o gerador
produziria (por exemplo, depois de um ajuste feito no Desktop), o gerador lista as
diferenças e termina sem alterar nada. Para substituir mesmo assim, descartando
essas edições, use --sobrescrever. O tema base (StaticResources/SharedResources) e
o logotipo são entradas: o gerador não os cria nem os altera.

Uso:  python powerbi/gerar_projeto_pbip.py [--sobrescrever]
"""

from __future__ import annotations

import io
import json
import sys
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
NOME = "dashboard_adventureworks"
PASTA_MODELO = RAIZ / f"{NOME}.SemanticModel"
PASTA_RELATORIO = RAIZ / f"{NOME}.Report"
ARQUIVO_DAX = RAIZ / "medidas_adventureworks.dax"
TEMA_BASE = "CY26SU08"
TEMA_PROPRIO = "TemaSalesiano.json"
NAMESPACE = uuid.UUID("6f2c1d2e-3a4b-4c5d-8e9f-0a1b2c3d4e5f")

ARQUIVOS: dict[Path, str | bytes] = {}


def tag(*partes: str) -> str:
    """Identificador determinístico (lineageTag, nomes de páginas e visuais)."""
    return str(uuid.uuid5(NAMESPACE, "|".join(partes)))


def adicionar(caminho: Path, conteudo: str | bytes) -> None:
    ARQUIVOS[caminho] = conteudo


def json_texto(dados: dict) -> str:
    return json.dumps(dados, indent=2, ensure_ascii=False) + "\n"


# =============================================================================
# 1. Modelo semântico (TMDL)
# =============================================================================

# tipo lógico -> (dataType TMDL, tipo M, formatString, anotação de data)
TIPOS = {
    "int":      ("int64", "Int64.Type", "0", None),
    "money":    ("decimal", "Currency.Type", "#,0.00", None),
    "pct":      ("double", "type number", "0.0000", None),
    "text":     ("string", "type text", None, None),
    "date":     ("dateTime", "type date", "Short Date", "Date"),
    "datetime": ("dateTime", "type datetime", "General Date", "DateTime"),
}

# Tabelas do schema dw (banco Adventureworks). Coluna: (nome, tipo, opções);
# opções: hidden (oculta na lista de campos), key, sort=<coluna>, sum (soma automática).
TABELAS = [
    {
        "nome": "dim_date", "data": True,
        "colunas": [
            ("date_key", "int", {"hidden": True}), ("full_date", "date", {"key": True}),
            ("day", "int", {}), ("month", "int", {}), ("month_name", "text", {"sort": "month"}),
            ("quarter", "int", {}), ("year", "int", {}),
        ],
        # (nome, expressão DAX, ordenar por)
        "calculadas": [
            ("AnoMes", 'FORMAT ( [full_date], "yyyy-MM" )', None),
            ("NomeMes", 'FORMAT ( [full_date], "mmm" )', "month"),
        ],
    },
    {
        "nome": "dim_product",
        "colunas": [
            ("product_key", "int", {"hidden": True}), ("product_id", "int", {"hidden": True}),
            ("product_name", "text", {}), ("subcategory_name", "text", {}), ("category_name", "text", {}),
        ],
    },
    {
        "nome": "dim_customer",
        "colunas": [
            ("customer_key", "int", {"hidden": True}), ("customer_id", "int", {"hidden": True}),
            ("customer_name", "text", {}), ("customer_type", "text", {}),
        ],
    },
    {
        "nome": "dim_territory",
        "colunas": [
            ("territory_key", "int", {"hidden": True}), ("territory_id", "int", {"hidden": True}),
            ("territory_name", "text", {}), ("country_region_code", "text", {}), ("territory_group", "text", {}),
        ],
    },
    {
        "nome": "fact_sales",
        "colunas": [
            ("sales_order_detail_id", "int", {"hidden": True}), ("sales_order_id", "int", {"hidden": True}),
            ("date_key", "int", {"hidden": True}), ("product_key", "int", {"hidden": True}),
            ("customer_key", "int", {"hidden": True}), ("territory_key", "int", {"hidden": True}),
            ("order_qty", "int", {"hidden": True, "sum": True}), ("unit_price", "money", {"hidden": True}),
            ("unit_price_discount", "pct", {"hidden": True}), ("gross_amount", "money", {"hidden": True, "sum": True}),
            ("discount_amount", "money", {"hidden": True, "sum": True}), ("net_amount", "money", {"hidden": True, "sum": True}),
            ("source_modified_at", "datetime", {"hidden": True}),
        ],
    },
    {
        "nome": "etl_control",
        "colunas": [
            ("process_name", "text", {}), ("last_successful_modified_at", "datetime", {}),
            ("last_run_at", "datetime", {}), ("last_rows_processed", "int", {}),
        ],
    },
]

# Relacionamentos 1:N com filtro em direção única: (lado N, lado 1)
RELACIONAMENTOS = [
    ("fact_sales.date_key", "dim_date.date_key"),
    ("fact_sales.product_key", "dim_product.product_key"),
    ("fact_sales.customer_key", "dim_customer.customer_key"),
    ("fact_sales.territory_key", "dim_territory.territory_key"),
]

KPI07 = """VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )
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
    )"""

KPI10 = """VAR Produtos = ALLSELECTED ( dim_product[product_name] )
VAR CincoMaiores = TOPN ( 5, Produtos, [Receita Líquida], DESC )
RETURN
    DIVIDE (
        SUMX ( CincoMaiores, [Receita Líquida] ),
        CALCULATE ( [Receita Líquida], Produtos )
    )"""

# Medidas: (tabela, nome, DAX, formatString, pasta, descrição)
MEDIDAS = [
    ("fact_sales", "Receita Líquida", "SUM ( fact_sales[net_amount] )", "#,0.00", "1. KPIs",
     "KPI 01 - Receita líquida: soma de net_amount (dólar, moeda do AdventureWorks)."),
    ("fact_sales", "Total de Pedidos", "DISTINCTCOUNT ( fact_sales[sales_order_id] )", "#,0", "1. KPIs",
     "KPI 02 - Total de pedidos: contagem distinta de sales_order_id (um pedido tem vários itens)."),
    ("fact_sales", "Itens Vendidos", "SUM ( fact_sales[order_qty] )", "#,0", "1. KPIs",
     "KPI 03 - Itens vendidos: soma das unidades (order_qty)."),
    ("fact_sales", "Ticket Médio", "DIVIDE ( [Receita Líquida], [Total de Pedidos] )", "#,0.00", "1. KPIs",
     "KPI 04 - Ticket médio por pedido: receita líquida / total de pedidos."),
    ("fact_sales", "Desconto Total", "SUM ( fact_sales[discount_amount] )", "#,0.00", "1. KPIs",
     "KPI 05 - Desconto total concedido: soma de discount_amount."),
    ("fact_sales", "Clientes Distintos", "DISTINCTCOUNT ( fact_sales[customer_key] )", "#,0", "1. KPIs",
     "KPI 06 - Clientes compradores distintos no período e filtros selecionados."),
    ("fact_sales", "Crescimento Anual da Receita", KPI07, "0.00%", "1. KPIs",
     "KPI 07 - Receita do ano / receita do ano anterior - 1, somente entre anos completos (12 meses com venda); exige um ano no contexto."),
    ("fact_sales", "Participação na Receita (Categoria)",
     "DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_product ) ) )", "0.00%", "1. KPIs",
     "KPI 08 - Participação da categoria (ou subcategoria) na receita dos produtos selecionados."),
    ("fact_sales", "Participação na Receita (Território)",
     "DIVIDE ( [Receita Líquida], CALCULATE ( [Receita Líquida], ALLSELECTED ( dim_territory ) ) )", "0.00%", "1. KPIs",
     "KPI 09 - Participação do território (ou grupo) na receita dos territórios selecionados."),
    ("fact_sales", "Participação dos 5 Maiores Produtos", KPI10, "0.00%", "1. KPIs",
     "KPI 10 - Receita dos 5 produtos de maior receita / receita dos produtos selecionados (concentração)."),
    ("fact_sales", "Receita Ano Anterior",
     "VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )\nRETURN\n    CALCULATE ( [Receita Líquida], REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual - 1 )",
     "#,0.00", "2. Apoio", "Receita do ano anterior ao ano no contexto (apoio ao KPI 07)."),
    ("fact_sales", "Meses com Venda",
     "VAR AnoAtual = SELECTEDVALUE ( dim_date[year] )\nRETURN\n    CALCULATE ( DISTINCTCOUNT ( dim_date[month] ), REMOVEFILTERS ( dim_date ), dim_date[year] = AnoAtual )",
     "0", "2. Apoio", "Meses do ano com vendas na base; 12 indica ano completo (apoio ao KPI 07)."),
    ("fact_sales", "Receita Bruta", "SUM ( fact_sales[gross_amount] )", "#,0.00", "2. Apoio",
     "Receita antes dos descontos (order_qty * unit_price)."),
    ("fact_sales", "Taxa de Desconto", "DIVIDE ( [Desconto Total], [Receita Bruta] )", "0.00%", "2. Apoio",
     "Desconto total / receita bruta (apoio ao KPI 05)."),
    ("fact_sales", "Receita dos 5 Maiores Produtos",
     "IF (\n    RANKX ( ALLSELECTED ( dim_product[product_name] ), [Receita Líquida], , DESC ) <= 5,\n    [Receita Líquida]\n)",
     "#,0.00", "2. Apoio", "Receita apenas dos 5 produtos de maior receita; os demais ficam vazios (gráfico do KPI 10)."),
    ("etl_control", "Última Carga do DW", "MAX ( etl_control[last_run_at] )", "dd/mm/yyyy hh:nn", "3. Controle",
     "Data e hora da última execução bem-sucedida da DAG adventureworks_sales_dw (UTC)."),
]

PARAMETROS = [
    ("PostgresServidor", "localhost:5433", "Servidor e porta do PostgreSQL do projeto (POSTGRES_PORT no .env)"),
    ("PostgresBanco", "Adventureworks", "Banco com o OLTP AdventureWorks e o Data Warehouse (schema dw)"),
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
    linhas.append(f"\t\tsummarizeBy: {'sum' if op.get('sum') else 'none'}")
    linhas.append(f"\t\tsourceColumn: {nome}")
    linhas.append("")
    linhas.append(f"\t\tannotation SummarizationSetBy = {'Automatic' if op.get('sum') else 'User'}")
    if anot_data:
        linhas.append("")
        linhas.append(f"\t\tannotation UnderlyingDateTimeDataType = {anot_data}")
    linhas.append("")
    return "\n".join(linhas)


def tmdl_coluna_calculada(tabela: str, nome: str, expressao: str, ordenar: str | None) -> str:
    linhas = [
        f"\tcolumn {nome} = {expressao}",
        "\t\tdataType: string",
        "\t\tisDataTypeInferred",
        f"\t\tlineageTag: {tag('calc', tabela, nome)}",
    ]
    if ordenar:
        linhas.append(f"\t\tsortByColumn: {ordenar}")
    linhas += ["\t\tsummarizeBy: none", "", "\t\tannotation SummarizationSetBy = Automatic", ""]
    return "\n".join(linhas)


def tmdl_medida(tabela: str, nome: str, dax: str, fmt: str, pasta: str, descricao: str) -> str:
    linhas = [f"\t/// {descricao}"]
    if "\n" in dax:
        linhas.append(f"\tmeasure '{nome}' =")
        linhas.extend("\t\t\t" + l for l in dax.split("\n"))
    else:
        linhas.append(f"\tmeasure '{nome}' = {dax}")
    linhas.append(f"\t\tformatString: {fmt}")
    linhas.append(f"\t\tdisplayFolder: {pasta}")
    linhas.append(f"\t\tlineageTag: {tag('measure', tabela, nome)}")
    linhas.append("")
    return "\n".join(linhas)


def tmdl_particao(t: dict) -> str:
    """Partição em modo Importação: servidor e banco vêm dos parâmetros (sem credenciais)."""
    tipos_m = ", ".join(f'{{"{c}", {TIPOS[tipo][1]}}}' for c, tipo, _ in t["colunas"])
    m = [
        "let",
        "    Fonte = PostgreSQL.Database(PostgresServidor, PostgresBanco),",
        f'    Tabela = Fonte{{[Schema="dw",Item="{t["nome"]}"]}}[Data],',
        f"    Tipos = Table.TransformColumnTypes(Tabela, {{{tipos_m}}})",
        "in",
        "    Tipos",
    ]
    linhas = [f"\tpartition {t['nome']} = m", "\t\tmode: import", "\t\tsource ="]
    linhas.extend("\t\t\t\t" + l for l in m)
    linhas += ["", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(linhas)


def gerar_modelo() -> None:
    d = PASTA_MODELO / "definition"
    adicionar(PASTA_MODELO / "definition.pbism", json_texto({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0",
        "settings": {},
    }))
    adicionar(d / "database.tmdl", "database\n\tcompatibilityLevel: 1567\n\n")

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
    modelo += ["", "ref cultureInfo pt-BR", ""]
    adicionar(d / "model.tmdl", "\n".join(modelo))

    adicionar(d / "cultures" / "pt-BR.tmdl", "\n".join([
        "cultureInfo pt-BR", "", "\tlinguisticMetadata =", "\t\t\t{",
        '\t\t\t  "Version": "1.0.0",', '\t\t\t  "Language": "pt-BR"', "\t\t\t}",
        "\t\tcontentType: json", "",
    ]))

    exps = []
    for nome, valor, descricao in PARAMETROS:
        exps += [
            f"/// {descricao}",
            f'expression {nome} = "{valor}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
            f"\tlineageTag: {tag('expr', nome)}", "", "\tannotation PBI_ResultType = Text", "",
        ]
    adicionar(d / "expressions.tmdl", "\n".join(exps))

    rels = []
    for origem, destino in RELACIONAMENTOS:
        rels += [f"relationship {tag('rel', origem, destino)}", f"\tfromColumn: {origem}", f"\ttoColumn: {destino}", ""]
    adicionar(d / "relationships.tmdl", "\n".join(rels))

    for t in TABELAS:
        partes = [f"table {t['nome']}", f"\tlineageTag: {tag('table', t['nome'])}"]
        if t.get("data"):
            partes.append("\tdataCategory: Time")
        partes.append("")
        partes += [tmdl_coluna(t["nome"], nome, tipo, op) for nome, tipo, op in t["colunas"]]
        partes += [tmdl_coluna_calculada(t["nome"], *c) for c in t.get("calculadas", [])]
        partes += [tmdl_medida(*m) for m in MEDIDAS if m[0] == t["nome"]]
        partes.append(tmdl_particao(t))
        adicionar(d / "tables" / f"{t['nome']}.tmdl", "\n".join(partes))


def gerar_dax() -> None:
    """Exporta as medidas em um arquivo .dax legível (mesmas definições do modelo)."""
    linhas = [
        "// =============================================================================",
        "// Medidas DAX do dashboard AdventureWorks (modelo dashboard_adventureworks)",
        "// Gerado por powerbi/gerar_projeto_pbip.py a partir das mesmas definições do",
        "// modelo semântico (TMDL); altere as medidas no gerador, não neste arquivo.",
        "// Correspondência com as consultas SQL: docs/indicadores.md",
        "// =============================================================================",
        "",
    ]
    for tabela, nome, dax, fmt, pasta, descricao in MEDIDAS:
        linhas.append(f"// {descricao}")
        linhas.append(f"// Tabela: {tabela} | Pasta: {pasta} | Formato: {fmt}")
        linhas.append(f"{nome} =")
        linhas.extend("    " + l for l in dax.split("\n"))
        linhas.append("")
    adicionar(ARQUIVO_DAX, "\n".join(linhas))



# =============================================================================
# 2. Relatório (PBIR)
# =============================================================================

S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
# Versões dos esquemas que o Power BI Desktop 2.157 (agosto de 2026) grava e traz embutidas.
# Com versões mais antigas o projeto PBIP até abre, mas um .pbix montado com elas é recusado.
SCHEMA_PAGE = S + "page/2.1.0/schema.json"
SCHEMA_VISUAL = S + "visualContainer/2.12.0/schema.json"
SCHEMA_REPORT = S + "report/3.3.0/schema.json"
SCHEMA_PAGINAS = S + "pagesMetadata/1.1.0/schema.json"
VERSOES = {"visual": "2.12.0", "report": "3.4.0", "page": "2.3.1"}
LARGURA, ALTURA = 1280, 720
RECURSOS = PASTA_RELATORIO / "StaticResources" / "RegisteredResources"
LOGO = "logo_salesiano_dom_bosco.png"
ESCALA_FUNDO = 2  # fundos em 2560 x 1440 pixels: nítidos também em telas de alta resolução

# Identidade visual Salesiano. O azul é a cor principal dos dados; o vermelho é só
# acento (linhas finas e o item ativo da navegação), para não ser lido como "ruim".
AZUL, VERMELHO = "#2857A4", "#ED3239"
AZUL_ESCURO, AZUL_MEDIO, AZUL_SUAVE = "#1B3C73", "#7E9CCF", "#EAF0F9"
TEXTO, TEXTO_SECUNDARIO, CINZA = "#1F2933", "#5B6675", "#9AA5B1"
FUNDO_PAGINA, PAINEL, BORDA = "#F2F4F8", "#FFFFFF", "#DCE3EC"

# Grade comum às quatro páginas (pixels da tela de 1280 x 720):
#   barra lateral (logotipo, navegação, filtros) | área dos visuais | coluna de leitura
BARRA = (12, 12, 224, 696)
AREA_X, AREA_L = 248, 752          # área dos visuais: x de 248 a 1000
LEITURA = (1012, 84, 256, 624)     # coluna "O que os dados mostram"
KPI_Y, KPI_A = 84, 92              # linha dos cartões (no máximo quatro por página)
GRAF_Y, FIM_Y = 188, 708           # área dos gráficos, abaixo dos cartões
ESPACO = 12

TEMA = {
    "name": "Tema Salesiano",
    "dataColors": [AZUL, AZUL_MEDIO, AZUL_ESCURO, CINZA, VERMELHO, "#4E8C74", "#C9892B", "#7A5FA6"],
    "foreground": TEXTO,
    "foregroundNeutralSecondary": TEXTO_SECUNDARIO,
    "background": PAINEL,
    "backgroundLight": FUNDO_PAGINA,
    "tableAccent": AZUL,
    "textClasses": {
        "callout": {"fontSize": 24, "fontFace": "Segoe UI Semibold", "color": AZUL},
        "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": TEXTO},
        "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": TEXTO},
        "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": TEXTO_SECUNDARIO},
    },
    "visualStyles": {
        "*": {"*": {
            "title": [{"show": True, "fontSize": 11, "fontFamily": "Segoe UI Semibold",
                       "fontColor": {"solid": {"color": TEXTO}}, "titleWrap": True}],
            "subTitle": [{"fontSize": 9, "fontFamily": "Segoe UI",
                          "fontColor": {"solid": {"color": TEXTO_SECUNDARIO}}, "titleWrap": True}],
            # Os painéis brancos estão desenhados no fundo da página; o visual fica transparente.
            "background": [{"show": False}],
            "border": [{"show": False}],
            "dropShadow": [{"show": False}],
            "padding": [{"top": 8, "bottom": 8, "left": 12, "right": 12}],
        }},
        "page": {"*": {
            "background": [{"color": {"solid": {"color": FUNDO_PAGINA}}, "transparency": 0}],
            "outspace": [{"color": {"solid": {"color": FUNDO_PAGINA}}}],
        }},
        "card": {"*": {
            "title": [{"show": True, "fontSize": 10, "fontFamily": "Segoe UI Semibold",
                       "fontColor": {"solid": {"color": TEXTO}}, "titleWrap": True}],
            "labels": [{"color": {"solid": {"color": AZUL}}, "fontSize": 24, "fontFamily": "Segoe UI Semibold"}],
            "categoryLabels": [{"show": False}],
        }},
        "slicer": {"*": {
            "header": [{"textSize": 10, "fontColor": {"solid": {"color": TEXTO}}}],
            "items": [{"textSize": 10}],
        }},
        # Tabelas: colunas que crescem até ocupar a largura do visual (sem tabela pequena isolada).
        "tableEx": {"*": {
            "columnHeaders": [{"fontSize": 10, "bold": True, "columnAdjustment": "growToFit",
                               "backColor": {"solid": {"color": AZUL_SUAVE}},
                               "fontColor": {"solid": {"color": AZUL_ESCURO}}}],
            "values": [{"fontSize": 10}],
            "total": [{"fontSize": 10, "bold": True}],
            "grid": [{"rowPadding": 2, "gridHorizontal": True, "gridHorizontalColor": {"solid": {"color": BORDA}}}],
        }},
        "pivotTable": {"*": {
            "columnHeaders": [{"fontSize": 10, "bold": True, "columnAdjustment": "growToFit",
                               "backColor": {"solid": {"color": AZUL_SUAVE}},
                               "fontColor": {"solid": {"color": AZUL_ESCURO}}}],
            "rowHeaders": [{"fontSize": 10}],
            "values": [{"fontSize": 10}],
            "total": [{"fontSize": 10, "bold": True}],
            "grid": [{"rowPadding": 2, "gridHorizontal": True, "gridHorizontalColor": {"solid": {"color": BORDA}}}],
        }},
        "textbox": {"*": {"padding": [{"top": 0, "bottom": 0, "left": 0, "right": 0}]}},
        "image": {"*": {"padding": [{"top": 0, "bottom": 0, "left": 0, "right": 0}]}},
        "actionButton": {"*": {"padding": [{"top": 0, "bottom": 0, "left": 0, "right": 0}]}},
        "pageNavigator": {"*": {"padding": [{"top": 0, "bottom": 0, "left": 0, "right": 0}]}},
        "clusteredBarChart": {"*": {
            "labels": [{"show": True, "fontSize": 10, "color": {"solid": {"color": TEXTO}}}],
            "categoryAxis": [{"fontSize": 10, "showAxisTitle": False}],
            "valueAxis": [{"show": False, "showAxisTitle": False}],
        }},
        "clusteredColumnChart": {"*": {
            "labels": [{"show": True, "fontSize": 10, "color": {"solid": {"color": TEXTO}}}],
            "categoryAxis": [{"fontSize": 10, "showAxisTitle": False}],
            "valueAxis": [{"show": False, "showAxisTitle": False}],
        }},
        "lineChart": {"*": {
            "categoryAxis": [{"fontSize": 9, "showAxisTitle": False}],
            "valueAxis": [{"fontSize": 9, "showAxisTitle": False}],
            "legend": [{"position": "Top", "fontSize": 9}],
        }},
        "lineClusteredColumnComboChart": {"*": {
            "categoryAxis": [{"fontSize": 10, "showAxisTitle": False}],
            "valueAxis": [{"fontSize": 9}],
            "legend": [{"position": "Top", "fontSize": 9}],
        }},
    },
}


# ---- Expressões e campos -----------------------------------------------------

def col(tabela: str, coluna: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": coluna}}


def med(medida: str, tabela: str = "fact_sales") -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": medida}}


def ref(campo: dict) -> str:
    tipo = "Column" if "Column" in campo else "Measure"
    return f"{campo[tipo]['Expression']['SourceRef']['Entity']}.{campo[tipo]['Property']}"


def projecao(campo: dict, rotulo: str | None = None) -> dict:
    p = {"field": campo, "queryRef": ref(campo)}
    if rotulo:
        p["displayName"] = rotulo
    return p


def literal(valor: str) -> dict:
    return {"expr": {"Literal": {"Value": valor}}}


def texto(valor: str) -> dict:
    return literal("'" + valor.replace("'", "''") + "'")


def num(valor: float) -> dict:
    return literal(f"{valor}D")


def sim(valor: bool = True) -> dict:
    return literal("true" if valor else "false")


def solido(cor: str) -> dict:
    return {"solid": {"color": texto(cor)}}


def recurso(arquivo: str) -> dict:
    """Imagem registrada no relatório (StaticResources/RegisteredResources)."""
    return {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": arquivo}}}


def estado(propriedades: dict, ident: str | None = None) -> dict:
    """Propriedades de formatação; ident = estado do botão (default, hover, selected)."""
    d = {"properties": propriedades}
    if ident:
        d["selector"] = {"id": ident}
    return d


ANO = col("dim_date", "year")
TRIMESTRE = col("dim_date", "quarter")
ANO_MES = col("dim_date", "AnoMes")
NOME_MES = col("dim_date", "NomeMes")
CATEGORIA = col("dim_product", "category_name")
SUBCATEGORIA = col("dim_product", "subcategory_name")
PRODUTO = col("dim_product", "product_name")
TERRITORIO = col("dim_territory", "territory_name")
GRUPO = col("dim_territory", "territory_group")
TIPO_CLIENTE = col("dim_customer", "customer_type")


# ---- Visuais -----------------------------------------------------------------

def visual(pagina: str, nome: str, tipo: str, pos: tuple[int, int, int, int], papeis: dict | None = None,
           titulo: str | None = None, subtitulo: str | None = None, objects: dict | None = None,
           ordenar: tuple[dict, str] | None = None, sincronizar: str | None = None,
           conteiner: dict | None = None, filtros: list | None = None, cabecalho: bool = True) -> dict:
    """Monta um visual PBIR. papeis = {"Category": [(campo, rótulo), ...], "Y": [...], ...}.
    Vários campos em Category formam níveis de drill-down (ex.: ano → trimestre → mês)."""
    x, y, w, h = pos
    corpo: dict = {"visualType": tipo}
    if papeis:
        estado_consulta = {}
        for papel, campos in papeis.items():
            projs = [projecao(c, r) for c, r in campos]
            # Como o Desktop grava: nos papéis de agrupamento (eixo, linhas da matriz e o campo do
            # segmentador), o primeiro campo é o nível ativo e os seguintes ficam inativos (drill-down).
            if papel in ("Category", "Rows") or (tipo == "slicer" and papel == "Values"):
                for i, proj in enumerate(projs):
                    proj["active"] = i == 0
            estado_consulta[papel] = {"projections": projs}
        corpo["query"] = {"queryState": estado_consulta}
        if ordenar:
            corpo["query"]["sortDefinition"] = {"sort": [{"field": ordenar[0], "direction": ordenar[1]}]}
    if objects:
        corpo["objects"] = objects
    vco = {}
    if titulo:
        vco["title"] = [estado({"show": sim(), "text": texto(titulo)})]
    if subtitulo:
        vco["subTitle"] = [estado({"show": sim(), "text": texto(subtitulo)})]
    if not cabecalho:
        vco["visualHeader"] = [estado({"show": sim(False)})]
    if conteiner:
        vco.update(conteiner)
    if vco:
        corpo["visualContainerObjects"] = vco
    if sincronizar:
        corpo["syncGroup"] = {"groupName": sincronizar, "fieldChanges": True, "filterChanges": True}
    corpo["drillFilterOtherVisuals"] = True
    v = {"$schema": SCHEMA_VISUAL, "name": tag("visual", pagina, nome)[:20],
         "position": {"x": x, "y": y, "z": 0, "height": h, "width": w}, "visual": corpo}
    if filtros:
        v["filterConfig"] = {"filters": filtros}
    return v


def caixa_texto(pagina: str, nome: str, pos: tuple[int, int, int, int], paragrafos: list) -> dict:
    """paragrafos = [[(texto, tamanho, cor, estilo), ...], ...]; estilo: 'negrito', 'italico' ou None."""
    ps = []
    for trechos in paragrafos:
        runs = []
        for valor, tamanho, cor, estilo in trechos:
            st = {"fontFamily": "Segoe UI Semibold" if estilo == "negrito" else "Segoe UI",
                  "fontSize": f"{tamanho}pt", "color": cor.lower()}
            if estilo == "italico":
                st["fontStyle"] = "italic"
            runs.append({"value": valor, "textStyle": st})
        ps.append({"textRuns": runs})
    return visual(pagina, nome, "textbox", pos, objects={"general": [{"properties": {"paragraphs": ps}}]}, cabecalho=False)


def cartao(pagina: str, nome: str, pos: tuple[int, int, int, int], medida: dict, titulo: str,
           unidades: str | None = None, casas: int | None = None, fonte: int | None = None,
           subtitulo: str | None = None, filtros: list | None = None, tamanho_titulo: int | None = None) -> dict:
    """Cartão de um valor. unidades='1D' mostra o número completo (sem 'Mil'/'Mi'); casas = decimais."""
    rotulos = {}
    if unidades:
        rotulos["labelDisplayUnits"] = literal(unidades)
    if casas is not None:
        rotulos["labelPrecision"] = literal(f"{casas}L")
    if fonte:
        rotulos["fontSize"] = num(fonte)
    objs = {"labels": [estado(rotulos)]} if rotulos else None
    conteiner = None
    if tamanho_titulo:
        conteiner = {"title": [estado({"show": sim(), "text": texto(titulo), "fontSize": num(tamanho_titulo)})]}
    return visual(pagina, nome, "card", pos, {"Values": [(medida, titulo)]}, titulo, subtitulo,
                  objects=objs, conteiner=conteiner, filtros=filtros)


def segmentador(pagina: str, nome: str, pos: tuple[int, int, int, int], campo: dict, rotulo: str,
                grupo: str | None) -> dict:
    objs = {"data": [estado({"mode": texto("Dropdown")})], "general": [estado({})]}
    return visual(pagina, nome, "slicer", pos, {"Values": [(campo, rotulo)]}, objects=objs, sincronizar=grupo)


def imagem(pagina: str, nome: str, pos: tuple[int, int, int, int], arquivo: str) -> dict:
    """Imagem registrada; 'Normal' ajusta sem distorcer (no Desktop: Dimensionamento = Ajustar)."""
    objs = {"general": [estado({"imageUrl": recurso(arquivo)})],
            "imageScaling": [estado({"imageScalingType": texto("Normal")})]}
    return visual(pagina, nome, "image", pos, objects=objs, cabecalho=False)


def navegador(pagina: str, pos: tuple[int, int, int, int]) -> dict:
    """Navegador de páginas vertical; a página atual aparece em azul com acento vermelho."""
    objs = {
        "layout": [estado({"orientation": num(1)})],
        "fill": [estado({"show": sim()}),
                 estado({"fillColor": solido(PAINEL), "transparency": num(0)}, "default"),
                 estado({"fillColor": solido(AZUL_SUAVE)}, "hover"),
                 estado({"fillColor": solido(AZUL)}, "selected")],
        "text": [estado({"show": sim()}),
                 estado({"fontSize": num(10), "fontColor": solido(TEXTO), "horizontalAlignment": texto("left"),
                         "leftMargin": num(14)}, "default"),
                 estado({"fontColor": solido(PAINEL), "bold": sim()}, "selected")],
        "outline": [estado({"show": sim(False)})],
        "accentBar": [estado({"show": sim(False)}, "default"),
                      estado({"show": sim(), "color": solido(VERMELHO), "position": texto("Left"), "width": num(4)},
                             "selected")],
    }
    return visual(pagina, "navegacao", "pageNavigator", pos, objects=objs, cabecalho=False)


def botao_limpar(pagina: str, pos: tuple[int, int, int, int]) -> dict:
    """Botão que limpa todos os segmentadores (ação nativa 'Limpar todas as segmentações')."""
    objs = {
        "icon": [estado({"show": sim(False)})],
        "text": [estado({"show": sim()}),
                 estado({"text": texto("Limpar todos os filtros"), "fontColor": solido(AZUL_ESCURO),
                         "fontSize": num(10), "bold": sim(), "horizontalAlignment": texto("center")}, "default")],
        "fill": [estado({"show": sim()}),
                 estado({"fillColor": solido(AZUL_SUAVE), "transparency": num(0)}, "default"),
                 estado({"fillColor": solido("#D5E0F2")}, "hover")],
        "outline": [estado({"show": sim()}),
                    estado({"lineColor": solido(AZUL), "weight": num(1), "transparency": num(0)}, "default")],
        "shape": [estado({"tileShape": texto("rectangleRounded")})],
    }
    acao = {"visualLink": [estado({"show": sim(), "type": texto("ClearAllSlicers")})]}
    return visual(pagina, "bt_limpar", "actionButton", pos, objects=objs, conteiner=acao, cabecalho=False)


def rotulos_dados(unidades: str | None = None, casas: int | None = None) -> dict:
    """Rótulos de dados visíveis; unidades='1000000D' mostra em milhões (Mi)."""
    props = {"show": sim()}
    if unidades:
        props["labelDisplayUnits"] = literal(unidades)
    if casas is not None:
        props["labelPrecision"] = literal(f"{casas}L")
    return {"labels": [estado(props)]}


def fonte_tabela(tamanho: int) -> dict:
    """Fonte menor numa tabela específica (cabeçalho, valores e total), para caber sem rolagem."""
    return {nome: [estado({"fontSize": num(tamanho)})] for nome in ("columnHeaders", "values", "total")}


def eixo_categorico() -> dict:
    """O ano é um número: sem isto o eixo vira contínuo e pula rótulos (2022, 2024)."""
    return {"categoryAxis": [estado({"axisType": texto("Categorical")})]}


def cor_por_valor(campo: dict, valor: str, cor: str) -> dict:
    """Cor de uma série definida pelo valor de uma coluna (ex.: ano = 2024L)."""
    return {"properties": {"fill": solido(cor)},
            "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": campo,
                                                              "Right": {"Literal": {"Value": valor}}}}}]}}


def cor_da_medida(medida: dict, cor: str) -> dict:
    return {"properties": {"fill": solido(cor)}, "selector": {"metadata": ref(medida)}}


def filtro_ano(ano: int) -> dict:
    """Filtro do próprio visual: somente o ano indicado."""
    return {
        "name": tag("filtro", "ano", str(ano))[:20],
        "field": ANO,
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "d", "Entity": "dim_date", "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "year"}}],
                "Values": [[{"Literal": {"Value": f"{ano}L"}}]],
            }}}],
        },
    }


# ---- Páginas -------------------------------------------------------------------

class Pagina:
    """Uma página: visuais, painéis desenhados no fundo e interações entre visuais."""

    def __init__(self, numero: int, slug: str, titulo: str, pergunta: str):
        self.numero, self.slug, self.titulo, self.pergunta = numero, slug, titulo, pergunta
        self.nome = tag("page", slug)[:20]
        self.fundo = f"fundo_{numero}_{slug}.png"
        self.visuais: list[dict] = []
        self.formas: list[list] = []   # [x, y, largura, altura, preenchimento, borda, raio]
        self.interacoes: list[dict] = []

    def add(self, v: dict, painel: str | None = None) -> dict:
        """Acrescenta o visual; painel = 'grafico' ou 'cartao' desenha um painel atrás dele."""
        self.visuais.append(v)
        if painel:
            p = v["position"]
            x, y, w, h = p["x"], p["y"], p["width"], p["height"]
            self.formas.append([x, y, w, h, PAINEL, BORDA, 10])
            if painel == "cartao":
                self.formas.append([x + 1, y + 16, 4, h - 32, AZUL, None, 2])
        return v

    def sem_filtro(self, origem: dict, alvo: dict) -> None:
        """O visual de origem (ex.: segmentador de ano) não filtra o visual alvo."""
        self.interacoes.append({"source": origem["name"], "target": alvo["name"], "type": "NoFilter"})


def linha_cartoes(n: int) -> list[tuple[int, int, int, int]]:
    """Posições de n cartões lado a lado na linha dos KPIs, ocupando a largura da área."""
    base = (AREA_L - (n - 1) * ESPACO) // n
    larguras = [base] * n
    larguras[-1] += AREA_L - (n - 1) * ESPACO - base * n
    x, posicoes = AREA_X, []
    for w in larguras:
        posicoes.append((x, KPI_Y, w, KPI_A))
        x += w + ESPACO
    return posicoes


def estrutura_comum(pg: Pagina, filtro_local: tuple[dict, str] | None = None) -> dict:
    """Barra lateral (igual em todas as páginas) e título com a pergunta da página.
    Devolve o segmentador de ano, usado em interações específicas."""
    p = pg.slug
    pg.formas += [
        [*BARRA, PAINEL, BORDA, 12],
        [28, 84, 192, 3, VERMELHO, None, 1],        # linha sob o logotipo
        [24, 250, 200, 1, BORDA, None, 0],          # separa navegação e filtros
        [24, 548, 200, 1, BORDA, None, 0],          # separa filtros e rodapé
        [AREA_X, 22, 5, 42, VERMELHO, None, 2],     # acento do título
    ]
    pg.add(imagem(p, "logo", (28, 22, 192, 54), LOGO))
    pg.add(navegador(p, (24, 96, 200, 148)))
    pg.add(caixa_texto(p, "rotulo_filtros", (24, 256, 200, 22),
                       [[("FILTROS DE TODAS AS PÁGINAS", 8, TEXTO_SECUNDARIO, "negrito")]]))
    sl_ano = pg.add(segmentador(p, "sl_ano", (24, 280, 200, 56), ANO, "Ano", "ano"))
    pg.add(segmentador(p, "sl_grupo", (24, 340, 200, 56), GRUPO, "Grupo de territórios", "grupo"))
    pg.add(segmentador(p, "sl_tipo", (24, 400, 200, 56), TIPO_CLIENTE, "Tipo de cliente", "tipo_cliente"))
    if filtro_local:
        campo, rotulo = filtro_local
        pg.add(caixa_texto(p, "rotulo_filtro_local", (24, 462, 200, 22),
                           [[("FILTRO SÓ DESTA PÁGINA", 8, TEXTO_SECUNDARIO, "negrito")]]))
        pg.add(segmentador(p, "sl_categoria", (24, 486, 200, 56), campo, rotulo, None))
    pg.add(botao_limpar(p, (24, 552, 200, 34)))
    pg.add(cartao(p, "card_carga", (24, 594, 200, 62), med("Última Carga do DW", "etl_control"),
                  "Última carga do DW (UTC)", fonte=12, tamanho_titulo=9))
    pg.add(caixa_texto(p, "fonte_dados", (24, 662, 200, 40), [
        [("Fonte: Data Warehouse PostgreSQL (dw)", 8, TEXTO_SECUNDARIO, None)],
        [("Valores em US$ · empresa fictícia", 8, TEXTO_SECUNDARIO, None)]]))
    pg.add(caixa_texto(p, "cabecalho", (262, 12, 1006, 66), [
        [(pg.titulo, 18, AZUL_ESCURO, "negrito")],
        [("Pergunta: " + pg.pergunta, 11, TEXTO_SECUNDARIO, None)],
    ]))
    return sl_ano


def coluna_leitura(pg: Pagina, achados: list[str], decisao: str, limite: str, interacao: str) -> None:
    """Coluna da direita: o que os dados mostram (sem filtros), decisão, limite e como interagir."""
    x, y, w, h = LEITURA
    pg.formas += [[x, y, w, h, AZUL_SUAVE, None, 10], [x + 1, y + 16, 4, h - 32, AZUL, None, 2]]
    pars = [[("O QUE OS DADOS MOSTRAM", 10, AZUL_ESCURO, "negrito")],
            [("Período completo, sem filtros.", 9, TEXTO_SECUNDARIO, "italico")]]
    for achado in achados:
        pars += [[("", 4, TEXTO, None)], [("• " + achado, 9.5, TEXTO, None)]]
    for rotulo, conteudo in (("DECISÃO POSSÍVEL", decisao), ("LIMITE", limite), ("COMO INTERAGIR", interacao)):
        pars += [[("", 4, TEXTO, None)], [(rotulo, 9, AZUL_ESCURO, "negrito")], [(conteudo, 9, TEXTO, None)]]
    pg.add(caixa_texto(pg.slug, "leitura", (x + 16, y + 10, w - 26, h - 20), pars))


def pagina_visao_executiva() -> Pagina:
    pg = Pagina(1, "visao_executiva", "1. Visão executiva",
                "qual é o tamanho do negócio e como a receita evoluiu?")
    p = pg.slug
    estrutura_comum(pg)
    kpis = [("card_kpi01", "Receita Líquida", "KPI 01 · Receita líquida", None, None),
            ("card_kpi02", "Total de Pedidos", "KPI 02 · Pedidos", "1D", 0),
            ("card_kpi03", "Itens Vendidos", "KPI 03 · Itens vendidos", "1D", 0),
            ("card_kpi06", "Clientes Distintos", "KPI 06 · Clientes", "1D", 0)]
    for (nome, medida, titulo, unidades, casas), pos in zip(kpis, linha_cartoes(4)):
        pg.add(cartao(p, nome, pos, med(medida), titulo, unidades, casas), "cartao")
    pg.add(visual(p, "linha_receita", "lineChart", (AREA_X, GRAF_Y, AREA_L, 318),
                  {"Category": [(ANO_MES, "Mês")], "Y": [(med("Receita Líquida"), "Receita líquida")]},
                  "Receita líquida por mês (US$)",
                  "Maio de 2022 começa em 30/05; junho de 2025, último mês da base, tem só pedidos pequenos",
                  # largura por mês menor, para os 38 meses caberem sem barra de rolagem
                  objects={"categoryAxis": [estado({"preferredCategoryWidth": num(10), "fontSize": num(8)})]},
                  ordenar=(ANO_MES, "Ascending")), "grafico")
    pg.add(visual(p, "colunas_ano", "clusteredColumnChart", (AREA_X, 518, AREA_L, FIM_Y - 518),
                  {"Category": [(ANO, "Ano"), (TRIMESTRE, "Trimestre"), (NOME_MES, "Mês")],
                   "Y": [(med("Receita Líquida"), "Receita líquida")]},
                  "Receita líquida por ano (US$): use ↓ no cabeçalho para ver trimestres e meses",
                  "2022 (desde 30/05) e 2025 (até 29/06) são anos parciais",
                  objects={**rotulos_dados("1000000D", 2), **eixo_categorico()},
                  ordenar=(ANO, "Ascending")), "grafico")
    coluna_leitura(
        pg,
        ["De 30/05/2022 a 29/06/2025: US$ 109,85 milhões em 31.465 pedidos de 19.119 clientes.",
         "Cada pedido tem, em média, 8,7 itens.",
         "2024 é o maior ano completo: US$ 43,67 milhões, contra US$ 31,60 milhões em 2023.",
         "Junho de 2025 não é queda: é o último mês da base, com 905 pedidos só de acessórios e vestuário."],
        "Acompanhar receita, pedidos e clientes mês a mês, conferindo sempre os filtros ativos.",
        "Receita não é lucro: o DW não tem custo. A AdventureWorks é fictícia.",
        "Os filtros da barra lateral valem para todas as páginas. No gráfico por ano, ↓ desce a trimestres "
        "e meses; ↑ volta.",
    )
    return pg


def pagina_evolucao() -> Pagina:
    pg = Pagina(2, "evolucao_vendas", "2. Evolução das vendas",
                "como as vendas evoluíram e o que mudou em 2024?")
    p = pg.slug
    sl_ano = estrutura_comum(pg)
    pos07, pos04 = linha_cartoes(2)
    # O KPI 07 só existe entre anos completos: o cartão fixa 2024 (× 2023) e ignora o filtro de ano.
    kpi07 = pg.add(cartao(p, "card_kpi07", pos07, med("Crescimento Anual da Receita"),
                          "KPI 07 · Crescimento da receita em 2024 (× 2023)", casas=2,
                          filtros=[filtro_ano(2024)]), "cartao")
    pg.sem_filtro(sl_ano, kpi07)
    pg.add(cartao(p, "card_kpi04", pos04, med("Ticket Médio"), "KPI 04 · Ticket médio (US$ por pedido)", "1D", 2),
           "cartao")
    altura_tabela = 196
    pg.add(visual(p, "tabela_crescimento", "tableEx", (AREA_X, GRAF_Y, AREA_L, altura_tabela),
                  {"Values": [(ANO, "Ano"), (med("Meses com Venda"), "Meses com venda"),
                              (med("Receita Líquida"), "Receita (US$)"),
                              (med("Receita Ano Anterior"), "Ano anterior (US$)"),
                              (med("Crescimento Anual da Receita"), "Crescimento (KPI 07)")]},
                  "KPI 07 · Crescimento anual da receita, ano a ano",
                  "Só há comparação válida entre dois anos completos (12 meses com venda): 2024 × 2023",
                  objects={"total": [estado({"totals": sim(False)})]},
                  ordenar=(ANO, "Ascending")), "grafico")
    y = GRAF_Y + altura_tabela + ESPACO
    meia = (AREA_L - ESPACO) // 2
    pg.add(visual(p, "combo_pedidos_ticket", "lineClusteredColumnComboChart", (AREA_X, y, meia, FIM_Y - y),
                  {"Category": [(ANO, "Ano"), (TRIMESTRE, "Trimestre"), (NOME_MES, "Mês")],
                   "Y": [(med("Total de Pedidos"), "Pedidos")], "Y2": [(med("Ticket Médio"), "Ticket médio (US$)")]},
                  "Pedidos (colunas) e ticket médio (linha, US$)",
                  "Use ↓ no cabeçalho para ver trimestres e meses",
                  objects={"dataPoint": [cor_da_medida(med("Ticket Médio"), VERMELHO)], **eixo_categorico()},
                  ordenar=(ANO, "Ascending")), "grafico")
    cores_ano = {"2022": "#B9C7DE", "2023": AZUL_MEDIO, "2024": AZUL, "2025": TEXTO_SECUNDARIO}
    pg.add(visual(p, "linha_sazonalidade", "lineChart", (AREA_X + meia + ESPACO, y, AREA_L - meia - ESPACO, FIM_Y - y),
                  {"Category": [(NOME_MES, "Mês")], "Series": [(ANO, "Ano")],
                   "Y": [(med("Receita Líquida"), "Receita líquida")]},
                  "Sazonalidade: receita líquida por mês em cada ano (US$)",
                  "Anos completos: 2023 e 2024",
                  objects={"dataPoint": [cor_por_valor(ANO, f"{a}L", c) for a, c in cores_ano.items()]},
                  ordenar=(NOME_MES, "Ascending")), "grafico")
    coluna_leitura(
        pg,
        ["Em 2024 a receita cresceu 38,18% (de US$ 31,60 para 43,67 milhões): a única comparação entre anos "
         "completos.",
         "O crescimento veio de volume: pedidos de 3.830 para 14.244; ticket médio de US$ 8.251,94 para 3.065,98.",
         "Junho teve a maior receita nos dois anos completos; julho ficou entre os três maiores em ambos."],
        "Reforçar estoque para junho e julho e acompanhar pedidos e ticket médio em separado.",
        "A base não informa a causa do aumento de pedidos.",
        "O cartão do KPI 07 ignora o filtro de ano. Com Grupo = Europe, ele mostra +172,10%; com Pacific, "
        "+100,87%.",
    )
    return pg


def pagina_produtos() -> Pagina:
    pg = Pagina(3, "produtos_categorias", "3. Produtos e categorias",
                "quais produtos e categorias concentram a receita?")
    p = pg.slug
    estrutura_comum(pg, filtro_local=(CATEGORIA, "Categoria"))
    pos10, pos05, pos_taxa = linha_cartoes(3)
    # Títulos de cartão em uma linha: com duas linhas o Desktop formatou o número com ponto decimal.
    pg.add(cartao(p, "card_top5", pos10, med("Participação dos 5 Maiores Produtos"),
                  "KPI 10 · 5 maiores produtos"), "cartao")
    pg.add(cartao(p, "card_kpi05", pos05, med("Desconto Total"), "KPI 05 · Desconto total (US$)"), "cartao")
    pg.add(cartao(p, "card_desconto", pos_taxa, med("Taxa de Desconto"), "Taxa de desconto (apoio ao KPI 05)"),
           "cartao")
    meia = (AREA_L - ESPACO) // 2
    altura = 262
    pg.add(visual(p, "barra_categoria", "clusteredBarChart", (AREA_X, GRAF_Y, meia, altura),
                  {"Category": [(CATEGORIA, "Categoria"), (SUBCATEGORIA, "Subcategoria"), (PRODUTO, "Produto")],
                   "Y": [(med("Participação na Receita (Categoria)"), "Participação na receita")]},
                  "KPI 08 · Participação na receita: categoria → subcategoria → produto",
                  "Use ↓ para detalhar; clique numa barra para filtrar a página",
                  objects=rotulos_dados(), ordenar=(med("Participação na Receita (Categoria)"), "Descending")),
           "grafico")
    pg.add(visual(p, "barra_top5", "clusteredBarChart", (AREA_X + meia + ESPACO, GRAF_Y, AREA_L - meia - ESPACO, altura),
                  {"Category": [(PRODUTO, "Produto")], "Y": [(med("Receita dos 5 Maiores Produtos"), "Receita líquida")]},
                  "Os 5 produtos de maior receita (base do KPI 10, US$)",
                  "Todos são versões da bicicleta Mountain-200",
                  # nomes de produto longos: o eixo pode ocupar até metade da largura do visual
                  objects={**rotulos_dados("1000000D", 2),
                           "categoryAxis": [estado({"maxMarginFactor": num(50)})]},
                  ordenar=(med("Receita dos 5 Maiores Produtos"), "Descending")), "grafico")
    y = GRAF_Y + altura + ESPACO
    pg.add(visual(p, "matriz_categorias", "pivotTable", (AREA_X, y, AREA_L, FIM_Y - y),
                  {"Rows": [(CATEGORIA, "Categoria"), (SUBCATEGORIA, "Subcategoria")],
                   "Values": [(med("Receita Líquida"), "Receita (US$)"),
                              (med("Participação na Receita (Categoria)"), "Participação (KPI 08)"),
                              (med("Itens Vendidos"), "Itens"),
                              (med("Desconto Total"), "Desconto (US$)"),
                              (med("Taxa de Desconto"), "Taxa de desconto")]},
                  "Categorias e subcategorias: clique em + para expandir",
                  ordenar=(med("Receita Líquida"), "Descending")), "grafico")
    coluna_leitura(
        pg,
        ["Bicicletas geram 86,17% da receita; vestuário e acessórios estão em 74,82% dos pedidos, mas somam 3,09%.",
         "Os 5 maiores produtos, todos da linha Mountain-200, concentram 17,28% da receita (KPI 10); dentro de "
         "Bikes, 20,05%.",
         "Descontos são raros: 0,48% da receita bruta, em 2,71% dos itens; bicicletas recebem 93,77% do valor."],
        "Proteger a disponibilidade da Mountain-200 e usar vestuário e acessórios como venda complementar.",
        "Sem custo e margem, não se sabe se as bicicletas são as mais lucrativas.",
        "O filtro de categoria vale só aqui. No KPI 08, ↓ desce a subcategoria e produto; clique em Bikes: o "
        "KPI 10 vai a 20,05%.",
    )
    return pg


def pagina_territorios() -> Pagina:
    pg = Pagina(4, "territorios_clientes", "4. Territórios e clientes", "onde e para quem a empresa vende?")
    p = pg.slug
    estrutura_comum(pg)
    meia = (AREA_L - ESPACO) // 2
    direita, largura_direita = AREA_X + meia + ESPACO, AREA_L - meia - ESPACO
    alto, alto_barra = 308, 146
    pg.add(visual(p, "barra_territorio", "clusteredBarChart", (AREA_X, KPI_Y, meia, alto),
                  {"Category": [(GRUPO, "Grupo de territórios"), (TERRITORIO, "Território")],
                   "Y": [(med("Participação na Receita (Território)"), "Participação na receita")]},
                  "KPI 09 · Participação na receita: grupo → território",
                  "Use ↓ para ver os territórios; a tabela abaixo mostra os dez",
                  objects=rotulos_dados(), ordenar=(med("Participação na Receita (Território)"), "Descending")),
           "grafico")
    # A pizza da versão anterior virou barras: comparar comprimentos é mais preciso que comparar ângulos.
    pg.add(visual(p, "barra_tipo_cliente", "clusteredBarChart", (direita, KPI_Y, largura_direita, alto_barra),
                  {"Category": [(TIPO_CLIENTE, "Tipo de cliente")], "Y": [(med("Receita Líquida"), "Receita líquida")]},
                  "Receita líquida por tipo de cliente (US$)",
                  objects=rotulos_dados("1000000D", 2), ordenar=(med("Receita Líquida"), "Descending")), "grafico")
    y_tabela = KPI_Y + alto_barra + ESPACO
    pg.add(visual(p, "tabela_tipo_cliente", "tableEx", (direita, y_tabela, largura_direita, KPI_Y + alto - y_tabela),
                  {"Values": [(TIPO_CLIENTE, "Tipo"), (med("Clientes Distintos"), "Clientes"),
                              (med("Ticket Médio"), "Ticket (US$)"), (med("Receita Líquida"), "Receita (US$)")]},
                  "Lojas (revendedores) e pessoas físicas",
                  objects=fonte_tabela(9), ordenar=(med("Receita Líquida"), "Descending")), "grafico")
    y = KPI_Y + alto + ESPACO
    pg.add(visual(p, "tabela_territorios", "tableEx", (AREA_X, y, AREA_L, FIM_Y - y),
                  {"Values": [(TERRITORIO, "Território"), (GRUPO, "Grupo"),
                              (med("Receita Líquida"), "Receita (US$)"),
                              (med("Participação na Receita (Território)"), "Participação (KPI 09)"),
                              (med("Total de Pedidos"), "Pedidos"), (med("Ticket Médio"), "Ticket médio (US$)"),
                              (med("Clientes Distintos"), "Clientes")]},
                  "Os dez territórios: receita, participação, pedidos, ticket médio e clientes",
                  objects=fonte_tabela(9), ordenar=(med("Receita Líquida"), "Descending")), "grafico")
    coluna_leitura(
        pg,
        ["A América do Norte concentra 72,24% da receita. Southwest lidera com 22,02% (KPI 09); Germany tem 4,47%.",
         "635 lojas (3,32% dos clientes) geram 73,27% da receita, com ticket de US$ 21.147,58; pessoas físicas, "
         "US$ 1.061,45.",
         "Central, Northeast e Southeast vendem quase só para lojas; na Australia, 85% da receita vem de pessoas "
         "físicas."],
        "Retenção e gestão de contas para as lojas; volume e recompra onde predominam pessoas físicas.",
        "A base não traz população, lojas ou investimento por território.",
        "No KPI 09, ↓ vai do grupo aos territórios. Clique em Loja ou Pessoa para filtrar a página.",
    )
    return pg


PAGINAS = (pagina_visao_executiva, pagina_evolucao, pagina_produtos, pagina_territorios)


# ---- Fundos das páginas ----------------------------------------------------------

def desenhar_fundo(pg: Pagina) -> bytes:
    """Desenha o fundo da página (PNG) com os painéis nas posições dos visuais.
    A especificação das formas vai gravada no próprio PNG (texto 'gerador'): é ela que o
    gerador compara para saber se o fundo mudou, independentemente da versão do Pillow."""
    try:
        from PIL import Image, ImageDraw
        from PIL.PngImagePlugin import PngInfo
    except ImportError:
        sys.exit("O gerador desenha os fundos das páginas com a biblioteca Pillow. "
                 "Instale-a com:  python -m pip install pillow")
    e = ESCALA_FUNDO
    img = Image.new("RGB", (LARGURA * e, ALTURA * e), FUNDO_PAGINA)
    d = ImageDraw.Draw(img)
    for x, y, w, h, preenchimento, borda, raio in pg.formas:
        d.rounded_rectangle((x * e, y * e, (x + w) * e - 1, (y + h) * e - 1), radius=raio * e,
                            fill=preenchimento, outline=borda, width=e if borda else 0)
    info = PngInfo()
    info.add_text("gerador", especificacao_fundo(pg))
    saida = io.BytesIO()
    img.save(saida, "PNG", pnginfo=info, compress_level=9)
    return saida.getvalue()


def especificacao_fundo(pg: Pagina) -> str:
    return json.dumps({"versao": 1, "escala": ESCALA_FUNDO, "tamanho": [LARGURA, ALTURA],
                       "fundo": FUNDO_PAGINA, "formas": pg.formas}, ensure_ascii=True, separators=(",", ":"))


def texto_png(dados: bytes, chave: bytes = b"gerador") -> str | None:
    """Lê um bloco de texto (tEXt) de um PNG sem bibliotecas externas."""
    pos = 8
    while pos + 8 <= len(dados):
        tamanho = int.from_bytes(dados[pos:pos + 4], "big")
        tipo = dados[pos + 4:pos + 8]
        if tipo == b"tEXt":
            nome, _, valor = dados[pos + 8:pos + 8 + tamanho].partition(b"\0")
            if nome == chave:
                return valor.decode("latin-1")
        pos += 12 + tamanho
    return None


def gerar_relatorio() -> None:
    d = PASTA_RELATORIO / "definition"
    paginas = [f() for f in PAGINAS]
    adicionar(PASTA_RELATORIO / "definition.pbir", json_texto({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}},
    }))
    adicionar(d / "version.json", json_texto({"$schema": S + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"}))
    imagens = [LOGO] + [pg.fundo for pg in paginas]
    adicionar(d / "report.json", json_texto({
        "$schema": SCHEMA_REPORT,
        "themeCollection": {
            "baseTheme": {"name": TEMA_BASE, "reportVersionAtImport": VERSOES, "type": "SharedResources"},
            "customTheme": {"name": TEMA_PROPRIO, "reportVersionAtImport": VERSOES, "type": "RegisteredResources"},
        },
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": TEMA_BASE, "path": f"BaseThemes/{TEMA_BASE}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": TEMA_PROPRIO, "path": TEMA_PROPRIO, "type": "CustomTheme"}]
                      + [{"name": i, "path": i, "type": "Image"} for i in imagens]},
        ],
        "settings": {"useStylableVisualContainerHeader": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    }))
    adicionar(RECURSOS / TEMA_PROPRIO, json_texto(TEMA))
    for pg in paginas:
        # Fundo da página: cor + imagem. A imagem tem a mesma proporção da tela (16:9), então
        # 'Fit' a ajusta exatamente ao canvas, sem distorcer. Sem a cor, o Desktop não aplicou a imagem.
        fundo = {"color": solido(FUNDO_PAGINA),
                 "image": {"image": {"name": texto(pg.fundo), "url": recurso(pg.fundo), "scaling": texto("Fit")}},
                 "transparency": num(0)}
        dados = {
            "$schema": SCHEMA_PAGE, "name": pg.nome, "displayName": pg.titulo, "displayOption": "FitToPage",
            "height": ALTURA, "width": LARGURA,
            "objects": {"background": [estado(fundo)], "outspace": [estado({"color": solido(FUNDO_PAGINA)})]},
        }
        if pg.interacoes:
            dados["visualInteractions"] = pg.interacoes
        adicionar(d / "pages" / pg.nome / "page.json", json_texto(dados))
        for v in pg.visuais:
            adicionar(d / "pages" / pg.nome / "visuals" / v["name"] / "visual.json", json_texto(v))
        adicionar(RECURSOS / pg.fundo, desenhar_fundo(pg))
    # O arquivo abre na página executiva (página 1), sem filtros.
    adicionar(d / "pages" / "pages.json", json_texto({
        "$schema": SCHEMA_PAGINAS, "pageOrder": [pg.nome for pg in paginas],
        "activePageName": paginas[0].nome,
    }))


def gerar_pbip() -> None:
    adicionar(RAIZ / f"{NOME}.pbip", json_texto({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NOME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }))


# =============================================================================
# 3. Gravação com proteção contra sobrescrita
# =============================================================================

def preservado(caminho: Path) -> bool:
    """Arquivos que o gerador não controla: cache local do Desktop, tema base e logotipo."""
    partes = caminho.parts
    return (".pbi" in partes or ("StaticResources" in partes and "SharedResources" in partes)
            or ("RegisteredResources" in partes and caminho.name == LOGO))


def igual(caminho: Path, conteudo: str | bytes) -> bool:
    if isinstance(conteudo, str):
        return caminho.read_text(encoding="utf-8") == conteudo
    atual = caminho.read_bytes()
    if caminho.suffix == ".png":
        return texto_png(atual) is not None and texto_png(atual) == texto_png(conteudo)
    return atual == conteudo


def gravar(sobrescrever: bool) -> None:
    alterados = sorted(p for p in ARQUIVOS if p.exists() and not igual(p, ARQUIVOS[p]))
    existentes = {p for pasta in (PASTA_MODELO, PASTA_RELATORIO) if pasta.exists()
                  for p in pasta.rglob("*") if p.is_file() and not preservado(p.relative_to(pasta))}
    existentes |= {p for p in (RAIZ / f"{NOME}.pbip", ARQUIVO_DAX) if p.exists()}
    extras = sorted(existentes - set(ARQUIVOS))
    novos = [p for p in ARQUIVOS if not p.exists()]
    if not (alterados or extras or novos):
        print("O projeto já corresponde às definições do gerador; nada foi alterado.")
        return
    if (alterados or extras) and not sobrescrever:
        print("Arquivos diferentes do que o gerador produziria (possível edição no Power BI Desktop):")
        for p in alterados:
            print("  alterado:", p.relative_to(RAIZ))
        for p in extras:
            print("  extra:   ", p.relative_to(RAIZ))
        sys.exit("Nada foi alterado. Para substituir esses arquivos (as edições serão perdidas), "
                 "execute novamente com --sobrescrever.")
    for p in extras:
        p.unlink()
    for p, conteudo in ARQUIVOS.items():
        if p in alterados or p in novos:
            p.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(conteudo, bytes):
                p.write_bytes(conteudo)
            else:
                p.write_text(conteudo, encoding="utf-8", newline="\n")
    for pasta in (PASTA_MODELO, PASTA_RELATORIO):
        for sub in sorted((s for s in pasta.rglob("*") if s.is_dir()), key=lambda s: len(s.parts), reverse=True):
            if not any(sub.iterdir()):
                sub.rmdir()
    print(f"Projeto gravado: {len(novos)} arquivos novos, {len(alterados)} substituídos, {len(extras)} removidos.")


def conferir_entradas() -> None:
    """O tema base e o logotipo são entradas do projeto: precisam existir antes de gerar."""
    tema_base = PASTA_RELATORIO / "StaticResources" / "SharedResources" / "BaseThemes" / f"{TEMA_BASE}.json"
    if not tema_base.exists():
        sys.exit(f"Tema base ausente: {tema_base.relative_to(RAIZ)}. Restaure-o pelo Git "
                 "(git checkout -- powerbi) ou copie-o da pasta BaseThemes da instalação do Power BI Desktop.")
    if not (RECURSOS / LOGO).exists():
        sys.exit(f"Logotipo ausente: {(RECURSOS / LOGO).relative_to(RAIZ)}. Restaure-o pelo Git (git checkout -- powerbi).")


if __name__ == "__main__":
    conferir_entradas()
    gerar_modelo()
    gerar_dax()
    gerar_relatorio()
    gerar_pbip()
    gravar(sobrescrever="--sobrescrever" in sys.argv[1:])
    print(f"Abra {RAIZ / (NOME + '.pbip')} no Power BI Desktop.")
