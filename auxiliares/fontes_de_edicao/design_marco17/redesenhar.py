"""Redesign reproduzível do relatório (não atualiza dados nem altera KPIs).

Uso: python redesenhar.py --baseline PBIX_ESTAVEL --candidate PBIX_COM_MEDIDAS --output PBIX_CANDIDATO
O Desktop precisa adicionar as medidas de apresentacao e salvar o modelo primeiro.
O resultado deve ser aberto, conferido e salvo no Desktop antes da entrega.
Requer PyMuPDF para rasterizar as formas SVG originais.
"""
import argparse
import copy
import json
import re
import uuid
import zipfile
from pathlib import Path

import pymupdf as fitz

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'auxiliares/fontes_de_edicao/powerbi'
REPORT = SOURCE / 'dashboard_adventureworks.Report'
BLUE, NAVY, RED = '#2857A4', '#142F56', '#ED3239'
INK, MUTED, PALE = '#20334B', '#52657D', '#EAF0F9'
PIDS = ['31fbd45c-4884-5d84-8', '094a4389-e13f-53b4-9', '0c9df818-4b5f-576f-a', '0de72648-ce2c-5b92-b']
NAMES = ['fundo_1_visao_executiva', 'fundo_2_evolucao_vendas', 'fundo_3_produtos_categorias', 'fundo_4_territorios_clientes']


def lit(value):
    if isinstance(value, bool): value = str(value).lower()
    elif isinstance(value, (int, float)): value = f'{value}D'
    else: value = "'" + value.replace("'", "''") + "'"
    return {'expr': {'Literal': {'Value': value}}}


def color(value):
    return {'solid': {'color': lit(value)}}


def props(v, bucket, **kw):
    objects = v['visual'].setdefault('objects', {})
    objects.setdefault(bucket, [{'properties': {}}])[0]['properties'].update(kw)


def container(v, bucket, **kw):
    o = v['visual'].setdefault('visualContainerObjects', {})
    o.setdefault(bucket, [{'properties': {}}])[0]['properties'].update(kw)


def pos(v, x, y, w, h):
    v['position'].update(x=x, y=y, width=w, height=h)


def title(v, text, subtitle=None):
    container(v, 'title', show=lit(True), text=lit(text), fontSize=lit(14), fontColor=color(INK), titleWrap=lit(True))
    if subtitle is not None:
        container(v, 'subTitle', show=lit(bool(subtitle)), text=lit(subtitle), fontSize=lit(11), fontColor=color(MUTED))


def paragraphs(lines):
    return [{'textRuns': [{'value': value, 'textStyle': {'fontFamily': 'Segoe UI Semibold' if bold else 'Segoe UI', 'fontSize': f'{size}pt', 'color': col}}]} for value, size, col, bold in lines]


def text(v, x, y, w, h, lines):
    pos(v, x, y, w, h)
    v['visual']['objects'] = {'general': [{'properties': {'paragraphs': paragraphs(lines)}}]}
    container(v, 'padding', top=lit(0), bottom=lit(0), left=lit(0), right=lit(0))
    container(v, 'background', show=lit(False))
    container(v, 'title', show=lit(False))
    container(v, 'subTitle', show=lit(False))
    container(v, 'visualHeader', show=lit(False))
    container(v, 'general', altText=lit(' '.join(line[0] for line in lines)))


def new_text(page, key, x, y, w, h, lines):
    v = {'$schema': 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.12.0/schema.json', 'name': uuid.uuid5(uuid.NAMESPACE_URL, 'marco17/' + page['name'] + '/' + key).hex[:20], 'position': {'x': x, 'y': y, 'width': w, 'height': h, 'z': 1}, 'visual': {'visualType': 'textbox'}}
    text(v, x, y, w, h, lines)
    return v


def card(v, x, y, w, h, label, size=32, col=BLUE, units=0, precision=0, subtitle='', pad_top=12):
    pos(v, x, y, w, h)
    title(v, label, subtitle)
    container(v, 'title', fontSize=lit(12), fontColor=color('#DCE8FB' if col == '#FFFFFF' else MUTED))
    props(v, 'labels', color=color(col), fontSize=lit(size), fontFamily=lit('Segoe UI Semibold'), labelDisplayUnits=lit(1 if units == 0 else units), labelPrecision=lit(precision))
    props(v, 'categoryLabels', show=lit(False))
    container(v, 'background', show=lit(False))
    container(v, 'padding', top=lit(pad_top), bottom=lit(8), left=lit(18), right=lit(18))
    container(v, 'general', altText=lit(label + '. Indicador no recorte aplicável. US$ identifica valores monetários; percentuais são participações ou variações, conforme o título.'))


def new_card(template, page, key, measure):
    v = copy.deepcopy(template)
    v['name'] = uuid.uuid5(uuid.NAMESPACE_URL, 'marco17/' + page['name'] + '/' + key).hex[:20]
    v.pop('filterConfig', None)
    v['visual']['query'] = {'queryState': {'Values': {'projections': [{'field': {'Measure': {'Expression': {'SourceRef': {'Entity': 'fact_sales'}}, 'Property': measure}}, 'queryRef': 'fact_sales.' + measure, 'displayName': measure}]}}}
    v['visual']['objects'] = {}
    v['visual']['visualContainerObjects'] = {}
    return v


def background(index):
    elements = []
    def rect(x, y, w, h, fill, radius=0, stroke=None):
        elements.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="1"' if stroke else '') + '/>')
    rect(0, 0, 1600, 900, '#F5F7FB')
    rect(12, 12, 204, 876, '#FFFFFF', 12)
    rect(232, 12, 1356, 96, '#FFFFFF', 12)
    rect(240, 26, 4, 64, RED, 2)
    rect(24, 96, 180, 1, '#DCE4EF')
    rect(24, 532, 180, 1, '#DCE4EF')
    rect(24, 704, 180, 132, '#FFF0DC', 8)
    rect(1256, 128, 320, 748, '#FFFFFF', 12)
    rect(1256, 128, 320, 280, NAVY, 12)
    rect(1256, 388, 320, 20, NAVY)
    rect(1280, 212, 36, 3, RED, 1)
    rect(1280, 628, 272, 1, '#DCE4EF')
    rect(1280, 776, 272, 1, '#DCE4EF')
    if index == 0:
        rect(240, 128, 440, 132, NAVY, 12)
        for x, w in [(704, 160), (880, 168), (1064, 168)]: rect(x, 128, w, 132, '#FFFFFF', 10)
        rect(240, 328, 992, 304, '#FFFFFF', 12)
        rect(240, 680, 992, 196, '#FFFFFF', 12)
    elif index == 1:
        rect(240, 128, 480, 132, NAVY, 12)
        rect(744, 128, 488, 132, PALE, 12)
        for x, w in [(240, 480), (744, 488)]: rect(x, 312, w, 204, '#FFFFFF', 12)
        rect(240, 564, 560, 312, '#FFFFFF', 12)
        rect(824, 564, 408, 312, '#FFFFFF', 12)
        rect(1272, 784, 288, 76, PALE, 8)
    elif index == 2:
        rect(240, 128, 480, 132, NAVY, 12)
        for x in [744, 1000]: rect(x, 128, 232, 132, '#FFFFFF', 10)
        for x, w in [(240, 480), (744, 488)]: rect(x, 312, w, 280, '#FFFFFF', 12)
        rect(240, 636, 992, 240, '#FFFFFF', 12)
        rect(1272, 784, 288, 76, PALE, 8)
    else:
        rect(240, 128, 480, 172, NAVY, 12)
        rect(744, 128, 488, 172, PALE, 12)
        rect(480, 180, 1, 92, '#6C86AC')
        rect(988, 180, 1, 92, '#C8D7EC')
        rect(240, 352, 480, 524, '#FFFFFF', 12)
        rect(744, 352, 488, 144, '#FFFFFF', 12)
        rect(744, 520, 488, 356, '#FFFFFF', 12)
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">\n' + '\n'.join(elements) + '\n</svg>\n'
    (HERE / (NAMES[index] + '.svg')).write_text(svg, encoding='utf-8')
    doc = fitz.open('svg', svg.encode())
    pdf = fitz.open('pdf', doc.convert_to_pdf())
    return pdf[0].get_pixmap(alpha=False).tobytes('png')


def run(args):
    output = Path(args.output).resolve()
    if output == (ROOT / 'powerbi/dashboard_adventureworks.pbix').resolve():
        raise ValueError('O gerador não substitui o PBIX oficial. Homologue o candidato no Desktop primeiro.')
    if output in [Path(args.baseline).resolve(), Path(args.candidate).resolve()]:
        raise ValueError('Saída precisa ser diferente dos arquivos de entrada.')
    with zipfile.ZipFile(args.baseline) as z:
        original = {n: z.read(n) for n in z.namelist()}
    pages = []
    template = json.loads(original[f'Report/definition/pages/{PIDS[0]}/visuals/0c3176f5-12ab-57f9-8/visual.json'])
    for i, pid in enumerate(PIDS):
        base = f'Report/definition/pages/{pid}/'
        page = json.loads(original[base + 'page.json'])
        page.update(width=1600, height=900, displayOption='FitToPage')
        vis = [json.loads(data) for name, data in original.items() if name.startswith(base + 'visuals/') and name.endswith('/visual.json')]
        byid = {v['name']: v for v in vis}
        def get(id): return byid[id]
        def add_text(key, x, y, w, h, lines):
            v = new_text(page, key, x, y, w, h, lines); vis.append(v); return v
        def add_card(key, measure):
            v = new_card(template, page, key, measure); vis.append(v); return v
        for v in vis:
            typ = v['visual']['visualType']; p = v['position']
            container(v, 'background', show=lit(False))
            container(v, 'border', show=lit(False))
            container(v, 'dropShadow', show=lit(False))
            if typ == 'image': pos(v, 24, 28, 180, 50)
            elif typ == 'slicer':
                ref = next(iter(v['visual']['query']['queryState'].values()))['projections'][0]['queryRef']
                yy = {'dim_date.year': 148, 'dim_territory.territory_group': 224, 'dim_customer.customer_type': 300, 'dim_product.category_name': 408}[ref]
                pos(v, 16, yy, 196, 66)
                props(v, 'header', textSize=lit(11), fontColor=color(INK))
                props(v, 'items', textSize=lit(12), fontColor=color(MUTED))
                # singleSelect=False é o que permite marcar vários itens; o Desktop descarta propriedades que não reconhece.
                props(v, 'selection', singleSelect=lit(False), selectAllCheckboxEnabled=lit(True))
            elif typ == 'pageNavigator':
                pos(v, 16, 560, 196, 128)
                for bucket in ['text', 'fill', 'accentBar']:
                    for entry in v['visual'].get('objects', {}).get(bucket, []):
                        pp = entry['properties']
                        if bucket == 'text':
                            pp['fontSize'] = lit(11)
                            pp['leftMargin'] = lit(6)
                            pp['rightMargin'] = lit(6)
                        if bucket == 'fill' and entry.get('selector', {}).get('id') == 'selected': pp['fillColor'] = color(BLUE)
            elif typ == 'actionButton': pos(v, 24, 488, 180, 40)
            elif typ == 'card' and p['x'] == 24:
                card(v, 20, 836, 188, 52, 'Dados incorporados · UTC', 10, MUTED)
                container(v, 'title', fontSize=lit(8), show=lit(True))
                container(v, 'padding', top=lit(2), bottom=lit(2), left=lit(4), right=lit(4))
            elif typ == 'textbox':
                x, y = p['x'], p['y']
                if x == 262:
                    names = ['Visão executiva', 'Evolução das vendas', 'Produtos e categorias', 'Territórios e clientes']
                    questions = ['O tamanho do negócio, o ritmo das vendas e a cobertura da base.', 'Como receita, pedidos e ticket se relacionam entre 2023 e 2024?', 'A concentração de uma categoria é diferente da concentração de produtos.', 'Onde a receita se concentra e qual perfil de cliente responde por ela?']
                    text(v, 260, 14, 1250, 92, [(f'ADVENTUREWORKS  /  {i+1:02d}', 9, MUTED, True), (names[i], 25, NAVY, True), (questions[i], 11, MUTED, False)])
                elif x == 1028 and y == 96:
                    text(v, 1280, 150, 272, 58, [('O QUE OS DADOS MOSTRAM', 12, '#FFFFFF', True), ('Base completa · texto de referência', 10, '#BDCCE4', False)])
                elif x == 1028 and y == 160:
                    headlines = ['A comparação segura está nos anos completos.', 'Mais receita.\nMenor valor por pedido.', 'Bikes concentra a receita do portfólio.', '3,32% dos clientes.\n73,27% da receita.']
                    text(v, 1280, 238, 272, 154, [(headlines[i], 23, '#FFFFFF', True)])
                elif x == 32:
                    text(v, 30, 706, 168, 128, [('Botões laterais', 10, '#8C541B', True), ('No Power BI Desktop (edição), use Ctrl + clique para navegar; na leitura, clique normalmente.', 9.5, '#8C541B', False), ('Abas: clique simples.', 9, '#8C541B', False)])
                elif y == 128: text(v, 24, 116, 180, 22, [('Filtrar a análise', 12, NAVY, True)])
                elif y == 328: text(v, 24, 380, 180, 24, [('Categoria · filtro local', 11, MUTED, True)])
                elif y == 454: text(v, 24, 536, 180, 24, [('Capítulos do relatório', 11, NAVY, True)])
                elif y == 700: text(v, 240, 882, 992, 16, [('AdventureWorks · US$ · modelo Import · dados incorporados', 8, MUTED, False)])
            if typ in ['clusteredBarChart', 'clusteredColumnChart', 'lineChart']:
                props(v, 'categoryAxis', fontSize=lit(12), showAxisTitle=lit(False))
                props(v, 'valueAxis', fontSize=lit(12), showAxisTitle=lit(False), start=lit(0))
                props(v, 'labels', fontSize=lit(12), color=color(INK))
                container(v, 'title', fontSize=lit(14), fontColor=color(INK))
                container(v, 'subTitle', fontSize=lit(11), fontColor=color(MUTED))
                container(v, 'visualHeader', show=lit(True))
            if typ in ['tableEx', 'pivotTable']:
                props(v, 'columnHeaders', fontSize=lit(11), bold=lit(True), fontColor=color(NAVY), backColor=color(PALE))
                props(v, 'values', fontSize=lit(11), backColorPrimary=color('#FFFFFF'), backColorSecondary=color('#F5F7FB'))
                if typ == 'pivotTable': props(v, 'rowHeaders', fontSize=lit(11))  # só a matriz tem cabeçalhos de linha
                props(v, 'total', fontSize=lit(11), bold=lit(True))
                props(v, 'grid', rowPadding=lit(3), gridHorizontal=lit(True), gridHorizontalColor=color('#E2E8F0'), gridVertical=lit(False))
        if i == 0:
            card(get('0c3176f5-12ab-57f9-8'), 240, 128, 440, 132, 'KPI 01 · Receita líquida (US$)', 48, '#FFFFFF', 1000000, 2)
            card(get('f42de1e8-db17-597d-8'), 704, 128, 160, 132, 'KPI 02 · Pedidos', 28)
            card(get('66ac3c39-79a7-55d6-8'), 880, 128, 168, 132, 'KPI 03 · Itens vendidos', 28)
            card(get('ed124220-67bf-53a9-8'), 1064, 128, 168, 132, 'KPI 06 · Clientes', 28)
            line = get('bf6347f5-a0cb-5974-8'); pos(line, 240, 328, 992, 304)
            container(line, 'title', fontSize=lit(16))
            container(line, 'subTitle', text=lit('Mês → dia: botão direito no ponto e Fazer drill down. ↑ retorna ao mês.'))
            props(line, 'valueAxis', labelDisplayUnits=lit(1000000), labelPrecision=lit(1))
            props(line, 'lineStyles', showMarker=lit(True), markerSize=lit(4), strokeWidth=lit(3))
            annual = get('45c404ae-0432-5421-8'); pos(annual, 240, 680, 992, 196)
            title(annual, 'Cobertura anual · compare 2024 com 2023', 'Meses na base: 2022 = 8 · 2023/2024 = 12 · 2025 = 6. ↑/↓: ano, trimestre e mês.')
            add_text('context', 240, 282, 992, 30, [('Resultados no recorte atual  /  filtros sincronizados nos quatro capítulos', 12, MUTED, False)])
            add_text('endnote', 240, 640, 992, 32, [('Base completa · Jun/2025: US$ 47,49 mil até dia 29; só Pessoa, Clothing e Accessories. A série mantém o ponto mensal.', 11, MUTED, False)])
            evidence = '2023: US$ 31,60 Mi.\n2024: US$ 43,67 Mi.\nAmbos têm 12 meses na base.'
            caution = '2022 tem 8 meses; 2025 tem 6. Junho/2025 não tem vendas de Bikes, Components ou Loja. A base não demonstra o motivo.'
            helptext = 'Clique comum seleciona e filtra. Clique de novo desfaz a seleção. O drill detalha apenas a série.'
        elif i == 1:
            card(get('ef6859e5-fbd6-5e3e-8'), 240, 128, 480, 132, 'KPI 07 · Receita 2024 × 2023', 46, '#FFFFFF', 0, 2)
            delta = add_card('ticket_delta', 'Variação do Ticket 2024 × 2023')
            card(delta, 744, 128, 488, 132, 'Apoio · Ticket 2024 × 2023', 46, BLUE, 0, 2)
            # Cartão de apoio com 82 px de altura: 27 pt cortava a base do valor (a vírgula sumia).
            card(get('047442a3-792a-5b17-a'), 1272, 784, 288, 82, 'KPI 04 · Ticket no recorte (US$)', 20, BLUE, 0, 2, pad_top=4)
            add_text('context', 240, 278, 992, 28, [('Destaques: 2024 × 2023 · ignoram Ano; Grupo e Tipo de cliente continuam filtrando.', 12, MUTED, False)])
            for id, x, w, label in [('3b7456fa-2ca6-5a73-b', 240, 480, 'Volume de pedidos no período'), ('9c6e14d2b13e448591fa', 744, 488, 'Ticket médio por pedido · US$')]:
                v = get(id); pos(v, x, 312, w, 204); title(v, label, 'Recorte atual · ano → trimestre → mês')
            monthly = get('8cc34c62-38f0-5ca7-9'); pos(monthly, 240, 564, 560, 312)
            title(monthly, 'Receita mensal · anos completos', '2023 e 2024 · Grupo e Tipo filtram · Ano não altera')
            props(monthly, 'valueAxis', labelDisplayUnits=lit(1000000), labelPrecision=lit(1))
            props(monthly, 'legend', fontSize=lit(11), position=lit('Top'))
            props(monthly, 'lineStyles', showMarker=lit(True), markerSize=lit(4), strokeWidth=lit(3))
            table = get('32d7b685-c013-5cb0-b'); pos(table, 824, 564, 408, 312)
            title(table, 'Evidência anual · US$', 'Meses na base; variação válida só entre anos completos')
            projs = table['visual']['query']['queryState']['Values']['projections']
            projs[:] = [p for p in projs if p['queryRef'] != 'fact_sales.Receita Ano Anterior']
            for p in projs:
                p['displayName'] = {'dim_date.year': 'Ano', 'fact_sales.Meses com Venda': 'Meses', 'fact_sales.Receita Líquida': 'Receita (US$)', 'fact_sales.Crescimento Anual da Receita': 'Variação'}.get(p['queryRef'], p.get('displayName'))
            add_text('explore', 240, 528, 992, 26, [('Explorar: botão direito em uma coluna → Fazer drill down. ↑ retorna. A tabela mantém a cobertura anual.', 11, MUTED, False)])
            evidence = 'Receita: US$ 31,60 → 43,67 Mi.\nPedidos: 3.830 → 14.244.\nTicket: US$ 8.251,94 → 3.065,98.'
            caution = 'Mais pedidos e ticket menor coexistem com o crescimento. Os dados não demonstram causalidade nem sustentam previsão.'
            helptext = None
        elif i == 2:
            bikes = add_card('bikes_share', 'Participação de Bikes no Recorte')
            card(bikes, 240, 128, 480, 132, 'KPI 08 · Bikes na receita do recorte', 46, '#FFFFFF', 0, 2)
            card(get('009b13ed-2d2e-5e54-a'), 744, 128, 232, 132, 'KPI 10 · TOP 5 (%)', 34, BLUE, 0, 2)
            card(get('06d76814-12f0-52bb-9'), 1000, 128, 232, 132, 'KPI 05 · Desconto (US$)', 30, BLUE, 1000, 2)
            card(get('ad9c987e-cc8b-5e43-8'), 1272, 784, 288, 82, 'Apoio · Desconto / receita bruta', 20, BLUE, 0, 2, pad_top=4)
            add_text('context', 240, 280, 992, 26, [('Percentuais e rankings acompanham o recorte. Categoria filtra somente este capítulo.', 12, MUTED, False)])
            category = get('8dc2e292-7167-5b44-9'); pos(category, 240, 312, 480, 280)
            title(category, 'Categoria ≠ produto · participação (%)', 'KPI 08 · categoria → subcategoria → produto')
            props(category, 'valueAxis', start=lit(0), end=lit(1))
            rank = get('01053d43-2d4e-5048-9'); pos(rank, 744, 312, 488, 280)
            title(rank, 'Cinco produtos, um ranking · US$', 'TOP 5 dinâmico · receita ↓; nome ↑ no desempate')
            props(rank, 'categoryAxis', maxMarginFactor=lit(60))
            matrix = get('c32d1423-88da-5a67-9'); pos(matrix, 240, 636, 992, 240)
            title(matrix, 'Evidência do portfólio · receita, volume e desconto', '+ abre subcategorias; − recolhe. A taxa usa receita bruta, não lucro.')
            add_text('explore', 240, 604, 992, 26, [('Drill: botão direito na barra → Fazer drill down; ↑ retorna. O percentual do gráfico usa o grupo exibido.', 11, MUTED, False)])
            evidence = 'Bikes: 86,17% da receita.\nTOP 5 produtos: 17,28%.\nSão concentrações diferentes.'
            caution = 'Base completa: US$ 527,51 mil em descontos, ou 0,48% da receita bruta. Concentração e descontos não demonstram margem.'
            helptext = None
        else:
            # As participações e os compradores substituem a comparação redundante de receita absoluta.
            vis.remove(get('e1dbcc33-c493-5438-a'))
            for label, x, width, dark in [('Loja', 240, 480, True), ('Pessoa', 744, 488, False)]:
                add_text(label + '_heading', x + 20, 136, width - 40, 42, [(label, 18, '#FFFFFF' if dark else NAVY, True)])
                c = add_card(label + '_buyers', 'Clientes ' + label + ' no Recorte')
                card(c, x + 4, 178, 232, 114, 'Clientes compradores', 38, '#FFFFFF' if dark else BLUE)
                share = add_card(label + '_share', 'Receita ' + label + ' no Recorte (%)')
                card(share, x + 244, 178, width - 248, 114, 'Da receita do recorte', 38, '#FFFFFF' if dark else BLUE, 0, 2)
            add_text('context', 240, 316, 992, 28, [('Perfis no recorte atual · Grupo North America ≠ território Southwest', 12, MUTED, False)])
            rank = get('4643dda8-a3b9-5866-8'); pos(rank, 240, 352, 480, 524)
            title(rank, 'KPI 09 · Participação geográfica (%)', 'Percentual do nível · ↑ grupo · botão direito: drill')
            props(rank, 'categoryAxis', fontSize=lit(12), maxMarginFactor=lit(46))
            customers = get('aea774b2-146b-511a-9'); pos(customers, 744, 352, 488, 144)
            title(customers, 'Compradores e ticket por pedido', '')
            props(customers, 'grid', rowPadding=lit(1))
            props(customers, 'total', totals=lit(False))
            table = get('095433d5-4ef1-57ee-b'); pos(table, 744, 520, 488, 356)
            title(table, 'Evidência por território · US$', 'Recorte externo · independente do drill do gráfico')
            props(table, 'grid', rowPadding=lit(1))
            projs = table['visual']['query']['queryState']['Values']['projections']
            projs[:] = [p for p in projs if p['queryRef'] != 'fact_sales.Ticket Médio']
            for p in projs:
                if 'Participação' in p['queryRef']: p['displayName'] = '% recorte'
            evidence = 'Loja: 635 compradores; 73,27% da receita.\nPessoa: 18.484; 26,73%.\nNorth America: 72,24% (grupo).'
            caution = 'Southwest lidera os territórios: 22,02%. Receita não é lucro; a base não mede potencial de mercado ou retenção.'
            helptext = 'Investigar a composição dos pedidos é uma pergunta de análise, não uma conclusão causal.'
        add_text('evidence_label', 1280, 430, 272, 26, [('Evidência', 12, NAVY, True)])
        add_text('evidence_body', 1280, 470, 272, 144, [(evidence, 14, INK, False)])
        add_text('scope_label', 1280, 648, 272, 26, [('Leitura e limites', 12, NAVY, True)])
        add_text('scope_body', 1280, 686, 272, 86 if helptext is None else 88, [(caution, 12, MUTED, False)])
        if helptext:
            add_text('help_body', 1280, 794, 272, 72, [(helptext, 11, MUTED, False)])
        # Ordem de tabulação previsível: cabeçalho, filtros, indicadores, gráficos, evidência.
        ordered = sorted(vis, key=lambda v: (0 if v['visual']['visualType'] == 'slicer' else 1, v['position']['y'], v['position']['x']))
        for n, v in enumerate(ordered): v['position']['tabOrder'] = n
        # Remove somente vínculos para o gráfico substituído na página 4.
        ids = {v['name'] for v in vis}
        page['visualInteractions'] = [it for it in page.get('visualInteractions', []) if it['source'] in ids and it['target'] in ids]
        pages.append((base, page, vis))
    replacements = {'Report/definition/pages/pages.json': original['Report/definition/pages/pages.json']}
    for base, page, vis in pages:
        replacements[base + 'page.json'] = json.dumps(page, ensure_ascii=False, indent=2).encode()
        for v in vis: replacements[base + 'visuals/' + v['name'] + '/visual.json'] = json.dumps(v, ensure_ascii=False, indent=2).encode()
    for i, name in enumerate(NAMES): replacements['Report/StaticResources/RegisteredResources/' + name + '.png'] = background(i)
    theme_path = 'Report/StaticResources/RegisteredResources/TemaSalesiano.json'
    theme = json.loads(original[theme_path])
    theme.update(name='Salesiano · Editorial executivo', foreground=INK, foregroundNeutralSecondary=MUTED, backgroundLight='#F5F7FB')
    for key, size in [('title', 14), ('header', 12), ('label', 11)]: theme['textClasses'][key]['fontSize'] = size
    theme['visualStyles']['*']['*']['title'][0]['fontSize'] = 14
    theme['visualStyles']['*']['*']['subTitle'][0]['fontSize'] = 11
    replacements[theme_path] = json.dumps(theme, ensure_ascii=False, indent=2).encode()
    model_path = SOURCE / 'dashboard_adventureworks.SemanticModel/definition/tables/fact_sales.tmdl'
    model_text = model_path.read_text(encoding='utf-8')
    model_text = re.sub(r'\n\t/// Medida auxiliar de apresentação do Marco 17; preserva os KPIs oficiais\.\n\tmeasure .*?(?=\n\t(?:///|column ))', '', model_text, flags=re.S)
    additions = []
    for measure in json.loads((HERE / 'medidas_de_apresentacao.json').read_text(encoding='utf-8')):
        if "measure '" + measure['name'] + "' =" in model_text:
            continue
        lines = '\n'.join('\t\t\t' + line for line in measure['expression'].splitlines())
        additions.append("\t/// Medida auxiliar de apresentação do Marco 17; preserva os KPIs oficiais.\n\tmeasure '" + measure['name'] + "' =\n" + lines + '\n\t\tformatString: ' + measure['formatString'] + '\n\t\tdisplayFolder: 4. Apresentação · Marco 17\n\t\tlineageTag: ' + str(uuid.uuid5(uuid.NAMESPACE_URL, 'marco17/measure/' + measure['name'])) + '\n')
    if additions:
        marker = '\n\tcolumn sales_order_detail_id'
        assert marker in model_text
        model_path.write_text(model_text.replace(marker, '\n' + '\n'.join(additions) + marker, 1), encoding='utf-8')
    remove = 'Report/definition/pages/' + PIDS[3] + '/visuals/e1dbcc33-c493-5438-a/visual.json'
    removed_source = REPORT / remove.removeprefix('Report/')
    if removed_source.exists(): removed_source.unlink(); removed_source.parent.rmdir()
    with zipfile.ZipFile(args.candidate) as candidate:
        with zipfile.ZipFile(args.output, 'w', compression=zipfile.ZIP_DEFLATED) as out:
            for item in candidate.infolist():
                if item.filename == remove or item.filename == 'SecurityBindings': continue
                if item.filename.startswith('Report/definition/pages/') and item.filename.endswith('/visual.json') and item.filename not in replacements:
                    continue
                out.writestr(item.filename, replacements.pop(item.filename, candidate.read(item.filename)))
            for name, data in replacements.items(): out.writestr(name, data)
    from sincronizar_fontes import synchronize
    with zipfile.ZipFile(args.output) as produced:
        assert produced.testzip() is None
        report_files = {name.removeprefix('Report/'): produced.read(name)
            for name in produced.namelist() if name.startswith('Report/') and not name.endswith('/')}
    synchronize(REPORT, report_files, ('definition/', 'StaticResources/'))
    print('Candidato criado; abertura, salvamento e homologação Desktop ainda obrigatórios:', args.output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ['baseline', 'candidate', 'output']: parser.add_argument('--' + arg, required=True)
    run(parser.parse_args())
