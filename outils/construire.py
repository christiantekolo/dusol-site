#!/usr/bin/env python3
"""Construit le site DuSol.

Chaque page est écrite dans contenu/pages/<page>.html : une première ligne
<!--{...}--> donne ses métadonnées (JSON), le reste est le contenu de <main>.
Ce script ajoute l'en-tête, le pied de page, les métadonnées de partage et
écrit les pages finales à la racine du dépôt, avec sitemap.xml et robots.txt.

Utilisation : python3 outils/construire.py
"""
import html
import json
import pathlib
import re
from datetime import date

from PIL import Image

RACINE = pathlib.Path(__file__).resolve().parent.parent
CONTENU = RACINE / "contenu" / "pages"
URL = "https://christiantekolo.github.io/dusol-site/"
VERSION = date.today().strftime("%Y%m%d")

# Ordre de lecture du site : sert au menu, au pied de page, au lien « Poursuivre » et au plan du site.
PAGES = [
    ("index", "Accueil"),
    ("qui-sommes-nous", "Qui sommes-nous"),
    ("domaines", "Domaines d'action"),
    ("programmes", "Programmes"),
    ("ou-nous-agissons", "Où nous agissons"),
    ("odd", "Objectifs de développement durable"),
    ("actualites", "Actualités et vidéos"),
    ("s-engager", "S'engager"),
    ("faire-un-don", "Faire un don"),
    ("contact", "Contact"),
    ("mentions-legales", "Mentions légales"),
    ("404", "Page introuvable"),
]
MENU = ["qui-sommes-nous", "domaines", "programmes", "ou-nous-agissons", "actualites", "s-engager"]
NOMS = dict(PAGES)

RESEAUX = [
    ("Facebook", "i-fb", "https://www.facebook.com/DuSolTogo/"),
    ("LinkedIn", "i-li", "https://www.linkedin.com/company/99276364/"),
    ("Instagram", "i-ig", None),  # adresse à compléter
    ("TikTok", "i-tt", None),     # adresse à compléter
    ("X (Twitter)", "i-x", "https://x.com/DuSol_tg"),
]


def lien(page):
    return "./" if page == "index" else f"{page}.html"


def reseaux(style):
    items = []
    for nom, icone, url in RESEAUX:
        svg = f'<svg aria-hidden="true"><use href="#{icone}"/></svg>'
        if url:
            items.append(f'<li><a href="{url}" target="_blank" rel="noopener" aria-label="DuSol sur {nom} (nouvel onglet)" title="{nom}">{svg}</a></li>')
        else:
            items.append(f'<li><span class="bientot" role="img" aria-label="{nom} : bientôt disponible" title="{nom} : bientôt">{svg}</span></li>')
    return f'<ul class="reseaux {style}">{"".join(items)}</ul>'


SPRITE = (RACINE / "outils" / "icones.svg").read_text().strip()

JEU = '''<canvas id="semis" aria-hidden="true"></canvas>
<div class="main-semeur" id="semeur" aria-hidden="true"><span class="anneau"></span><span class="graine"></span></div>
<div class="potager" id="potager" aria-hidden="true"><span class="pastille"><svg viewBox="0 0 20 20"><path d="M10 17V9" stroke="#F5F1E8" stroke-width="1.8" stroke-linecap="round"/><path d="M10 10C10 6 7 4 3.5 4 3.5 7.5 6 10 10 10z" fill="#9BC27E"/><path d="M10 9c0-3.5 2.6-5.5 6.5-5.5 0 3.5-2.5 5.5-6.5 5.5z" fill="#DFA851"/></svg></span><span id="pot-txt">Déplacez la souris pour semer</span><span class="jauge-pot"><i id="pot-j"></i></span></div>'''


def entete(page):
    items = []
    for p in MENU:
        courant = ' aria-current="page"' if p == page else ""
        items.append(f'<li><a href="{lien(p)}"{courant}>{NOMS[p]}</a></li>')
    courant = ' aria-current="page"' if page == "faire-un-don" else ""
    items.append(f'<li class="cta"><a href="faire-un-don.html"{courant}>Faire un don</a></li>')
    return f'''<header class="site" id="entete">
  <div class="wrap">
    <a class="brand" href="./" aria-label="DuSol, page d'accueil"><img src="logos/dusol-blanc.svg" alt="DuSol" width="160" height="50"></a>
    <button class="menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="nav-main">Menu</button>
    <nav class="main" id="nav-main" aria-label="Navigation principale">
      <ul>{"".join(items)}</ul>
    </nav>
  </div>
  <div class="lecture" aria-hidden="true"><i id="lecture"></i></div>
</header>'''


def pied():
    return f'''<footer class="strate site">
  <div class="wrap">
    <p class="devise">Gardiens des <em>Terres,</em><br>Bâtisseurs d'Avenir.</p>
    <div class="haut">
      <div>
        <img class="logo" src="logos/dusol-blanc.svg" alt="DuSol" width="186" height="58" loading="lazy">
        <p class="slogan">Gestion durable des sols pour un avenir résilient.</p>
        <div class="pied-reseaux">{reseaux("sombre")}</div>
      </div>
      <nav aria-label="Le réseau"><h2>DuSol</h2><ul><li><a href="qui-sommes-nous.html">Qui sommes-nous</a></li><li><a href="domaines.html">Domaines d'action</a></li><li><a href="programmes.html">Programmes</a></li><li><a href="ou-nous-agissons.html">Où nous agissons</a></li><li><a href="odd.html">Objectifs de développement durable</a></li></ul></nav>
      <nav aria-label="Agir"><h2>Agir</h2><ul><li><a href="faire-un-don.html">Faire un don</a></li><li><a href="s-engager.html">Devenir ambassadeur</a></li><li><a href="s-engager.html#partenaire">Devenir partenaire</a></li><li><a href="actualites.html">Actualités et vidéos</a></li><li><a href="contact.html">Contact</a></li></ul></nav>
      <div><h2>DuSol Togo</h2><ul><li><a href="mailto:dusoltogo@gmail.com">dusoltogo@gmail.com</a></li><li><a class="num" href="tel:+22891812618">+228 91 81 26 18</a></li><li><a class="num" href="tel:+22897713272">+228 97 71 32 72</a></li><li>Lomé, Togo</li></ul></div>
    </div>
    <div class="bas"><span>© <span class="num">{date.today().year}</span> DuSol Sustainable Network · Branche Togo : DuSol Togo, Lomé</span><a href="mentions-legales.html">Mentions légales et confidentialité</a></div>
  </div>
</footer>'''


def hero_page(m):
    h = m["hero"]
    fil = f'<nav class="fil" aria-label="Fil d\'Ariane"><ol><li><a href="./">Accueil</a></li><li aria-current="page">{h.get("fil", NOMS[m["page"]])}</li></ol></nav>'
    lignes = "".join(f'<span class="l"><span style="--d:{.12 + i * .12:.2f}s">{l}</span></span>' for i, l in enumerate(h["h1"]))
    chapo = f'<p class="chapo">{h["chapo"]}</p>' if h.get("chapo") else ""
    court = " court" if h.get("court") else ""
    return f'''<section class="hero-page{court} semer">
  <div class="fond"><img src="{h["photo"]}" alt="" fetchpriority="high"></div>
  <div class="wrap">
    {fil}
    <p class="rubrique">{h["rubrique"]}</p>
    <h1>{lignes}</h1>
    {chapo}
  </div>
  {('<p class="credit">' + h["legende"] + '</p>') if h.get("legende") else ""}
</section>'''


def poursuivre(m):
    suite = m.get("suite")
    if not suite:
        return ""
    return f'''<nav class="poursuivre" aria-label="Page suivante">
  <a class="wrap" href="{lien(suite)}">
    <span class="k">Poursuivre</span>
    <span class="t">{NOMS[suite]}</span>
    <span class="fleche" aria-hidden="true"><svg viewBox="0 0 48 48"><path d="M8 24h30M28 13l11 11-11 11"/></svg></span>
  </a>
</nav>'''


def dimensions(corps):
    """Ajoute largeur et hauteur aux images locales, pour éviter les sauts de mise en page."""
    def ajoute(mo):
        balise = mo.group(0)
        if " width=" in balise:
            return balise
        src = re.search(r'src="([^"]+)"', balise)
        if not src or src.group(1).startswith("http"):
            return balise
        f = RACINE / src.group(1)
        if f.suffix.lower() not in (".jpg", ".jpeg", ".png") or not f.exists():
            return balise
        with Image.open(f) as im:
            w, h = im.size
        return balise[:-1] + f' width="{w}" height="{h}">'
    return re.sub(r"<img\b[^>]*>", ajoute, corps)


def page(nom_fichier):
    texte = (CONTENU / nom_fichier).read_text()
    meta_brut, corps = texte.split("\n", 1)
    m = json.loads(meta_brut.strip()[4:-3])
    p = nom_fichier[:-5]
    m["page"] = p
    corps = corps.replace("{{reseaux sombre}}", reseaux("sombre")).replace("{{reseaux clair}}", reseaux("clair-r"))
    titre = m["titre"] if p == "index" else f'{m["titre"]} · DuSol'
    url = URL + ("" if p == "index" else f"{p}.html")
    image = URL + m.get("partage", "img/partage.jpg")
    fichier_partage = RACINE / m.get("partage", "img/partage.jpg")
    with Image.open(fichier_partage) as im:
        dims_partage = f'<meta property="og:image:width" content="{im.width}">\n<meta property="og:image:height" content="{im.height}">\n'

    desc = html.escape(m["description"], quote=True)
    jsonld = ""
    if p == "index":
        jsonld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "NGO", "name": "DuSol Togo",
            "alternateName": "DuSol", "url": URL, "logo": URL + "logos/favicon.png",
            "slogan": "Gestion durable des sols pour un avenir résilient", "foundingDate": "2023",
            "parentOrganization": {"@type": "Organization", "name": "DuSol Sustainable Network", "foundingDate": "2021"},
            "email": "dusoltogo@gmail.com", "telephone": "+228 91 81 26 18",
            "address": {"@type": "PostalAddress", "addressLocality": "Lomé", "addressCountry": "TG"},
            "areaServed": "Togo", "sameAs": [u for _, _, u in RESEAUX if u],
        }, ensure_ascii=False) + "</script>"
    robots = '<meta name="robots" content="noindex">' if p == "404" else ""
    # La page 404 peut être servie à n'importe quelle adresse : ses liens partent de la racine du site.
    base = '<base href="/dusol-site/">\n' if p == "404" else ""
    canon = "" if p == "404" else f'<link rel="canonical" href="{url}">'
    intro = hero_page(m) if "hero" in m else ""
    principal = dimensions(intro + "\n" + corps.strip() + "\n" + poursuivre(m))
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{base}<title>{html.escape(titre)}</title>
<meta name="description" content="{desc}">
{robots}{canon}
<meta name="theme-color" content="#1C2916">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="DuSol">
<meta property="og:title" content="{html.escape(titre, quote=True)}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
{dims_partage}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@DuSol_tg">
<link rel="icon" type="image/png" href="logos/favicon.png">
<link rel="apple-touch-icon" href="logos/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&amp;display=swap">
<link rel="stylesheet" href="assets/css/dusol.css?v={VERSION}">
{jsonld}
</head>
<body class="page-{p}">
<a class="evitement" href="#contenu">Aller au contenu</a>
{SPRITE}
{JEU}
<div class="grain" aria-hidden="true"></div>
{entete(p)}
<main id="contenu" tabindex="-1">
{principal}
</main>
{pied()}
<button class="haut-page" id="haut" type="button" aria-label="Revenir en haut de la page"><img src="logos/favicon.png" alt="" width="58" height="58"><span class="fl" aria-hidden="true"><svg viewBox="0 0 12 12"><path d="M6 10V2M2.5 5.5L6 2l3.5 3.5"/></svg></span></button>
<script src="assets/js/dusol.js?v={VERSION}" defer></script>
</body>
</html>
'''


def main():
    for p, _ in PAGES:
        (RACINE / f"{p}.html").write_text(page(f"{p}.html"))
    plan = "".join(f"  <url><loc>{URL}{'' if p == 'index' else p + '.html'}</loc><lastmod>{date.today()}</lastmod></url>\n"
                   for p, _ in PAGES if p != "404")
    (RACINE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + plan + "</urlset>\n")
    (RACINE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {URL}sitemap.xml\n")
    print(f"{len(PAGES)} pages construites.")


if __name__ == "__main__":
    main()
