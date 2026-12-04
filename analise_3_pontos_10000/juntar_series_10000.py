"""
Junta os CSVs dos 10.000 pontos em um único arquivo:
- coleções antigas e atuais;
- covariáveis estáticas (5 grupos temáticos);
- covariáveis dinâmicas (3 blocos de anos), se existirem.

Uso:
  python juntar_series_10000.py [OUT]
"""
import glob
import re
import sys
import pandas as pd

OUT = sys.argv[1] if len(sys.argv) > 1 else "data/pontos_aleatorios_10000_series.csv"

DIR = "dados_brutos/"
PARTS = [
    DIR + "pontos_aleatorios_10000_col1.csv",
    DIR + "pontos_aleatorios_10000_col2.csv",
    DIR + "pontos_aleatorios_10000_col21.csv",
    DIR + "pontos_aleatorios_10000_col3.csv",
    DIR + "pontos_aleatorios_10000_c4b.csv",
]
PARTS += sorted(glob.glob(DIR + "pontos_aleatorios_10000_estaticas_*.csv"))
PARTS += sorted(glob.glob(DIR + "pontos_aleatorios_10000_dinamicas_*.csv"))
PARTS += sorted(glob.glob(DIR + "pontos_aleatorios_10000_lulc_*.csv"))

base = None
for p in PARTS:
    try:
        d = pd.read_csv(p, encoding="utf-8-sig")
    except FileNotFoundError:
        print("faltando:", p)
        continue
    if base is None:
        base = d
    else:
        d = d.drop(columns=[c for c in ["lon", "lat"] if c in d.columns])
        base = base.merge(d, on="pid", how="outer")
    print("ok:", p, d.shape)

if base is None:
    raise SystemExit("nenhum CSV encontrado")

# normaliza col1_/col2_/col21_ para Col1_/Col2_/Col21_
ren = {}
for c in base.columns:
    m = re.match(r"^col(1|2|21)_(\d{4})$", c)
    if m:
        ren[c] = "Col" + m.group(1) + "_" + m.group(2)
base = base.rename(columns=ren)

base.to_csv(OUT, index=False, encoding="utf-8-sig")
print("gerado:", OUT, "| linhas:", len(base), "| colunas:", len(base.columns))
