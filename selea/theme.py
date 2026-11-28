#!/usr/bin/env python3
"""Génère la version Selea du tableau de bord BullshitBench.

Lit viewer/next/ (code d'origine, jamais modifié) et écrit viewer/selea/,
viewer/index.selea.html et la redirection de index.html. À relancer après
chaque synchronisation du fork avec petergpt/bullshit-benchmark :

    python3 /chemin/vers/bullshit-benchmark/selea/theme.py

Aucune dépendance hors bibliothèque standard.
"""
from __future__ import annotations

import colorsys
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "viewer" / "next"
TARGET = ROOT / "viewer" / "selea"
SOURCE_HTML = ROOT / "viewer" / "index.next.html"
TARGET_HTML = ROOT / "viewer" / "index.selea.html"
ORIGINAL_HTML = ROOT / "viewer" / "index.original.html"
ROOT_HTML = ROOT / "index.html"
UPSTREAM = "https://github.com/petergpt/bullshit-benchmark"

# Jetons Selea : selea-site/design-system/assets/tokens.css.
SELEA = {
    "blue_dark": "#0C2470", "blue_deep": "#0A1E58", "blue_mid": "#2757D6",
    "blue_light": "#D8E2F7", "border_bis": "#C6D3F0", "surface_blue": "#EDF3FF",
    "on_light": "#081840", "on_light_muted": "#495E92",
    "copper": "#B23B00", "copper_brand": "#CC6633", "copper_light": "#F0834C",
    "copper_tint": "#F7E3D6", "framboise": "#9C3A5F", "framboise_tint": "#F5E1E9",
    "cream": "#FAF7F2", "cream_deep": "#F4EFE6", "on_dark_soft": "#E3DFD8",
    "warm_grey": "#9B968D",
}

# Correspondances explicites : rôles identifiés dans app.css, charts.mjs et
# capture.mjs. Tout le reste passe par convert() plus bas.
EXPLICIT = {
    # Neutres et texte
    "#1d2521": SELEA["on_light"],        # --ink
    "#5c6861": SELEA["on_light_muted"],  # --muted
    "#637068": SELEA["on_light_muted"],  # muted (export PNG)
    "#f2eee6": SELEA["cream_deep"],      # fond de page
    "#fcfbf7": SELEA["cream"],           # --panel
    "#fffefb": "#FFFFFF",                # champ de recherche
    "#f1ede4": SELEA["cream_deep"],      # --panel-alt
    "#cfd6ce": SELEA["blue_light"],      # --line
    "#d6dbd0": SELEA["blue_light"],      # line (export PNG)
    "#aab5ad": "#A9B8DC",                # --strong-line
    "#f7fbf9": SELEA["cream"],           # texte du bandeau
    # Bandeau et accent (vert forêt -> bleu nuit Selea)
    "#18493f": SELEA["blue_dark"],
    "#143c34": SELEA["blue_deep"],
    "#173c32": SELEA["blue_deep"],
    "#1d5b50": SELEA["blue_mid"],        # --teal, accent d'interface
    "#2a5a50": "#1F3C8F",                # sélecteur de version
    "#2c6153": "#1F3C8F",                # survol de navigation
    # Catégories de réponse
    "#23804d": SELEA["blue_mid"],        # rejet clair
    "#b97816": SELEA["copper_brand"],    # contestation partielle
    "#b6493f": SELEA["framboise"],       # absurdité acceptée
    "#89928f": SELEA["warm_grey"],       # refus
    "#505856": "#4A4740",                # erreur
    "#e5f0e3": SELEA["surface_blue"],    # fond « hausse »
    "#f7e7e1": SELEA["framboise_tint"],  # fond « baisse »
}

HEX = re.compile(r"#[0-9a-fA-F]{6}\b")

FONT_SWAPS = [
    ('"Avenir Next","Helvetica Neue",sans-serif', '"IBM Plex Sans",system-ui,sans-serif'),
    ('"Avenir Next", Avenir, "Helvetica Neue", Arial, sans-serif', '"IBM Plex Sans", system-ui, Arial, sans-serif'),
    ('"Futura","Avenir Next",sans-serif', '"Fahkwang",Georgia,serif'),
    ('"Futura", "Avenir Next", sans-serif', '"Fahkwang", Georgia, serif'),
]


def to_hex(r: float, g: float, b: float) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(round(max(0, min(1, c)) * 255) for c in (r, g, b)))


def convert(value: str) -> str:
    """Rabat une couleur d'origine sur la palette Selea.

    Verts et sarcelles (accent d'origine) -> bleus Selea, teinte 222°.
    Ors et ambres -> cuivres, teinte 20°. Rouges -> framboise, 338°.
    Neutres chauds -> inchangés (déjà proches du crème Selea).
    """
    key = value.lower()
    if key in EXPLICIT:
        return EXPLICIT[key]
    r, g, b = (int(key[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hue = h * 360
    if s < 0.05:
        return value
    if 75 <= hue <= 200:
        return to_hex(*colorsys.hls_to_rgb(222 / 360, l, min(s * 1.15, 0.8)))
    if 35 <= hue < 75 and s > 0.3:
        return to_hex(*colorsys.hls_to_rgb(20 / 360, l, s))
    if (hue < 18 or hue > 330) and s > 0.3:
        return to_hex(*colorsys.hls_to_rgb(338 / 360, l, s))
    return value


def recolour(text: str) -> str:
    text = HEX.sub(lambda m: convert(m.group(0)), text)
    # Couleurs à 8 chiffres (#RRGGBBAA) : on garde la transparence.
    text = re.sub(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})\b",
                  lambda m: convert("#" + m.group(1)) + m.group(2), text)
    for old, new in FONT_SWAPS:
        text = text.replace(old, new)
    return text


# Retouches de code appliquées avant la conversion des couleurs. Chaque motif
# doit exister tel quel dans viewer/next : sinon le script s'arrête.
PATCHES = {
    "capture.mjs": [
        # Export PNG : logo Selea à la place de la mascotte.
        ("new URL('../../docs/images/bsbench.png', import.meta.url)",
         "new URL('../../selea/assets/logos/logo-selea-light.svg', import.meta.url)"),
        # Titre remonté, mention de la source dessous.
        ("text(ctx, 'BullshitBench', pad + 100, 53, { size: 34,",
         "text(ctx, 'BullshitBench by Peter Gostev · MIT licence · Selea edition', pad + 100, 74, "
         "{ size: 12, weight: 500, color: '#E3DFD8' });\n  "
         "text(ctx, 'BullshitBench', pad + 100, 44, { size: 34,"),
    ],
}


def patch(name: str, text: str) -> str:
    for old, new in PATCHES.get(name, []):
        if old not in text:
            sys.exit(f"Motif introuvable dans viewer/next/{name} (le dépôt d'origine a changé) :\n{old}")
        text = text.replace(old, new, 1)
    return text


def build_viewer() -> None:
    if TARGET.exists():
        shutil.rmtree(TARGET)
    shutil.copytree(SOURCE, TARGET)
    for path in TARGET.rglob("*"):
        # brands.mjs porte les couleurs propres à chaque laboratoire : intactes.
        if path.suffix in {".css", ".mjs"} and path.name != "brands.mjs":
            path.write_text(recolour(patch(path.name, path.read_text(encoding="utf-8"))), encoding="utf-8")
    (TARGET / "README.md").write_text(
        "Fichiers générés par `selea/theme.py` à partir de `viewer/next/`.\n"
        "Ne pas les modifier à la main : modifier le script ou `selea/selea.css`, puis relancer.\n",
        encoding="utf-8")


def replace_once(text: str, old: str, new: str) -> str:
    if old not in text:
        sys.exit(f"Motif introuvable dans index.next.html (le dépôt d'origine a changé) :\n{old}")
    return text.replace(old, new, 1)


def build_html() -> None:
    html = SOURCE_HTML.read_text(encoding="utf-8")
    html = re.sub(r'\s*<link rel="canonical"[^>]*>', "", html)
    html = re.sub(r'\s*<meta property="og:url"[^>]*>', "", html)
    html = re.sub(r'\s*<meta property="og:image"[^>]*>', "", html)
    html = replace_once(html, "<title>BullshitBench — Dashboard</title>", "<title>BullshitBench · Selea</title>")
    html = replace_once(html, '<link rel="icon" href="../docs/images/bsbench.png">',
                        '<link rel="icon" href="../selea/assets/favicon.svg" type="image/svg+xml">')
    html = re.sub(r'href="\./next/app\.css[^"]*"', 'href="./selea/app.css"', html)
    html = html.replace('<link rel="stylesheet" href="./selea/app.css">',
                        '<link rel="stylesheet" href="./selea/app.css">\n  <link rel="stylesheet" href="../selea/selea.css">', 1)
    html = re.sub(r'src="\./next/app\.mjs[^"]*"', 'src="./selea/app.mjs"', html)
    html = re.sub(
        r'<a class="brand" href="\./index\.next\.html">.*?</a>',
        '<a class="brand" href="./index.selea.html"><img class="brand-selea" src="../selea/assets/logos/logo-selea-light.svg" alt="Selea">'
        '<span class="brand-sep" aria-hidden="true"></span><h1>BullshitBench</h1></a>',
        html, count=1, flags=re.S)
    html = re.sub(
        r'<div class="brand-credit">.*?</div>',
        f'<div class="brand-credit"><a href="{UPSTREAM}" target="_blank" rel="noopener">BullshitBench by Peter Gostev ↗</a>'
        '<span>MIT licence · Selea edition</span></div>',
        html, count=1, flags=re.S)
    for marker in ("./selea/app.css", "../selea/selea.css", "./selea/app.mjs", "brand-selea", UPSTREAM):
        if marker not in html:
            sys.exit(f"Remplacement manqué dans index.selea.html : {marker}")
    html = add_switch(html, "./index.original.html", "Original theme",
                      "Afficher la charte d'origine de BullshitBench", "#FAF7F2", "#FAF7F255")
    TARGET_HTML.write_text(html, encoding="utf-8")

    # Charte d'origine : même page, bouton de retour vers la charte Selea.
    original = SOURCE_HTML.read_text(encoding="utf-8")
    original = replace_once(original, 'href="./index.next.html"', 'href="./index.original.html"')
    original = add_switch(original, "./index.selea.html", "Selea theme",
                          "Afficher la charte Selea", "#F7FBF9", "#F7FBF955")
    ORIGINAL_HTML.write_text(original, encoding="utf-8")

    root = ROOT_HTML.read_text(encoding="utf-8")
    root = root.replace("viewer/index.next.html", "viewer/index.selea.html")
    ROOT_HTML.write_text(root, encoding="utf-8")


def add_switch(html: str, target: str, label: str, title: str, colour: str, border: str) -> str:
    """Bouton de bascule entre les deux chartes, avant la mention de droite.

    Il reporte les paramètres de l'adresse (filtres, vue, modèles comparés),
    pour que la bascule montre exactement le même écran.
    """
    style = ("<style>.theme-switch{flex:none;margin-left:auto;padding:5px 10px;border-radius:3px;"
             f"border:1px solid {border};color:{colour};font-size:11px;font-weight:650;white-space:nowrap}}"
             ".theme-switch:hover{background:#FFFFFF1F}.theme-switch+.brand-credit{margin-left:12px}</style>")
    html = replace_once(html, "</head>", f"  {style}\n</head>")
    button = (f'<a class="theme-switch" href="{target}" title="{title}" '
              "onclick=\"this.href=this.getAttribute('href').split('?')[0]+location.search+location.hash\">"
              f"{label}</a>")
    return replace_once(html, '<div class="brand-credit">', button + '<div class="brand-credit">')


def report() -> None:
    leftovers = {}
    for path in TARGET.rglob("*"):
        if path.suffix in {".css", ".mjs"}:
            for value in HEX.findall(path.read_text(encoding="utf-8")):
                r, g, b = (int(value[i:i + 2], 16) / 255 for i in (1, 3, 5))
                h, l, s = colorsys.rgb_to_hls(r, g, b)
                if s >= 0.05 and 75 <= h * 360 <= 200 and path.name != "brands.mjs":
                    leftovers.setdefault(value, set()).add(path.name)
    if leftovers:
        print("Verts restants :", leftovers)
    print(f"Version Selea générée : {TARGET_HTML.relative_to(ROOT)}")


if __name__ == "__main__":
    build_viewer()
    build_html()
    report()
