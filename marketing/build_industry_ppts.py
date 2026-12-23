"""
Generates:
  1. gcp25_ALL_industries.pptx  — all 21 industries, one slide per industry
  2. gcp25_pair_01_*.pptx ... gcp25_pair_11_*.pptx  — 2 industries per PPT

Run: python build_industry_ppts.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data import STORIES

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ── Palette ───────────────────────────────────────────────────────────────────
C = {
    "blue_dark":  RGBColor(0x0d, 0x47, 0xa1),
    "blue_mid":   RGBColor(0x1a, 0x73, 0xe8),
    "blue_light": RGBColor(0xe8, 0xf0, 0xfe),
    "green":      RGBColor(0x1e, 0x8e, 0x3e),
    "green_bg":   RGBColor(0xe6, 0xf4, 0xea),
    "red":        RGBColor(0xc5, 0x22, 0x1f),
    "red_bg":     RGBColor(0xfc, 0xe8, 0xe6),
    "amber":      RGBColor(0xb0, 0x60, 0x00),
    "amber_bg":   RGBColor(0xfe, 0xf7, 0xe0),
    "purple":     RGBColor(0x6a, 0x1b, 0x9a),
    "purple_bg":  RGBColor(0xf3, 0xe5, 0xf5),
    "white":      RGBColor(0xff, 0xff, 0xff),
    "grey_dark":  RGBColor(0x20, 0x21, 0x24),
    "grey_mid":   RGBColor(0x5f, 0x63, 0x68),
    "grey_light": RGBColor(0xf8, 0xfa, 0xff),
    "grey_line":  RGBColor(0xe0, 0xe4, 0xeb),
}

ROI_BADGE = {
    "Cost Reduction":        (C["red"],    C["red_bg"]),
    "Productivity":          (C["green"],  C["green_bg"]),
    "Operational Efficiency":(C["blue_mid"], C["blue_light"]),
    "Revenue Growth":        (C["amber"],  C["amber_bg"]),
}

IND_COLORS = {
    "Automotive & EV":               RGBColor(0x0d,0x47,0xa1),
    "Banking & Finance":             RGBColor(0x00,0x60,0x64),
    "Beauty & Consumer Goods":       RGBColor(0x88,0x00,0x4f),
    "Customer Experience Technology":RGBColor(0x6a,0x1b,0x9a),
    "Data & Analytics Services":     RGBColor(0x1b,0x5e,0x20),
    "Data Center & Infrastructure":  RGBColor(0x37,0x47,0x4f),
    "E-Commerce & Marketplace":      RGBColor(0xe6,0x57,0x00),
    "E-Commerce & Retail":           RGBColor(0xbf,0x36,0x0c),
    "Energy & Utilities":            RGBColor(0x1a,0x73,0xe8),
    "Financial Services":            RGBColor(0x00,0x4d,0x40),
    "Food & Beverage":               RGBColor(0x33,0x69,0x1d),
    "Food Distribution":             RGBColor(0x49,0x5c,0x26),
    "Government & Public Sector":    RGBColor(0x0d,0x47,0xa1),
    "Healthcare IT":                 RGBColor(0xb7,0x1c,0x1c),
    "Industrial & Engineering":      RGBColor(0x4a,0x14,0x8c),
    "Manufacturing & Forestry":      RGBColor(0x1b,0x5e,0x20),
    "Media & Entertainment":         RGBColor(0x88,0x00,0x4f),
    "Retail & Home Improvement":     RGBColor(0xe6,0x57,0x00),
    "Sports & Commerce":             RGBColor(0x0d,0x47,0xa1),
    "Telecommunications":            RGBColor(0x00,0x60,0x64),
    "Telecommunications & Technology":RGBColor(0x00,0x57,0x8a),
}

W = Inches(13.33)
H = Inches(7.5)

# ── Low-level helpers ─────────────────────────────────────────────────────────
def blank_prs():
    p = Presentation()
    p.slide_width  = W
    p.slide_height = H
    return p

def blank_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])

def rect(sl, l, t, w, h, fill=None, lc=None, lw=Pt(0)):
    s = sl.shapes.add_shape(1, l, t, w, h)
    s.line.width = lw
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    else:
        s.fill.background()
    if lc:
        s.line.color.rgb = lc; s.line.width = lw or Pt(1)
    else:
        s.line.fill.background()
    return s

def txt(sl, text, l, t, w, h, size=11, bold=False, color=None,
        align=PP_ALIGN.LEFT, italic=False, wrap=True):
    color = color or C["grey_dark"]
    tb = sl.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = wrap
    p  = tf.paragraphs[0]; p.alignment = align
    r  = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.italic = italic
    return tb

# ── Reusable slide builders ───────────────────────────────────────────────────
def title_slide(prs, main, sub, pill_tags=None):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, fill=C["blue_dark"])
    rect(sl, 0, Inches(5.6), W, Inches(1.9), fill=C["blue_mid"])
    txt(sl, main, Inches(0.8), Inches(1.0), Inches(11.7), Inches(1.4),
        size=38, bold=True, color=C["white"], align=PP_ALIGN.CENTER)
    txt(sl, sub,  Inches(0.8), Inches(2.6), Inches(11.7), Inches(0.6),
        size=15, color=RGBColor(0xc5,0xd8,0xfd), align=PP_ALIGN.CENTER)
    if pill_tags:
        gap = Inches(13.0) / max(len(pill_tags), 1)
        for i, tag in enumerate(pill_tags):
            x = Inches(0.15) + i * gap
            rect(sl, x, Inches(3.5), gap - Inches(0.1), Inches(0.42),
                 fill=C["blue_mid"])
            txt(sl, tag, x + Inches(0.05), Inches(3.52),
                gap - Inches(0.2), Inches(0.38),
                size=10, bold=True, color=C["white"], align=PP_ALIGN.CENTER)
    txt(sl, "Industry AI · Gen AI ROI Stories · 2026",
        Inches(0.6), Inches(5.9), Inches(12), Inches(0.4),
        size=10, color=C["white"], align=PP_ALIGN.CENTER, italic=True)
    return sl

def industry_slide(prs, industry, stories_in_ind, slide_num=None, total=None):
    """One slide per industry — up to 6 story cards in a 3×2 grid."""
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, fill=C["grey_light"])

    ind_color = IND_COLORS.get(industry, C["blue_dark"])
    hh = Inches(1.3)
    rect(sl, 0, 0, W, hh, fill=ind_color)
    txt(sl, industry.upper(), Inches(0.5), Inches(0.12), Inches(10), Inches(0.5),
        size=11, bold=True, color=RGBColor(0xc5,0xd8,0xfd), align=PP_ALIGN.LEFT)
    story_count = len(stories_in_ind)
    txt(sl, f"{story_count} {'story' if story_count==1 else 'stories'}",
        Inches(10.5), Inches(0.12), Inches(2.5), Inches(0.5),
        size=11, color=RGBColor(0xc5,0xd8,0xfd), align=PP_ALIGN.RIGHT)
    txt(sl, industry, Inches(0.5), Inches(0.55), Inches(12), Inches(0.65),
        size=28, bold=True, color=C["white"])

    # Story cards — max 6 (3 cols × 2 rows)
    cols = min(3, story_count)
    rows = -(-story_count // cols)  # ceiling div
    cw = Inches(12.9) / cols
    ch = Inches(5.85) / max(rows, 1)
    card_pad = Inches(0.08)

    for idx, s in enumerate(stories_in_ind[:6]):
        col_i = idx % cols
        row_i = idx // cols
        cx = Inches(0.2) + col_i * cw
        cy = hh + Inches(0.15) + row_i * ch

        badge_color, badge_bg = ROI_BADGE.get(s["roi_category"],
                                              (C["grey_mid"], C["grey_light"]))

        rect(sl, cx+card_pad, cy+card_pad,
             cw - card_pad*2, ch - card_pad*2,
             fill=C["white"], lc=C["grey_line"], lw=Pt(0.75))
        rect(sl, cx+card_pad, cy+card_pad,
             cw - card_pad*2, Inches(0.07), fill=ind_color)

        # Company name
        txt(sl, s["company"],
            cx+card_pad+Inches(0.15), cy+card_pad+Inches(0.12),
            cw - Inches(0.5), Inches(0.38),
            size=13, bold=True, color=C["grey_dark"])

        # ROI badge
        bw = Inches(1.9); bh = Inches(0.26)
        bx = cx + cw - card_pad - bw - Inches(0.1)
        by = cy + card_pad + Inches(0.12)
        rect(sl, bx, by, bw, bh, fill=badge_bg)
        txt(sl, s["roi_category"], bx, by, bw, bh,
            size=8, bold=True, color=badge_color, align=PP_ALIGN.CENTER)

        # Use case
        txt(sl, s["use_case"],
            cx+card_pad+Inches(0.15), cy+card_pad+Inches(0.52),
            cw - Inches(0.4), Inches(0.32),
            size=9.5, color=C["grey_mid"], italic=True)

        # ROI headline — main value
        txt(sl, s["roi_headline"],
            cx+card_pad+Inches(0.15), cy+card_pad+Inches(0.88),
            cw - Inches(0.4), ch - Inches(1.1),
            size=11, bold=False, color=C["grey_dark"], wrap=True)

    # slide number
    if slide_num and total:
        txt(sl, f"{slide_num} / {total}",
            Inches(12.3), Inches(7.1), Inches(0.9), Inches(0.3),
            size=8, color=C["grey_mid"], align=PP_ALIGN.RIGHT)
    return sl

def summary_slide(prs, industries_shown, total_stories):
    sl = blank_slide(prs)
    rect(sl, 0, 0, W, H, fill=C["blue_dark"])
    txt(sl, "Summary", Inches(0.6), Inches(0.3), Inches(12), Inches(0.6),
        size=28, bold=True, color=C["white"])

    stats = [
        (str(total_stories), "Stories"),
        (str(len(industries_shown)), "Industries"),
        ("4", "ROI Categories"),
        ("12+", "Countries"),
    ]
    for i, (n, l) in enumerate(stats):
        x = Inches(0.4 + i * 3.2)
        rect(sl, x, Inches(1.1), Inches(2.9), Inches(1.5),
             fill=C["blue_mid"])
        txt(sl, n, x, Inches(1.2), Inches(2.9), Inches(0.9),
            size=36, bold=True, color=C["white"], align=PP_ALIGN.CENTER)
        txt(sl, l, x, Inches(2.1), Inches(2.9), Inches(0.4),
            size=11, color=RGBColor(0xc5,0xd8,0xfd), align=PP_ALIGN.CENTER)

    # List all industries in 2 columns
    txt(sl, "Industries Covered", Inches(0.6), Inches(2.9), Inches(6), Inches(0.4),
        size=13, bold=True, color=C["white"])
    half = len(industries_shown) // 2 + len(industries_shown) % 2
    for i, ind in enumerate(industries_shown):
        col = i // half
        row = i  % half
        txt(sl, f"• {ind}",
            Inches(0.6 + col*6.4), Inches(3.4 + row*0.37),
            Inches(6.0), Inches(0.35),
            size=10, color=RGBColor(0xc5,0xd8,0xfd))
    return sl

# ── Build data structures ─────────────────────────────────────────────────────
from collections import OrderedDict

def group_by_industry(stories):
    d = OrderedDict()
    for s in stories:
        d.setdefault(s["industry"], []).append(s)
    return d

grouped = group_by_industry(STORIES)
industries = list(grouped.keys())   # 21 industries in natural order

# ── 1. ALL-INDUSTRIES PPT ─────────────────────────────────────────────────────
print("Building: gcp25_ALL_industries.pptx ...")
prs = blank_prs()

total_slides = 1 + len(industries) + 1   # title + industry slides + summary

title_slide(prs,
    "Industry AI — Gen AI ROI Stories",
    "25 verified enterprise ROI stories across 21 industries",
    pill_tags=["21 Industries", "25 Stories", "4 ROI Categories", "12+ Countries", "Cloud Agnostic"])

for i, ind in enumerate(industries, start=2):
    industry_slide(prs, ind, grouped[ind], slide_num=i, total=total_slides)

summary_slide(prs, industries, len(STORIES))

out = os.path.join(os.path.dirname(__file__), "gcp25_ALL_industries.pptx")
prs.save(out)
print(f"  Saved: {out}  ({len(prs.slides)} slides)")

# ── 2. PAIR PPTs (2 industries each) ─────────────────────────────────────────
pairs = []
for i in range(0, len(industries), 2):
    pairs.append(industries[i:i+2])

print(f"\nBuilding {len(pairs)} pair PPTs ...")

for pi, pair in enumerate(pairs, start=1):
    ind1 = pair[0]
    ind2 = pair[1] if len(pair) > 1 else None

    slug1 = ind1.replace(" & ", "_").replace(" ", "_").replace("/", "").lower()
    slug2 = ind2.replace(" & ", "_").replace(" ", "_").replace("/", "").lower() if ind2 else "only"

    fname = f"gcp25_pair_{pi:02d}_{slug1}__{slug2}.pptx"
    prs2 = blank_prs()

    sub = f"{ind1}  +  {ind2}" if ind2 else ind1
    pills = [ind1] + ([ind2] if ind2 else [])
    title_slide(prs2, "Industry AI — Gen AI ROI Stories", sub, pill_tags=pills)

    pair_stories = grouped[ind1] + (grouped[ind2] if ind2 else [])
    total2 = 1 + len(pair) + 1

    industry_slide(prs2, ind1, grouped[ind1], slide_num=2, total=total2)
    if ind2:
        industry_slide(prs2, ind2, grouped[ind2], slide_num=3, total=total2)

    summary_slide(prs2, [ind1] + ([ind2] if ind2 else []), len(pair_stories))

    out2 = os.path.join(os.path.dirname(__file__), fname)
    prs2.save(out2)
    print(f"  [{pi:02d}] {fname}  ({len(prs2.slides)} slides)")

print("\nDone. All PPTs saved to marketing/")
