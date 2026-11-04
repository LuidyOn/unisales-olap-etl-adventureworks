"""
Gera o projeto Power BI (PBIP) do dashboard de vendas AdventureWorks:

    powerbi/dashboard_adventureworks.pbip
    powerbi/dashboard_adventureworks.SemanticModel/   modelo semântico (TMDL)
    powerbi/dashboard_adventureworks.Report/          relatório (PBIR)
    powerbi/medidas_adventureworks.dax                lista legível das medidas

Formatos oficiais da Microsoft: PBIP (Power BI Project), TMDL (Tabular Model
Definition Language) e PBIR (formato de relatório em pastas). Os identificadores
são determinísticos (uuid5): gerar de novo produz exatamente os mesmos arquivos.

Proteção contra sobrescrita: o Power BI Desktop reescreve estes arquivos quando o
projeto é salvo. Se algum arquivo existente for diferente do que o gerador
produziria (por exemplo, depois de um ajuste feito no Desktop), o gerador lista as
diferenças e termina sem alterar nada. Para substituir mesmo assim, descartando
essas edições, use --sobrescrever. O tema base em StaticResources/SharedResources
é um recurso do Power BI Desktop: o gerador não o cria nem o altera.

Uso:  python powerbi/gerar_projeto_pbip.py [--sobrescrever]
"""

from __future__ import annotations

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
TEMA_PROPRIO = "TemaAdventureWorks.json"
NAMESPACE = uuid.UUID("6f2c1d2e-3a4b-4c5d-8e9f-0a1b2c3d4e5f")

ARQUIVOS: dict[Path, str] = {}


def tag(*partes: str) -> str:
    """Identificador determinístico (lineageTag, nomes de páginas e visuais)."""
    return str(uuid.uuid5(NAMESPACE, "|".join(partes)))


def adicionar(caminho: Path, conteudo: str) -> None:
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
SCHEMA_PAGE = S + "page/2.1.0/schema.json"
SCHEMA_VISUAL = S + "visualContainer/2.5.0/schema.json"
SCHEMA_REPORT = S + "report/3.1.0/schema.json"
VERSOES = {"visual": "2.5.0", "page": "2.1.0", "report": "3.1.0"}
LARGURA, ALTURA = 1280, 720

# Identidade visual: azul-marinho como cor principal, laranja como destaque.
AZUL, AZUL_CLARO, LARANJA, CINZA = "#1F4E79", "#2E86C1", "#E67E22", "#7F8C8D"
TEXTO, TEXTO_SECUNDARIO, FUNDO_PAGINA, BORDA = "#1F2933", "#52606D", "#F3F6F9", "#D9E2EC"

TEMA = {
    "name": "Tema AdventureWorks",
    "dataColors": [AZUL, AZUL_CLARO, LARANJA, CINZA, "#16A085", "#8E44AD", "#C0392B", "#D4AC0D"],
    "foreground": TEXTO,
    "foregroundNeutralSecondary": TEXTO_SECUNDARIO,
    "background": "#FFFFFF",
    "backgroundLight": FUNDO_PAGINA,
    "tableAccent": AZUL,
    "textClasses": {
        "callout": {"fontSize": 22, "fontFace": "Segoe UI Semibold", "color": AZUL},
        "title": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": TEXTO},
        "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": TEXTO},
        "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": TEXTO_SECUNDARIO},
    },
    "visualStyles": {
        "*": {"*": {
            "title": [{"show": True, "fontSize": 12, "fontFamily": "Segoe UI Semibold", "fontColor": {"solid": {"color": TEXTO}}}],
            "subTitle": [{"fontSize": 9, "fontFamily": "Segoe UI", "fontColor": {"solid": {"color": TEXTO_SECUNDARIO}}}],
            "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
            "border": [{"show": True, "color": {"solid": {"color": BORDA}}, "radius": 6}],
            "dropShadow": [{"show": False}],
        }},
        "page": {"*": {
            "background": [{"color": {"solid": {"color": FUNDO_PAGINA}}, "transparency": 0}],
            "outspace": [{"color": {"solid": {"color": FUNDO_PAGINA}}}],
        }},
        "card": {"*": {
            "labels": [{"color": {"solid": {"color": AZUL}}, "fontSize": 22}],
            "categoryLabels": [{"show": False}],
        }},
        "textbox": {"*": {
            "title": [{"show": False}],
            "background": [{"show": False}],
            "border": [{"show": False}],
        }},
    },
}


def col(tabela: str, coluna: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": coluna}}


def med(medida: str, tabela: str = "fact_sales") -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": tabela}}, "Property": medida}}


def projecao(campo: dict, rotulo: str | None = None) -> dict:
    tipo = "Column" if "Column" in campo else "Measure"
    p = {"field": campo, "queryRef": f"{campo[tipo]['Expression']['SourceRef']['Entity']}.{campo[tipo]['Property']}"}
    if rotulo:
        p["displayName"] = rotulo
    return p


def literal(valor: str) -> dict:
    return {"expr": {"Literal": {"Value": valor}}}


def texto(valor: str) -> dict:
    return literal("'" + valor.replace("'", "''") + "'")


def visual(pagina: str, nome: str, tipo: str, pos: tuple[int, int, int, int], papeis: dict,
           titulo: str | None = None, subtitulo: str | None = None, objects: dict | None = None,
           ordenar: tuple[dict, str] | None = None, sincronizar: str | None = None) -> dict:
    """Monta um visual PBIR. papeis = {"Category": [(campo, rótulo), ...], "Y": [...], ...}."""
    x, y, w, h = pos
    v = {
        "$schema": SCHEMA_VISUAL,
        "name": tag("visual", pagina, nome)[:20],
        "position": {"x": x, "y": y, "z": 0, "height": h, "width": w},
        "visual": {
            "visualType": tipo,
            "query": {"queryState": {
                papel: {"projections": [projecao(c, r) for c, r in campos]} for papel, campos in papeis.items()
            }},
            "drillFilterOtherVisuals": True,
        },
    }
    if ordenar:
        v["visual"]["query"]["sortDefinition"] = {"sort": [{"field": ordenar[0], "direction": ordenar[1]}], "isDefaultSort": False}
    if objects:
        v["visual"]["objects"] = objects
    conteiner = {}
    if titulo:
        conteiner["title"] = [{"properties": {"show": literal("true"), "text": texto(titulo)}}]
    if subtitulo:
        conteiner["subTitle"] = [{"properties": {"show": literal("true"), "text": texto(subtitulo)}}]
    if conteiner:
        v["visual"]["visualContainerObjects"] = conteiner
    if sincronizar:
        v["visual"]["syncGroup"] = {"groupName": sincronizar, "fieldChanges": True, "filterChanges": True}
    return v


def cabecalho(pagina: str, titulo: str, subtitulo: str) -> dict:
    """Caixa de texto com o título da página e uma linha de contexto (largura total da página)."""
    return {
        "$schema": SCHEMA_VISUAL,
        "name": tag("visual", pagina, "cabecalho")[:20],
        "position": {"x": 16, "y": 4, "z": 0, "height": 72, "width": 1248},
        "visual": {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [
                {"textRuns": [{"value": titulo, "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "18pt", "color": AZUL}}]},
                {"textRuns": [{"value": subtitulo, "textStyle": {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": TEXTO_SECUNDARIO}}]},
            ]}}]},
            "drillFilterOtherVisuals": True,
        },
    }


def cartao(pagina: str, nome: str, pos: tuple[int, int, int, int], medida: dict, titulo: str,
           unidades: str | None = None, casas: int | None = None, fonte: int | None = None) -> dict:
    """Cartão de um valor. unidades='1D' mostra o número completo (sem 'Mil'/'Mi'); casas = decimais."""
    rotulos = {}
    if unidades:
        rotulos["labelDisplayUnits"] = literal(unidades)
    if casas is not None:
        rotulos["labelPrecision"] = literal(f"{casas}L")
    if fonte:
        rotulos["fontSize"] = literal(f"{fonte}D")
    objs = {"labels": [{"properties": rotulos}]} if rotulos else None
    return visual(pagina, nome, "card", pos, {"Values": [(medida, titulo)]}, titulo, objects=objs)


def segmentador(pagina: str, nome: str, pos: tuple[int, int, int, int], campo: dict, rotulo: str, grupo: str) -> dict:
    objs = {"data": [{"properties": {"mode": texto("Dropdown")}}]}
    return visual(pagina, nome, "slicer", pos, {"Values": [(campo, rotulo)]}, objects=objs, sincronizar=grupo)


def rotulos_dados() -> dict:
    return {"labels": [{"properties": {"show": literal("true")}}]}


# ---- Campos usados nos visuais (tabela, coluna) e rótulos em português -------
ANO = col("dim_date", "year")
ANO_MES = col("dim_date", "AnoMes")
NOME_MES = col("dim_date", "NomeMes")
CATEGORIA = col("dim_product", "category_name")
SUBCATEGORIA = col("dim_product", "subcategory_name")
PRODUTO = col("dim_product", "product_name")
TERRITORIO = col("dim_territory", "territory_name")
GRUPO = col("dim_territory", "territory_group")
TIPO_CLIENTE = col("dim_customer", "customer_type")


def segmentadores_comuns(p: str) -> list[dict]:
    """Os mesmos três segmentadores, na mesma posição e sincronizados em todas as páginas."""
    return [
        segmentador(p, "sl_ano", (16, 82, 180, 68), ANO, "Ano", "ano"),
        segmentador(p, "sl_grupo", (208, 82, 220, 68), GRUPO, "Grupo de territórios", "grupo"),
        segmentador(p, "sl_tipo", (440, 82, 200, 68), TIPO_CLIENTE, "Tipo de cliente", "tipo_cliente"),
    ]


def pagina_visao_executiva():
    p = "visao_executiva"
    vs = [cabecalho(p, "Visão executiva",
                    "AdventureWorks, empresa fictícia de demonstração da Microsoft | valores em dólares | "
                    "fonte: Data Warehouse PostgreSQL (schema dw) carregado pela DAG adventureworks_sales_dw")]
    vs += segmentadores_comuns(p)
    vs.append(cartao(p, "card_carga", (1024, 82, 240, 68), med("Última Carga do DW", "etl_control"),
                     "Última carga do DW (UTC)", fonte=14))
    kpis = [("Receita Líquida", "Receita líquida (KPI 01)", None, None),
            ("Total de Pedidos", "Pedidos (KPI 02)", "1D", 0),
            ("Itens Vendidos", "Itens vendidos (KPI 03)", "1D", 0),
            ("Ticket Médio", "Ticket médio (KPI 04)", "1D", 2),
            ("Desconto Total", "Desconto total (KPI 05)", None, None),
            ("Clientes Distintos", "Clientes (KPI 06)", "1D", 0)]
    for i, (m, t, unidades, casas) in enumerate(kpis):
        vs.append(cartao(p, f"card_kpi{i + 1}", (16 + i * 210, 160, 198, 96), med(m), t, unidades, casas))
    vs.append(visual(p, "linha_receita", "lineChart", (16, 268, 1248, 440),
                     {"Category": [(ANO_MES, "Mês")], "Y": [(med("Receita Líquida"), "Receita líquida")]},
                     "Receita líquida por mês",
                     "2022 começa em 30/05 e junho de 2025 é o último mês da base (parcial)",
                     ordenar=(ANO_MES, "Ascending")))
    return "1. Visão executiva", p, vs


def pagina_evolucao():
    p = "evolucao_vendas"
    vs = [cabecalho(p, "Evolução das vendas", "Crescimento anual, pedidos, ticket médio e sazonalidade")]
    vs += segmentadores_comuns(p)
    vs.append(visual(p, "tabela_crescimento", "tableEx", (16, 160, 600, 230),
                     {"Values": [(ANO, "Ano"), (med("Meses com Venda"), "Meses com venda"),
                                 (med("Receita Líquida"), "Receita líquida"), (med("Receita Ano Anterior"), "Receita do ano anterior"),
                                 (med("Crescimento Anual da Receita"), "Crescimento anual")]},
                     "Crescimento anual da receita (KPI 07)",
                     "Calculado só entre anos completos; 2022 e 2025 são parciais",
                     objects={"total": [{"properties": {"totals": literal("false")}}]},
                     ordenar=(ANO, "Ascending")))
    vs.append(visual(p, "combo_pedidos_ticket", "lineClusteredColumnComboChart", (628, 160, 636, 230),
                     {"Category": [(ANO, "Ano")], "Y": [(med("Total de Pedidos"), "Pedidos")],
                      "Y2": [(med("Ticket Médio"), "Ticket médio")]},
                     "Pedidos (colunas) e ticket médio (linha) por ano",
                     ordenar=(ANO, "Ascending")))
    vs.append(visual(p, "linha_sazonalidade", "lineChart", (16, 402, 1248, 306),
                     {"Category": [(NOME_MES, "Mês")], "Series": [(ANO, "Ano")],
                      "Y": [(med("Receita Líquida"), "Receita líquida")]},
                     "Sazonalidade: receita líquida por mês em cada ano",
                     ordenar=(NOME_MES, "Ascending")))
    return "2. Evolução das vendas", p, vs


def pagina_produtos():
    p = "produtos_categorias"
    vs = [cabecalho(p, "Produtos e categorias", "Composição da receita, concentração em produtos e descontos")]
    vs += segmentadores_comuns(p)
    vs.append(segmentador(p, "sl_categoria", (652, 82, 220, 68), CATEGORIA, "Categoria", "categoria"))
    vs.append(visual(p, "barra_categoria", "clusteredBarChart", (16, 160, 420, 250),
                     {"Category": [(CATEGORIA, "Categoria")], "Y": [(med("Participação na Receita (Categoria)"), "Participação na receita")]},
                     "Participação de cada categoria na receita (KPI 08)", objects=rotulos_dados(),
                     ordenar=(med("Participação na Receita (Categoria)"), "Descending")))
    vs.append(cartao(p, "card_top5", (448, 160, 236, 119), med("Participação dos 5 Maiores Produtos"),
                     "5 maiores produtos na receita (KPI 10)"))
    vs.append(cartao(p, "card_desconto", (448, 291, 236, 119), med("Taxa de Desconto"), "Taxa de desconto"))
    vs.append(visual(p, "barra_top5", "clusteredBarChart", (696, 160, 568, 250),
                     {"Category": [(PRODUTO, "Produto")], "Y": [(med("Receita dos 5 Maiores Produtos"), "Receita líquida")]},
                     "Os 5 produtos de maior receita", objects=rotulos_dados(),
                     ordenar=(med("Receita dos 5 Maiores Produtos"), "Descending")))
    vs.append(visual(p, "matriz_categorias", "pivotTable", (16, 422, 1248, 286),
                     {"Rows": [(CATEGORIA, "Categoria"), (SUBCATEGORIA, "Subcategoria")],
                      "Values": [(med("Receita Líquida"), "Receita líquida"),
                                 (med("Participação na Receita (Categoria)"), "Participação"),
                                 (med("Itens Vendidos"), "Itens vendidos"), (med("Desconto Total"), "Desconto total"),
                                 (med("Taxa de Desconto"), "Taxa de desconto")]},
                     "Categorias e subcategorias (expanda a categoria para ver as subcategorias)",
                     ordenar=(med("Receita Líquida"), "Descending")))
    return "3. Produtos e categorias", p, vs


def pagina_territorios():
    p = "territorios_clientes"
    vs = [cabecalho(p, "Territórios e clientes", "Distribuição geográfica da receita e perfil dos clientes")]
    vs += segmentadores_comuns(p)
    vs.append(visual(p, "barra_territorio", "clusteredBarChart", (16, 160, 600, 320),
                     {"Category": [(TERRITORIO, "Território")], "Y": [(med("Participação na Receita (Território)"), "Participação na receita")]},
                     "Participação de cada território na receita (KPI 09)", objects=rotulos_dados(),
                     ordenar=(med("Participação na Receita (Território)"), "Descending")))
    vs.append(visual(p, "tabela_territorios", "tableEx", (628, 160, 636, 320),
                     {"Values": [(TERRITORIO, "Território"), (GRUPO, "Grupo"), (med("Receita Líquida"), "Receita líquida"),
                                 (med("Total de Pedidos"), "Pedidos"), (med("Ticket Médio"), "Ticket médio"),
                                 (med("Clientes Distintos"), "Clientes")]},
                     "Receita, pedidos, ticket médio e clientes por território",
                     ordenar=(med("Receita Líquida"), "Descending")))
    vs.append(visual(p, "pizza_tipo_cliente", "pieChart", (16, 492, 420, 216),
                     {"Category": [(TIPO_CLIENTE, "Tipo de cliente")], "Y": [(med("Receita Líquida"), "Receita líquida")]},
                     "Receita por tipo de cliente"))
    vs.append(visual(p, "tabela_tipo_cliente", "tableEx", (448, 492, 816, 216),
                     {"Values": [(TIPO_CLIENTE, "Tipo de cliente"), (med("Clientes Distintos"), "Clientes"),
                                 (med("Total de Pedidos"), "Pedidos"), (med("Ticket Médio"), "Ticket médio"),
                                 (med("Receita Líquida"), "Receita líquida")]},
                     "Lojas (revendedores) e pessoas físicas",
                     ordenar=(med("Receita Líquida"), "Descending")))
    return "4. Territórios e clientes", p, vs


def gerar_relatorio() -> None:
    d = PASTA_RELATORIO / "definition"
    adicionar(PASTA_RELATORIO / "definition.pbir", json_texto({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/1.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NOME}.SemanticModel"}},
    }))
    adicionar(d / "version.json", json_texto({"$schema": S + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"}))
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
             "items": [{"name": TEMA_PROPRIO, "path": TEMA_PROPRIO, "type": "CustomTheme"}]},
        ],
        "settings": {"useStylableVisualContainerHeader": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True},
    }))
    adicionar(PASTA_RELATORIO / "StaticResources" / "RegisteredResources" / TEMA_PROPRIO, json_texto(TEMA))
    nomes = []
    for titulo, p, visuais in (pagina_visao_executiva(), pagina_evolucao(), pagina_produtos(), pagina_territorios()):
        nome = tag("page", p)[:20]
        nomes.append(nome)
        adicionar(d / "pages" / nome / "page.json", json_texto({
            "$schema": SCHEMA_PAGE, "name": nome, "displayName": titulo, "displayOption": "FitToPage",
            "height": ALTURA, "width": LARGURA,
        }))
        for v in visuais:
            adicionar(d / "pages" / nome / "visuals" / v["name"] / "visual.json", json_texto(v))
    adicionar(d / "pages" / "pages.json", json_texto({
        "$schema": S + "pagesMetadata/1.0.0/schema.json", "pageOrder": nomes, "activePageName": nomes[0],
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
    """Arquivos que o gerador não controla: cache local do Desktop e tema base do Power BI."""
    partes = caminho.parts
    return ".pbi" in partes or ("StaticResources" in partes and "SharedResources" in partes)


def gravar(sobrescrever: bool) -> None:
    tema_base = PASTA_RELATORIO / "StaticResources" / "SharedResources" / "BaseThemes" / f"{TEMA_BASE}.json"
    if not tema_base.exists():
        sys.exit(f"Tema base ausente: {tema_base.relative_to(RAIZ)}. Restaure-o pelo Git "
                 "(git checkout -- powerbi) ou copie-o da pasta BaseThemes da instalação do Power BI Desktop.")
    existentes = {p for pasta in (PASTA_MODELO, PASTA_RELATORIO) if pasta.exists()
                  for p in pasta.rglob("*") if p.is_file() and not preservado(p.relative_to(pasta))}
    existentes |= {p for p in (RAIZ / f"{NOME}.pbip", ARQUIVO_DAX) if p.exists()}
    alterados = sorted(p for p in ARQUIVOS if p.exists() and p.read_text(encoding="utf-8") != ARQUIVOS[p])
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
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(conteudo, encoding="utf-8", newline="\n")
    for pasta in (PASTA_MODELO, PASTA_RELATORIO):
        for sub in sorted((s for s in pasta.rglob("*") if s.is_dir()), key=lambda s: len(s.parts), reverse=True):
            if not any(sub.iterdir()):
                sub.rmdir()
    print(f"Projeto gravado: {len(novos)} arquivos novos, {len(alterados)} substituídos, {len(extras)} removidos.")


if __name__ == "__main__":
    gerar_modelo()
    gerar_dax()
    gerar_relatorio()
    gerar_pbip()
    gravar(sobrescrever="--sobrescrever" in sys.argv[1:])
    print(f"Abra {RAIZ / (NOME + '.pbip')} no Power BI Desktop.")
