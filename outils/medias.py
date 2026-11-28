"""Photos et vidéos du site DuSol : galeries, lecteurs vidéo et images d'aperçu.

Une vidéo vient soit d'un fichier chargé sur le site (champ « fichier »), soit d'un lien
vers un réseau (champ « adresse »). Dans les deux cas le site affiche un aperçu :
  - fichier : l'image d'aperçu choisie, sinon une image tirée de la vidéo (ffmpeg) ;
  - lien    : l'image d'aperçu choisie, sinon la miniature publiée par la plateforme
              (YouTube, Vimeo, TikTok), sinon une carte aux couleurs de DuSol.
Les lecteurs des plateformes ne se chargent qu'au clic : aucune connexion à un réseau
social tant que le visiteur ne lance pas la vidéo (voir les mentions légales).

Les images d'aperçu calculées sont enregistrées dans medias/apercus/ et réutilisées
aux constructions suivantes.
"""
import hashlib
import html
import json
import pathlib
import re
import shutil
import subprocess
import urllib.parse
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parent.parent
APERCUS = RACINE / "medias" / "apercus"
CACHE = APERCUS / "liens.json"

FORMATS_VIDEO = {".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/mp4", ".webm": "video/webm"}
COULEURS = ["#436336", "#4C371D", "#2F4A26", "#5C4424"]

PLATEFORMES = {
    "youtube": ("YouTube", "i-yt"),
    "vimeo": ("Vimeo", "i-play"),
    "facebook": ("Facebook", "i-fb"),
    "instagram": ("Instagram", "i-ig"),
    "tiktok": ("TikTok", "i-tt"),
    "linkedin": ("LinkedIn", "i-li"),
    "x": ("X", "i-x"),
    "lien": ("Lien", "i-play"),
}


def esc(texte):
    return html.escape(str(texte or "").strip(), quote=False)


def attr(texte):
    return html.escape(str(texte or "").strip(), quote=True)


def chemin_local(src):
    """L'éditeur visuel enregistre les fichiers avec un « / » initial ; le site utilise des chemins relatifs."""
    return str(src or "").strip().lstrip("/")


def existe(src):
    return bool(src) and (RACINE / chemin_local(src)).is_file()


# ---------- Mémoire des liens résolus (adresses de partage Facebook, miniatures absentes) ----------

try:
    _cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
except ValueError:
    _cache = {}
_cache_modifie = False


def enregistre_cache():
    if _cache_modifie:
        APERCUS.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(_cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n")


def _telecharge(url, limite=6_000_000):
    requete = urllib.request.Request(url, headers={"User-Agent": "DuSol-site-builder/1.0"})
    with urllib.request.urlopen(requete, timeout=10) as r:
        return r.geturl(), r.read(limite)


def _adresse_finale(url):
    """Une adresse de partage (facebook.com/share/…, fb.watch/…) redirige vers l'adresse de la vidéo."""
    global _cache_modifie
    cle = "lien:" + url
    if cle not in _cache:
        try:
            finale, _ = _telecharge(url, limite=1)
            finale = finale.split("?")[0]
            if "login" in finale:
                finale = url
        except Exception:
            return url
        _cache[cle] = finale
        _cache_modifie = True
    return _cache[cle]


def _miniature(cle, url_image=None, oembed=None):
    """Télécharge une fois la miniature d'une vidéo en ligne dans medias/apercus/."""
    global _cache_modifie
    nom = re.sub(r"[^a-z0-9-]+", "-", cle.lower()).strip("-")[:80] + ".jpg"
    cible = APERCUS / nom
    if cible.exists():
        return f"medias/apercus/{nom}"
    if _cache.get("sans:" + cle):
        return None
    try:
        if oembed:
            _, brut = _telecharge(oembed)
            url_image = json.loads(brut).get("thumbnail_url")
        if not url_image:
            raise ValueError("pas de miniature")
        _, image = _telecharge(url_image)
        if len(image) < 2000:
            raise ValueError("miniature vide")
        APERCUS.mkdir(parents=True, exist_ok=True)
        cible.write_bytes(image)
        print(f"Aperçu téléchargé : {cible.relative_to(RACINE)}")
        return f"medias/apercus/{nom}"
    except Exception:
        _cache["sans:" + cle] = True
        _cache_modifie = True
        return None


# ---------- Vidéos chargées sur le site ----------

def _ffmpeg():
    return shutil.which("ffmpeg") and shutil.which("ffprobe")


def _infos_fichier(chemin):
    """Durée et orientation d'une vidéo chargée sur le site (ffprobe), si disponible."""
    if not _ffmpeg():
        return {}
    try:
        sortie = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", str(chemin)],
            capture_output=True, text=True, timeout=60).stdout
        d = json.loads(sortie or "{}")
        flux = (d.get("streams") or [{}])[0]
        l, h = flux.get("width") or 0, flux.get("height") or 0
        rotation = abs(int(float(((flux.get("side_data_list") or [{}])[0]).get("rotation") or 0)))
        if rotation in (90, 270):
            l, h = h, l
        return {"duree": float((d.get("format") or {}).get("duration") or 0), "vertical": h > l > 0}
    except Exception:
        return {}


def _apercu_fichier(chemin):
    """Image tirée de la vidéo (vers la première seconde), enregistrée une fois pour toutes."""
    empreinte = hashlib.sha1(f"{chemin.name}{chemin.stat().st_size}".encode()).hexdigest()[:8]
    nom = f"video-{re.sub(r'[^a-z0-9-]+', '-', chemin.stem.lower()).strip('-')[:60]}-{empreinte}.jpg"
    cible = APERCUS / nom
    if cible.exists():
        return f"medias/apercus/{nom}"
    if not _ffmpeg():
        return None
    APERCUS.mkdir(parents=True, exist_ok=True)
    for instant in ("1", "0"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", instant, "-i", str(chemin), "-frames:v", "1",
                        "-vf", "scale='min(1280,iw)':-2", "-q:v", "3", str(cible)], capture_output=True, timeout=120)
        if cible.exists() and cible.stat().st_size > 0:
            print(f"Aperçu extrait de la vidéo : {cible.relative_to(RACINE)}")
            return f"medias/apercus/{nom}"
    return None


def duree_texte(secondes):
    if not secondes:
        return ""
    if secondes < 60:
        return f"{round(secondes)} s"
    return f"{max(1, round(secondes / 60))} min"


# ---------- Analyse d'une vidéo (fichier ou lien) ----------

def analyse(v):
    """Renvoie la description d'une vidéo, ou None si elle n'a ni fichier ni adresse valable."""
    v = v or {}
    titre = str(v.get("titre") or "").strip() or "Vidéo DuSol"
    apercu_choisi = chemin_local(v.get("apercu")) if existe(v.get("apercu")) else None
    base = {"titre": titre, "description": str(v.get("description") or "").strip(),
            "alt": str(v.get("description_video") or "").strip() or titre}

    fichier = chemin_local(v.get("fichier"))
    if fichier:
        chemin = RACINE / fichier
        if not chemin.is_file():
            print(f"Attention : vidéo introuvable, ignorée : {fichier}")
        else:
            if chemin.stat().st_size > 50_000_000:
                print(f"Attention : la vidéo {fichier} dépasse 50 Mo ; elle sera lente à charger.")
            infos = _infos_fichier(chemin)
            return {**base, "type": "fichier", "src": fichier,
                    "mime": FORMATS_VIDEO.get(chemin.suffix.lower(), "video/mp4"),
                    "apercu": apercu_choisi or _apercu_fichier(chemin),
                    "vertical": infos.get("vertical", False), "duree": duree_texte(infos.get("duree")),
                    "plateforme": None, "icone": "i-play", "lien": None, "integrer": None}

    adresse = str(v.get("adresse") or "").strip()
    if not adresse:
        return None
    if not re.match(r"https?://", adresse):
        adresse = "https://" + adresse
    u = urllib.parse.urlparse(adresse)
    hote = u.netloc.lower().removeprefix("www.").removeprefix("m.")
    chemin = u.path
    q = urllib.parse.parse_qs(u.query)
    d = {**base, "type": "lien", "lien": adresse, "integrer": None, "vertical": False, "duree": "",
         "apercu": apercu_choisi, "src": None}

    yt = None
    if hote in ("youtube.com", "music.youtube.com", "youtube-nocookie.com"):
        yt = (q.get("v") or [None])[0] or (re.match(r"/(?:shorts|embed|live|v)/([\w-]{6,})", chemin) or [None, None])[1]
        d["vertical"] = chemin.startswith("/shorts/")
    elif hote == "youtu.be":
        yt = chemin.strip("/").split("/")[0] or None
    if yt:
        d.update(plateforme="youtube", integrer=f"https://www.youtube-nocookie.com/embed/{yt}?autoplay=1&rel=0")
        d["apercu"] = d["apercu"] or _miniature(f"youtube-{yt}", f"https://i.ytimg.com/vi/{yt}/hqdefault.jpg")
    elif hote.endswith("vimeo.com"):
        m = re.search(r"/(\d{5,})", chemin)
        d["plateforme"] = "vimeo"
        if m:
            d["integrer"] = f"https://player.vimeo.com/video/{m.group(1)}?autoplay=1&dnt=1"
            d["apercu"] = d["apercu"] or _miniature(f"vimeo-{m.group(1)}", oembed="https://vimeo.com/api/oembed.json?url=" + urllib.parse.quote(adresse, safe=""))
    elif hote in ("facebook.com", "fb.watch", "web.facebook.com", "fb.com"):
        if "/share/" in chemin or hote == "fb.watch":
            adresse_video = _adresse_finale(adresse)
        else:
            adresse_video = adresse
        d["plateforme"] = "facebook"
        d["vertical"] = "/reel/" in adresse_video
        d["integrer"] = ("https://www.facebook.com/plugins/video.php?autoplay=1&show_text=false&href="
                         + urllib.parse.quote(adresse_video, safe=""))
    elif hote == "instagram.com":
        m = re.search(r"/(p|reel|reels|tv)/([\w-]+)", chemin)
        d["plateforme"] = "instagram"
        d["vertical"] = True
        if m:
            d["integrer"] = f"https://www.instagram.com/{'reel' if m.group(1).startswith('reel') else 'p'}/{m.group(2)}/embed"
    elif hote.endswith("tiktok.com"):
        m = re.search(r"/video/(\d+)", chemin)
        d["plateforme"] = "tiktok"
        d["vertical"] = True
        if m:
            d["integrer"] = f"https://www.tiktok.com/embed/v2/{m.group(1)}"
            d["apercu"] = d["apercu"] or _miniature(f"tiktok-{m.group(1)}", oembed="https://www.tiktok.com/oembed?url=" + urllib.parse.quote(adresse, safe=""))
    elif hote.endswith("linkedin.com"):
        m = re.search(r"(?:activity|ugcPost|share)[:-](\d{10,})", adresse)
        d["plateforme"] = "linkedin"
        if m:
            genre = "ugcPost" if "ugcPost" in adresse else "share" if re.search(r"share[:-]\d", adresse) else "activity"
            d["integrer"] = f"https://www.linkedin.com/embed/feed/update/urn:li:{genre}:{m.group(1)}"
    elif hote in ("x.com", "twitter.com", "mobile.twitter.com"):
        d["plateforme"] = "x"
    else:
        d["plateforme"] = "lien"
    d["nom_plateforme"], d["icone"] = PLATEFORMES[d["plateforme"]]
    return d


# ---------- Rendu HTML ----------

ICONE_LIRE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5l13 7.5-13 7.5z"/></svg>'


def cadre(d, rang=0):
    """Zone de lecture d'une vidéo : lecteur intégré, aperçu cliquable ou carte vers le réseau."""
    vertical = " vertical" if d.get("vertical") else ""
    couleur = COULEURS[rang % len(COULEURS)]
    image = f'<img src="{attr(d["apercu"])}" alt="" loading="lazy">' if d.get("apercu") else ""
    sans_image = "" if d.get("apercu") else " sans-apercu"
    if d["type"] == "fichier":
        poster = f' poster="{attr(d["apercu"])}"' if d.get("apercu") else ""
        src = d["src"] if d.get("apercu") else d["src"] + "#t=0.5"
        return (f'<div class="cadre{vertical}"><video controls playsinline preload="metadata"{poster} aria-label="{attr(d["alt"])}">'
                f'<source src="{attr(src)}" type="{d["mime"]}">'
                f'<a href="{attr(d["src"])}">Télécharger la vidéo</a></video></div>')
    nom = d["nom_plateforme"]
    etiquette = f'<span class="plateforme"><svg aria-hidden="true"><use href="#{d["icone"]}"/></svg>{esc(nom)}</span>' if d["plateforme"] != "lien" else ""
    if d.get("integrer"):
        return (f'<div class="cadre{vertical}{sans_image}" style="--c:{couleur}" data-integrer="{attr(d["integrer"])}" data-titre="{attr(d["titre"])}">'
                f'{image}{etiquette}'
                f'<button class="jouer-v" type="button" aria-label="Lire la vidéo « {attr(d["titre"])} » ({attr(nom)})"><span>{ICONE_LIRE}</span></button>'
                f'<span class="avis">Lecture via {esc(nom)}</span></div>')
    texte = f"Regarder sur {nom}" if d["plateforme"] != "lien" else "Regarder la vidéo"
    return (f'<a class="cadre{vertical}{sans_image}" style="--c:{couleur}" href="{attr(d["lien"])}" target="_blank" rel="noopener" '
            f'aria-label="{attr(d["titre"])}, {attr(texte.lower())} (nouvel onglet)">{image}{etiquette}'
            f'<span class="jouer-v"><span>{ICONE_LIRE}</span></span><span class="avis">{esc(texte)}</span></a>')


def lecteur(d, rang=0, numero=None):
    """Une vidéo avec son titre, pour les vidéothèques et les articles."""
    no = f'<span class="no num">{numero:02d}</span>' if numero else ""
    desc = f'<p class="desc">{esc(d["description"])}</p>' if d.get("description") else ""
    lien = ""
    if d["type"] == "lien" and d.get("integrer"):
        lien = f'<a class="voir" href="{attr(d["lien"])}" target="_blank" rel="noopener">Voir sur {esc(d["nom_plateforme"])}</a>'
    elif d["type"] == "fichier" and d.get("duree"):
        lien = f'<span class="voir num">{esc(d["duree"])}</span>'
    vertical = " vertical" if d.get("vertical") else ""
    return (f'<figure class="lecteur{vertical}">{cadre(d, rang)}'
            f'<figcaption>{no}<span class="tt">{esc(d["titre"])}</span>{desc}{lien}</figcaption></figure>')


def videotheque(liste, numeros=False):
    videos = [d for d in (analyse(v) for v in liste or []) if d]
    if not videos:
        return ""
    return '<div class="videotheque">' + "".join(lecteur(d, i, i + 1 if numeros else None) for i, d in enumerate(videos)) + "</div>"


def galerie(photos):
    """Galerie de photos agrandissables. Chaque élément : {image, legende} (ou un simple chemin)."""
    figures = []
    for p in photos or []:
        if isinstance(p, str):
            p = {"image": p}
        src = chemin_local((p or {}).get("image"))
        if not src:
            continue
        if not (RACINE / src).is_file():
            print(f"Attention : photo introuvable, ignorée : {src}")
            continue
        legende = str(p.get("legende") or "").strip()
        cap = f"<figcaption>{esc(legende)}</figcaption>" if legende else ""
        figures.append(f'<figure><a href="{attr(src)}" data-agrandir data-legende="{attr(legende)}">'
                       f'<img src="{attr(src)}" alt="{attr(legende)}" loading="lazy"></a>{cap}</figure>')
    if not figures:
        return ""
    classe = " une" if len(figures) == 1 else " deux" if len(figures) == 2 else ""
    return f'<div class="galerie{classe}">' + "".join(figures) + "</div>"


def nombre_photos(photos):
    return sum(1 for p in photos or [] if chemin_local((p if isinstance(p, str) else (p or {}).get("image"))))


def premiere_photo(photos):
    for p in photos or []:
        src = chemin_local(p if isinstance(p, str) else (p or {}).get("image"))
        if src and (RACINE / src).is_file():
            return src, ("" if isinstance(p, str) else str(p.get("legende") or ""))
    return None, ""


LIGNE_VIDEO = re.compile(r"^<p>(?:<a href=\"([^\"]+)\">[^<]*</a>|(https?://\S+))</p>$", re.M)


def videos_dans_texte(corps_html):
    """Dans le texte d'un article, un lien vidéo seul sur sa ligne devient un lecteur."""
    def remplace(m):
        url = html.unescape(m.group(1) or m.group(2))
        if re.search(r"\.(mp4|webm|mov|m4v)$", url, re.I) and not url.startswith("http"):
            d = analyse({"fichier": url, "titre": ""})
        else:
            d = analyse({"adresse": url})
        if not d or (d["type"] == "lien" and not d.get("integrer") and d["plateforme"] == "lien"):
            return m.group(0)
        return f'<div class="video-texte">{cadre(d)}</div>'
    return LIGNE_VIDEO.sub(remplace, corps_html)
