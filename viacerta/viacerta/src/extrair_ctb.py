
import json
import re
from pathlib import Path
from datetime import datetime
from bs4 import BeautifulSoup

URL = "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm"

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "ctb_oficial.html"
OUTPUT = BASE_DIR / "data" / "ctb_completo.json"


def corrigir_texto(texto):
    tabela = str.maketrans({
        "ă": "ã",
        "Ă": "Ã",
        "ŏ": "õ",
        "Ŏ": "Õ",
        "ő": "õ",
        "Ő": "Õ",
        "ę": "ê",
        "Ę": "Ê",
        "ş": "º",
        "Ş": "ª",
        "ŕ": "à",
        "Ŕ": "À"
    })

    texto = texto.translate(tabela)
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto


def extrair_ctb():

    print("Lendo legislacao oficial salva no computador...")

    if not INPUT.exists():
        raise FileNotFoundError(
            f"Arquivo HTML nao encontrado: {INPUT}"
        )

    html = INPUT.read_bytes()

    soup = BeautifulSoup(html, "html.parser")

    for tag in soup.find_all(
        ["script", "style", "strike", "s", "del"]
    ):
        tag.decompose()

    for tag in soup.find_all(style=True):
        if "line-through" in tag["style"].lower():
            tag.decompose()

    artigos = []
    artigo_atual = None
    tema_atual = "Legislação de trânsito"

    padrao = re.compile(
        r"^Art\.?\s*(\d+)\s*[º°o]?\s*(-\s*[A-Z]+)?\s*\.?\s*",
        re.IGNORECASE
    )

    for paragrafo in soup.find_all("p"):

        texto = corrigir_texto(
            paragrafo.get_text(" ", strip=True)
        )

        if not texto:
            continue

        if re.match(r"^ANEXO\s+I\b", texto, re.I):
            break

        if texto.upper().startswith("CAPÍTULO "):
            tema_atual = texto
            artigo_atual = None
            continue

        if texto.lower().startswith(
            ("seção ", "subseção ")
        ):
            artigo_atual = None
            continue

        resultado = padrao.match(texto)

        if resultado:

            numero = resultado.group(1)
            complemento = resultado.group(2) or ""
            complemento = complemento.replace(" ", "")

            artigo_atual = {
                "documento": (
                    "Código de Trânsito Brasileiro "
                    "(Lei 9.503/1997)"
                ),
                "artigo": f"Art. {numero}{complemento}",
                "tema": tema_atual,
                "texto": texto,
                "fonte": URL,
                "data_extracao": datetime.now().strftime(
                    "%Y-%m-%d"
                )
            }

            artigos.append(artigo_atual)

        elif artigo_atual is not None:

            artigo_atual["texto"] += "\n" + texto

    if len(artigos) < 250:
        raise RuntimeError(
            f"Extracao incompleta: {len(artigos)} artigos."
        )

    identificadores = [
        artigo["artigo"] for artigo in artigos
    ]

    if len(identificadores) != len(set(identificadores)):
        raise RuntimeError(
            "Foram encontrados artigos duplicados."
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT, "w", encoding="utf-8") as arquivo:
        json.dump(
            artigos,
            arquivo,
            ensure_ascii=False,
            indent=2
        )

    print("\nExtracao concluida!")
    print(f"Total de artigos extraidos: {len(artigos)}")
    print("Verificacao de duplicidades concluida.")
    print(f"Arquivo gerado: {OUTPUT}")


if __name__ == "__main__":
    extrair_ctb()
