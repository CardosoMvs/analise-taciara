"""
Mapa da quantidade de pontos por UF e por bioma.

Fontes fornecidas pelo usuário:
  BR_Municipios_2025/BR_Municipios_2025.shp  -> UFs
  GEOFT_BIOMA/GEOFT_BIOMA/GEOFT_BIOMA.shp    -> biomas

Saídas:
  mapa_pontos_uf_bioma.png
  contagem_pontos_por_uf.csv
  contagem_pontos_por_bioma_geoft.csv
"""
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_hex
from shapely.geometry import Point
from pyproj import Transformer

INK = "#191919"; INK2 = "#666666"; WHITE = "#ffffff"; GRAY0 = "#ededed"
BLUE = "#257de0"; ORANGE = "#f47230"; AQUA = "#00b894"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
CMAP = LinearSegmentedColormap.from_list("blue_seq", SEQ)

plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 10,
    "text.color": INK, "axes.titlecolor": INK,
    "figure.facecolor": WHITE, "axes.facecolor": WHITE, "savefig.facecolor": WHITE,
})

# ---------------------------------------------------------------------------
# malhas e pontos
# ---------------------------------------------------------------------------
mun = gpd.read_file("../comum/BR_Municipios_2025/BR_Municipios_2025.shp")
ufs = mun.dissolve(by="SIGLA_UF", as_index=False)[["SIGLA_UF", "geometry"]]
ufs["geometry"] = ufs.geometry.make_valid()

BIO_SHP = ("../comum/2025_Biomas-e-Sistema-Costeiro-Marinho-do-Brasil-1-250000_shp/"
           "lml_bioma_e250k_v20250911_A.shp")
bio = gpd.read_file(BIO_SHP)
bio["geometry"] = bio.geometry.make_valid()
bio_br = gpd.clip(bio, ufs.geometry.union_all())
bio_br = bio_br[bio_br.geometry.type.isin(["Polygon", "MultiPolygon"])].copy()

pts = pd.read_csv("pontos_0_30.csv", encoding="utf-8-sig")
g = gpd.GeoDataFrame(
    pts,
    geometry=[Point(x, y) for x, y in zip(pts.longitude, pts.latitude)],
    crs="EPSG:4674",
)

# contagens por UF e por bioma
juf = gpd.sjoin(g, ufs[["SIGLA_UF", "geometry"]], how="left", predicate="intersects")
jb = gpd.sjoin(g, bio_br[["NM_BIOMA", "geometry"]], how="left", predicate="intersects")
cnt_uf = juf["SIGLA_UF"].value_counts()
cnt_bio = (jb["NM_BIOMA"].value_counts()
           .reindex(bio_br["NM_BIOMA"].unique(), fill_value=0)
           .astype(int)
           .sort_values(ascending=False))

pd.DataFrame({"uf": cnt_uf.index, "n": cnt_uf.values}).to_csv(
    "contagem_pontos_por_uf.csv", index=False, encoding="utf-8-sig")
pd.DataFrame({"bioma": cnt_bio.index, "n": cnt_bio.values}).to_csv(
    "contagem_pontos_por_bioma.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------------------
# projeção e figura
# ---------------------------------------------------------------------------
CRS = "EPSG:5880"  # Brasil policônico
ufs_p = ufs.to_crs(CRS)
bio_p = bio_br.to_crs(CRS)
pts_p = g.to_crs(CRS)
minx, miny, maxx, maxy = ufs_p.total_bounds
pad_x, pad_y = (maxx - minx) * 0.03, (maxy - miny) * 0.07

fig, axes = plt.subplots(1, 2, figsize=(16.2, 8.6),
                         gridspec_kw={"wspace": 0.03})
fig.subplots_adjust(left=0.01, right=0.99, top=0.845, bottom=0.10)

# ---------------------------------------------------------------------------
# painel A: UF (coroplético por contagem)
# ---------------------------------------------------------------------------
ax = axes[0]
ufs_p["n"] = ufs_p["SIGLA_UF"].map(cnt_uf).fillna(0).astype(int)
vmax = max(1, int(cnt_uf.max()))
norm = Normalize(vmin=1, vmax=vmax)
ufs_p["cor"] = ufs_p["n"].apply(lambda n: GRAY0 if n == 0 else to_hex(CMAP(norm(n))))
ufs_p.plot(ax=ax, color=ufs_p["cor"], edgecolor=WHITE, linewidth=0.9)
pts_p.plot(ax=ax, color=INK, markersize=3.2, alpha=0.45, linewidths=0, zorder=4)

for _, row in ufs_p.iterrows():
    n = int(row["n"])
    if n == 0:
        continue
    p = row.geometry.representative_point()
    ax.annotate(f"{row['SIGLA_UF']}\n{n}", xy=(p.x, p.y), ha="center", va="center",
                fontsize=9.2, fontweight="bold", color=INK, zorder=6,
                bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec="none", alpha=0.88))

ax.set_xlim(minx - pad_x, maxx + pad_x)
ax.set_ylim(miny - pad_y, maxy + pad_y)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Por estado (UF)", fontsize=14, fontweight="bold", loc="left", pad=10)

# ---------------------------------------------------------------------------
# painel B: biomas IBGE 2025 (coroplético por contagem)
# ---------------------------------------------------------------------------
ax = axes[1]
bio_p["n"] = bio_p["NM_BIOMA"].map(cnt_bio).fillna(0).astype(int)
vmax_b = max(1, int(cnt_bio.max()))
norm_b = Normalize(vmin=1, vmax=vmax_b)
bio_p["cor"] = bio_p["n"].apply(lambda n: GRAY0 if n == 0 else to_hex(CMAP(norm_b(n))))
bio_p.plot(ax=ax, color=bio_p["cor"], edgecolor=WHITE, linewidth=1.1)
pts_p.plot(ax=ax, color=INK, markersize=3.2, alpha=0.45, linewidths=0, zorder=4)

short = {
    "Amazônia": "Amazônia",
    "Cerrado": "Cerrado",
    "Mata Atlântica": "Mata\nAtlântica",
    "Pampa": "Pampa",
    "Caatinga": "Caatinga",
    "Pantanal": "Pantanal",
}
pos = {
    "Amazônia": (-62.0, -5.0),
    "Cerrado": (-48.0, -14.0),
    "Mata Atlântica": (-44.5, -20.5),
    "Pampa": (-53.0, -30.2),
    "Caatinga": (-39.5, -9.0),
    "Pantanal": (-56.5, -18.0),
}
tr = Transformer.from_crs(4326, CRS, always_xy=True)
for name, (lon, lat) in pos.items():
    row = bio_p[bio_p["NM_BIOMA"] == name]
    if row.empty:
        continue
    n = int(cnt_bio.get(name, 0))
    geom = row.geometry.iloc[0]
    x0, y0 = tr.transform(lon, lat)
    pt = Point(x0, y0)
    if not geom.contains(pt):
        g2 = max(geom.geoms, key=lambda p: p.area) if geom.geom_type == "MultiPolygon" else geom
        pt = g2.representative_point()
    ax.annotate(f"{short[name]}\n{n}", xy=(pt.x, pt.y), ha="center", va="center",
                fontsize=9.0, fontweight="bold" if n > 0 else "normal",
                color=INK if n > 0 else INK2, zorder=6,
                bbox=dict(boxstyle="round,pad=0.24", fc=WHITE, ec="none", alpha=0.88))

ax.set_xlim(minx - pad_x, maxx + pad_x)
ax.set_ylim(miny - pad_y, maxy + pad_y)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Por bioma (IBGE 2025)", fontsize=14, fontweight="bold", loc="left", pad=10)

# ---------------------------------------------------------------------------
# títulos e nota
# ---------------------------------------------------------------------------
fig.suptitle("Distribuição dos 920 pontos de campo", fontsize=19, fontweight="bold",
             x=0.01, ha="left", y=0.985)
fig.text(0.01, 0.935,
         "Amostras de 0–30 cm (2024). Azul mais escuro = mais pontos; cinza = zero. "
         "Estados: malha municipal IBGE 2025. Biomas: IBGE 2025.",
         fontsize=9.5, color=INK2, ha="left")
fig.text(0.01, 0.022,
         "Cada ponto é uma amostra (Agricultura ou Mata). Em cinza, biomas sem pontos (Caatinga e Pantanal). "
         "Biomas: IBGE 2025 (lml_bioma_e250k_v20250911_A), a mesma classificação usada na análise.",
         fontsize=7.8, color=INK2, ha="left")

fig.savefig("mapa_pontos_uf_bioma.png", dpi=220, bbox_inches="tight")
plt.close(fig)
print("gerado: mapa_pontos_uf_bioma.png")
print("UF:"); print(cnt_uf.to_string())
print("Bioma:"); print(cnt_bio.to_string())
