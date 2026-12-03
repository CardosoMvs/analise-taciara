"""
Prepara a tabela de pontos 0-30 cm a partir de 'dados laudos century gab (2).xlsx'.

Regras:
- Estoque 0-30 = 0-10 + 10-20 + 20-30 (quando existem essas camadas)
- Estoque 0-30 = 0-20 + 0.5 * (20-40) (para os pontos com camadas 0-20/20-40/40-60)
- Coordenadas: o xlsx perdeu a virgula decimal (ex.: -53,706588 -> -53706588).
  Longitude do Brasil tem 2 digitos inteiros; latitude tem 1 ou 2, decidido por fazenda
  pelo numero de digitos modal dos Y (>=8 -> 2 digitos; 7 -> 1 digito).

Saidas:
- pontos_0_30.csv
- pontos_0_30_array.js  (array compacto para embutir no script do GEE)
"""
import collections
import csv
import json
import unicodedata
import openpyxl

SRC = "dados laudos century gab (2).xlsx"

wb = openpyxl.load_workbook(SRC, data_only=True)
ws = wb["dados"]
rows = [r for r in ws.iter_rows(min_row=3, values_only=True) if any(v is not None for v in r)]

# colunas (0-based): 2=codigo_fazenda, 3=fazenda, 4=X, 5=Y, 6=CAMADA,
# 7=amostra, 8=ponto, 18=Estoque Libbs, 19=Estoque NC, 20=Estoque WB
samples = collections.defaultdict(dict)
coords = {}
for r in rows:
    if r[6] is None:
        continue
    if r[4] is None or r[5] is None:
        continue
    key = (str(r[2]), str(r[3]), int(r[8]), str(r[7]))
    samples[key][str(r[6])] = r
    coords[key] = (r[4], r[5])

def ndigits(v):
    return len(str(abs(int(round(v)))))

def correct_lon(v):
    # Brasil: longitude com 2 digitos inteiros
    return v / (10 ** (ndigits(v) - 2))

def correct_lat(v, two_int_digits):
    d = ndigits(v)
    return v / (10 ** (d - 2 if two_int_digits else d - 1))

# decide 1 vs 2 digitos inteiros da latitude por fazenda
farm_y_digits = collections.defaultdict(list)
for key, (x, y) in coords.items():
    farm_y_digits[(key[0], key[1])].append(ndigits(y))

farm_two = {}
for farm, ds in farm_y_digits.items():
    mode = collections.Counter(ds).most_common(1)[0][0]
    farm_two[farm] = mode >= 8

def sanitize(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in s).strip("_")

records = []
skipped = []
for key, layers in sorted(samples.items()):
    cod, farm, ponto, amostra = key
    if "0-10" in layers and "10-20" in layers and "20-30" in layers:
        use = ["0-10", "10-20", "20-30"]
        regra = "soma_0_10_10_20_20_30"
        def stock(col):
            vals = [layers[c][col] for c in use]
            if any(v is None for v in vals):
                return None
            return sum(float(v) for v in vals)
    elif "0-20" in layers and "20-40" in layers:
        regra = "0_20_mais_metade_20_40"
        def stock(col):
            a, b = layers["0-20"][col], layers["20-40"][col]
            if a is None or b is None:
                return None
            return float(a) + 0.5 * float(b)
    else:
        skipped.append((key, sorted(layers)))
        continue

    libbs, nc, wb = stock(18), stock(19), stock(20)
    flag_estoque = "completo" if all(v is not None for v in (libbs, nc, wb)) else "metodo_incompleto"

    x, y = coords[key]
    lon = correct_lon(x)
    lat = correct_lat(y, farm_two[(cod, farm)])

    pid = f"{cod}_{ponto}_{sanitize(amostra)}"
    records.append({
        "pid": pid,
        "codigo_fazenda": cod,
        "fazenda": farm,
        "ponto": ponto,
        "amostra": amostra,
        "longitude": round(lon, 6),
        "latitude": round(lat, 6),
        "libbs_0_30": None if libbs is None else round(libbs, 6),
        "nc_0_30": None if nc is None else round(nc, 6),
        "wb_0_30": None if wb is None else round(wb, 6),
        "regra_0_30": regra,
        "flag_estoque": flag_estoque,
        "flag_coord": "ok",
    })

# flag de pontos muito distantes do centroide da fazenda (>1 grau)
by_farm = collections.defaultdict(list)
for rec in records:
    by_farm[rec["codigo_fazenda"]].append(rec)
for cod, recs in by_farm.items():
    lons = sorted(r["longitude"] for r in recs)
    lats = sorted(r["latitude"] for r in recs)
    mlon = lons[len(lons) // 2]
    mlat = lats[len(lats) // 2]
    for r in recs:
        if abs(r["longitude"] - mlon) > 1 or abs(r["latitude"] - mlat) > 1:
            r["flag_coord"] = "distante_do_cluster"

# CSV
fields = ["pid", "codigo_fazenda", "fazenda", "ponto", "amostra",
          "longitude", "latitude", "libbs_0_30", "nc_0_30", "wb_0_30",
          "regra_0_30", "flag_estoque", "flag_coord"]
with open("pontos_0_30.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(records)

# array para o GEE: [lon, lat, pid, libbs, nc, wb]
# metodo ausente vira -9999 para o GEE (o CSV mantém vazio)
def arrval(v):
    return -9999 if v is None else v

arr = [[r["longitude"], r["latitude"], r["pid"],
        arrval(r["libbs_0_30"]), arrval(r["nc_0_30"]), arrval(r["wb_0_30"])]
       for r in records]
with open("pontos_0_30_array.js", "w", encoding="utf-8") as f:
    f.write("var PONTOS = [\n")
    for i, row in enumerate(arr):
        f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
        f.write(",\n" if i < len(arr) - 1 else "\n")
    f.write("];\n")

print("amostras geradas:", len(records))
print("ignoradas:", len(skipped), skipped[:10])
print("flags:", collections.Counter(r["flag_coord"] for r in records))
print("regras:", collections.Counter(r["regra_0_30"] for r in records))
for r in records[:3]:
    print(r)
for r in records:
    if r["flag_coord"] != "ok":
        print("FLAG:", r)
