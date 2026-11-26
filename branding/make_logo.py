#!/usr/bin/env python3
"""Génère les logos Etichack Desk (SVG + PNG) pour le fork de GLPI.

Usage : python3 make_logo.py <dossier public/pics du fork>
Texte converti en tracés (fontTools) : les SVG n'ont besoin d'aucune police.
"""
import os
import subprocess
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/"
NAVY = "#0f2a3d"
TEAL = "#14b8a6"
TEAL_DARK = "#0e7490"
GREY = "#6b7280"
WHITE = "#ffffff"


def text_path(text, font_file, size, x, y, tracking=0.0):
    """Retourne (d, largeur) : tracé SVG du texte, ligne de base en (x, y)."""
    font = TTFont(FONT_DIR + font_file)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(gs)
    cursor = 0.0
    for ch in text:
        g = cmap[ord(ch)]
        tp = TransformPen(pen, (scale, 0, 0, -scale, x + cursor, y))
        gs[g].draw(tp)
        cursor += gs[g].width * scale + tracking
    return pen.getCommands(), cursor - tracking


def width_of(text, font_file, size, tracking=0.0):
    return text_path(text, font_file, size, 0, 0, tracking)[1]


def shield(x, y, h, uid):
    """Bouclier (largeur = 0.82 h) avec une invite de terminal >_ blanche."""
    w = 0.82 * h
    s = h / 100.0

    def p(px, py):
        return f"{x + px * s:.2f},{y + py * s:.2f}"

    W = w / s  # largeur en unités 0..100
    d = (
        f"M{p(W / 2, 0)} "
        f"C{p(W * 0.70, 7)} {p(W * 0.86, 10)} {p(W, 11)} "
        f"L{p(W, 46)} "
        f"C{p(W, 72)} {p(W * 0.78, 90)} {p(W / 2, 100)} "
        f"C{p(W * 0.22, 90)} {p(0, 72)} {p(0, 46)} "
        f"L{p(0, 11)} "
        f"C{p(W * 0.14, 10)} {p(W * 0.30, 7)} {p(W / 2, 0)} Z"
    )
    sw = 9 * s
    chevron = f"M{p(W * 0.22, 32)} L{p(W * 0.44, 49)} L{p(W * 0.22, 66)}"
    underscore = f"M{p(W * 0.52, 68)} L{p(W * 0.78, 68)}"
    return (
        f'<defs><linearGradient id="g{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{TEAL_DARK}"/>'
        f"</linearGradient></defs>"
        f'<path d="{d}" fill="url(#g{uid})"/>'
        f'<path d="{chevron}" fill="none" stroke="{WHITE}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{underscore}" fill="none" stroke="{WHITE}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round"/>'
    ), w


def full_logo(text_color, uid):
    """Logo horizontal, viewBox 200x110 (ratio des logos GLPI 100x55 / 250x138)."""
    VW, VH = 200, 110
    sh, sw = shield(4, 17, 76, uid)
    tx = 4 + sw + 9
    avail = VW - tx - 4
    size1 = 40
    while width_of("etichack", "FiraSans-ExtraBold.ttf", size1) > avail:
        size1 -= 0.5
    d1, w1 = text_path("etichack", "FiraSans-ExtraBold.ttf", size1, tx, 58)
    size2 = 22
    track = 0
    w2 = width_of("DESK", "FiraSans-Bold.ttf", size2)
    track = (w1 - w2) / 3  # « DESK » justifié sur la largeur de « etichack »
    d2, _ = text_path("DESK", "FiraSans-Bold.ttf", size2, tx + 1, 86, track)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}">'
        f"{sh}"
        f'<path d="{d1}" fill="{text_color}"/>'
        f'<path d="{d2}" fill="{TEAL}"/>'
        f"</svg>"
    )


def mark(uid):
    sh, w = shield(0, 0, 100, uid)
    pad = (100 - w) / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad - 6:.2f} -6 112 112">{sh}</svg>'
    )


def stacked(uid):
    """Logo carré (265x265) : bouclier + wordmark dessous."""
    sh, w = shield(0, 0, 130, uid)
    size1 = 52
    w1 = width_of("etichack", "FiraSans-ExtraBold.ttf", size1)
    VW = 265
    sx = (VW - w) / 2
    sh, _ = shield(sx, 22, 130, uid)
    tx = (VW - w1) / 2
    d1, _ = text_path("etichack", "FiraSans-ExtraBold.ttf", size1, tx, 205)
    w2 = width_of("DESK", "FiraSans-Bold.ttf", 28)
    track = (w1 - w2) / 3
    d2, _ = text_path("DESK", "FiraSans-Bold.ttf", 28, tx + 1, 243, track)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VW}">{sh}'
        f'<path d="{d1}" fill="{NAVY}"/><path d="{d2}" fill="{TEAL}"/></svg>'
    )


def render(svg_file, png_file, w, h):
    subprocess.run(
        ["rsvg-convert", "-w", str(w), "-h", str(h), "-a", "-o", png_file, svg_file],
        check=True,
    )
    # Recentre sur un canevas transparent aux dimensions exactes de l'original
    subprocess.run(
        ["convert", png_file, "-background", "none", "-gravity", "center",
         "-extent", f"{w}x{h}", png_file],
        check=True,
    )


def main(pics):
    src = os.path.join(pics, "logos", "sources")
    os.makedirs(src, exist_ok=True)
    svgs = {
        "EtichackDesk_Logo-color.svg": full_logo(NAVY, "c"),
        "EtichackDesk_Logo-white.svg": full_logo(WHITE, "w"),
        "EtichackDesk_Logo-grey.svg": full_logo(GREY, "g"),
        "EtichackDesk_Mark.svg": mark("m"),
        "EtichackDesk_Logo-stacked.svg": stacked("s"),
    }
    for name, content in svgs.items():
        with open(os.path.join(src, name), "w") as f:
            f.write(content)
    S = lambda n: os.path.join(src, n)  # noqa: E731
    L = lambda n: os.path.join(pics, "logos", n)  # noqa: E731
    for variant, svg in (("black", "color"), ("white", "white"), ("grey", "grey")):
        render(S(f"EtichackDesk_Logo-{svg}.svg"), L(f"logo-GLPI-100-{variant}.png"), 100, 55)
        render(S(f"EtichackDesk_Logo-{svg}.svg"), L(f"logo-GLPI-250-{variant}.png"), 250, 138)
        render(S("EtichackDesk_Mark.svg"), L(f"logo-G-100-{variant}.png"), 53, 53)
    render(S("EtichackDesk_Logo-color.svg"), os.path.join(pics, "login_logo_glpi.png"), 145, 80)
    render(S("EtichackDesk_Logo-color.svg"), os.path.join(pics, "fd_logo.png"), 100, 55)
    render(S("EtichackDesk_Logo-stacked.svg"), os.path.join(pics, "glpi.png"), 265, 265)
    # favicon multi-tailles
    tmp = []
    for sz in (16, 32, 48):
        t = f"/tmp/fav{sz}.png"
        render(S("EtichackDesk_Mark.svg"), t, sz, sz)
        tmp.append(t)
    subprocess.run(["convert", *tmp, os.path.join(pics, "favicon.ico")], check=True)
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1])
