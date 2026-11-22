from __future__ import annotations

import hashlib
import re
import urllib.request
import zipfile
from pathlib import Path

URL_CSV_ZIP = (
    "https://github.com/Microsoft/sql-server-samples/releases/download/"
    "adventureworks/AdventureWorks-oltp-install-script.zip"
)
URL_INSTALL_SQL = (
    "https://raw.githubusercontent.com/lorint/AdventureWorks-for-Postgres/"
    "b474991f0df1c4bf55ca4735eb0254ca0709eed2/install.sql"
)
SHA256_CSV_ZIP = "58962e94ea386ef7cd3d8a08211bfd42a79d9b81bdd68fd4b6b0051de6c5bd42"
SHA256_INSTALL_SQL = "27f71c99365aa5f44dba5d3b7ca092a654fcf50e6931c4dbe96ba2a13f8b7e0e"
DESTINO = Path(__file__).resolve().parent.parent / "data" / "adventureworks"


def baixar(url: str, destino: Path, sha256_esperado: str) -> None:
    if destino.exists():
        if hashlib.sha256(destino.read_bytes()).hexdigest() != sha256_esperado:
            raise ValueError(f"SHA-256 divergente em {destino.name}; preserve o arquivo e confira sua origem.")
        print(f"ja existe e SHA-256 confere: {destino.name}")
        return
    print(f"baixando {url}")
    requisicao = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(requisicao, timeout=300) as resposta:
        dados = resposta.read()
    if hashlib.sha256(dados).hexdigest() != sha256_esperado:
        raise ValueError(f"SHA-256 divergente no download de {destino.name}.")
    destino.write_bytes(dados)


def ajustar_csv(caminho: Path) -> bool:

    try:
        texto = caminho.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return False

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
    baixar(URL_CSV_ZIP, zip_csv, SHA256_CSV_ZIP)
    baixar(URL_INSTALL_SQL, DESTINO / "install.sql", SHA256_INSTALL_SQL)

    with zipfile.ZipFile(zip_csv) as pacote:
        nomes = [n for n in pacote.namelist() if n.lower().endswith(".csv")]
        if len(nomes) != 69 or any(Path(n).name != n for n in nomes):
            raise ValueError("O pacote deve conter os 69 CSVs esperados na raiz.")
        pacote.extractall(DESTINO, members=nomes)
    print(f"{len(nomes)} arquivos CSV extraidos em {DESTINO}")

    ajustados = [c.name for c in sorted(DESTINO.glob("*.csv")) if ajustar_csv(c)]
    print(f"{len(ajustados)} arquivos CSV ajustados para o PostgreSQL: {', '.join(ajustados)}")

    print("Proximo passo: carga inicial conforme README, somente em banco novo e vazio.")


if __name__ == "__main__":
    main()
