"""
Deck final da Análise 2 — 3.000 pontos aleatórios (A+B).
Organização:
  1-4   abertura, roteiro, objetivo/definições, dados/métodos
  5-11  visão geral, comportamento, C4a, validação, covariáveis (2), LULC 11
  12-23 suspeitos, divergências, saltos e LULC 11 (1–20 e 21–40),
        com séries
  24-27 recortes sem LULC 11 predominante
  28-30 sobreposição, zeros + séries
  31-33 síntese, recomendações/limitações, arquivos
"""
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

INK = RGBColor(0x19, 0x19, 0x19)
INK2 = RGBColor(0x66, 0x66, 0x66)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
DARKBLUE = RGBColor(0x17, 0x57, 0xAC)
LIGHTBLUE = RGBColor(0xEE, 0xF4, 0xFD)
PALE = RGBColor(0xF4, 0xF7, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRID = RGBColor(0xE7, 0xE7, 0xE7)
RED = RGBColor(0xD0, 0x35, 0x35)
ORANGE = RGBColor(0xF4, 0x72, 0x30)
FONT = "Segoe UI"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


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


def bullets(slide, items, x, y, w, h, size=11, gap=7):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.06
        rb = p.add_run(); rb.text = "•  "
        rb.font.size = Pt(size); rb.font.color.rgb = BLUE; rb.font.name = FONT
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run(); r1.text = lead
            r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = INK; r1.font.name = FONT
            r2 = p.add_run(); r2.text = rest
            r2.font.size = Pt(size); r2.font.color.rgb = INK; r2.font.name = FONT
        else:
            r = p.add_run(); r.text = item
            r.font.size = Pt(size); r.font.color.rgb = INK; r.font.name = FONT


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def callout(slide, s, x, y, w, h, size=10):
    box = rect(slide, x, y, w, h, LIGHTBLUE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    try:
        box.adjustments[0] = 0.08
    except Exception:
        pass
    rect(slide, x, y, 0.07, h, BLUE)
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
    text(slide, 0.6, 7.14, 9.8, 0.22,
         "Análise 2 · 3.000 pontos (A+B) · 0–30 cm · 1985–2025",
         size=7.5, color=INK2)
    text(slide, 12.1, 7.12, 0.6, 0.22, str(idx), size=8.5, color=INK2, align=PP_ALIGN.RIGHT)


def content(title, idx):
    slide = prs.slides.add_slide(BLANK)
    text(slide, 0.6, 0.32, 11.5, 0.22, "ANÁLISE 2 · 3.000 PONTOS", size=8.5, bold=True, color=BLUE)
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


def table(slide, data, x, y, w, col_w, row_h=0.36, font=9.0,
          highlight=None, aligns=None):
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
            fill = DARKBLUE if r == 0 else (
                LIGHTBLUE if highlight and r in highlight else
                (WHITE if r % 2 == 1 else PALE))
            cell.fill.solid(); cell.fill.fore_color.rgb = fill
            p = cell.text_frame.paragraphs[0]
            if aligns:
                p.alignment = aligns[c]
            run = p.add_run(); run.text = str(data[r][c])
            run.font.size = Pt(font); run.font.name = FONT
            run.font.bold = (r == 0) or bool(highlight and r in highlight)
            run.font.color.rgb = WHITE if r == 0 else INK


def stat(slide, x, y, n, label):
    rect(slide, x, y, 2.9, 0.78, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(slide, x + 0.16, y + 0.06, 2.6, 0.38, n, size=21, bold=True, color=BLUE)
    text(slide, x + 0.16, y + 0.47, 2.6, 0.2, label, size=8.2, color=INK2)


def sf(s):
    return (str(s).replace("divergência", "div.")
            .replace("tendência oposta", "tend.")
            .replace("uso mascarado", "uso"))


def lulc_ref(r):
    v = r.get("LULC_div_year")
    if pd.isna(v):
        v = r.get("LULC_jump_year")
    return str(int(v)) if pd.notna(v) else "—"


# ---------------------------------------------------------------------------
# dados
# ---------------------------------------------------------------------------
val = pd.read_csv("validacao_A_vs_B.csv", encoding="utf-8-sig").set_index("origem")
top_sus = pd.read_csv("top20_suspeitos.csv", encoding="utf-8-sig")
top_div = pd.read_csv("top20_divergencias.csv", encoding="utf-8-sig")
top_jump = pd.read_csv("top20_saltos.csv", encoding="utf-8-sig")
top_l11 = pd.read_csv("top20_lulc11.csv", encoding="utf-8-sig")
resumo20 = pd.read_csv("top20_resumo.csv", encoding="utf-8-sig")
zerados = pd.read_csv("pontos_zerados_3000.csv", encoding="utf-8-sig")
rel = pd.read_csv("relacoes_covariaveis.csv", encoding="utf-8-sig").set_index("covariavel")
rel3 = pd.read_csv("relacoes_covariaveis_3000.csv", encoding="utf-8-sig").set_index("covariavel")
rmod = pd.read_csv("resumo_por_modelo_3000.csv", encoding="utf-8-sig").set_index("modelo")

# ===========================================================================
# 1. capa
# ===========================================================================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 0.18, H, BLUE)
text(s, 0.8, 0.8, 11.5, 0.3, "ANÁLISE 2 · PONTOS ALEATÓRIOS", size=10, bold=True, color=BLUE)
text(s, 0.8, 1.15, 11.8, 1.1, "3.000 pontos no Brasil", size=40, bold=True, color=INK)
text(s, 0.8, 2.3, 11.8, 0.8,
     "A 1.500 já analisados + B 1.500 novos independentes", size=18, color=INK2)
text(s, 0.8, 2.95, 11.8, 0.5,
     "Séries de 1985 a 2025 · 0–30 cm · Col3, C4a, C4b, uso e covariáveis",
     size=12.5, color=INK2)
rect(s, 0.8, 3.6, 2.2, 0.045, ORANGE)
for i, (n, lab) in enumerate([("3.000", "pontos (A+B)"), ("131", "suspeitos"), ("2", "amostras independentes")]):
    x = 0.8 + i * 3.9
    rect(s, x, 4.3, 3.45, 1.2, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.25, 4.43, 2.9, 0.55, n, size=29, bold=True, color=BLUE)
    text(s, x + 0.25, 5.03, 2.9, 0.3, lab, size=10.5, color=INK2)
text(s, 0.8, 6.8, 11.5, 0.3, "Dezembro de 2026", size=9.5, color=INK2)
footer(s, 1)

# ===========================================================================
# 2. roteiro
# ===========================================================================
s = content("Roteiro", 2)
blocks = [
    ("01", "Base e método", "A e B, séries 1985–2025, LULC, textura e covariáveis."),
    ("02", "Comportamento", "Estabilidade, saltos da C4a e relação com uso do solo."),
    ("03", "Anomalias", "Validação A×B, top 20 suspeitos/divergências/saltos/LULC 11."),
    ("04", "Contexto e síntese", "Covariáveis, LULC 11, sobreposição, zeros e recomendações."),
]
for i, (num, tit, desc) in enumerate(blocks):
    x = 0.6 + (i % 2) * 6.2
    y = 1.5 + (i // 2) * 2.45
    rect(s, x, y, 5.9, 2.0, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.3, y + 0.2, 1.0, 0.35, num, size=18, bold=True, color=BLUE)
    text(s, x + 0.3, y + 0.65, 5.3, 0.35, tit, size=15, bold=True, color=INK)
    text(s, x + 0.3, y + 1.1, 5.3, 0.7, desc, size=10, color=INK2)
callout(s, "A mesma lógica em todos os recortes: excluir zerados dos gráficos, "
           "reportá-los à parte e comparar A com B.", 0.6, 6.4, 12.1, 0.55, size=9.2)

# ===========================================================================
# 3. objetivo e definições
# ===========================================================================
s = content("Objetivo e definições", 3)
text(s, 0.6, 1.35, 5.9, 0.3, "Perguntas", size=11.5, bold=True, color=BLUE)
bullets(s, [
    "Onde e quando Col3, C4a e C4b divergem?",
    "Quais pontos têm comportamento estranho?",
    "Quais covariáveis e usos explicam esses pontos?",
    "Os padrões se repetem na segunda amostra?",
], 0.6, 1.75, 5.9, 2.3, size=10.5, gap=7)
text(s, 6.9, 1.35, 5.8, 0.3, "Definições", size=11.5, bold=True, color=BLUE)
bullets(s, [
    ("Suspeito:", " score = divergência + salto + zero + uso mascarado."),
    ("Divergência:", " máx−mín entre Col3/C4a/C4b em um ano."),
    ("Salto:", " variação ano a ano ≥20 t/ha."),
    ("Zero:", " alguma coleção igual a 0; máscara LULC 23/24/30."),
    ("Zerados:", " fora dos gráficos, reportados em CSV."),
], 6.9, 1.75, 5.8, 3.2, size=10.2, gap=7)
callout(s, "Os recortes de 20 são independentes entre si como ranking, mas podem "
           "conter os mesmos pontos — a sobreposição é analisada no slide 16.",
        0.6, 5.25, 12.1, 1.0, size=9.8)

# ===========================================================================
# 4. dados e métodos
# ===========================================================================
s = content("Dados e métodos", 4)
text(s, 0.6, 1.35, 5.9, 0.3, "Amostragem", size=11.5, bold=True, color=BLUE)
bullets(s, [
    "A: 1.500 pontos sorteados no Brasil (semente 2024).",
    "B: 1.500 novos, independentes, a ≥1 km dos pontos A (semente 2025).",
    "Total: 3.000 pontos; cada ponto é um pixel de 30 m.",
    "Séries: Col3 1985–2024; C4a/C4b 1985–2025.",
], 0.6, 1.75, 5.9, 2.6, size=10.3, gap=7)
text(s, 6.9, 1.35, 5.8, 0.3, "Variáveis e modelo", size=11.5, bold=True, color=BLUE)
bullets(s, [
    "Carbono: Col3, C4a e C4b.",
    "Uso: LULC anual de 1985 a 2025.",
    "Contexto: areia, silte, argila, textura, relevo, clima, bioma, distâncias.",
    "C4a/C4b treinados no GEE com o mesmo pipeline do script.js.",
], 6.9, 1.75, 5.8, 2.6, size=10.3, gap=7)
data = [["Amostra", "Pontos", "Série", "Variáveis"],
        ["A", "1.500", "1985–2025", "212"],
        ["B", "1.500", "1985–2025", "212"],
        ["Total", "3.000", "1985–2025", "213 (com origem)"]]
table(s, data, 0.6, 3.35, 6.0, [1.2, 1.2, 1.6, 2.0],
      row_h=0.36, font=9.0,
      aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 3)

callout(s, "Estoque 0–30 cm e comparações sempre no mesmo pixel. Zeros e pixels "
           "mascarados não entram nos gráficos; são auditados em separado.",
        0.6, 5.1, 12.1, 1.0, size=9.8)

# ===========================================================================
# 5. visão geral
# ===========================================================================
s = content("Visão geral: 3.000 pontos", 5)
text(s, 0.6, 1.2, 12.1, 0.25,
     "A: 1.500 já analisados · B: 1.500 novos · total 3.000.",
     size=9.5, color=INK2)
image_fit(s, "mapa_pontos_aleatorios_3000.png", 0.35, 1.55, 5.6, 5.2)
stat(s, 6.3, 1.45, "3.000", "pontos (A+B)")
stat(s, 9.4, 1.45, "131", "suspeitos")
stat(s, 6.3, 2.35, "107", "divergências")
stat(s, 9.4, 2.35, "84", "saltos")
stat(s, 6.3, 3.25, "21", "zeros")
stat(s, 9.4, 3.25, "16", "uso mascarado")
callout(s, "C4a é o valor alto em 82/107 divergências e responde por 69/84 saltos. "
           "LULC 11: 59/74 (79,7%) dos pontos são suspeitos.",
        6.3, 4.35, 6.4, 1.55, size=9.5)
text(s, 6.3, 6.08, 6.4, 0.4, "Mapa: azul = A (1.500); laranja = B (1.500).",
     size=8.0, color=INK2)

# ===========================================================================
# 6. comportamento do dataset
# ===========================================================================
s = content("Como o dataset se comporta", 6)
image_fit(s, "exploracao_series.png", 0.35, 1.3, 7.7, 4.7)
text(s, 8.35, 1.4, 4.4, 0.3, "O que os números mostram", size=11.5, bold=True, color=INK)
bullets(s, [
    "42 pontos sem Col3; 38 sem C4a/C4b.",
    "Séries constantes: 116 Col3 · 86 C4a · 103 C4b.",
    "Amplitude mediana 2–3 t/ha; P95 da C4a é 15 (Col3 7).",
    "Saltos ≥20: 14 Col3 · 40 C4a · 8 C4b.",
    "LULC 2024: floresta 41%, pastagem 20%, savana 12%, soja 5%.",
], 8.35, 1.8, 4.4, 3.9, size=9.2, gap=6)
callout(s, "A maior parte das séries é estável (amplitude mediana 2–3 t/ha). "
           "O problema está na cauda: a C4a tem 40 pontos com salto ≥20, "
           "contra 14 da Col3 e 8 da C4b.",
        0.6, 5.95, 12.1, 0.9, size=9.8)

# ===========================================================================
# 7. C4a saltos x uso
# ===========================================================================
s = content("C4a: degraus e uso do solo", 7)
image_fit(s, "exploracao_saltos.png", 0.35, 1.3, 8.0, 4.5)
text(s, 8.55, 1.4, 4.2, 0.3, "O que os números mostram", size=11.5, bold=True, color=INK)
bullets(s, [
    "40 pontos com salto ≥20 na C4a.",
    "Só 14/40 (35%) coincidem com mudança de LULC.",
    "26/40 (65%) ocorrem sem mudança de uso.",
    "LULC 11 no ano do salto: 21/40.",
    "Concentração em 2013–2014 e 2021–2022.",
], 8.55, 1.8, 4.2, 3.9, size=9.2, gap=6)
callout(s, "A C4a não está apenas seguindo o LULC: em 65% dos saltos o uso não mudou. "
           "O padrão sugere sensibilidade a NDVI/clima/contexto — áreas úmidas e baixas.",
        0.6, 5.95, 12.1, 0.9, size=9.8)

# ===========================================================================
# 8. validação A x B
# ===========================================================================
s = content("Validação: A × B", 8)
a = val.loc["A"]; b = val.loc["B"]
data = [["Métrica", "A (1.500)", "B (1.500)"],
        ["Suspeitos", f"{int(a['suspeitos'])} ({a['taxa_sus']:.1f}%)", f"{int(b['suspeitos'])} ({b['taxa_sus']:.1f}%)"],
        ["Divergências", str(int(a["divergencia"])), str(int(b["divergencia"]))],
        ["Saltos ≥20", str(int(a["salto"])), str(int(b["salto"]))],
        ["Zeros", str(int(a["zero"])), str(int(b["zero"]))],
        ["Uso mascarado", str(int(a["uso_mascarado"])), str(int(b["uso_mascarado"]))],
        ["LULC 11", f"{int(a['lulc11_sus'])}/{int(a['lulc11_n'])} ({a['lulc11_taxa']:.1f}%)",
         f"{int(b['lulc11_sus'])}/{int(b['lulc11_n'])} ({b['lulc11_taxa']:.1f}%)"]]
table(s, data, 0.6, 1.5, 6.2, [2.4, 1.9, 1.9], row_h=0.42, font=9.5,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER])
bullets(s, [
    "C4a é o valor alto em 39/54 (A) e 43/53 (B) das divergências.",
    "C4a responde por 37/47 (A) e 32/37 (B) dos saltos.",
    "Zeros: 11 (A) + 10 (B) = 21 — fora dos gráficos.",
    "LULC 11: 75,6% (A) e 84,8% (B) dos pontos são suspeitos.",
    "Os padrões se repetem; a amostra B valida a A.",
], 7.0, 1.55, 5.8, 3.9, size=9.6, gap=7)
callout(s, "A taxa de suspeitos (4,5% em A, 4,2% em B) e a dominância da C4a se repetem. "
           "Dos 21 zeros, 14 são LULC 24 e 2 LULC 30; 16 têm uso mascarado.",
        0.6, 5.55, 12.1, 1.0, size=9.8)

# ===========================================================================
# 9. relações com covariáveis
# ===========================================================================
s = content("O que está por trás das anomalias?", 9)
data = [["Covariável", "Não susp.", "Susp.", "SMD"]]
spec = [("elevation", "Elevação (m)", 1, 1),
        ("Distance_to_wetlands", "Dist. áreas úmidas (km)", 1000, 2),
        ("Distance_to_water", "Dist. água (km)", 1000, 1),
        ("silt_000_030cm", "Silte (%)", 1, 1),
        ("slope", "Declive (%)", 1, 1),
        ("cti", "CTI", 1, 1),
        ("Distance_to_sand", "Dist. areia (km)", 1000, 2),
        ("roughness", "Rugosidade", 1, 1)]
for key, label, div, nd in spec:
    r = rel3.loc[key]
    smd = f"{r['smd']:+.2f}".replace(".", ",").replace("-", "−")
    data.append([label, f"{r['media_nao']/div:.{nd}f}".replace(".", ","),
                 f"{r['media_suspeitos']/div:.{nd}f}".replace(".", ","), smd])
table(s, data, 0.6, 1.5, 6.0, [2.6, 1.2, 1.1, 1.1], row_h=0.38, font=8.8,
      aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER])
image_fit(s, "relacoes_anomalias_3000.png", 6.7, 1.35, 6.1, 3.5)
callout(s, "LULC 11 é variável diagnóstica, não input dos modelos: 59/74 (79,7%) "
           "dos pontos são suspeitos, contra 2,5% nos demais. No RF exploratório "
           "(AUC 0,93), distância a áreas úmidas, elevação e LULC 11 são os sinais "
           "mais fortes.",
        0.6, 5.15, 12.1, 1.0, size=9.8)

# ===========================================================================
# 10. anomalias por modelo (C4a x Col3, C4b x Col3)
# ===========================================================================
s = content("Anomalias por modelo: C4a × Col3 e C4b × Col3", 10)
text(s, 0.6, 1.2, 12.1, 0.3,
     "|C4x − Col3| ≥ 20 t/ha no pico · 2.979 pontos válidos "
     "(21 zerados/mascarados fora) · modelo dominante: C4a n = 156 · C4b n = 52.",
     size=8.6, color=INK2)

data = [["Modelo", "n", "Δ médio", "LULC 11*", "AUC"]]
for g in ["C4a", "C4b"]:
    rr = rmod.loc[g]
    dmed = f"{rr['vies_medio']:+.1f}".replace(".", ",").replace("-", "−")
    data.append([f"{g} × Col3", f"{int(rr['n'])}", dmed,
                 f"{rr['lulc11_pico_pct']:.1f}%".replace(".", ","),
                 f"{rr['auc']:.2f}".replace(".", ",")])
table(s, data, 8.1, 1.55, 4.6, [1.45, 0.55, 0.95, 0.9, 0.75],
      row_h=0.42, font=8.8,
      aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 4)

text(s, 8.1, 3.0, 4.6, 0.95,
     "Maiores desvios (≥20): C4a 188 (6,3%) · C4b 127 (4,3%)\n"
     "Ambos 107 · só C4b 20 · só C4a 81\n"
     "*Classe 11 no ano do pico; variável diagnóstica, não input.",
     size=8.2, color=INK2, spacing=1.1)

text(s, 8.1, 4.0, 4.6, 0.25, "Sinais mais fortes", size=9.4, bold=True, color=BLUE)
bullets(s, [
    "C4a: áreas úmidas, elevação, argila/areia e LULC 11 (diagn.).",
    "C4b: elevação, áreas úmidas, água e rugosidade.",
], 8.1, 4.3, 4.6, 1.0, size=8.6, gap=5)

image_fit(s, "relacoes_anomalias_por_modelo_3000.png", 0.6, 1.5, 7.2, 3.65)
text(s, 0.6, 4.82, 12.1, 0.42,
     "Inputs diferentes: C4a = 80 covariáveis (campoAlagadoAreaPantanosa; sem "
     "Distance_to_water/wetlands); C4b = 143 (Distance_to_water/wetlands, carry_* "
     "e máscaras). LULC 11 é variável diagnóstica, não input dos modelos.",
     size=7.4, color=INK2, spacing=1.05)
callout(s, "Os dois falham no mesmo ambiente baixo/úmido, por caminhos distintos: "
           "a C4a superestima (+37,5 t/ha) e é mais ligada a textura e áreas "
           "alagadas; a C4b, quando é o maior desvio, subestima (−15,3 t/ha) e é "
           "mais controlada pelo relevo. Distância a áreas úmidas é o sinal comum.",
        0.6, 5.45, 12.1, 0.95, size=9.6)

# ===========================================================================
# 11. LULC 11
# ===========================================================================
s = content("LULC 11: por que concentra suspeitos?", 11)
image_fit(s, "lulc11_taxa_AB.png", 0.6, 1.4, 5.4, 3.5)
bullets(s, [
    "A: 75,6% dos pontos em LULC 11 são suspeitos; B: 84,8%.",
    "Média de 0,0 km de áreas úmidas e 193 m de elevação.",
    "Top 20 LULC 11: divergência média 128 t/ha; salto 55 t/ha.",
    "C4a é a coleção alta em 20/20 desses pontos.",
    "Áreas baixas, planas e alagáveis — onde a C4a mais extrapola.",
], 6.4, 1.45, 6.3, 3.7, size=10.0, gap=8)
callout(s, "LULC 11 é o contexto mais recorrente das anomalias. A C4a reage de forma "
           "exagerada nesses ambientes; não é só uma questão de textura.",
        0.6, 5.35, 12.1, 1.0, size=10.0)

# ===========================================================================
# 12. top 20 suspeitos
# ===========================================================================
s = content("Top 20 suspeitos (A+B, sem zerados)", 12)
text(s, 0.6, 1.2, 12.1, 0.2,
     "A 8 · B 12 · score = divergência + salto + zero + uso mascarado.",
     size=8.5, color=INK2)
data = [["#", "Ponto", "UF", "Origem", "Score", "Máx. div. (ano)",
         "Salto (coleção/ano)", "LULC", "Flags"]]
for _, r in top_sus.iterrows():
    data.append([str(int(r["rank"])), r["pid"], r["uf"], r["origem"],
                 f"{r['score']:.1f}", f"{r['max_div']:.0f} ({int(r['div_year'])})",
                 f"{r['max_jump']:.0f} {r['jump_col']} ({int(r['jump_year'])})",
                 lulc_ref(r), sf(r["flags"])])
table(s, data, 0.6, 1.42, 12.1,
      [0.3, 0.85, 0.4, 0.55, 0.6, 1.35, 1.7, 0.5, 5.85],
      row_h=0.26, font=7.0,
      aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
              PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER,
              PP_ALIGN.LEFT])
text(s, 0.6, 6.9, 12.1, 0.18, "C4a é a coleção alta em 19/20 e a que salta em 18/20.",
     size=7.2, color=INK2)

# ===========================================================================
# 13. séries dos 20
# ===========================================================================
s = content("Séries dos 20 suspeitos", 13)
image_fit(s, "top20_suspeitos_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "C4a (laranja) domina; Col3 (azul) e C4b (verde) ficam estáveis. "
           "Faixas de fundo = uso e cobertura no ano; a maioria está em LULC 11, "
           "baixa elevação e perto de áreas úmidas.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 14. séries dos suspeitos 21–40
# ===========================================================================
s = content("Séries dos suspeitos 21–40", 14)
image_fit(s, "top20_suspeitos_2_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Segunda metade do ranking de suspeitos (21–40). C4a (laranja) segue "
           "dominante; faixas de fundo = uso e cobertura no ano. Compare com os 20 primeiros.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 15. top 20 divergências
# ===========================================================================
s = content("Top 20 divergências", 15)
text(s, 0.6, 1.2, 12.1, 0.2,
     "Maior diferença entre a coleção alta e a baixa, em qualquer ano · sem zerados.",
     size=8.5, color=INK2)
data = [["#", "Ponto", "UF", "Origem", "Máx. div.", "Ano", "Alta", "Baixa", "LULC", "Flags"]]
for _, r in top_div.iterrows():
    data.append([str(int(r["rank"])), r["pid"], r["uf"], r["origem"],
                 f"{r['max_div']:.0f}", str(int(r["div_year"])), r["div_hi"],
                 r["div_lo"], lulc_ref(r), sf(r["flags"])])
table(s, data, 0.6, 1.42, 12.1,
      [0.3, 0.9, 0.4, 0.55, 0.9, 0.5, 0.55, 0.55, 0.5, 6.95],
      row_h=0.26, font=7.0,
      aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
              PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
              PP_ALIGN.CENTER, PP_ALIGN.LEFT])
text(s, 0.6, 6.9, 12.1, 0.18,
     "C4a é a coleção alta em 20/20; a baixa é quase sempre C4b ou Col3.",
     size=7.2, color=INK2)

# ===========================================================================
# 16. séries das divergências
# ===========================================================================
s = content("Séries das 20 divergências", 16)
image_fit(s, "top20_divergencias_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Linha vertical = ano da maior divergência. C4a (laranja) é a coleção alta "
           "em 20/20; Col3 e C4b ficam estáveis. Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 17. séries das divergências 21–40
# ===========================================================================
s = content("Séries das divergências 21–40", 17)
image_fit(s, "top20_divergencias_2_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Segunda metade do ranking de divergências (21–40). Linha vertical = ano "
           "da maior divergência; C4a (laranja) segue dominante. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 18. top 20 saltos
# ===========================================================================
s = content("Top 20 saltos", 18)
text(s, 0.6, 1.2, 12.1, 0.2, "Maior variação ano a ano · sem zerados.",
     size=8.5, color=INK2)
data = [["#", "Ponto", "UF", "Origem", "Salto", "Coleção", "Ano", "LULC", "Flags"]]
for _, r in top_jump.iterrows():
    data.append([str(int(r["rank"])), r["pid"], r["uf"], r["origem"],
                 f"{r['max_jump']:.0f}", r["jump_col"], str(int(r["jump_year"])),
                 lulc_ref(r), sf(r["flags"])])
table(s, data, 0.6, 1.42, 12.1,
      [0.3, 0.9, 0.4, 0.55, 0.9, 0.65, 0.5, 0.5, 7.4],
      row_h=0.26, font=7.0,
      aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
              PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
              PP_ALIGN.LEFT])
text(s, 0.6, 6.9, 12.1, 0.18, "C4a responde por 19/20 dos maiores saltos.",
     size=7.2, color=INK2)

# ===========================================================================
# 19. séries dos saltos
# ===========================================================================
s = content("Séries dos 20 saltos", 19)
image_fit(s, "top20_saltos_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Linha vertical = ano do maior salto. C4a responde por 19/20; "
           "os casos se espalham por 1991–2023, com vários em 2013–2014. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 20. séries dos saltos 21–40
# ===========================================================================
s = content("Séries dos saltos 21–40", 20)
image_fit(s, "top20_saltos_2_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Segunda metade do ranking de saltos (21–40). Linha vertical = ano do "
           "maior salto; C4a (laranja) segue dominante. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 21. 20 em LULC 11
# ===========================================================================
s = content("20 pontos em LULC 11", 21)
text(s, 0.6, 1.2, 12.1, 0.2,
     "Campo alagado/úmido no ano da divergência · sem zerados · A 9 · B 11.",
     size=8.5, color=INK2)
data = [["#", "Ponto", "UF", "Origem", "Score", "Máx. div.", "Salto", "Bioma", "Flags"]]
for _, r in top_l11.iterrows():
    data.append([str(int(r["rank"])), r["pid"], r["uf"], r["origem"],
                 f"{r['score']:.1f}", f"{r['max_div']:.0f}", f"{r['max_jump']:.0f}",
                 r["bioma"], sf(r["flags"])])
table(s, data, 0.6, 1.42, 12.1,
      [0.3, 0.9, 0.4, 0.55, 0.6, 0.9, 0.9, 1.3, 6.25],
      row_h=0.26, font=7.0,
      aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
              PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT,
              PP_ALIGN.LEFT])
text(s, 0.6, 6.9, 12.1, 0.18,
     "C4a é a coleção alta em 20/20 e a que salta em 19/20.",
     size=7.2, color=INK2)

# ===========================================================================
# 22. séries dos 20 em LULC 11
# ===========================================================================
s = content("Séries dos 20 em LULC 11", 22)
image_fit(s, "top20_lulc11_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Faixas de fundo = uso e cobertura no ano; o verde-azulado é LULC 11. "
           "C4a é a coleção alta em 20/20; as áreas alagadas/úmidas são o contexto recorrente.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 23. séries 21–40 em LULC 11
# ===========================================================================
s = content("Séries 21–40 em LULC 11", 23)
image_fit(s, "top20_lulc11_2_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Segunda metade dos pontos em LULC 11 (21–40). Faixas de fundo = uso e "
           "cobertura no ano; o verde-azulado é LULC 11. "
           "C4a segue como a coleção alta na maioria.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 24. suspeitos fora do LULC 11 predominante
# ===========================================================================
s = content("20 suspeitos fora do LULC 11 predominante", 24)
image_fit(s, "top20_suspeitos_nao11_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "LULC 11 em menos de 50% dos anos; ranking por score. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 25. divergências fora do LULC 11 predominante
# ===========================================================================
s = content("20 divergências fora do LULC 11 predominante", 25)
image_fit(s, "top20_divergencias_nao11_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "LULC 11 em menos de 50% dos anos; ranking por divergência. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 26. saltos fora do LULC 11 predominante
# ===========================================================================
s = content("20 saltos fora do LULC 11 predominante", 26)
image_fit(s, "top20_saltos_nao11_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "LULC 11 em menos de 50% dos anos; ranking por salto. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 27. LULC 11 pontual, não predominante
# ===========================================================================
s = content("LULC 11 pontual: 20 pontos não predominantes", 27)
image_fit(s, "top20_lulc11_nao11_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "LULC 11 no ano da divergência ou do salto, mas em menos de 50% dos anos. "
           "Faixas de fundo = uso e cobertura no ano.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 28. sobreposição
# ===========================================================================
s = content("Os recortes se sobrepõem", 28)
image_fit(s, "top20_sobreposicao.png", 0.6, 1.4, 5.0, 3.5)
data = [["Conjunto", "n", "A", "B", "Score", "Div.", "Salto"]]
for _, r in resumo20.iterrows():
    data.append([r["conjunto"], str(int(r["n"])), str(int(r["A"])), str(int(r["B"])),
                 f"{r['score_medio']:.1f}", f"{r['div_media']:.0f}",
                 f"{r['salto_medio']:.0f}"])
table(s, data, 5.9, 1.4, 6.7, [1.9, 0.5, 0.5, 0.5, 0.8, 1.0, 1.0],
      row_h=0.36, font=8.5,
      aligns=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * 6)
bullets(s, [
    "37 pontos únicos nos quatro recortes de 20.",
    "14 em 1 conjunto · 7 em 2 · 12 em 3 · 4 em todos os quatro.",
    "Os mesmos pontos acumulam suspeita, divergência, salto e LULC 11.",
], 5.9, 3.5, 6.7, 2.0, size=9.5, gap=6)
callout(s, "Os recortes não são independentes: a C4a é o eixo comum. "
           "Poucos pontos explicam a maior parte do comportamento estranho.",
        0.6, 5.55, 12.1, 0.9, size=10.0)

# ===========================================================================
# 29. zerados
# ===========================================================================
s = content("Zerados: informe separado", 29)
text(s, 0.6, 1.2, 12.1, 0.2, "21 pontos com zero em alguma coleção · fora dos gráficos.",
     size=8.5, color=INK2)
data = [["#", "Ponto", "LULC 2024", "n_zero", "Motivo"]]
for i, (_, r) in enumerate(zerados.iterrows(), start=1):
    data.append([str(i), r["pid"],
                 str(int(r["LULC_2024"])) if pd.notna(r["LULC_2024"]) else "—",
                 str(int(r["n_zero"])), sf(r["flags"])])
table(s, data, 0.6, 1.42, 7.4, [0.35, 0.95, 0.8, 0.7, 4.6],
      row_h=0.24, font=6.9,
      aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER,
              PP_ALIGN.CENTER, PP_ALIGN.LEFT])
bullets(s, [
    "21 no total: 11 em A e 10 em B.",
    "14 em LULC 24 (urbano), 2 em LULC 30 (mineração), 2 em LULC 4.",
    "1 em LULC 3, 1 em LULC 21 e 1 em LULC 29.",
    "16 têm uso mascarado (LULC 23/24/30).",
    "Detalhes completos em pontos_zerados_3000.csv.",
], 8.3, 1.45, 4.3, 3.4, size=9.3, gap=6)

# ===========================================================================
# 30. séries dos zerados
# ===========================================================================
s = content("Zerados: séries", 30)
image_fit(s, "zerados_series_3000.png", 0.3, 1.2, 12.7, 5.05)
callout(s, "Faixas vermelhas = anos com zero. 14 dos 21 são LULC 24 (urbano), "
           "2 LULC 30 (mineração) e 16 têm uso mascarado. Fora dos demais gráficos.",
        0.3, 6.35, 12.7, 0.6, size=9.2)

# ===========================================================================
# 31. síntese
# ===========================================================================
s = content("Síntese", 31)
bullets(s, [
    "3.000 pontos: 131 suspeitos (4,4%) — A 68, B 63.",
    "C4a domina divergências e saltos nas duas amostras.",
    "Por modelo: C4a superestima (+37,5 t/ha) e é mais ligada a textura e LULC 11 (diagnóstico); C4b subestima (−15,3) e é mais controlada pelo relevo.",
    "Top 20: C4a é a coleção alta em 19/20 (suspeitos), 20/20 (divergências) e 20/20 (LULC 11).",
    "LULC 11: 75,6% (A) e 84,8% (B) dos pontos são suspeitos; áreas baixas e próximas de wetlands.",
    "Os recortes se sobrepõem: 37 pontos únicos; 4 aparecem em todos os quatro.",
    "21 zeros (urbano/mineração), reportados fora dos gráficos.",
], 0.6, 1.45, 7.2, 2.8, size=11.2, gap=9)
for i, (n, lab) in enumerate([("131", "suspeitos"), ("107", "divergências"),
                              ("84", "saltos"), ("21", "zeros")]):
    x = 0.6 + i * 1.7
    rect(s, x, 4.25, 1.55, 0.8, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x + 0.1, 4.32, 1.4, 0.35, n, size=18, bold=True, color=BLUE)
    text(s, x + 0.1, 4.72, 1.4, 0.2, lab, size=8, color=INK2)
rect(s, 8.1, 1.45, 4.6, 3.3, PALE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 8.4, 1.65, 4.0, 0.3, "Mensagem central", size=12, bold=True, color=RED)
text(s, 8.4, 2.05, 4.0, 2.4,
     "A C4a não é instável de forma aleatória: ela extrapola em áreas baixas, "
     "planas e alagáveis (classe 11), onde as covariáveis do modelo não explicam os degraus.",
     size=11.0, color=INK, spacing=1.15)

# ===========================================================================
# 32. recomendações e limitações
# ===========================================================================
s = content("Recomendações e limitações", 32)
text(s, 0.6, 1.35, 5.9, 0.3, "Recomendações", size=11.5, bold=True, color=BLUE)
bullets(s, [
    "Restringir/estabilizar a C4a em LULC 11 e áreas baixas/úmidas.",
    "Usar C4b como referência mais estável nesses ambientes.",
    "Investigar NDVI/EVI2 nos degraus de 2013–2014 e 2021–2022.",
    "Manter zeros como máscara, nunca como 0 t/ha.",
    "Revisar as coordenadas da Fazenda Rotta (20 pontos no mesmo pixel).",
], 0.6, 1.75, 5.9, 3.4, size=10.0, gap=8)
text(s, 6.9, 1.35, 5.8, 0.3, "Limitações", size=11.5, bold=True, color=BLUE)
bullets(s, [
    "Amostra aleatória de 3.000 pixels; não representa todos os usos.",
    "B com ≥1 km de A; independência espacial parcial.",
    "0–30 cm tratado como estoque; sem separar camadas.",
    "Covariáveis estáticas + flags de LULC (diagnóstico); NDVI/EVI2 não exportados.",
    "C4a e C4b usam 80 vs 143 covariáveis; diferenças de input afetam a comparação.",
    "Modelo exploratório: associação não é causalidade.",
], 6.9, 1.75, 5.8, 3.4, size=9.6, gap=7)
callout(s, "O diagnóstico é robusto entre A e B, mas a causa dos degraus da C4a "
           "ainda precisa ser confirmada com NDVI/clima e uma revisão do treino.",
        0.6, 5.45, 12.1, 0.95, size=9.8)

# ===========================================================================
# 33. arquivos
# ===========================================================================
s = content("Arquivos e reprodutibilidade", 33)
text(s, 0.6, 1.35, 5.9, 0.3, "Dados", size=12, bold=True, color=BLUE)
bullets(s, [
    "pontos_aleatorios_3000.csv",
    "pontos_aleatorios_3000_series.csv",
    "anomalias_3000_enriquecido.csv",
    "anomalias_por_modelo_3000.csv",
    "pontos_zerados_3000.csv",
], 0.6, 1.75, 5.9, 2.0, size=9.8, gap=5)
text(s, 6.9, 1.35, 5.8, 0.3, "Resultados", size=12, bold=True, color=BLUE)
bullets(s, [
    "top20_*.csv: 1–20, 21–40 e *_nao11",
    "top20_resumo.csv · validacao_A_vs_B.csv",
    "top20_suspeitos[_2]_3000.png",
    "top20_divergencias[_2]_3000.png · top20_saltos[_2]_3000.png",
    "top20_lulc11[_2]_3000.png",
    "top20_*_nao11_3000.png · top20_sobreposicao.png",
    "lulc11_taxa_AB.png · exploracao_series/saltos.png",
    "resumo/relacoes/importancia_por_modelo_3000.csv",
    "relacoes_anomalias_por_modelo_3000.png",
], 6.9, 1.75, 5.8, 2.1, size=8.8, gap=4)
text(s, 0.6, 3.9, 5.9, 0.3, "Scripts", size=12, bold=True, color=BLUE)
bullets(s, [
    "gerar_script_aleatorios.py · script_aleatorios_1500_b.js",
    "analisar_aleatorios.py · explorar_covariaveis.py",
    "explorar_por_modelo.py · explorar_series.py · selecionar_top20.py",
    "gerar_ppt_analise2_final.py",
], 0.6, 4.3, 12.1, 1.4, size=9.8, gap=5)
callout(s, "Base: 3.000 pontos (A 1.500 + B 1.500) · 0–30 cm · 1985–2025 · "
           "projeto GEE cardosomvs. Zeros fora dos gráficos e auditados em CSV.",
        0.6, 6.1, 12.1, 0.7, size=9.5)

prs.save("Analise_2_Pontos_Aleatorios.pptx")
print("salvo: Analise_2_Pontos_Aleatorios.pptx")
