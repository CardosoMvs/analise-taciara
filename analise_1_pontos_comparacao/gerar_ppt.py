"""
Gera 'Analise_Carbono_0-30cm.pptx' com os resultados da comparação
Col3/C4a/C4b x Libbs/NC/WB, por UF, bioma e uso.
"""
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---------------------------------------------------------------------------
# tokens
# ---------------------------------------------------------------------------
INK = RGBColor(0x19, 0x19, 0x19)
INK2 = RGBColor(0x66, 0x66, 0x66)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
DARKBLUE = RGBColor(0x17, 0x57, 0xAC)
LIGHTBLUE = RGBColor(0xEE, 0xF4, 0xFD)
ORANGE = RGBColor(0xF4, 0x72, 0x30)
AQUA = RGBColor(0x00, 0xB8, 0x94)
GRID = RGBColor(0xE7, 0xE7, 0xE7)
PALE = RGBColor(0xF4, 0xF7, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RED = RGBColor(0xD0, 0x35, 0x35)
FONT = "Segoe UI"

W, H = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]

OBS_LABEL = {"libbs": "Libbs", "nc": "NC", "wb": "WB"}

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def text(slide, x, y, w, h, s, size=14, bold=False, color=INK,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = spacing
    r = p.add_run()
    r.text = s
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = FONT
    return tb


def bullets(slide, items, x, y, w, h, size=13, color=INK, gap=7, bullet_color=BLUE):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.08
        rb = p.add_run()
        rb.text = "•  "
        rb.font.size = Pt(size)
        rb.font.color.rgb = bullet_color
        rb.font.name = FONT
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run(); r1.text = lead
            r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = color; r1.font.name = FONT
            r2 = p.add_run(); r2.text = rest
            r2.font.size = Pt(size); r2.font.color.rgb = color; r2.font.name = FONT
        else:
            r = p.add_run(); r.text = item
            r.font.size = Pt(size); r.font.color.rgb = color; r.font.name = FONT
    return tb


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(0.75)
    sh.shadow.inherit = False
    return sh


def callout(slide, s, x, y, w, h, fill=LIGHTBLUE, accent=BLUE, size=11):
    box = rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        box.adjustments[0] = 0.08
    except Exception:
        pass
    rect(slide, x, y, 0.07, h, accent)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.22); tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.08); tf.margin_bottom = Inches(0.08)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    try:
        tf._txBody.bodyPr.attrib.pop("anchorCtr", None)
    except Exception:
        pass
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.05
    r = p.add_run(); r.text = s
    r.font.size = Pt(size); r.font.color.rgb = INK; r.font.name = FONT


def footer(slide, idx):
    rect(slide, 0.6, 7.08, 12.1, 0.008, GRID)
    text(slide, 0.6, 7.14, 8.0, 0.22,
         "Análise de carbono no solo 0–30 cm · 2024", size=7.5, color=INK2)
    text(slide, 12.1, 7.12, 0.6, 0.22, str(idx), size=8.5, color=INK2, align=PP_ALIGN.RIGHT)


def content(title, idx, eyebrow="ANÁLISE CARBONO 0–30 CM"):
    slide = prs.slides.add_slide(BLANK)
    text(slide, 0.6, 0.32, 10.0, 0.22, eyebrow, size=8.5, bold=True, color=BLUE)
    text(slide, 0.6, 0.55, 12.1, 0.55, title, size=24, bold=True, color=INK)
    rect(slide, 0.6, 1.14, 12.1, 0.009, GRID)
    footer(slide, idx)
    return slide


def image_fit(slide, path, x, y, max_w, max_h):
    iw, ih = Image.open(path).size
    ar = iw / ih
    w, h = max_w, max_w / ar
    if h > max_h:
        h, w = max_h, max_h * ar
    left = x + (max_w - w) / 2
    top = y + (max_h - h) / 2
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w), Inches(h))
    return left, top, w, h


def num(v, nd=1, plus=False):
    s = f"{v:+.{nd}f}" if plus else f"{v:.{nd}f}"
    return s.replace(".", ",").replace("-", "−")


def table(slide, data, x, y, w, col_w, row_h=0.36, font=9.5,
          highlight=None, aligns=None, header_fill=DARKBLUE):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(row_h * rows))
    t = shape.table
    t.first_row = False
    t.horz_banding = False
    for i, cw in enumerate(col_w):
        t.columns[i].width = Inches(cw)
    for r in range(rows):
        t.rows[r].height = Inches(row_h)
        for c in range(cols):
            cell = t.cell(r, c)
            cell.margin_left = Inches(0.05); cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.01); cell.margin_bottom = Inches(0.01)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r == 0:
                fill = header_fill
            elif highlight and r in highlight:
                fill = LIGHTBLUE
            else:
                fill = WHITE if r % 2 == 1 else PALE
            cell.fill.solid(); cell.fill.fore_color.rgb = fill
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            if aligns:
                p.alignment = aligns[c]
            r0 = p.add_run()
            r0.text = str(data[r][c])
            r0.font.size = Pt(font)
            r0.font.name = FONT
            r0.font.bold = (r == 0) or bool(highlight and r in highlight)
            r0.font.color.rgb = WHITE if r == 0 else INK
    return t


# ---------------------------------------------------------------------------
# dados
# ---------------------------------------------------------------------------
geral = pd.read_csv("metricas_geral.csv", encoding="utf-8-sig")
r_uf = pd.read_csv("resumo_por_uf.csv", encoding="utf-8-sig")
r_bio = pd.read_csv("resumo_por_bioma.csv", encoding="utf-8-sig")
r_uso = pd.read_csv("resumo_por_uso.csv", encoding="utf-8-sig")
desc = pd.read_csv("estatisticas_descritivas.csv", encoding="utf-8-sig")

# ===========================================================================
# 1. capa
# ===========================================================================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 0.18, H, BLUE)
text(s, 0.8, 0.75, 11.5, 0.3, "ANÁLISE DE CARBONO NO SOLO · 2024", size=10, bold=True, color=BLUE)
text(s, 0.8, 1.12, 11.8, 1.2, "Carbono no solo 0–30 cm", size=40, bold=True, color=INK)
text(s, 0.8, 2.45, 11.8, 0.9, "Col3 vs C4a vs C4b × Estoques Libbs, NC e WB", size=19, color=INK2)
rect(s, 0.8, 3.38, 2.2, 0.045, ORANGE)
text(s, 0.8, 3.62, 11.8, 0.45,
     "920 amostras de campo · 44 fazendas · 9 UFs · 4 biomas", size=12.5, color=INK2)

for i, (n, lab) in enumerate([("920", "amostras"), ("44", "fazendas"), ("9 · 4", "UFs · biomas")]):
    x = 0.8 + i * 3.9
    rect(s, x, 4.45, 3.45, 1.25, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.25, 4.6, 2.9, 0.55, n, size=30, bold=True, color=BLUE)
    text(s, x + 0.25, 5.2, 2.9, 0.3, lab, size=10.5, color=INK2)

text(s, 0.8, 6.85, 11.5, 0.3, "Dezembro de 2026", size=9.5, color=INK2)


# ===========================================================================
# 2. base e método
# ===========================================================================
s = content("Base e método", 2)
bullets(s, [
    ("920 amostras", " em 44 fazendas, 9 UFs e 4 biomas."),
    ("Estoque 0–30 cm:", " 0–10 + 10–20 + 20–30 (840); 0–20 + ½(20–40) (80)."),
    ("Referências:", " Libbs (n=897), NC (n=897) e WB (n=898) nas métricas."),
    ("Predições:", " Col3, C4a e C4b para 2024, em t/ha, no mesmo pixel de 30 m."),
    ("UF e bioma", " atribuídos pela coordenada de cada ponto."),
    ("Sinalizações:", " 2 métodos incompletos e 1 ponto distante do cluster."),
    ("Exclusão nas métricas:", " 22 pontos: 21 com predição 0 em pixel urbano + 1 NC > 200 t/ha."),
], 0.65, 1.45, 7.6, 5.3, size=12.8, gap=9)

rect(s, 8.55, 1.45, 4.15, 5.05, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 8.85, 1.68, 3.6, 0.3, "Cobertura da amostra", size=12, bold=True, color=INK)
text(s, 8.85, 2.08, 3.55, 0.22, "UF", size=8.5, bold=True, color=BLUE)
text(s, 8.85, 2.33, 3.55, 1.25,
     "PR 315 · MT 273 · PI 83\nMS 63 · GO 63 · MA 60\nRS 21 · MG 21 · TO 21",
     size=9.5, color=INK, spacing=1.2)
text(s, 8.85, 3.35, 3.55, 0.22, "BIOMA", size=8.5, bold=True, color=BLUE)
text(s, 8.85, 3.6, 3.55, 0.9,
     "Cerrado 563 · Mata Atlântica 315\nPampa 21 · Amazônia 21",
     size=9.5, color=INK, spacing=1.2)
text(s, 8.85, 4.35, 3.55, 0.22, "USO", size=8.5, bold=True, color=BLUE)
text(s, 8.85, 4.6, 3.55, 0.55, "Agricultura 880 · Mata 40", size=9.5, color=INK, spacing=1.2)
text(s, 8.85, 5.35, 3.55, 0.85,
     "Ano de referência: 2024\n(último ano comum aos três mapas)\n22 pontos excluídos das métricas.",
     size=8.5, color=INK2, spacing=1.15)


# ===========================================================================
# 3. resultado geral
# ===========================================================================
s = content("Resultado geral", 3)
data = [["Combinação", "n", "Obs. média", "Pred. média", "Viés", "MAE",
         "Erro P5–P95", "RMSE", "r", "r²"]]
for _, row in geral.iterrows():
    data.append([
        f"{row['pred']} × {OBS_LABEL[row['obs']]}",
        int(row["n"]), num(row["obs_media"]), num(row["pred_media"]),
        num(row["vies"], plus=True), num(row["mae"]),
        f"{num(row['p5_erro'], plus=True)} a {num(row['p95_erro'], plus=True)}",
        num(row["rmse"]), num(row["r"], 2), num(row["r2"], 2),
    ])
aligns = [PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 9
table(s, data, 0.6, 1.38, 12.1,
      [2.6, 0.8, 1.15, 1.15, 1.0, 0.95, 2.0, 0.95, 0.75, 0.75],
      row_h=0.355, font=9.2, highlight={9}, aligns=aligns)
text(s, 0.6, 5.02, 12.1, 0.2,
     "P5–P95 do erro: faixa que contém 90% das diferenças predito − observado.",
     size=8, color=INK2)
callout(s,
        "WB é o método mais próximo das predições: viés de +1,3 a +3,2 e RMSE 15,5–16,2. "
        "Contra Libbs/NC as predições subestimam 4,8–9,7 t/ha. "
        "Melhor RMSE: C4b × WB (15,5); maior correlação: C4b × NC (r = 0,61). "
        "22 pontos excluídos (21 predição 0 + 1 NC > 200).",
        0.6, 5.5, 12.1, 1.15, size=11.5)


# ===========================================================================
# 4. dispersão
# ===========================================================================
s = content("Predito × observado", 4)
image_fit(s, "scatter_ppt.png", 0.25, 1.3, 8.1, 5.55)
text(s, 8.5, 1.45, 4.3, 0.3, "Como ler", size=12, bold=True, color=INK)
bullets(s, [
    "Cada painel: uma predição; a 4ª coluna reúne Col3, C4a e C4b.",
    "Linha tracejada = 1:1; acima dela = subestimação.",
    ("WB:", " RMSE 15,5–16,2."),
    ("NC:", " r 0,59–0,61, com viés negativo."),
    ("Libbs:", " r 0,18–0,27, o pior ajuste."),
    "22 pontos excluídos (21 predição 0 + 1 NC > 200).",
    "Eixo comum: X = Y = 0–160.",
], 8.5, 1.8, 4.3, 3.9, size=9.6, gap=6)
callout(s, "As três predições são quase indistinguíveis entre si; a diferença grande "
           "vem do método de referência escolhido.", 8.5, 5.85, 4.3, 0.9, size=9.5)


# ===========================================================================
# 5. RMSE por grupo
# ===========================================================================
s = content("Erro por estado, bioma e uso", 5)
image_fit(s, "rmse_ppt.png", 0.3, 1.25, 7.95, 5.7)
text(s, 8.45, 1.4, 4.25, 0.3, "RMSE (t/ha) — menor é melhor", size=11.5, bold=True, color=INK)
bullets(s, [
    "Azul escuro = maior erro; azul claro = menor erro.",
    ("MA:", " RMSE 43,9–45,6 contra Libbs — a maior discrepância do conjunto."),
    ("PR / Mata Atlântica:", " RMSE 12,4 e a maior correlação (r até 0,84)."),
    ("Cerrado:", " 15,3 (n=542); sem os zeros, MT cai para 12,3 (n=253)."),
    "Grupos com n=21 (RS, MG, TO, Amazônia, Pampa) devem ser lidos com cautela.",
    "22 pontos excluídos; os n do eixo Y já refletem a exclusão.",
], 8.45, 1.8, 4.3, 3.9, size=10.0, gap=7)
callout(s, "O erro é menor onde a amostra é mais densa e o clima/uso é mais homogêneo (PR).",
        8.45, 5.85, 4.3, 0.9, size=10.5)


# ===========================================================================
# 6. viés por grupo
# ===========================================================================
s = content("Viés por estado, bioma e uso", 6)
image_fit(s, "vies_ppt.png", 0.3, 1.25, 7.95, 5.7)
text(s, 8.45, 1.4, 4.25, 0.3, "Predito − observado (t/ha)", size=11.5, bold=True, color=INK)
bullets(s, [
    "Azul = subestimação; vermelho = superestimação; cinza = próximo de zero.",
    "Libbs e NC: as predições ficam abaixo do observado em quase todos os grupos.",
    ("WB:", " viés de +1,3 a +3,2 no geral; nos estados, varia de ~0 a +10."),
    ("MA e PI:", " −38,7 e −26,1 contra Libbs."),
    ("PR:", " +9,2 contra WB e −2,8 contra Libbs."),
    "22 pontos excluídos; n no eixo Y.",
], 8.45, 1.8, 4.3, 3.9, size=10.0, gap=7)
callout(s, "O sinal do viés depende do método: o mesmo mapa pode subestimar Libbs e superestimar WB.",
        8.45, 5.85, 4.3, 0.9, size=10.5)


# ===========================================================================
# 7. por estado
# ===========================================================================
s = content("Por estado (UF)", 7)
data = [["UF", "n", "Melhor par", "Obs.", "Pred.", "Viés", "RMSE", "r"]]
for _, row in r_uf.iterrows():
    data.append([
        row["grupo"], int(row["n"]),
        f"{row['pred']} × {OBS_LABEL[row['obs']]}",
        num(row["obs_media"]), num(row["pred_media"]),
        num(row["vies"], plus=True), num(row["rmse"]), num(row["r"], 2),
    ])
table(s, data, 0.6, 1.38, 12.1, [1.3, 0.9, 3.0, 1.5, 1.5, 1.3, 1.3, 1.2],
      row_h=0.36, font=9.5, highlight={1},
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 5)
callout(s,
        "MS tem o menor RMSE (10,6) após a exclusão; PR mantém a maior correlação do estudo, "
        "Col3 × NC com r = 0,84. MA tem o maior viés contra Libbs (−38,7). RS, MG e TO têm n=21.",
        0.6, 5.55, 12.1, 1.05, size=11)


# ===========================================================================
# 8. bioma e uso
# ===========================================================================
s = content("Por bioma e uso do solo", 8)
text(s, 0.6, 1.35, 6.0, 0.3, "Melhor par por bioma", size=12, bold=True, color=INK)
data = [["Bioma", "n", "Melhor par", "RMSE", "r"]]
for _, row in r_bio.iterrows():
    data.append([row["grupo"], int(row["n"]),
                 f"{row['pred']} × {OBS_LABEL[row['obs']]}",
                 num(row["rmse"]), num(row["r"], 2)])
table(s, data, 0.6, 1.75, 5.95, [1.9, 0.75, 1.9, 0.8, 0.6],
      row_h=0.42, font=10, highlight={2},
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER])

text(s, 6.85, 1.35, 5.8, 0.3, "Melhor par por uso", size=12, bold=True, color=INK)
data = [["Uso", "n", "Melhor par", "RMSE", "r"]]
for _, row in r_uso.iterrows():
    data.append([row["grupo"], int(row["n"]),
                 f"{row['pred']} × {OBS_LABEL[row['obs']]}",
                 num(row["rmse"]), num(row["r"], 2)])
table(s, data, 6.85, 1.75, 5.85, [1.8, 0.75, 1.9, 0.8, 0.6],
      row_h=0.42, font=10, highlight={2},
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER])

rect(s, 0.6, 4.15, 12.1, 2.35, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.9, 4.35, 11.5, 0.3, "Leitura", size=11.5, bold=True, color=INK)
text(s, 0.9, 4.72, 11.5, 1.6,
     "•  Cerrado concentra 542 amostras nas métricas (60%) e a maior parte do erro total.\n"
     "•  Mata Atlântica tem o melhor ajuste (RMSE 12,4; r até 0,84).\n"
     "•  Nas 40 amostras de Mata, as correlações sobem: C4a × NC r = 0,81 e C4a × WB r = 0,76;\n"
     "    o melhor par é C4a × WB (RMSE 14,3). O n pequeno pede cautela.\n"
     "•  Agricultura (n=858) reproduz o padrão geral: melhor par C4b × WB (RMSE 15,5; r = 0,47).\n"
     "•  22 pontos excluídos: 21 com predição 0 (pixel urbano) + 1 NC > 200 t/ha.",
     size=10.5, color=INK, spacing=1.15)


# ===========================================================================
# 9. mapa de pontos
# ===========================================================================
s = content("Distribuição dos pontos", 9)
text(s, 0.6, 1.2, 12.1, 0.3,
     "920 amostras mapeadas · 9 UFs · 4 biomas com pontos — 22 excluídas das métricas (21 predição 0 + 1 NC > 200).",
     size=10, color=INK2)
image_fit(s, "mapa_pontos_uf_bioma_ppt.png", 0.35, 1.5, 12.6, 5.4)

# ===========================================================================
# 10. conclusões
# ===========================================================================
s = content("O que os dados mostram", 10)
bullets(s, [
    ("Nível das predições:", " ~46–48 t/ha, próximo do WB (44,7) e abaixo de Libbs (55,7) e NC (52,6)."),
    ("WB:", " menor RMSE (15,5–16,2) e viés de +1,3 a +3,2; é o método mais compatível."),
    ("NC:", " maior correlação (r 0,59–0,61), porém com viés de −4,8 a −6,6 t/ha."),
    ("Libbs:", " pior ajuste (r 0,18–0,27) e viés de −7,9 a −9,7 t/ha."),
    ("PR / Mata Atlântica:", " maior correlação (r até 0,84); RMSE 12,4."),
    ("Cerrado / MT:", " maior n, mas correlações baixas (r 0,07–0,40) e subestimação contra Libbs."),
    ("MA / PI:", " discrepância forte contra Libbs (−38,7 e −26,1 t/ha)."),
], 0.65, 1.45, 7.3, 5.3, size=11.8, gap=9)

rect(s, 8.35, 1.45, 4.35, 5.05, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 8.65, 1.65, 3.8, 0.3, "Limitações", size=12, bold=True, color=RED)
text(s, 8.65, 2.05, 3.8, 4.2,
     "•  0–30 cm aproximado em 80 amostras\n"
     "    (0–20 + ½ de 20–40).\n\n"
     "•  2 amostras com método incompleto:\n"
     "    Libbs ausente em 1; NC ausente em 1.\n\n"
     "•  1 ponto afastado do cluster; 22\n"
     "    excluídos: 21 predição 0 + 1 NC > 200.\n\n"
     "•  5 grupos com n = 21: RS, MG, TO,\n"
     "    Amazônia e Pampa.\n\n"
     "•  Comparação apenas para 2024.\n\n"
     "•  Os métodos de laboratório também\n"
     "    divergem entre si.",
     size=10.2, color=INK, spacing=1.1)
rect(s, 8.65, 5.62, 3.75, 0.012, GRID)
text(s, 8.65, 5.78, 3.85, 0.62,
     "Conclusão: o mapa é mais compatível com WB; o método de referência muda a leitura.",
     size=9.2, italic=True, color=INK2, spacing=1.1)


# ===========================================================================
# 11. arquivos
# ===========================================================================
s = content("Arquivos e reprodutibilidade", 11)
text(s, 0.65, 1.4, 6.0, 0.3, "Dados", size=12, bold=True, color=BLUE)
bullets(s, [
    "pontos_0_30.csv",
    "pontos_uf_bioma.csv",
    "soc_0_30_Col3_C4a_C4b_2024.csv",
    "comparacao_por_ponto.csv",
    "pontos_predito_zero.csv",
    "pontos_excluidos_metricas.csv",
], 0.65, 1.75, 6.0, 2.2, size=10.5, gap=5, bullet_color=INK2)

text(s, 6.85, 1.4, 5.9, 0.3, "Métricas", size=12, bold=True, color=BLUE)
bullets(s, [
    "metricas_geral.csv",
    "metricas_por_uf.csv · _bioma.csv · _uso.csv",
    "resumo_por_uf.csv · _bioma.csv · _uso.csv",
    "metricas_antes_depois_exclusao.csv",
], 6.85, 1.75, 5.9, 2.2, size=10.5, gap=5, bullet_color=INK2)

text(s, 0.65, 3.65, 6.0, 0.3, "Figuras", size=12, bold=True, color=BLUE)
bullets(s, [
    "comparacao_scatter_3x3.png",
    "comparacao_rmse_heatmaps.png",
    "comparacao_vies_heatmaps.png",
    "mapa_pontos_uf_bioma.png",
], 0.65, 4.0, 6.0, 1.8, size=10.5, gap=5, bullet_color=INK2)

text(s, 6.85, 3.65, 5.9, 0.3, "Reprodução", size=12, bold=True, color=BLUE)
bullets(s, [
    "script_pontos_0_30.js — extração no GEE",
    "preparar_pontos.py — base 0–30",
    "analisar_comparacao.py — métricas e figuras",
    "gerar_mapa_pontos.py — mapa UF/bioma",
    "gerar_figuras_ppt.py — figuras do deck",
    "gerar_ppt.py — esta apresentação",
], 6.85, 4.0, 5.9, 1.8, size=10.5, gap=5, bullet_color=INK2)

callout(s, "Base: 920 pontos de campo · 0–30 cm · ano 2024 · projeto GEE cardosomvs.",
        0.65, 6.15, 12.0, 0.65, size=10.5)


# ===========================================================================
# 12. o conjunto de dados
# ===========================================================================
s = content("O conjunto de dados", 12)
text(s, 0.6, 1.2, 12.1, 0.25,
     "Estatísticas descritivas das seis variáveis, após as 22 exclusões.",
     size=9.5, color=INK2)

labels = {"libbs": "Libbs", "nc": "NC", "wb": "WB",
          "Col3": "Col3", "C4a": "C4a", "C4b": "C4b"}
data = [["Variável", "n", "Mín", "P5", "Mediana", "Média", "P95", "Máx", "DP"]]
for _, r in desc.iterrows():
    data.append([
        labels[r["variavel"]], int(r["n"]), num(r["min"]), num(r["p5"]),
        num(r["p50"]), num(r["media"]), num(r["p95"]), num(r["max"]), num(r["dp"]),
    ])
table(s, data, 0.6, 1.5, 7.25,
      [1.35, 0.6, 0.75, 0.7, 0.9, 0.8, 0.7, 0.75, 0.7],
      row_h=0.38, font=9.5,
      aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 8)

rect(s, 0.6, 4.35, 7.25, 2.35, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.85, 4.5, 6.8, 0.3, "O que os números mostram", size=11.5, bold=True, color=INK)
text(s, 0.85, 4.85, 6.75, 1.7,
     "•  Predições mais compressas: Col3 30–59, C4a 33–63, C4b 32–62.\n"
     "•  Observados: Libbs 34–82, NC 16–91, WB 16–76 (P5–P95).\n"
     "•  Máximo observado 151 (NC) vs máximo previsto 85 (C4b).\n"
     "•  A compressão explica a subestimação nos estoques altos.\n"
     "•  DP: NC 23,0; WB 17,4; Libbs 15,6; predições 10,3–11,6.",
     size=9.5, color=INK, spacing=1.12)

image_fit(s, "distribuicao_estoques_ppt.png", 8.0, 1.35, 4.95, 3.45)
callout(s, "As predições ocupam uma faixa estreita (~30–63 t/ha); os observados vão de ~16 a ~91 (P5–P95).",
        8.05, 4.85, 4.75, 1.35, size=10.0)


# ===========================================================================
# 13. melhor coleção por critério
# ===========================================================================
s = content("Melhor coleção por critério", 13)
text(s, 0.6, 1.2, 12.1, 0.25,
     "Comparação por método de referência — 22 pontos excluídos.",
     size=9.5, color=INK2)

data = [
    ["Critério", "Melhor", "Valor"],
    ["RMSE contra Libbs", "C4a", "19,26"],
    ["RMSE contra NC", "C4a", "19,29"],
    ["RMSE contra WB", "C4b", "15,45"],
    ["r contra Libbs", "Col3", "0,27"],
    ["r contra NC", "C4b", "0,61"],
    ["r contra WB", "Col3", "0,49"],
]
table(s, data, 2.0, 1.65, 9.3, [4.6, 2.2, 2.5],
      row_h=0.58, font=12.5,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER])
text(s, 2.0, 5.88, 9.3, 0.25,
     "No RMSE contra Libbs, C4a (19,26) e Col3 (19,27) estão praticamente empatadas.",
     size=9, color=INK2)
callout(s, "Não há uma vencedora única: C4a ganha em RMSE contra Libbs/NC, "
           "C4b contra WB e em r contra NC; Col3 ganha em r contra Libbs/WB. "
           "No agregado dos três métodos, Col3.",
        2.0, 6.22, 9.3, 0.72, size=10.0)


# ===========================================================================
# 14. comportamento estranho entre as coleções
# ===========================================================================
s = content("Comportamento estranho entre as coleções", 14)
text(s, 0.6, 1.2, 12.1, 0.25,
     "1.500 pontos aleatórios · séries 1985–2025 · 68 suspeitos (4,5%).",
     size=9.5, color=INK2)

for i, (n, lab) in enumerate([("68", "suspeitos"), ("54", "divergências"),
                              ("47", "saltos"), ("11", "zeros")]):
    x = 0.6 + i * 1.72
    rect(s, x, 1.45, 1.55, 0.85, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.12, 1.5, 1.3, 0.4, n, size=20, bold=True, color=BLUE)
    text(s, x + 0.12, 1.94, 1.3, 0.2, lab, size=8, color=INK2)

data = [
    ["Métrica", "Col3", "C4a", "C4b"],
    ["Máx > 100", "20", "40", "10"],
    ["Máx > 150", "0", "15", "1"],
    ["Máx > 200", "0", "3", "0"],
    ["Maior valor", "147", "236", "153"],
]
table(s, data, 0.6, 2.55, 6.7, [2.5, 1.4, 1.4, 1.4],
      row_h=0.38, font=9.5,
      aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 3)

bullets(s, [
    "R0464 (AP): C4a 233→61 em 2022, LULC 11→15.",
    "R1342 (PA): C4a 171→65 em 2021, LULC 11→33.",
    "R0516 (GO/DF): C4a/C4b→0 em 2007, LULC 4→24.",
], 0.6, 4.62, 6.8, 1.15, size=9.3, gap=4)

callout(s, "Nos 68 suspeitos, a C4a é o valor alto em 45/63 divergências "
           "e responde por 50/65 saltos.",
        0.6, 6.02, 6.8, 0.78, size=9.5)

image_fit(s, "../analise_2_pontos_aleatorios/mapa_pontos_suspeitos.png", 7.55, 1.35, 5.2, 5.5)


# ===========================================================================
# 15. covariáveis nos pontos suspeitos
# ===========================================================================
s = content("Covariáveis nos pontos suspeitos", 15)
text(s, 0.6, 1.2, 12.1, 0.25,
     "68 suspeitos comparados aos 1.500 pontos.",
     size=9.5, color=INK2)

data = [
    ["Covariável", "Todos", "Suspeitos"],
    ["Areia média (%)", "52,6", "49,8"],
    ["Silte médio (%)", "18,2", "22,7"],
    ["Argila média (%)", "29,3", "27,5"],
    ["Grupo textural 6 (%)", "67,7", "67,6"],
    ["Grupo textural 5 (%)", "5,0", "8,8"],
    ["Mata Atlântica (%)", "13,4", "22,1"],
    ["Caatinga (%)", "9,7", "2,9"],
]
table(s, data, 0.6, 1.5, 5.9, [2.6, 1.6, 1.7],
      row_h=0.42, font=9.5,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER])

image_fit(s, "../analise_2_pontos_aleatorios/covariaveis_suspeitos.png", 6.7, 1.35, 6.1, 3.5)

callout(s, "LULC 11 (campo alagado/úmido) domina: 31/68 divergências e 24/68 saltos. "
           "Mata Atlântica e o grupo textural 5 (arenoso) estão sobre-representados; "
           "a textura média é parecida entre suspeitos e o total.",
        0.6, 5.15, 12.1, 1.25, size=10.0)


prs.save("../apresentacao/Analise_Carbono_0-30cm.pptx")
print("salvo: Analise_Carbono_0-30cm.pptx")
