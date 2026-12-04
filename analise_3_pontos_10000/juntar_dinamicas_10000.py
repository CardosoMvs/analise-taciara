"""
Junta os 3 CSVs de covariáveis dinâmicas (blocos de anos) ao CSV
principal dos 10.000 pontos.

Uso:
  python juntar_dinamicas_10000.py [SERIES_CSV] [OUT_CSV]
"""
import glob
import sys
import pandas as pd

SERIES = sys.argv[1] if len(sys.argv) > 1 else "data/pontos_aleatorios_10000_series.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data/pontos_aleatorios_10000_full.csv"

base = pd.read_csv(SERIES, encoding="utf-8-sig")
partes = sorted(glob.glob("pontos_aleatorios_10000_dinamicas_*.csv"))
print("blocos encontrados:", partes)
for p in partes:
    d = pd.read_csv(p, encoding="utf-8-sig")
    d = d.drop(columns=[c for c in ["lon", "lat"] if c in d.columns])
    base = base.merge(d, on="pid", how="left")
base.to_csv(OUT, index=False, encoding="utf-8-sig")
print("gerado:", OUT, "| colunas:", len(base.columns))
