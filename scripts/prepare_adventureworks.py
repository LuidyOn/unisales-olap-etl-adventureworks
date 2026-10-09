"""
Prepara os arquivos do AdventureWorks para carga no PostgreSQL do Docker.

O que o script faz (executar no computador, fora dos containers):
1. baixa o pacote oficial da Microsoft com os CSVs do AdventureWorks OLTP;
2. baixa o install.sql do projeto AdventureWorks-for-Postgres (Lorin Thwaits);
3. extrai os CSVs em data/adventureworks/;
4. ajusta os CSVs para o formato aceito pelo PostgreSQL (equivalente em Python
   ao update_csvs.rb do projeto original, que exige Ruby).

Depois, com os containers no ar, carregue o banco com:
    docker compose exec postgres sh -c "cd /data/adventureworks && psql -U airflow -d Adventureworks -f install.sql"

Uso:  python scripts/prepare_adventureworks.py
"""

from __future__ import annotations

import re
import urllib.request
import zipfile
from pathlib import Path

URL_CSV_ZIP = (
    "https://github.com/Microsoft/sql-server-samples/releases/download/"
    "adventureworks/AdventureWorks-oltp-install-script.zip"
)
URL_INSTALL_SQL = (
    "https://raw.githubusercontent.com/lorint/AdventureWorks-for-Postgres/master/install.sql"
)
DESTINO = Path(__file__).resolve().parent.parent / "data" / "adventureworks"


def baixar(url: str, destino: Path) -> None:
    if destino.exists():
        print(f"ja existe, pulando download: {destino.name}")
        return
    print(f"baixando {url}")
    requisicao = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(requisicao, timeout=300) as resposta:
        destino.write_bytes(resposta.read())


def ajustar_csv(caminho: Path) -> bool:
    """Reproduz as regras do update_csvs.rb. Devolve True se o arquivo foi alterado."""
    try:
        texto = caminho.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return False  # o script original ignora arquivos que nao sao UTF-8

    partes = texto.split("\n")
    linhas = [p + "\n" for p in partes[:-1]] + ([partes[-1]] if partes[-1] else [])
    precisa = False
    pipes = False
    limpar = False
    primeira = True
    saida: list[str] = []
    registro = ""

    for linha in linhas:
        if primeira:
            if "+|" in linha:
                pipes = precisa = limpar = True
            if linha[:1] == "﻿":
                linha = linha[1:]
                precisa = True
            if "&|" in linha or "\tE6100000010C" in linha:
                precisa = limpar = True
        primeira = False
        if not precisa:
            break

        if pipes:
            # campos separados por "+|" e registros terminados por "&|" (arquivos com XML)
            linha = linha.replace("|474946383961", "|\\x474946383961").replace('"', '""')
            while (fim := linha.find("&|")) != -1:
                registro += linha[:fim].strip(" \t\n\r\x0b\x0c\x00")
                campos = []
                for indice, campo in enumerate(registro.split("+|")):
                    campo = "00" if (indice == 0 and campo == "\x00") else campo.replace("\x00", "")
                    if campo[:1] == "<" and campo[-1:] == ">":
                        campos.append('"' + campo + '"')
                    elif campo[1:2] == "<" and campo[-1:] == ">":
                        campos.append('"' + campo[1:] + '"')
                    elif "\t" in campo:
                        campos.append('"' + campo + '"')
                    else:
                        campos.append(campo)
                saida.append("\t".join(campos) + "\n")
                registro = ""
                linha = linha[fim + 2:]
            if linha.strip():
                registro += re.sub(r"\r?\n", r"\\n", linha)
        elif limpar:
            linha = linha.replace('"', '""')
            linha = re.sub(r"&\|\n", "\n", linha)
            linha = re.sub(r"&\|\r\n", "\n", linha)
            linha = linha.replace("\tE6100000010C", "\t\\xE6100000010C").replace("\r\n", "\n")
            saida.append(linha)
        else:
            saida.append(linha)

    if precisa:
        caminho.write_bytes("".join(saida).encode("utf-8"))
    return precisa


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    zip_csv = DESTINO / "AdventureWorks-oltp-install-script.zip"
    baixar(URL_CSV_ZIP, zip_csv)
    baixar(URL_INSTALL_SQL, DESTINO / "install.sql")

    with zipfile.ZipFile(zip_csv) as pacote:
        nomes = [n for n in pacote.namelist() if n.lower().endswith(".csv")]
        pacote.extractall(DESTINO, members=nomes)
    print(f"{len(nomes)} arquivos CSV extraidos em {DESTINO}")

    ajustados = [c.name for c in sorted(DESTINO.glob("*.csv")) if ajustar_csv(c)]
    print(f"{len(ajustados)} arquivos CSV ajustados para o PostgreSQL: {', '.join(ajustados)}")

    print(
        "\nProximo passo (com os containers no ar):\n"
        '  docker compose exec postgres sh -c "cd /data/adventureworks '
        '&& psql -U airflow -d Adventureworks -f install.sql"'
    )


if __name__ == "__main__":
    main()
