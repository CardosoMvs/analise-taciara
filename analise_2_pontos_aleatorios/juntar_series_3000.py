"""
Junta as séries dos dois conjuntos de 1.500 pontos:
  pontos_aleatorios_1500_series.csv    (A, já analisado)
  pontos_aleatorios_1500_b_series.csv  (B, novo)
Saída:
  pontos_aleatorios_3000_series.csv
"""
import os
import pandas as pd

A = "pontos_aleatorios_1500_series.csv"
B = "pontos_aleatorios_1500_b_series.csv"
OUT = "pontos_aleatorios_3000_series.csv"

if not os.path.exists(A):
    raise SystemExit("Arquivo não encontrado: " + A)
if not os.path.exists(B):
    raise SystemExit(
        "Arquivo não encontrado: " + B + "\n"
        "Rode o script_aleatorios_1500_b.js no Code Editor e exporte o CSV."
    )

a = pd.read_csv(A, encoding="utf-8-sig")
b = pd.read_csv(B, encoding="utf-8-sig")
a["origem"] = "A"
b["origem"] = "B"

# alinha colunas
cols = list(a.columns) + [c for c in b.columns if c not in a.columns]
for df in (a, b):
    for c in cols:
        if c not in df.columns:
            df[c] = pd.NA

out = pd.concat([a[cols], b[cols]], ignore_index=True)
out.to_csv(OUT, index=False, encoding="utf-8-sig")

print("A:", len(a), "| B:", len(b), "| total:", len(out))
print("arquivo:", OUT)
