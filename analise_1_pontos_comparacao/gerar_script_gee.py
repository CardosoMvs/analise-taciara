"""Gera o script do GEE a partir de script.js.txt + pontos embutidos.

Mantém intacto o pipeline original (filtros, covariáveis, RF C4a/C4b,
predições 1985-2025) e substitui apenas o painel de gráficos pela
extração/comparação nos pontos 0-30.
"""
import io

SRC = "../comum/script.js.txt"
ARRAY = "pontos_0_30_array.js"
TRECHO = "trecho_amostragem.js"
OUT = "script_pontos_0_30.js"

with io.open(SRC, "r", encoding="utf-8") as f:
    linhas = f.readlines()

# corta antes do painel de gráficos / Map.onClick
corte = None
for i, linha in enumerate(linhas):
    if "PAINEL COM GRÁFICO" in linha or "PAINEL COM GRAFICO" in linha:
        corte = i
        break
if corte is None:
    for i, linha in enumerate(linhas):
        if linha.startswith("var chartPanel"):
            corte = i
            break
if corte is None:
    raise SystemExit("marcador do painel de gráficos não encontrado")

base = "".join(linhas[:corte]).rstrip() + "\n"

with io.open(ARRAY, "r", encoding="utf-8") as f:
    array = f.read().rstrip() + "\n"
with io.open(TRECHO, "r", encoding="utf-8") as f:
    trecho = f.read().rstrip() + "\n"

with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(base)
    f.write("\n// ===========================================================================\n")
    f.write("// PONTOS DE CAMPO 0-30 cm (embutidos)\n")
    f.write("// [longitude, latitude, pid, Estoque Libbs, Estoque NC, Estoque WB]\n")
    f.write("// ===========================================================================\n")
    f.write(array)
    f.write(trecho)

print("gerado:", OUT)
