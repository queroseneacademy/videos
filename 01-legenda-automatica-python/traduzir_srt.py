#!/usr/bin/env python3
"""
traduzir_srt.py

Traduz um arquivo de legenda .srt (gerado pelo Whisper, por exemplo) para
português, mantendo os números dos blocos e os timestamps intactos.

Tradução 100% OFFLINE via argostranslate — sem limite de requisição, sem
depender de internet depois de baixar o pacote de idioma uma vez.

Uso:
    python traduzir_srt.py entrada.srt saida.srt
    python traduzir_srt.py entrada.srt saida.srt --origem en --destino pt

Instalação da dependência:
    pip install argostranslate
"""

import argparse
import re
import sys

try:
    import argostranslate.package
    import argostranslate.translate
except ImportError:
    sys.exit(
        "Faltou instalar a dependência. Rode:\n"
        "    pip install argostranslate"
    )

# Um bloco de SRT tem esse formato:
# 1
# 00:00:01,000 --> 00:00:04,000
# Texto da legenda
# (linha em branco)
BLOCO_SRT = re.compile(
    r"(\d+)\s*\n"                       # número do bloco
    r"(\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3})\s*\n"  # timestamp
    r"(.*?)(?=\n\s*\n|\Z)",             # texto (até linha em branco ou fim)
    re.DOTALL,
)


def ler_srt(caminho):
    with open(caminho, "r", encoding="utf-8") as f:
        conteudo = f.read()
    return conteudo


def garantir_pacote_instalado(origem, destino):
    """Baixa e instala o pacote de tradução origem->destino se ainda não estiver instalado."""
    instalados = argostranslate.translate.get_installed_languages()
    de_instalado = next((l for l in instalados if l.code == origem), None)
    para_instalado = next((l for l in instalados if l.code == destino), None)

    if de_instalado and para_instalado:
        traducao = de_instalado.get_translation(para_instalado)
        if traducao:
            return traducao

    print(f"Pacote de tradução {origem}->{destino} não encontrado localmente. Baixando (precisa de internet uma única vez)...")
    argostranslate.package.update_package_index()
    pacotes_disponiveis = argostranslate.package.get_available_packages()
    pacote = next(
        (p for p in pacotes_disponiveis if p.from_code == origem and p.to_code == destino),
        None,
    )
    if not pacote:
        sys.exit(f"Não achei um pacote de tradução de '{origem}' para '{destino}' no índice do argostranslate.")

    caminho_baixado = pacote.download()
    argostranslate.package.install_from_path(caminho_baixado)
    print("Pacote instalado.")

    instalados = argostranslate.translate.get_installed_languages()
    de_instalado = next(l for l in instalados if l.code == origem)
    para_instalado = next(l for l in instalados if l.code == destino)
    return de_instalado.get_translation(para_instalado)


def traduzir_blocos(conteudo, origem, destino):
    traducao = garantir_pacote_instalado(origem, destino)
    blocos = BLOCO_SRT.findall(conteudo)

    if not blocos:
        sys.exit("Não encontrei nenhum bloco de legenda válido no arquivo de entrada.")

    saida = []
    total = len(blocos)
    for i, (numero, timestamp, texto) in enumerate(blocos, start=1):
        texto_limpo = texto.strip().replace("\n", " ")
        try:
            texto_traduzido = traducao.translate(texto_limpo) if texto_limpo else ""
        except Exception as e:
            print(f"[aviso] falha ao traduzir bloco {numero}: {e}. Mantendo original.")
            texto_traduzido = texto_limpo

        saida.append(f"{numero}\n{timestamp}\n{texto_traduzido}\n")
        print(f"Traduzido {i}/{total}", end="\r")

    print()  # nova linha depois da barra de progresso
    return "\n".join(saida) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Traduz um arquivo .srt mantendo os timestamps (offline, via argostranslate).")
    parser.add_argument("entrada", help="Caminho do .srt original")
    parser.add_argument("saida", help="Caminho do .srt traduzido a ser gerado")
    parser.add_argument("--origem", default="en", help="Idioma de origem (padrão: en)")
    parser.add_argument("--destino", default="pt", help="Idioma de destino (padrão: pt)")
    args = parser.parse_args()

    conteudo = ler_srt(args.entrada)
    resultado = traduzir_blocos(conteudo, args.origem, args.destino)

    with open(args.saida, "w", encoding="utf-8") as f:
        f.write(resultado)

    print(f"Legenda traduzida salva em: {args.saida}")


if __name__ == "__main__":
    main()
