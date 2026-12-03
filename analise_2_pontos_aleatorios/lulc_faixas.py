"""
Faixas de uso e cobertura (MapBiomas) no fundo dos gráficos de séries.

Cada ano é pintado com a cor da classe LULC daquele ano. A legenda é
montada apenas com as classes presentes no conjunto de pontos.
"""
import pandas as pd
import matplotlib.patches as mpatches

# Cores oficiais — MapBiomas Brasil, Coleção 11
CLASSES = {
    3: ("Floresta", "#1f8d49"),
    4: ("Savana", "#7dc975"),
    5: ("Mangue", "#04381d"),
    6: ("Floresta alag.", "#007785"),
    7: ("Savana alagada", "#228c70"),
    9: ("Silvicultura", "#7a5900"),
    11: ("Campo alagado", "#519799"),
    12: ("Campo campestre", "#d6bc74"),
    15: ("Pastagem", "#edde8e"),
    21: ("Mosaico", "#ffefc3"),
    24: ("Urbano", "#d4271e"),
    30: ("Mineração", "#9c0027"),
    33: ("Água", "#2532e4"),
    39: ("Soja", "#f5b3c8"),
    40: ("Arroz", "#c71585"),
    41: ("Outras lavouras temp.", "#f54ca9"),
    49: ("Restinga arb.", "#02d659"),
    50: ("Restinga herb.", "#ffaa5f"),
}
# classes de cor clara precisam de mais opacidade para aparecer no fundo
ALPHA_CLARA = {4: 0.38, 12: 0.55, 15: 0.55, 21: 0.65}


def faixas_lulc(ax, rr, y0=1985, y1=2025):
    """Pinta o fundo do eixo com a classe LULC de cada ano. Retorna o set usado."""
    vals = []
    for y in range(y0, y1 + 1):
        v = rr.get(f"LULC_{y}")
        vals.append(int(v) if pd.notna(v) else None)

    usados = set()
    start = 0
    for i in range(1, len(vals) + 1):
        if i == len(vals) or vals[i] != vals[start]:
            v = vals[start]
            if v is not None:
                _, cor = CLASSES.get(v, (f"Classe {v}", "#bbbbbb"))
                alpha = ALPHA_CLARA.get(v, 0.30 if v == 11 else 0.24)
                ax.axvspan(y0 + start - 0.5, y0 + i - 0.5,
                           color=cor, alpha=alpha, lw=0, zorder=0)
                usados.add(v)
            start = i
    return usados


def legenda_lulc(fig, usados, y=0.012):
    """Legenda horizontal das classes usadas, abaixo da figura."""
    handles = []
    for v in sorted(usados):
        nome, cor = CLASSES.get(v, (f"Classe {v}", "#bbbbbb"))
        handles.append(mpatches.Patch(facecolor=cor, alpha=0.90,
                                      edgecolor="#888888", linewidth=0.4,
                                      label=nome))
    if not handles:
        return
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, y),
               ncol=min(len(handles), 5), fontsize=12.5, frameon=False,
               title="Uso e cobertura no ano (faixas de fundo)",
               title_fontsize=13.0, handlelength=2.0,
               columnspacing=1.5, handletextpad=0.6)
