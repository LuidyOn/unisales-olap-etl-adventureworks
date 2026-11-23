"""Testes da carga incremental do AdventureWorks em banco DESCARTÁVEL.

Chama as funções reais das seis tasks da DAG, na ordem do grafo, contra um PostgreSQL de teste
restaurado a cada cenário a partir de um instantâneo da carga inicial. Não é uma execução pelo
scheduler do Airflow: quando uma task falha, as seguintes não são chamadas, como na regra all_success.

O roteiro apaga e recria o banco de teste. Por isso só roda com BANCO_DESCARTAVEL=sim e se o banco
e o instantâneo tiverem a tabela public.teste_descartavel.

Uso, dentro de um contêiner Airflow da pilha de teste:
    BANCO_DESCARTAVEL=sim python testar_incremental.py DAG_NOVA.py DAG_ANTERIOR.py SAIDA.json
"""
import importlib.util
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

import psycopg2

USUARIO, SENHA = os.environ["POSTGRES_USER"], os.environ["POSTGRES_PASSWORD"]
HOST = os.environ.get("TESTE_HOST", "postgres")
BANCO, MODELO = "Adventureworks", "aw_base"
os.environ["AIRFLOW_CONN_ADVENTUREWORKS_DB"] = f"postgresql://{USUARIO}:{SENHA}@{HOST}:5432/{BANCO}"

ORDEM = ["prepare_staging", "extract_incremental", "load_dimensions",
         "load_fact_sales", "validate_load", "update_watermark"]
T1 = datetime(2026, 11, 23, 20, 0, 0)
RESULTADOS = []


def conectar(banco=BANCO, autocommit=True):
    conexao = psycopg2.connect(host=HOST, port=5432, dbname=banco, user=USUARIO, password=SENHA)
    conexao.autocommit = autocommit
    return conexao


def sql(texto, parametros=None, banco=BANCO):
    conexao = conectar(banco)
    try:
        with conexao.cursor() as cursor:
            cursor.execute(texto, parametros)
            return cursor.fetchall() if cursor.description else cursor.rowcount
    finally:
        conexao.close()


def um(texto, parametros=None):
    return sql(texto, parametros)[0][0]


def exigir_banco_descartavel():
    if os.environ.get("BANCO_DESCARTAVEL") != "sim":
        sys.exit("Defina BANCO_DESCARTAVEL=sim para confirmar que o banco pode ser apagado.")
    for banco in (BANCO, MODELO):
        try:
            marcado = sql("SELECT COUNT(*) FROM public.teste_descartavel", banco=banco)[0][0] > 0
        except psycopg2.Error:
            marcado = False
        if not marcado:
            sys.exit(f"O banco {banco} não tem o marcador public.teste_descartavel. Testes cancelados.")


def restaurar():
    conexao = conectar("postgres")
    with conexao.cursor() as cursor:
        cursor.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
            "WHERE datname IN (%s, %s) AND pid <> pg_backend_pid()", (BANCO, MODELO))
        cursor.execute(f'DROP DATABASE IF EXISTS "{BANCO}"')
        cursor.execute(f'CREATE DATABASE "{BANCO}" TEMPLATE {MODELO}')
    conexao.close()


def carregar_tasks(caminho):
    especificacao = importlib.util.spec_from_file_location("dag_" + Path(caminho).parent.name, caminho)
    modulo = importlib.util.module_from_spec(especificacao)
    especificacao.loader.exec_module(modulo)
    dag = modulo.adventureworks_sales_dw()
    return {nome: dag.get_task(nome).python_callable for nome in ORDEM}


def executar(tasks, parar_apos=None, antes_de=None):
    resultado = {"extraidos": None, "fato_gravadas": None, "falha": None}
    for nome in ORDEM:
        if antes_de and nome in antes_de:
            antes_de[nome]()
        try:
            retorno = tasks[nome]()
        except Exception as erro:
            resultado["falha"] = f"{nome}: {str(erro)[:160]}"
            break
        if nome == "extract_incremental":
            resultado["extraidos"] = retorno
        if nome == "load_fact_sales":
            resultado["fato_gravadas"] = retorno
        if nome == parar_apos:
            break
    return resultado


def marca():
    return um("SELECT last_successful_modified_at FROM dw.etl_control")


def linhas_fato():
    return um("SELECT COUNT(*) FROM dw.fact_sales")


def duplicatas():
    return um("SELECT COUNT(*) - COUNT(DISTINCT sales_order_detail_id) FROM dw.fact_sales")


def auditoria():
    consultas = [c for c in Path("/opt/airflow/sql/04_validation.sql").read_text(encoding="utf-8").split(";") if c.strip()]
    linha = sql(consultas[-1])[0]
    return {"ausentes_na_fato": linha[0], "fato_sem_origem": linha[1], "medidas_diferentes": linha[2]}


SEM_DIVERGENCIA = {"ausentes_na_fato": 0, "fato_sem_origem": 0, "medidas_diferentes": 0}


def assinatura_fato():
    return um("SELECT md5(string_agg(md5(f::text), '' ORDER BY sales_order_detail_id)) FROM dw.fact_sales f")


def calculo_incoerente():
    return um("""SELECT COUNT(*) FROM dw.fact_sales
                 WHERE gross_amount <> order_qty * unit_price
                    OR discount_amount <> ROUND(order_qty * unit_price * unit_price_discount, 4)
                    OR net_amount <> gross_amount - discount_amount""")


def registrar(codigo, cenario, esperado, observado, nota=""):
    passou = esperado == observado
    RESULTADOS.append({"codigo": codigo, "cenario": cenario, "esperado": esperado,
                       "observado": observado, "passou": passou, "nota": nota})
    print(f"[{'OK' if passou else 'FALHOU'}] {codigo} {cenario}")
    if not passou:
        for chave in sorted(set(esperado) | set(observado)):
            if esperado.get(chave) != observado.get(chave):
                print(f"        {chave}: esperado {esperado.get(chave)!r} | observado {observado.get(chave)!r}")


def texto(valor):
    return None if valor is None else str(valor)


def item_de(tipo, posicao=0):
    condicao = "IS NOT NULL" if tipo == "Loja" else "IS NULL"
    return um(f"""SELECT sod.salesorderdetailid
                  FROM sales.salesorderdetail sod
                  JOIN sales.salesorderheader soh ON soh.salesorderid = sod.salesorderid
                  JOIN sales.customer c ON c.customerid = soh.customerid
                  WHERE c.storeid {condicao}
                  ORDER BY sod.salesorderdetailid OFFSET %s LIMIT 1""", (posicao,))


def alterar_quantidade(item, data):
    sql("UPDATE sales.salesorderdetail SET orderqty = orderqty + 1, modifieddate = %s "
        "WHERE salesorderdetailid = %s", (data, item))


def copiar_item(pedido, deslocamento, data):
    sql("""CREATE TEMP TABLE copia AS
               SELECT * FROM sales.salesorderdetail WHERE salesorderid = %(pedido)s
               ORDER BY salesorderdetailid LIMIT 1;
           UPDATE copia SET salesorderdetailid = salesorderdetailid + %(deslocamento)s,
                            rowguid = gen_random_uuid(), modifieddate = %(data)s;
           INSERT INTO sales.salesorderdetail SELECT * FROM copia;""",
        {"pedido": pedido, "deslocamento": deslocamento, "data": data})


# --------------------------------------------------------------------------- cenários

def c01_carga_inicial_e_kpis():
    restaurar()
    consultas = [c for c in Path("/opt/airflow/sql/03_kpis.sql").read_text(encoding="utf-8").split(";") if c.strip()]
    r = [sql(c) for c in consultas]
    anos = {linha[0]: linha for linha in r[6]}
    receita_total = sum(linha[3] for linha in r[8])
    america_do_norte = sum(linha[3] for linha in r[8] if linha[2] == "North America") * 100 / receita_total
    observado = {
        "itens_na_origem": um("SELECT COUNT(*) FROM sales.salesorderdetail"),
        "fato": linhas_fato(),
        "dim_date": um("SELECT COUNT(*) FROM dw.dim_date"),
        "dim_product": um("SELECT COUNT(*) FROM dw.dim_product"),
        "dim_customer": um("SELECT COUNT(*) FROM dw.dim_customer"),
        "dim_territory": um("SELECT COUNT(*) FROM dw.dim_territory"),
        "kpi01_receita": texto(r[0][0][0]), "kpi02_pedidos": r[1][0][0], "kpi03_unidades": r[2][0][0],
        "kpi04_ticket": texto(r[3][0][0]), "kpi05_desconto": texto(r[4][0][0]), "kpi06_clientes": r[5][0][0],
        "kpi07_crescimento_2024": texto(anos[2024][4]),
        "meses_2022_2023_2024_2025": [anos[a][1] for a in (2022, 2023, 2024, 2025)],
        "crescimento_de_anos_parciais": [texto(anos[a][4]) for a in (2022, 2023, 2025)],
        "kpi08_bikes": texto([linha[2] for linha in r[7] if linha[0] == "Bikes"][0]),
        "kpi09_southwest": texto([linha[4] for linha in r[8] if linha[0] == "Southwest"][0]),
        "grupo_north_america": f"{america_do_norte:.2f}",
        "kpi10_cinco_produtos": texto(r[9][-1][4]),
        "calculo_incoerente": calculo_incoerente(), "duplicatas": duplicatas(), "auditoria": auditoria(),
    }
    esperado = {
        "itens_na_origem": 121317, "fato": 121317, "dim_date": 1124, "dim_product": 266,
        "dim_customer": 19119, "dim_territory": 10,
        "kpi01_receita": "109846381.39", "kpi02_pedidos": 31465, "kpi03_unidades": 274914,
        "kpi04_ticket": "3491.07", "kpi05_desconto": "527507.93", "kpi06_clientes": 19119,
        "kpi07_crescimento_2024": "38.18", "meses_2022_2023_2024_2025": [8, 12, 12, 6],
        "crescimento_de_anos_parciais": [None, None, None],
        "kpi08_bikes": "86.17", "kpi09_southwest": "22.02", "grupo_north_america": "72.24",
        "kpi10_cinco_produtos": "17.28",
        "calculo_incoerente": 0, "duplicatas": 0, "auditoria": SEM_DIVERGENCIA,
    }
    registrar("C01", "Carga inicial: contagens, validações e dez KPIs de sql/03_kpis.sql", esperado, observado,
              "Instantâneo da carga inicial feita pelo Airflow real na pilha de teste.")


def c02_sem_alteracao(tasks):
    restaurar()
    antes, assinatura = marca(), assinatura_fato()
    r = executar(tasks)
    observado = {"extraidos": r["extraidos"], "fato_gravadas": r["fato_gravadas"], "falha": r["falha"],
                 "fato": linhas_fato(), "marca_inalterada": marca() == antes,
                 "conteudo_da_fato_inalterado": assinatura_fato() == assinatura,
                 "processados_no_controle": um("SELECT last_rows_processed FROM dw.etl_control")}
    esperado = {"extraidos": 0, "fato_gravadas": 0, "falha": None, "fato": 121317, "marca_inalterada": True,
                "conteudo_da_fato_inalterado": True, "processados_no_controle": 0}
    registrar("C02", "Execução sem alteração na origem", esperado, observado,
              "Na origem recém-carregada todos os itens têm data dentro da janela; nenhum é extraído.")


def c03_itens_novos(tasks):
    restaurar()
    pedido = um("SELECT salesorderid FROM sales.salesorderdetail GROUP BY 1 HAVING COUNT(*) >= 2 ORDER BY 1 DESC LIMIT 1")
    novo = um("SELECT MAX(salesorderid) + 1 FROM sales.salesorderheader")
    sql("""CREATE TEMP TABLE cabecalho AS SELECT * FROM sales.salesorderheader WHERE salesorderid = %(pedido)s;
           UPDATE cabecalho SET salesorderid = %(novo)s, rowguid = gen_random_uuid(),
                                orderdate = DATE '2025-07-01', modifieddate = %(data)s;
           INSERT INTO sales.salesorderheader SELECT * FROM cabecalho;
           CREATE TEMP TABLE itens AS SELECT * FROM sales.salesorderdetail WHERE salesorderid = %(pedido)s
               ORDER BY salesorderdetailid LIMIT 2;
           UPDATE itens SET salesorderid = %(novo)s, salesorderdetailid = salesorderdetailid + 1000000,
                            rowguid = gen_random_uuid(), modifieddate = %(data)s;
           INSERT INTO sales.salesorderdetail SELECT * FROM itens;""",
        {"pedido": pedido, "novo": novo, "data": T1})
    copiar_item(pedido, 2000000, T1)
    r = executar(tasks)
    observado = {"extraidos": r["extraidos"], "fato_gravadas": r["fato_gravadas"], "falha": r["falha"],
                 "fato": linhas_fato(), "dim_date": um("SELECT COUNT(*) FROM dw.dim_date"),
                 "itens_do_pedido_novo_na_fato": um("SELECT COUNT(*) FROM dw.fact_sales WHERE sales_order_id = %s", (novo,)),
                 "data_do_pedido_novo": texto(um("SELECT d.full_date FROM dw.fact_sales f JOIN dw.dim_date d USING (date_key) WHERE f.sales_order_id = %s LIMIT 1", (novo,))),
                 "duplicatas": duplicatas(), "auditoria": auditoria(), "marca": texto(marca())}
    esperado = {"extraidos": 3, "fato_gravadas": 3, "falha": None, "fato": 121320, "dim_date": 1125,
                "itens_do_pedido_novo_na_fato": 2, "data_do_pedido_novo": "2025-07-01",
                "duplicatas": 0, "auditoria": SEM_DIVERGENCIA, "marca": texto(T1)}
    registrar("C03", "Pedido novo com dois itens e item novo em pedido existente", esperado, observado)
    r2 = executar(tasks)
    registrar("C03b", "Execução seguinte, sem novas mudanças", {"extraidos": 0, "fato": 121320},
              {"extraidos": r2["extraidos"], "fato": linhas_fato()})


def c04_medidas(tasks):
    restaurar()
    a, b, c = item_de("Loja", 10), item_de("Pessoa", 10), item_de("Loja", 20)
    alterar_quantidade(a, T1)
    sql("UPDATE sales.salesorderdetail SET unitprice = ROUND(unitprice * 1.10, 4), modifieddate = %s WHERE salesorderdetailid = %s", (T1, b))
    sql("UPDATE sales.salesorderdetail SET unitpricediscount = 0.1000, modifieddate = %s WHERE salesorderdetailid = %s", (T1, c))
    r = executar(tasks)
    iguais = um("""SELECT COUNT(*) FROM dw.fact_sales f JOIN sales.salesorderdetail o ON o.salesorderdetailid = f.sales_order_detail_id
                   WHERE f.sales_order_detail_id IN (%s, %s, %s)
                     AND f.order_qty = o.orderqty AND f.unit_price = o.unitprice AND f.unit_price_discount = o.unitpricediscount
                     AND f.net_amount = o.orderqty * o.unitprice - ROUND(o.orderqty * o.unitprice * o.unitpricediscount, 4)""", (a, b, c))
    observado = {"extraidos": r["extraidos"], "fato_gravadas": r["fato_gravadas"], "falha": r["falha"],
                 "fato": linhas_fato(), "itens_com_valores_e_receita_corretos": iguais,
                 "calculo_incoerente": calculo_incoerente(), "auditoria": auditoria(), "marca": texto(marca())}
    esperado = {"extraidos": 3, "fato_gravadas": 3, "falha": None, "fato": 121317,
                "itens_com_valores_e_receita_corretos": 3, "calculo_incoerente": 0,
                "auditoria": SEM_DIVERGENCIA, "marca": texto(T1)}
    registrar("C04", "Quantidade, preço e desconto alterados em três itens", esperado, observado)


def c05_dimensoes(tasks):
    restaurar()
    passo = [0]

    def data():
        passo[0] += 1
        return T1 + timedelta(minutes=passo[0])

    def conferir(codigo, cenario, itens_esperados, observado_extra, esperado_extra):
        r = executar(tasks)
        observado = {"extraidos": r["extraidos"], "falha": r["falha"], "fato": linhas_fato(), "duplicatas": duplicatas()}
        esperado = {"extraidos": itens_esperados, "falha": None, "fato": 121317, "duplicatas": 0}
        observado.update(observado_extra())
        esperado.update(esperado_extra)
        registrar(codigo, cenario, esperado, observado)

    produto, itens = sql("SELECT productid, COUNT(*) FROM sales.salesorderdetail GROUP BY 1 HAVING COUNT(*) >= 2 ORDER BY 2, 1 LIMIT 1")[0]
    chave = um("SELECT product_key FROM dw.dim_product WHERE product_id = %s", (produto,))
    momento = data()
    sql("UPDATE production.product SET name = name || ' T', modifieddate = %s WHERE productid = %s", (momento, produto))
    conferir("C05a", "Produto renomeado", itens,
             lambda: {"nome_igual_ao_da_origem": um("SELECT d.product_name = p.name FROM dw.dim_product d JOIN production.product p ON p.productid = d.product_id WHERE d.product_id = %s", (produto,)),
                      "chave_substituta_preservada": um("SELECT product_key FROM dw.dim_product WHERE product_id = %s", (produto,)) == chave,
                      "itens_com_a_nova_data": um("SELECT COUNT(*) FROM dw.fact_sales WHERE product_key = %s AND source_modified_at = %s", (chave, momento))},
             {"nome_igual_ao_da_origem": True, "chave_substituta_preservada": True, "itens_com_a_nova_data": itens})

    subcategoria, itens = sql("""SELECT p.productsubcategoryid, COUNT(*) FROM sales.salesorderdetail sod
                                 JOIN production.product p ON p.productid = sod.productid GROUP BY 1 ORDER BY 2, 1 LIMIT 1""")[0]
    sql("UPDATE production.productsubcategory SET name = name || ' T', modifieddate = %s WHERE productsubcategoryid = %s", (data(), subcategoria))
    conferir("C05b", "Subcategoria renomeada (dependência indireta do item)", itens,
             lambda: {"produtos_com_subcategoria_diferente_da_origem": um("""
                 SELECT COUNT(*) FROM dw.dim_product d JOIN production.product p ON p.productid = d.product_id
                 JOIN production.productsubcategory s ON s.productsubcategoryid = p.productsubcategoryid
                 WHERE d.subcategory_name <> s.name""")},
             {"produtos_com_subcategoria_diferente_da_origem": 0})

    categoria, itens = sql("""SELECT s.productcategoryid, COUNT(*) FROM sales.salesorderdetail sod
                              JOIN production.product p ON p.productid = sod.productid
                              JOIN production.productsubcategory s ON s.productsubcategoryid = p.productsubcategoryid
                              GROUP BY 1 ORDER BY 2, 1 LIMIT 1""")[0]
    sql("UPDATE production.productcategory SET name = name || ' T', modifieddate = %s WHERE productcategoryid = %s", (data(), categoria))
    conferir("C05c", "Categoria renomeada (dependência indireta do item)", itens,
             lambda: {"produtos_com_categoria_diferente_da_origem": um("""
                 SELECT COUNT(*) FROM dw.dim_product d JOIN production.product p ON p.productid = d.product_id
                 JOIN production.productsubcategory s ON s.productsubcategoryid = p.productsubcategoryid
                 JOIN production.productcategory c ON c.productcategoryid = s.productcategoryid
                 WHERE d.category_name <> c.name""")},
             {"produtos_com_categoria_diferente_da_origem": 0})

    pessoa = um("""SELECT c.personid FROM sales.customer c JOIN sales.salesorderheader h ON h.customerid = c.customerid
                   WHERE c.storeid IS NULL ORDER BY c.customerid LIMIT 1""")
    itens = um("""SELECT COUNT(*) FROM sales.salesorderdetail sod JOIN sales.salesorderheader h ON h.salesorderid = sod.salesorderid
                  JOIN sales.customer c ON c.customerid = h.customerid WHERE c.personid = %s""", (pessoa,))
    sql("UPDATE person.person SET lastname = lastname || ' T', modifieddate = %s WHERE businessentityid = %s", (data(), pessoa))
    conferir("C05d", "Pessoa renomeada (cliente do tipo Pessoa)", itens,
             lambda: {"clientes_pessoa_com_nome_diferente_da_origem": um("""
                 SELECT COUNT(*) FROM dw.dim_customer d JOIN sales.customer c ON c.customerid = d.customer_id
                 JOIN person.person p ON p.businessentityid = c.personid
                 WHERE c.storeid IS NULL AND d.customer_name <> p.firstname || ' ' || p.lastname""")},
             {"clientes_pessoa_com_nome_diferente_da_origem": 0})

    loja, itens = sql("""SELECT c.storeid, COUNT(*) FROM sales.salesorderdetail sod JOIN sales.salesorderheader h ON h.salesorderid = sod.salesorderid
                         JOIN sales.customer c ON c.customerid = h.customerid WHERE c.storeid IS NOT NULL GROUP BY 1 ORDER BY 2, 1 LIMIT 1""")[0]
    sql("UPDATE sales.store SET name = name || ' T', modifieddate = %s WHERE businessentityid = %s", (data(), loja))
    conferir("C05e", "Loja renomeada (cliente do tipo Loja)", itens,
             lambda: {"clientes_loja_com_nome_diferente_da_origem": um("""
                 SELECT COUNT(*) FROM dw.dim_customer d JOIN sales.customer c ON c.customerid = d.customer_id
                 JOIN sales.store s ON s.businessentityid = c.storeid WHERE d.customer_name <> s.name""")},
             {"clientes_loja_com_nome_diferente_da_origem": 0})

    territorio, itens = sql("""SELECT h.territoryid, COUNT(*) FROM sales.salesorderdetail sod
                               JOIN sales.salesorderheader h ON h.salesorderid = sod.salesorderid GROUP BY 1 ORDER BY 2, 1 LIMIT 1""")[0]
    chave = um("SELECT territory_key FROM dw.dim_territory WHERE territory_id = %s", (territorio,))
    sql("UPDATE sales.salesterritory SET name = name || ' T', modifieddate = %s WHERE territoryid = %s", (data(), territorio))
    conferir("C05f", "Território renomeado", itens,
             lambda: {"territorios_diferentes_da_origem": um("""
                 SELECT COUNT(*) FROM dw.dim_territory d JOIN sales.salesterritory t ON t.territoryid = d.territory_id
                 WHERE d.territory_name <> t.name"""),
                      "chave_substituta_preservada": um("SELECT territory_key FROM dw.dim_territory WHERE territory_id = %s", (territorio,)) == chave},
             {"territorios_diferentes_da_origem": 0, "chave_substituta_preservada": True})

    pedido, itens = sql("SELECT salesorderid, COUNT(*) FROM sales.salesorderdetail GROUP BY 1 HAVING COUNT(*) >= 2 ORDER BY 1 LIMIT 1")[0]
    cliente = um("""SELECT MIN(c.customerid) FROM sales.customer c
                    WHERE NOT EXISTS (SELECT 1 FROM sales.salesorderheader h WHERE h.customerid = c.customerid)""")
    clientes_antes = um("SELECT COUNT(*) FROM dw.dim_customer")
    sql("UPDATE sales.salesorderheader SET customerid = %s, modifieddate = %s WHERE salesorderid = %s", (cliente, data(), pedido))
    conferir("C05g", "Pedido transferido para cliente que ainda não estava no DW", itens,
             lambda: {"clientes_novos_na_dimensao": um("SELECT COUNT(*) FROM dw.dim_customer") - clientes_antes,
                      "itens_do_pedido_com_o_novo_cliente": um("""SELECT COUNT(*) FROM dw.fact_sales f JOIN dw.dim_customer c USING (customer_key)
                                                                  WHERE f.sales_order_id = %s AND c.customer_id = %s""", (pedido, cliente))},
             {"clientes_novos_na_dimensao": 1, "itens_do_pedido_com_o_novo_cliente": itens})

    produto, itens, subcategoria = sql("""SELECT sod.productid, COUNT(*), p.productsubcategoryid FROM sales.salesorderdetail sod
                                          JOIN production.product p ON p.productid = sod.productid
                                          GROUP BY 1, 3 HAVING COUNT(*) >= 2 ORDER BY 2, 1 OFFSET 5 LIMIT 1""")[0]
    chave = um("SELECT product_key FROM dw.dim_product WHERE product_id = %s", (produto,))
    sql("UPDATE production.product SET productsubcategoryid = NULL, modifieddate = %s WHERE productid = %s", (data(), produto))
    conferir("C05h", "Produto fica sem subcategoria (valores nulos)", itens,
             lambda: {"subcategoria_e_categoria_nulas": um("SELECT subcategory_name IS NULL AND category_name IS NULL FROM dw.dim_product WHERE product_id = %s", (produto,)),
                      "chave_substituta_preservada": um("SELECT product_key FROM dw.dim_product WHERE product_id = %s", (produto,)) == chave},
             {"subcategoria_e_categoria_nulas": True, "chave_substituta_preservada": True})
    sql("UPDATE production.product SET productsubcategoryid = %s, modifieddate = %s WHERE productid = %s", (subcategoria, data(), produto))
    conferir("C05i", "Produto volta a ter subcategoria (nulo para valor)", itens,
             lambda: {"subcategoria_e_categoria_preenchidas": um("SELECT subcategory_name IS NOT NULL AND category_name IS NOT NULL FROM dw.dim_product WHERE product_id = %s", (produto,))},
             {"subcategoria_e_categoria_preenchidas": True})

    r = executar(tasks)
    registrar("C05j", "Execução seguinte, sem novas mudanças", {"extraidos": 0, "falha": None, "auditoria": SEM_DIVERGENCIA},
              {"extraidos": r["extraidos"], "falha": r["falha"], "auditoria": auditoria()})


def c06_data_igual_a_marca(tasks, rotulo, esperado):
    restaurar()
    marca_inicial = marca()
    item = item_de("Loja", 30)
    alterar_quantidade(item, marca_inicial)
    pedido = um("SELECT salesorderid FROM sales.salesorderdetail WHERE salesorderdetailid = %s", (item,))
    copiar_item(pedido, 3000000, datetime(2025, 6, 29))
    r = executar(tasks)
    observado = {"extraidos": r["extraidos"], "falha": r["falha"], "auditoria": auditoria(),
                 "marca_inalterada": marca() == marca_inicial}
    registrar("C06" + ("a" if rotulo == "código anterior" else "b"), f"Item alterado com data igual à marca e item novo com data anterior ({rotulo})",
              esperado, observado,
              "A data composta dos dois itens continua igual à marca, porque a data do cliente é a maior.")


def c07_commit_tardio(tasks, rotulo, esperado):
    restaurar()
    x, y = item_de("Loja", 40), item_de("Pessoa", 40)
    data_a, data_b = T1, T1 + timedelta(seconds=5)
    sessao_a = conectar(autocommit=False)
    with sessao_a.cursor() as cursor:
        cursor.execute("UPDATE sales.salesorderdetail SET orderqty = orderqty + 1, modifieddate = %s WHERE salesorderdetailid = %s", (data_a, x))
    alterar_quantidade(y, data_b)
    primeira = executar(tasks)
    marca_apos_primeira = marca()
    sessao_a.commit()
    sessao_a.close()
    segunda = executar(tasks)
    observado = {"primeira_extraidos": primeira["extraidos"], "marca_apos_primeira": texto(marca_apos_primeira),
                 "segunda_extraidos": segunda["extraidos"], "falha": segunda["falha"],
                 "auditoria": auditoria(), "marca_final": texto(marca())}
    registrar("C07" + ("a" if rotulo == "código anterior" else "b"), f"Transação A confirmada depois de B já ter sido carregada ({rotulo})", esperado, observado,
              "Duas sessões reais: A altera às 20:00:00 e fica aberta; B altera às 20:00:05 e confirma; a carga roda; A confirma.")


def c08_fora_da_janela_e_recuperacao(tasks):
    restaurar()
    alterar_quantidade(item_de("Pessoa", 50), T1)
    executar(tasks)
    alterar_quantidade(item_de("Loja", 50), T1 - timedelta(days=2))
    r = executar(tasks)
    registrar("C08a", "Alteração com data dois dias anterior à marca (fora da janela)",
              {"extraidos": 0, "falha": None, "medidas_diferentes": 1, "marca": texto(T1)},
              {"extraidos": r["extraidos"], "falha": r["falha"], "medidas_diferentes": auditoria()["medidas_diferentes"], "marca": texto(marca())},
              "Limite declarado: a carga não captura; a consulta de reconciliação acusa a divergência.")
    sql("UPDATE dw.etl_control SET last_successful_modified_at = NULL")
    r = executar(tasks)
    registrar("C08b", "Recuperação: marca zerada, a carga compara toda a origem com o DW",
              {"extraidos": 1, "fato_gravadas": 1, "falha": None, "fato": 121317, "duplicatas": 0,
               "auditoria": SEM_DIVERGENCIA, "marca": texto(T1)},
              {"extraidos": r["extraidos"], "fato_gravadas": r["fato_gravadas"], "falha": r["falha"], "fato": linhas_fato(),
               "duplicatas": duplicatas(), "auditoria": auditoria(), "marca": texto(marca())},
              "Só o item divergente é regravado; a marca volta à maior data carregada.")
    r = executar(tasks)
    registrar("C08c", "Execução seguinte, sem novas mudanças", {"extraidos": 0}, {"extraidos": r["extraidos"]})


def c09_interrupcao_antes_da_marca(tasks):
    restaurar()
    marca_inicial = marca()
    item = item_de("Loja", 60)
    alterar_quantidade(item, T1)
    parcial = executar(tasks, parar_apos="load_fact_sales")
    registrar("C09a", "Execução interrompida depois da carga da fato",
              {"extraidos": 1, "fato_gravadas": 1, "marca_inalterada": True},
              {"extraidos": parcial["extraidos"], "fato_gravadas": parcial["fato_gravadas"], "marca_inalterada": marca() == marca_inicial},
              "As tasks gravam em transações separadas: a fato já tem o valor novo e a marca ainda é a anterior.")
    r = executar(tasks)
    registrar("C09b", "Reexecução completa da DAG depois da interrupção",
              {"extraidos": 0, "falha": None, "fato": 121317, "duplicatas": 0, "auditoria": SEM_DIVERGENCIA, "marca": texto(T1)},
              {"extraidos": r["extraidos"], "falha": r["falha"], "fato": linhas_fato(), "duplicatas": duplicatas(),
               "auditoria": auditoria(), "marca": texto(marca())},
              "Nada é regravado porque o DW já está igual à origem; a marca avança para a maior data validada.")


def c10_integridade_financeira(tasks):
    restaurar()
    marca_inicial = marca()
    item = item_de("Pessoa", 70)
    alterar_quantidade(item, T1)

    def adulterar():
        sql("UPDATE dw.fact_sales SET discount_amount = discount_amount + 1 WHERE sales_order_detail_id = %s", (item,))

    r = executar(tasks, antes_de={"validate_load": adulterar})
    registrar("C10a", "Desconto da fato adulterado antes da validação",
              {"falhou_na_validacao": True, "marca_inalterada": True, "calculo_incoerente": 1},
              {"falhou_na_validacao": bool(r["falha"]) and r["falha"].startswith("validate_load"),
               "marca_inalterada": marca() == marca_inicial, "calculo_incoerente": calculo_incoerente()},
              r["falha"] or "")
    r = executar(tasks)
    registrar("C10b", "Reexecução completa depois da falha de validação",
              {"extraidos": 1, "falha": None, "calculo_incoerente": 0, "fato": 121317, "duplicatas": 0, "marca": texto(T1)},
              {"extraidos": r["extraidos"], "falha": r["falha"], "calculo_incoerente": calculo_incoerente(),
               "fato": linhas_fato(), "duplicatas": duplicatas(), "marca": texto(marca())},
              "A linha incoerente não conta como já carregada: é extraída de novo e regravada com os valores calculados.")
    antigo = item_de("Loja", 70)
    sql("UPDATE dw.fact_sales SET net_amount = net_amount + 1 WHERE sales_order_detail_id = %s", (antigo,))
    r = executar(tasks)
    registrar("C10c", "Linha antiga da fato adulterada, fora da janela",
              {"falhou_na_validacao": True, "marca": texto(T1)},
              {"falhou_na_validacao": bool(r["falha"]) and r["falha"].startswith("validate_load"), "marca": texto(marca())},
              r["falha"] or "")
    sql("UPDATE dw.etl_control SET last_successful_modified_at = NULL")
    r = executar(tasks)
    registrar("C10d", "Recuperação da linha antiga com a marca zerada",
              {"extraidos": 1, "falha": None, "calculo_incoerente": 0, "marca": texto(T1)},
              {"extraidos": r["extraidos"], "falha": r["falha"], "calculo_incoerente": calculo_incoerente(), "marca": texto(marca())})


def c11_marca_nao_regride(tasks):
    restaurar()
    item = item_de("Loja", 80)
    alterar_quantidade(item, T1)
    executar(tasks)
    sql("UPDATE sales.salesorderdetail SET modifieddate = %s WHERE salesorderdetailid = %s", (T1 - timedelta(hours=1), item))
    r = executar(tasks)
    registrar("C11", "Maior data da fato diminui; a marca não regride",
              {"extraidos": 1, "falha": None, "maior_data_na_fato": texto(T1 - timedelta(hours=1)), "marca": texto(T1)},
              {"extraidos": r["extraidos"], "falha": r["falha"],
               "maior_data_na_fato": texto(um("SELECT MAX(source_modified_at) FROM dw.fact_sales")), "marca": texto(marca())})


def c12_fronteira_da_janela(tasks):
    restaurar()
    alterar_quantidade(item_de("Pessoa", 90), T1)
    executar(tasks)
    limite = T1 - timedelta(days=1)
    no_limite, apos_o_limite = item_de("Loja", 90), item_de("Loja", 91)
    alterar_quantidade(no_limite, limite)
    alterar_quantidade(apos_o_limite, limite + timedelta(microseconds=1))
    r = executar(tasks)
    registrar("C12", "Fronteira da janela: data exatamente um dia antes da marca e um microssegundo depois",
              {"extraidos": 1, "falha": None, "item_apos_o_limite_carregado": True, "item_no_limite_carregado": False},
              {"extraidos": r["extraidos"], "falha": r["falha"],
               "item_apos_o_limite_carregado": um("SELECT f.order_qty = o.orderqty FROM dw.fact_sales f JOIN sales.salesorderdetail o ON o.salesorderdetailid = f.sales_order_detail_id WHERE o.salesorderdetailid = %s", (apos_o_limite,)),
               "item_no_limite_carregado": um("SELECT f.order_qty = o.orderqty FROM dw.fact_sales f JOIN sales.salesorderdetail o ON o.salesorderdetailid = f.sales_order_detail_id WHERE o.salesorderdetailid = %s", (no_limite,))},
              "A comparação com o limite é estrita (maior que).")


def c13_exclusao_fisica(tasks):
    restaurar()
    item = item_de("Pessoa", 100)
    sql("DELETE FROM sales.salesorderdetail WHERE salesorderdetailid = %s", (item,))
    r = executar(tasks)
    registrar("C13", "Item excluído fisicamente da origem (fora do contrato)",
              {"extraidos": 0, "falha": None, "fato": 121317, "fato_sem_origem": 1},
              {"extraidos": r["extraidos"], "falha": r["falha"], "fato": linhas_fato(), "fato_sem_origem": auditoria()["fato_sem_origem"]},
              "A carga não remove a linha da fato; a consulta de reconciliação mostra a sobra.")


def c14_datas_sem_fuso():
    restaurar()
    tipos = dict(sql("""SELECT table_schema || '.' || table_name || '.' || column_name, data_type FROM information_schema.columns
                        WHERE (table_schema, table_name, column_name) IN (('dw', 'etl_control', 'last_successful_modified_at'),
                              ('dw', 'fact_sales', 'source_modified_at'), ('stg', 'sales_incremental', 'source_modified_at'),
                              ('sales', 'salesorderdetail', 'modifieddate'))"""))
    conexao = conectar()
    with conexao.cursor() as cursor:
        leituras = []
        for fuso in ("UTC", "America/Sao_Paulo", "Asia/Tokyo"):
            cursor.execute("SET timezone = %s", (fuso,))
            cursor.execute("SELECT last_successful_modified_at::text FROM dw.etl_control")
            leituras.append(cursor.fetchone()[0])
    conexao.close()
    registrar("C14", "Datas de controle sem fuso horário",
              {"tipos_sem_fuso": True, "marca_igual_em_tres_fusos": True},
              {"tipos_sem_fuso": set(tipos.values()) == {"timestamp without time zone"} and len(tipos) == 4,
               "marca_igual_em_tres_fusos": len(set(leituras)) == 1},
              f"Marca lida: {leituras[0]}. Origem, staging, fato e controle usam timestamp without time zone.")


def main():
    dag_nova, dag_anterior, saida = sys.argv[1], sys.argv[2], sys.argv[3]
    exigir_banco_descartavel()
    novas, anteriores = carregar_tasks(dag_nova), carregar_tasks(dag_anterior)

    c01_carga_inicial_e_kpis()
    c02_sem_alteracao(novas)
    c03_itens_novos(novas)
    c04_medidas(novas)
    c05_dimensoes(novas)
    c06_data_igual_a_marca(anteriores, "código anterior",
                           {"extraidos": 0, "falha": None, "marca_inalterada": True,
                            "auditoria": {"ausentes_na_fato": 1, "fato_sem_origem": 0, "medidas_diferentes": 1}})
    c06_data_igual_a_marca(novas, "código novo",
                           {"extraidos": 2, "falha": None, "marca_inalterada": True, "auditoria": SEM_DIVERGENCIA})
    c07_commit_tardio(anteriores, "código anterior",
                      {"primeira_extraidos": 1, "marca_apos_primeira": texto(T1 + timedelta(seconds=5)), "segunda_extraidos": 0,
                       "falha": None, "auditoria": {"ausentes_na_fato": 0, "fato_sem_origem": 0, "medidas_diferentes": 1},
                       "marca_final": texto(T1 + timedelta(seconds=5))})
    c07_commit_tardio(novas, "código novo",
                      {"primeira_extraidos": 1, "marca_apos_primeira": texto(T1 + timedelta(seconds=5)), "segunda_extraidos": 1,
                       "falha": None, "auditoria": SEM_DIVERGENCIA, "marca_final": texto(T1 + timedelta(seconds=5))})
    c08_fora_da_janela_e_recuperacao(novas)
    c09_interrupcao_antes_da_marca(novas)
    c10_integridade_financeira(novas)
    c11_marca_nao_regride(novas)
    c12_fronteira_da_janela(novas)
    c13_exclusao_fisica(novas)
    c14_datas_sem_fuso()
    restaurar()

    aprovados = sum(1 for r in RESULTADOS if r["passou"])
    resumo = {"executado_em": datetime.now().isoformat(timespec="seconds"), "total": len(RESULTADOS),
              "aprovados": aprovados, "reprovados": len(RESULTADOS) - aprovados, "resultados": RESULTADOS}
    Path(saida).write_text(json.dumps(resumo, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(f"\n{aprovados} de {len(RESULTADOS)} verificações aprovadas. Resultado em {saida}")
    sys.exit(0 if aprovados == len(RESULTADOS) else 1)


if __name__ == "__main__":
    main()
