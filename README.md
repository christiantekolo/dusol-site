# DuSol — site web

Site du réseau DuSol (DuSol Sustainable Network) et de sa branche Togo, DuSol Togo.
En ligne : https://christiantekolo.github.io/dusol-site/

## Pages

| Page | Fichier |
| --- | --- |
| Accueil | `index.html` |
| Qui sommes-nous | `qui-sommes-nous.html` |
| Domaines d'action | `domaines.html` |
| Programmes | `programmes.html` |
| Où nous agissons | `ou-nous-agissons.html` |
| Objectifs de développement durable | `odd.html` |
| Actualités et vidéos | `actualites.html` |
| S'engager | `s-engager.html` |
| Faire un don | `faire-un-don.html` |
| Contact | `contact.html` |
| Mentions légales et confidentialité | `mentions-legales.html` |
| Page introuvable | `404.html` |

## Modifier le site

Les pages à la racine sont **générées** : ne les modifiez pas directement.

1. Modifiez le contenu dans `contenu/pages/<page>.html`. La première ligne de chaque fichier
   contient les informations de la page (titre, description, photo d'en-tête, page suivante).
2. L'en-tête, le menu, le pied de page et les métadonnées de partage sont dans `outils/construire.py`.
3. Reconstruisez le site :

   ```bash
   python3 outils/construire.py
   ```

   Le script écrit les pages, `sitemap.xml` et `robots.txt`. Il nécessite Python 3 et Pillow.

Carte du Togo : limites régionales geoBoundaries, d'après © contributeurs d'OpenStreetMap (ODbL).

Styles : `assets/css/dusol.css`. Comportements (jeu de semis, carte, ODD, module de don…) : `assets/js/dusol.js`.

## À compléter

- Adresses Instagram et TikTok (`RESEAUX` dans `outils/construire.py`).
- Coûts unitaires du module de don (`CAUSES` dans `assets/js/dusol.js`), aujourd'hui indicatifs.
- Présentation du programme SolVie et titres des vidéos Facebook.

## Publication avec GitHub Pages

Settings → Pages → « Deploy from a branch », branche `main`, dossier `/ (root)`.
