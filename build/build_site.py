# -*- coding: utf-8 -*-
"""Génère le site statique de La Cuisine d'Ophély (piste O4) dans ../site/.

    python build_site.py                    version de travail : noindex, badge « version de travail », dans ../site/
    python build_site.py --final --base=/la-cuisine-dophely/ --out=docs --noindex
                                            version en ligne (GitHub Pages), encore cachée aux moteurs de recherche
    Quand les mentions légales sont complètes et le domaine branché : enlever --noindex.

--base : chemin du site sur l'hébergeur, utile pour la page 404 (« / » pour un domaine à soi,
         « /nom-du-depot/ » pour un site GitHub Pages de projet).
"""
import os, sys, json, shutil, unicodedata, math, hashlib
from html import escape
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_IMG = os.path.join(ROOT, "img")
def arg(name, default):
    return next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--%s=" % name)), default)
OUT = os.path.join(ROOT, arg("out", "site"))
FINAL = "--final" in sys.argv
INDEX = FINAL and "--noindex" not in sys.argv
BASE = arg("base", "/")
# Hébergeur, pour les mentions légales
HOST = "GitHub, Inc. (GitHub Pages)<br>88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis<br><a href=\"https://github.com\">github.com</a>"
INSTA = "https://www.instagram.com/lacuisinedophely/"
# Polices hébergées sur le site (licence SIL Open Font License, voir build/fonts/OFL-*.txt) :
# aucune requête vers Google. Sous-ensemble « latin » de Google Fonts, qui couvre le français (é, à, ç, œ…).
LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, "
         "U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD")
FONT_FACES = [("Cormorant Garamond", "normal", "300 500", "cormorant-garamond"), ("Cormorant Garamond", "italic", "300 400", "cormorant-garamond-italic"),
              ("Montserrat", "normal", "300 600", "montserrat"), ("Montserrat", "italic", "300", "montserrat-italic")]
def font_css():
    return "".join("@font-face{font-family:'%s';font-style:%s;font-weight:%s;font-display:swap;src:url(../fonts/%s.woff2) format('woff2');unicode-range:%s}\n"
                   % (f, st, w, n, LATIN) for f, st, w, n in FONT_FACES)

# ---------------------------------------------------------------- photos
# Les photos actuelles sont des couvertures de reels avec le titre incrusté en haut.
# CLEAN = part de la photo, comptée depuis le bas, où il n'y a pas de texte.
FILES = {"babka": "babka-couronne", "banana": "banana-bread", "banoffee": "banoffee", "buche": "buche-tiramisu",
         "cheesecake": "cheesecake-pommes", "pecan": "cinnamon-pecan", "rolls": "cinnamon-rolls", "alice": "film-alice",
         "belle": "film-belle-bois-dormant", "hunger": "film-hunger-games", "kiki": "film-kiki", "peau": "film-peau-dane",
         "pole": "film-pole-express", "tiana": "film-tiana", "flan": "flan", "madeleines": "madeleines",
         "millefeuilles": "mini-mille-feuilles", "nids": "nids-feuilletes", "oursons": "oursons-guimauve",
         "sables": "sables-noel", "sapin": "sapin-feuillete", "pommes": "tarte-pommes", "tatin": "tarte-tatin"}
CLEAN = {"babka": .66, "banana": .62, "banoffee": .6, "buche": .6, "cheesecake": .6, "pecan": .58, "rolls": .66,
         "alice": .56, "belle": .58, "hunger": .56, "kiki": .62, "peau": .5, "pole": .64, "tiana": .6,
         "flan": .55, "madeleines": .64, "millefeuilles": .62, "nids": .62, "oursons": .62, "sables": .6,
         "sapin": .6, "pommes": .63, "tatin": .63}

# ---------------------------------------------------------------- recettes
COLS = [("noel", "Noël"), ("gouter", "Le goûter"), ("films", "Un film, une recette"), ("classiques", "Les classiques")]
COLL = dict(COLS)
FAMS = [("gateaux", "Les gâteaux"), ("tartes", "Flans et tartes"), ("brioches", "Les brioches"),
        ("petits", "Les petits gâteaux"), ("feuilletes", "Les feuilletés"), ("gourmandises", "Les gourmandises")]
FAM = dict(FAMS)
# (photo, nom, sous-titre, collection, famille, mots en plus pour la recherche, page de recette ou None)
R = [
    ("buche", "La bûche tiramisu", "Biscuit roulé, mascarpone et cacao", "noel", "gateaux", "", None),
    ("sapin", "Le sapin feuilleté", "Au chocolat", "noel", "feuilletes", "", None),
    ("sables", "Les petits sablés de Noël", "Glaçage royal", "noel", "petits", "biscuits", None),
    ("nids", "Les nids feuilletés", "Mascarpone et fruits rouges", "noel", "feuilletes", "", None),
    ("babka", "La babka", "Praliné chocolat", "noel", "brioches", "", None),
    ("madeleines", "Les madeleines", "Vanille et miel", "gouter", "petits", "", None),
    ("banana", "Le banana bread", "Moelleux à la banane", "gouter", "gateaux", "cake", None),
    ("oursons", "Les oursons guimauve", "Vanille et caramel beurre salé", "gouter", "gourmandises", "", None),
    ("rolls", "Les cinnamon rolls", "Glaçage au fromage frais", "gouter", "brioches", "cannelle", None),
    ("pecan", "Les rolls aux noix de pécan", "Cannelle et noix de pécan", "gouter", "brioches", "", None),
    ("banoffee", "Le banoffee", "Caramel beurre salé", "gouter", "tartes", "banane", None),
    ("millefeuilles", "Les mini mille-feuilles", "Vanille et caramel", "gouter", "feuilletes", "", None),
    ("flan", "Le flan pâtissier", "Vanille, façon crème brûlée", "classiques", "tartes", "", None),
    ("tatin", "La tarte tatin", "Pommes caramélisées", "classiques", "tartes", "", None),
    ("pommes", "La tarte aux pommes", "Pâte brisée et croisillons", "classiques", "tartes", "", None),
    ("cheesecake", "Le cheesecake aux pommes", "Et son crumble", "classiques", "tartes", "", None),
    ("kiki", "Le gâteau de Kiki", "Kiki la petite sorcière", "films", "gateaux", "chocolat ganache Ghibli", "gateau-de-kiki"),
    ("peau", "Le cake d'amour", "Peau d'Âne", "films", "gateaux", "", None),
    ("pole", "Le chocolat chaud", "Le Pôle Express", "films", "gourmandises", "", None),
    ("tiana", "Les beignets de Tiana", "La Princesse et la Grenouille", "films", "brioches", "", None),
    ("alice", "Les Eat Me Cakes", "Alice au pays des merveilles", "films", "petits", "", None),
    ("belle", "Le gâteau de la Belle", "La Belle au bois dormant", "films", "gateaux", "anniversaire", None),
    ("hunger", "Le pain de Peeta", "Hunger Games", "films", "brioches", "pain", None),
]
RD = {r[0]: r for r in R}
assert len(RD) == len(R) and set(RD) == set(FILES)

# Accueil
HERO_SETS = {"noel": ["nids", "buche", "sapin"], "gouter": ["millefeuilles", "babka", "banoffee"],
             "films": ["kiki", "pole", "tiana"], "classiques": ["tatin", "flan", "pommes"]}  # au téléphone : celle du milieu
FEAT = {"noel": ["buche", "sapin", "sables", "babka"], "gouter": ["madeleines", "banana", "oursons", "rolls"],
        "films": ["kiki", "peau", "pole", "tiana"], "classiques": ["flan", "tatin", "pommes", "cheesecake"]}
FILMS = [("pole", "Le Pôle Express", "Le chocolat chaud, sa chantilly et son petit train en pain d'épices"),
         ("kiki", "Kiki la petite sorcière", "Le gâteau au chocolat, avec Jiji dessiné dessus"),
         ("tiana", "La Princesse et la Grenouille", "Les beignets de Tiana, sous une pluie de sucre glace"),
         ("peau", "Peau d'Âne", "Le cake d'amour, comme dans la chanson")]
FILM_DEFAULT = "kiki"
TILES = [("babka", "brioches"), ("flan", "tartes"), ("madeleines", "petits"), ("nids", "feuilletes")]
INSTA_GRID = ["sapin", "oursons", "banana", "cheesecake", "pecan", "pommes"]
IDX_TILES = {"noel": "buche", "gouter": "rolls", "films": "kiki", "classiques": "tatin"}
SUGG = ["Chocolat", "Pommes", "Caramel", "Vanille"]
BANNER = [("recettes/?c=noel", "Noël · les recettes de fêtes"),
          ("recettes/gateau-de-kiki.html", "Un film, une recette · le gâteau de Kiki"),
          (INSTA, "Toutes les vidéos sur Instagram")]

# La recette de Kiki, telle qu'Ophély l'a publiée (3 moules de 16 cm)
KIKI_GROUPS = [
    ("m", "Moelleux chocolat", [(240, None, "g", "Farine"), (68, None, "g", "Cacao non sucré"), (210, None, "g", "Sucre"),
      (7.5, None, "g", "Levure chimique"), (6, None, "g", "Bicarbonate"), (3, None, "g", "Sel"), (150, None, "g", "Œufs"),
      (135, None, "g", "Lait entier"), (15, None, "g", "Jus de citron"), (105, None, "g", "Yaourt nature"), (105, None, "g", "Huile neutre"),
      (135, None, "g", "Café chaud ou eau chaude"), (7, 8, "g", "Vanille")]),
    ("c", "Crémeux chocolat", [(120, None, "g", "Lait entier"), (120, None, "g", "Crème liquide entière 35 %"), (50, None, "g", "Jaunes d'œufs"),
      (20, None, "g", "Sucre"), (110, None, "g", "Chocolat noir 60–66 %")]),
    ("g", "Ganache", [(450, None, "g", "Chocolat noir 60–66 %"), (300, None, "g", "Crème liquide entière 35 %")]),
    ("d", "Décor Jiji", [(None, None, "", "Pâte à sucre noire ou chocolat, pour la silhouette"), (None, None, "", "Pâte à sucre blanche, pour les yeux et les détails")]),
]
KIKI_STEPS = [
    ("Le lait caillé", "Mélange le lait et le jus de citron, puis laisse reposer 10 min. Mélange à part la farine, le cacao, la levure, le bicarbonate et le sel."),
    ("La pâte", "Mélange les œufs, le sucre, le yaourt, l'huile, la vanille et le lait citronné. Incorpore les poudres, puis verse progressivement le café chaud ou l'eau chaude."),
    ("La cuisson", "Répartis la pâte dans 3 moules de MOLD. Enfourne 22 à 28 min à 165 °C, puis laisse refroidir complètement."),
    ("Le crémeux", "Chauffe le lait et la crème. Mélange les jaunes et le sucre, verse le lait et la crème chauds dessus, puis remets sur le feu en remuant jusqu'à 82–84 °C. Verse sur le chocolat, émulsionne puis mixe. Filme au contact et laisse prendre au frais."),
    ("La ganache", "Verse la crème chaude en plusieurs fois sur le chocolat. Mélange au centre jusqu'à obtenir une ganache lisse et brillante. Laisse épaissir jusqu'à ce qu'elle soit assez ferme pour être pochée."),
    ("Le montage", "Poche un boudin de ganache sur le pourtour du premier étage, garnis le centre de crémeux, et recommence. Recouvre de ganache et lisse."),
    ("Le décor", "Dépose Jiji sur le dessus et réserve au frais. Sors le gâteau 20 à 30 min avant de servir."),
]
KIKI_RELATED = ["peau", "pole", "tiana", "alice"]

# ---------------------------------------------------------------- icônes (SVG)
CHEV_L = '<svg width="7" height="12" viewBox="0 0 7 12" aria-hidden="true"><path d="M6 1L1 6l5 5" stroke="currentColor" stroke-width="1.2" fill="none"/></svg>'
CHEV_R = '<svg width="7" height="12" viewBox="0 0 7 12" aria-hidden="true"><path d="M1 1l5 5-5 5" stroke="currentColor" stroke-width="1.2" fill="none"/></svg>'
BURGER = '<svg width="18" height="12" viewBox="0 0 18 12" aria-hidden="true"><path d="M0 1h18M0 6h18M0 11h18" stroke="currentColor" stroke-width="1.2"/></svg>'
CLOSE = '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2l12 12M14 2L2 14" stroke="currentColor" stroke-width="1.2"/></svg>'
CLOSE_SM = '<svg width="9" height="9" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2l12 12M14 2L2 14" stroke="currentColor" stroke-width="1.8"/></svg>'
WHISK = ('<svg width="22" height="34" viewBox="0 0 22 34" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.1">'
         '<path d="M11 33V20"/><path d="M11 20C3 15 3 3 11 1c8 2 8 14 0 19z"/><path d="M11 20C7 15 7 4 11 1c4 3 4 14 0 19z"/><path d="M11 1v19"/></svg>')
SEARCH = ('<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><circle cx="8" cy="8" r="6" stroke="currentColor" stroke-width="1.4" fill="none"/>'
          '<path d="M12.5 12.5L17 17" stroke="currentColor" stroke-width="1.4"/></svg>')
def insta_svg(s=16):
    return ('<svg width="%d" height="%d" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5">'
            '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="0.6" fill="currentColor" stroke="none"/></svg>') % (s, s)
CLOCK = ('<svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.2">'
         '<circle cx="8" cy="8" r="6.5"/><path d="M8 4.5V8l2.5 1.6"/></svg>')
PLAY = '<svg width="20" height="22" viewBox="0 0 20 22" aria-hidden="true"><path d="M2 1.5l16 9.5-16 9.5z" fill="#3B2A20"/></svg>'
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="32" fill="#8E1F26"/>'
           '<g fill="none" stroke="#F6EFE6" stroke-width="2.6" stroke-linecap="round"><path d="M32 54V38"/>'
           '<path d="M32 38C21 32 21 14 32 11c11 3 11 21 0 27z"/><path d="M32 38c-5-6-5-21 0-27 5 6 5 21 0 27z"/></g></svg>')

# ---------------------------------------------------------------- outils
# Le numéro de version des fichiers CSS et JS change avec leur contenu : les navigateurs ne gardent pas une ancienne version en cache.
def _ver(*texts):
    return hashlib.md5("".join(texts).encode("utf-8")).hexdigest()[:8]
CSS_V = _ver(font_css(), open(os.path.join(HERE, "site.css"), encoding="utf-8").read())
JS_V = _ver(open(os.path.join(HERE, "site.js"), encoding="utf-8").read())

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()

def fmt(v):
    r = math.floor(v * 2 + .5) / 2 if v < 10 else math.floor(v + .5) if v < 100 else math.floor(v / 5 + .5) * 5
    return ("%g" % r).replace(".", ",")

def e(s):
    return escape(s, quote=True)

def img(root, k, alt="", lazy=True, extra=""):
    return '<img src="%sassets/img/%s.jpg" alt="%s"%s%s>' % (root, FILES[k], e(alt), ' loading="lazy" decoding="async"' if lazy else "", extra)

def rec_href(root, k):
    page = RD[k][6]
    return (root + "recettes/" + page + ".html", "") if page else (INSTA, ' target="_blank" rel="noopener"')

def card(root, k, film_tag=True, data=False):
    _, name, sub, col, fam, extra, page = RD[k]
    href, attrs = rec_href(root, k)
    tag = '<span class="card-tag">Un film</span>' if (film_tag and col == "films") else ""
    ext = "" if page else '<span class="card-ext">%s Vidéo</span><span class="sr"> (la vidéo sur Instagram, nouvel onglet)</span>' % insta_svg(12)
    d = ""
    if data:
        hay = norm(" ".join([name, sub, COLL[col], FAM[fam], extra]))
        d = ' data-col="%s" data-fam="%s" data-hay="%s"' % (col, fam, e(hay))
    return ('<a class="card" href="%s"%s%s><div class="ph">%s%s%s</div><span class="card-name">%s</span><span class="card-sub">%s</span></a>'
            % (href, attrs, d, img(root, k), tag, ext, e(name), e(sub)))

def layout(root, title, desc, body, cls="", current=""):
    robots = "" if INDEX else '<meta name="robots" content="noindex, nofollow">\n'
    badge = "" if FINAL else '<div class="prelaunch" aria-hidden="true">Version de travail</div>\n'
    over = " is-over" if cls == "home" else ""
    banner = "".join('<a class="ban-msg%s" href="%s"%s>%s</a>' % (
        " on" if i == 0 else "", u if u.startswith("http") else root + u, ' target="_blank" rel="noopener"' if u.startswith("http") else "", e(t))
        for i, (u, t) in enumerate(BANNER))
    cur = ' aria-current="page"' if current == "recettes" else ""
    head = f'''<header class="site-head{over}" id="head">
  <div class="banner">
    <button type="button" class="ban-prev" aria-label="Message précédent">{CHEV_L}</button>
    <div class="ban-msgs" aria-live="off">{banner}</div>
    <button type="button" class="ban-next" aria-label="Message suivant">{CHEV_R}</button>
  </div>
  <div class="nav">
    <nav class="nav-l" aria-label="Navigation principale"><button type="button" class="burger" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="menu">{BURGER}</button><a href="{root}recettes/"{cur}>Recettes</a><a href="{root}recettes/?c=films">Un film, une recette</a></nav>
    <a class="logo" href="{root}" aria-label="La Cuisine d'Ophély, accueil">{WHISK}<span class="logo-name">La Cuisine d'Ophély</span><span class="logo-tag">Recettes de pâtisserie</span></a>
    <div class="nav-r"><a class="nav-insta" href="{INSTA}" target="_blank" rel="noopener" aria-label="Instagram (nouvel onglet)">{insta_svg(16)}</a><a href="{root}recettes/#recherche" aria-label="Chercher une recette">{SEARCH}</a></div>
  </div>
</header>'''
    cols_m = "".join('<a class="menu-big" href="%srecettes/?c=%s">%s%s</a>' % (root, k, e(l), CHEV_R) for k, l in COLS)
    fams_m = "".join('<a class="menu-small" href="%srecettes/?f=%s">%s</a>' % (root, k, e(l)) for k, l in FAMS)
    menu = f'''<div class="menu-veil" data-menu-close></div>
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Menu">
  <div class="menu-top"><span class="logo-name">La Cuisine d'Ophély</span><button type="button" data-menu-close aria-label="Fermer le menu">{CLOSE}</button></div>
  <div class="menu-body">
    <span class="eyebrow menu-h">Les collections</span>
    {cols_m}<a class="menu-big" href="{root}recettes/">Toutes les recettes{CHEV_R}</a>
    <span class="eyebrow menu-h">Par envie</span>
    {fams_m}
    <span class="eyebrow menu-h">Suivre Ophély</span>
    <a class="menu-small" href="{INSTA}" target="_blank" rel="noopener">Instagram · @lacuisinedophely</a>
  </div>
</div>'''
    foot = f'''<footer class="foot">
  <div class="foot-cols">
    <div class="foot-col"><span class="foot-h">Recettes</span><a href="{root}recettes/?c=noel">Noël</a><a href="{root}recettes/?c=gouter">Le goûter</a><a href="{root}recettes/?c=classiques">Les classiques</a><a href="{root}recettes/">Toutes les recettes</a></div>
    <div class="foot-col"><span class="foot-h">Un film, une recette</span><a href="{root}recettes/gateau-de-kiki.html">Kiki la petite sorcière</a><a href="{root}recettes/?c=films">Tous les films</a></div>
    <div class="foot-col"><span class="foot-h">Le site</span><a href="{root}mentions-legales.html">Mentions légales</a><a href="{INSTA}" target="_blank" rel="noopener">Instagram</a></div>
    <div class="foot-col foot-follow"><span class="foot-h">Suivre Ophély</span><p>Toutes les recettes en vidéo, sur Instagram.</p><a class="btn" href="{INSTA}" target="_blank" rel="noopener">{insta_svg(14)} @lacuisinedophely</a></div>
  </div>
  <div class="foot-bottom"><span>La Cuisine d'Ophély</span><span>Recettes de pâtisserie</span></div>
</footer>'''
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<meta name="theme-color" content="#8E1F26">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:locale" content="fr_FR">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/montserrat.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/site.css?v={CSS_V}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{cls}">
<a class="skip" href="#contenu">Aller au contenu</a>
{head}
{menu}
<main id="contenu">
{body}
</main>
{foot}
{badge}<script src="{root}assets/js/site.js?v={JS_V}" defer></script>
</body>
</html>
'''

# ---------------------------------------------------------------- accueil
def page_home():
    root = "./"
    sets = "".join('<div class="hero-set%s" data-set="%s">%s</div>' % (
        " on" if i == 0 else "", k, "".join('<div class="p">%s</div>' % img(root, im, lazy=i > 0, extra=' style="animation-delay:-%ds"' % (j * 5)) for j, im in enumerate(HERO_SETS[k])))
        for i, (k, _) in enumerate(COLS))
    cols = "".join('<a class="hero-col%s" data-col="%s" href="recettes/?c=%s">%s</a>' % (" on" if i == 0 else "", k, k, e(l)) for i, (k, l) in enumerate(COLS))
    tabs = "".join('<button type="button" role="tab" class="tab" id="tab-%s" data-col="%s" aria-controls="panel-%s" aria-selected="%s"%s>%s</button>' % (
        k, k, k, "true" if i == 0 else "false", "" if i == 0 else ' tabindex="-1"', e(l)) for i, (k, l) in enumerate(COLS))
    panels = "".join('<div class="cards" role="tabpanel" id="panel-%s" aria-labelledby="tab-%s"%s>%s</div>' % (
        k, k, "" if i == 0 else " hidden", "".join(card(root, r, film_tag=False) for r in FEAT[k])) for i, (k, _) in enumerate(COLS))
    copies, imgs, rings = "", "", ""
    for k, t, s in FILMS:
        on = k == FILM_DEFAULT
        href, attrs = rec_href(root, k)
        label = "Voir la recette" if RD[k][6] else "Voir la vidéo"
        copies += ('<div class="film-copy" data-film="%s"%s><h2 class="film-title">%s</h2><p class="film-sub">%s</p><a class="btn-ghost" href="%s"%s>%s</a></div>'
                   % (k, "" if on else " hidden", e(t), e(s), href, attrs, label))
        imgs += '<div class="film-img%s" data-film="%s">%s</div>' % (" on" if on else "", k, img(root, k))
        rings += '<button type="button" class="ring" data-film="%s" aria-pressed="%s" aria-label="%s">%s</button>' % (k, "true" if on else "false", e(t), img(root, k))
    tiles = "".join('<a class="tile" href="recettes/?f=%s">%s<span>%s</span></a>' % (f, img(root, k), e(FAM[f])) for k, f in TILES)
    insta = "".join('<a href="%s" target="_blank" rel="noopener" aria-label="%s, sur Instagram">%s</a>' % (INSTA, e(RD[k][1]), img(root, k)) for k in INSTA_GRID)
    body = f'''<section class="hero" id="haut" aria-label="Les collections">
  <div class="hero-sets" aria-hidden="true">{sets}</div>
  <div class="hero-veil"></div>
  <div class="hero-in">
    <h1 class="sr">La Cuisine d'Ophély, recettes de pâtisserie</h1>
    <span class="eyebrow">Les collections</span>
    {cols}
  </div>
  <span class="scroll-hint" aria-hidden="true">Faire défiler</span>
</section>

<section class="feat" id="a-la-une" aria-label="Recettes à la une">
  <div class="feat-head rv">
    <div class="tabs" role="tablist" aria-label="Collections">{tabs}</div>
    <a class="link-more" href="recettes/">Toutes les recettes {CHEV_R}</a>
  </div>
  {panels}
  <div class="feat-all"><a class="btn-line" href="recettes/">Toutes les recettes</a></div>
</section>

<section class="film" id="un-film" aria-label="Un film, une recette">
  <div class="film-text rv">
    <span class="eyebrow">Un film, une recette</span>
    {copies}
    <div class="film-others"><span>Les autres films</span><div class="rings">{rings}</div></div>
  </div>
  <div class="film-media" aria-hidden="true">{imgs}</div>
</section>

<section class="all" aria-label="Découvrir">
  <div class="all-text rv">
    <span class="eyebrow">Découvrir</span>
    <h2>Toutes les recettes,<br><em>rangées par envie</em></h2>
    <div class="all-btns"><a class="btn" href="recettes/">Voir tout</a><a class="plain-link" href="{INSTA}" target="_blank" rel="noopener">Suivre sur Instagram</a></div>
  </div>
  <div class="tiles rv">{tiles}</div>
</section>

<section class="insta" aria-label="Instagram">
  <div class="insta-head rv"><a href="{INSTA}" target="_blank" rel="noopener">{insta_svg(18)} @lacuisinedophely</a><span>Les coulisses de la cuisine, en vidéo</span></div>
  <div class="insta-grid">{insta}</div>
</section>'''
    return layout(root, "La Cuisine d'Ophély · Recettes de pâtisserie",
                  "Les recettes de pâtisserie d'Ophély : Noël, le goûter, les classiques, et « un film, une recette ».", body, "home")

# ---------------------------------------------------------------- index
def page_index():
    root = "../"
    n = len(R)
    count = lambda pred: sum(1 for r in R if pred(r))
    sugg = "".join('<button type="button" class="chip" data-sugg="%s" aria-pressed="false">%s</button>' % (s, s) for s in SUGG)
    tiles = "".join('<button type="button" class="coltile" data-col="%s" aria-pressed="false">%s<span><small>%d recettes</small><b>%s</b></span></button>' % (
        k, img(root, IDX_TILES[k], lazy=False), count(lambda r: r[3] == k), e(l)) for k, l in COLS)
    fcols = '<button type="button" class="fcol" data-col="" data-label="Toutes" aria-pressed="true"><span>Toutes</span><span class="n">%d</span></button>' % n
    fcols += "".join('<button type="button" class="fcol" data-col="%s" data-label="%s" aria-pressed="false"><span>%s</span><span class="n">%d</span></button>' % (
        k, e(l), e(l), count(lambda r: r[3] == k)) for k, l in COLS)
    ffams = "".join('<button type="button" class="ffam" data-fam="%s" data-label="%s" aria-pressed="false"><span class="box"></span><span>%s</span><span class="n">%d</span></button>' % (
        k, e(l), e(l), count(lambda r: r[4] == k)) for k, l in FAMS)
    cards = "".join(card(root, r[0], data=True) for r in R)
    body = f'''<div class="idx" id="idx">
<nav class="crumbs" aria-label="Fil d'Ariane"><a href="../">Accueil</a><i aria-hidden="true">/</i><span aria-current="page">Toutes les recettes</span></nav>
<section class="idx-top">
  <div><span class="eyebrow">Les recettes d'Ophély</span><h1>Toutes les recettes</h1><p class="lead">{n} recettes, de Noël au goûter, et celles des films qu'elle aime.</p></div>
  <form class="search" role="search" id="recherche" action="./" method="get">
    <label for="q">Chercher une recette</label>
    <div class="qbox">{SEARCH}<input id="q" name="q" type="search" placeholder="Un ingrédient, un film…" autocomplete="off" enterkeyhint="search"><button type="button" id="q-clear" aria-label="Effacer la recherche" hidden>{CLOSE}</button></div>
    <div class="sugg"><span>Par exemple</span>{sugg}</div>
  </form>
</section>
<div class="coltiles" aria-label="Collections">{tiles}</div>
<div class="idx-main">
  <aside class="filters" aria-label="Filtres">
    <span class="fh">Collections</span>
    <div class="flist">{fcols}</div>
    <span class="fh">Familles</span>
    <div class="flist">{ffams}</div>
    <button type="button" class="reset" id="reset" hidden>Tout effacer</button>
    <div class="filmnote"><b>Un film, une recette</b><span>Les gâteaux des films qu'Ophély aime, refaits pour de vrai.</span></div>
  </aside>
  <section class="results" aria-label="Résultats">
    <div class="res-head"><span class="res-count" id="count" role="status">{n} recettes</span><span class="pills" id="pills"></span></div>
    <div class="cards" id="grid">{cards}</div>
    <div class="empty" id="empty" hidden><b>Aucune recette ne correspond.</b><p>Essaie un autre mot, ou enlève un filtre.</p><button type="button" class="btn-line" id="reset2">Voir toutes les recettes</button></div>
  </section>
</div>
</div>'''
    return layout(root, "Toutes les recettes · La Cuisine d'Ophély",
                  "Toutes les recettes de pâtisserie d'Ophély, par collection et par envie, avec une recherche par ingrédient ou par film.", body, "index", "recettes")

# ---------------------------------------------------------------- recette de Kiki
def page_kiki():
    root = "../"
    nall = sum(len(g[2]) for g in KIKI_GROUPS)
    molds = "".join('<button type="button" role="radio" data-d="%d" aria-checked="%s">%d cm</button>' % (d, "true" if d == 16 else "false", d) for d in (14, 16, 20))
    groups = "".join('<button type="button" role="tab" class="grp" id="tab-g-%s" data-g="%s" aria-controls="g-%s" aria-selected="%s"%s><span>%s</span><span class="n" data-count="%s">%d ingr.</span></button>' % (
        k, k, k, "true" if i == 0 else "false", "" if i == 0 else ' tabindex="-1"', e(n), k, len(items)) for i, (k, n, items) in enumerate(KIKI_GROUPS))
    lists = ""
    for i, (k, n, items) in enumerate(KIKI_GROUPS):
        rows = ""
        for j, (q, q2, u, l) in enumerate(items):
            qtxt = "" if q is None else ((fmt(q) + " à " + fmt(q2)) if q2 else fmt(q)) + (" " + u if u else "")
            rows += ('<button type="button" role="checkbox" class="ing" data-k="%s%d" aria-checked="false"><span class="box"></span><span class="q"%s>%s</span><span class="l">%s</span></button>'
                     % (k, j, "" if q is None else ' data-q="%g" data-q2="%s" data-u="%s"' % (q, "" if q2 is None else "%g" % q2, u), qtxt, e(l)))
        lists += '<div class="ing-list" role="tabpanel" id="g-%s" aria-labelledby="tab-g-%s" data-name="%s"%s>%s</div>' % (k, k, e(n), "" if i == 0 else " hidden", rows)
    steps = "".join('<li class="step%s" data-i="%d" tabindex="0"%s><span class="step-n">%d</span><div class="step-b"><span class="step-t">%s<em>Fait</em></span><p>%s</p></div></li>' % (
        " on" if i == 0 else "", i, ' aria-current="step"' if i == 0 else "", i + 1, e(t), e(x).replace("MOLD", '<span data-mold-txt>16 cm</span>')) for i, (t, x) in enumerate(KIKI_STEPS))
    related = "".join(card(root, k, film_tag=False) for k in KIKI_RELATED)
    body = f'''<article class="recipe" id="recette" data-slug="gateau-de-kiki" data-base="16">
<div class="r-num"><nav aria-label="Fil d'Ariane"><a href="../">Accueil</a><i aria-hidden="true">/</i><a href="./?c=films">Un film, une recette</a><i aria-hidden="true">/</i><span aria-current="page">Kiki la petite sorcière</span></nav><b>Recette de film n°14</b></div>

<section class="r-top">
  <div class="ph">{img(root, "kiki", "Le gâteau au chocolat de Kiki, avec Jiji dessiné dessus", lazy=False, extra=' fetchpriority="high"')}</div>
  <div class="r-intro rv">
    <span class="eyebrow">Un film, une recette · n°14</span>
    <h1>Le gâteau au chocolat<br>de Kiki</h1>
    <span class="r-film">Kiki la petite sorcière</span>
    <p class="r-desc">Un moelleux au chocolat en trois étages, un crémeux au cœur, une ganache lisse et brillante, et Jiji, le chat noir, posé sur le dessus.</p>
    <div class="facts"><div><span>Moules</span><b>3 × <span data-mold-txt>16 cm</span></b></div><div><span>Cuisson</span><b>22 à 28 min</b></div><div><span>Four</span><b>165 °C</b></div></div>
    <div class="r-actions"><a class="btn" href="#ingredients" data-go="ing">Voir la recette</a><a class="plain" href="#video">{insta_svg(15)} La vidéo</a></div>
  </div>
</section>

<section class="scene" id="scene" aria-label="La scène">
  <div class="rv">
    <span class="eyebrow">La scène</span>
    <q>Le gâteau au chocolat offert à Kiki, avec Jiji dessiné dessus.</q>
    <p>Ophély le refait pour de vrai, en trois étages, avec un crémeux au cœur. Le décor de Jiji se fait en pâte à sucre.</p>
    <small>Kiki la petite sorcière · Studio Ghibli</small>
  </div>
</section>

<div class="subbar" id="subbar"><span>Le gâteau de Kiki</span><nav aria-label="Sections de la recette"><a href="#scene">La scène</a><a href="#ingredients">Ingrédients</a><a href="#etapes">Les étapes</a><a href="#video">La vidéo</a></nav><a class="link-more" href="#contenu">Haut de page</a></div>

<div class="r-cook">
<div class="rtabs" role="tablist" aria-label="La recette"><button type="button" role="tab" data-view="ing" aria-selected="true">Ingrédients</button><button type="button" role="tab" data-view="steps" aria-selected="false">Étapes</button></div>

<section class="r-sec" id="ingredients" aria-labelledby="h-ing">
  <div>
    <span class="eyebrow">Ce qu'il te faut</span>
    <h2 id="h-ing">Ingrédients</h2>
    <span class="molds-l" id="molds-l">Taille des moules</span>
    <div class="molds" role="radiogroup" aria-labelledby="molds-l">{molds}</div>
    <p class="mold-note" id="mold-note" aria-live="polite">Les quantités d'Ophély, pour 3 moules de 16 cm.</p>
    <div class="groups" role="tablist" aria-label="Préparations">{groups}</div>
  </div>
  <div>
    <div class="ing-head"><b id="g-name">{e(KIKI_GROUPS[0][1])}</b><span>Coche au fur et à mesure</span></div>
    {lists}
    <div class="ing-foot"><span id="ready">0 sur {nall} ingrédients prêts</span><button type="button" id="uncheck">Tout décocher</button></div>
    <button type="button" class="btn to-steps" data-go="steps">Passer aux étapes</button>
  </div>
</section>

<section class="r-sec" id="etapes" aria-labelledby="h-steps">
  <div class="panel">
    <span class="eyebrow">Pas à pas</span>
    <h2 id="h-steps">Les étapes</h2>
    <div class="step-of"><b id="step-of">Étape 1 sur {len(KIKI_STEPS)}</b><span id="step-name">{e(KIKI_STEPS[0][0])}</span></div>
    <div class="bar"><i id="bar" style="width:{round(100 / len(KIKI_STEPS))}%"></i></div>
    <div class="step-nav"><button type="button" class="prev" id="prev" disabled>Précédente</button><button type="button" class="next" id="next">Étape suivante</button></div>
    <div class="timer" id="timer">
      <span class="timer-h">{CLOCK} Minuteur de cuisson</span>
      <div class="timer-row"><span class="timer-t" id="timer-t">25:00</span><button type="button" id="timer-b">Lancer</button></div>
      <small id="timer-note">Réglé sur 25 min, le milieu de la fourchette 22 à 28 min.</small>
    </div>
  </div>
  <ol class="steps">{steps}</ol>
</section>
</div>

<section class="video" id="video" aria-labelledby="h-video">
  <div class="video-media rv"><a href="{INSTA}" target="_blank" rel="noopener" aria-label="Voir la vidéo sur Instagram (nouvel onglet)">{img(root, "kiki")}<span class="play">{PLAY}</span></a></div>
  <div class="video-text rv">
    <span class="eyebrow">La vidéo</span>
    <h2 id="h-video">Toute la recette,<br><em>en vidéo</em></h2>
    <p>Les gestes, la texture de la ganache et le décor de Jiji, pas à pas, sur le compte Instagram d'Ophély.</p>
    <a class="btn-line" href="{INSTA}" target="_blank" rel="noopener">{insta_svg(15)} Voir sur Instagram</a>
    <div class="made"><b>Tu l'as faite ?</b><p>Montre-la en taguant @lacuisinedophely.</p></div>
  </div>
</section>

<section class="related" aria-labelledby="h-rel">
  <div class="related-head rv"><div><span class="eyebrow">Un film, une recette</span><h2 id="h-rel">Dans le même univers</h2></div><a class="link-more" href="./?c=films">Toutes les recettes de films {CHEV_R}</a></div>
  <div class="cards">{related}</div>
</section>
</article>'''
    return layout(root, "Le gâteau au chocolat de Kiki · La Cuisine d'Ophély",
                  "La recette du gâteau au chocolat de Kiki la petite sorcière : moelleux en trois étages, crémeux, ganache et décor de Jiji.", body, "recipe-page", "recettes")

# ---------------------------------------------------------------- pages simples
def todo(s="à compléter"):
    return ('<em>%s</em>' if FINAL else '<span class="todo">%s</span>') % s

def page_legal():
    root = "./"
    body = f'''<div class="page">
<span class="eyebrow">Le site</span>
<h1>Mentions légales</h1>
<h2>Éditeur du site</h2>
<p>La Cuisine d'Ophély<br>Nom et prénom ou raison sociale : {todo()}<br>Adresse : {todo()}<br>Contact : {todo()}</p>
<p>Directeur ou directrice de la publication : {todo()}</p>
<h2>Hébergement</h2>
<p>{HOST}</p>
<h2>Propriété intellectuelle</h2>
<p>Les recettes, les photos et les vidéos de ce site appartiennent à Ophély (La Cuisine d'Ophély). Merci de ne pas les reproduire sans son accord. Les films cités appartiennent à leurs ayants droit : les recettes en sont des interprétations faites maison.</p>
<h2>Données personnelles et cookies</h2>
<p>Ce site ne dépose aucun cookie et ne mesure pas l'audience. Il ne demande aucune donnée personnelle.</p>
<p>Sur une page de recette, la taille de moule choisie et les ingrédients cochés restent dans ton navigateur (stockage local), pour ne pas les perdre en cuisinant. Ils ne sont envoyés nulle part.</p>
<p>Les polices de caractères (Montserrat et Cormorant Garamond, sous licence SIL Open Font License) sont hébergées sur le site lui-même : afficher une page n\'envoie rien à Google ni à un autre service.</p>
</div>'''
    return layout(root, "Mentions légales · La Cuisine d'Ophély", "Mentions légales du site La Cuisine d'Ophély.", body, "legal")

def page_404():
    root = BASE
    body = f'''<div class="notfound">
<span class="eyebrow">Erreur 404</span>
<h1>Cette page n'existe pas</h1>
<p>Elle a peut-être été mangée.</p>
<div class="r-actions"><a class="btn" href="{BASE}recettes/">Toutes les recettes</a><a class="btn-line" href="{BASE}">L'accueil</a></div>
</div>'''
    return layout(root, "Page introuvable · La Cuisine d'Ophély", "Cette page n'existe pas.", body, "nf")

# ---------------------------------------------------------------- écriture
def write(rel, s):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)

def build_images():
    d = os.path.join(OUT, "assets", "img")
    os.makedirs(d, exist_ok=True)
    total = 0
    for k, name in FILES.items():
        im = Image.open(os.path.join(SRC_IMG, name + ".jpg")).convert("RGB")
        W, H = im.size
        top = int(round(H * (1 - CLEAN[k])))
        im = im.crop((0, top, W, H))
        p = os.path.join(d, name + ".jpg")
        im.save(p, "JPEG", quality=86, optimize=True, progressive=True)
        total += os.path.getsize(p)
    return total

def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    size = build_images()
    for sub in ("css", "js"):
        os.makedirs(os.path.join(OUT, "assets", sub), exist_ok=True)
    css = font_css() + open(os.path.join(HERE, "site.css"), encoding="utf-8").read()
    write("assets/css/site.css", css)
    shutil.copy(os.path.join(HERE, "site.js"), os.path.join(OUT, "assets", "js", "site.js"))
    shutil.copytree(os.path.join(HERE, "fonts"), os.path.join(OUT, "assets", "fonts"))
    write("assets/favicon.svg", FAVICON)
    write("index.html", page_home())
    write("recettes/index.html", page_index())
    write("recettes/gateau-de-kiki.html", page_kiki())
    write("mentions-legales.html", page_legal())
    write("404.html", page_404())
    write("robots.txt", "User-agent: *\nAllow: /\n" if INDEX else "User-agent: *\nDisallow: /\n")
    write(".nojekyll", "")
    print("site généré dans", OUT, "| final" if FINAL else "| version de travail", "| indexable" if INDEX else "| noindex", "| photos : %d ko" % (size // 1024))

if __name__ == "__main__":
    main()
