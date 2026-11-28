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

## Modifier le contenu sans coder : l'éditeur visuel

L'équipe modifie les actualités, l'événement à la une, les vidéos et les coordonnées depuis
**Pages CMS**, un éditeur en ligne relié à ce dépôt.

1. Se connecter sur https://app.pagescms.org avec son compte GitHub
   (chaque personne doit être invitée sur le dépôt : Settings → Collaborators).
2. Choisir le dépôt `dusol-site`, branche `main`.
3. Modifier une rubrique, puis cliquer sur **Save**.
4. Le site se met à jour tout seul en deux à trois minutes (onglet **Actions** du dépôt pour suivre).

| Rubrique de l'éditeur | Ce qu'elle change | Fichier |
| --- | --- | --- |
| Actualités | Cartes de la page Actualités ; une page par actualité qui a un texte complet | `contenu/actualites/*.md` |
| Événement à la une | Bloc de l'accueil, compte à rebours, présentation et programme | `contenu/donnees/evenement.yml` |
| Vidéos sur nos réseaux | Cartes « Nos autres vidéos » | `contenu/donnees/videos.yml` |
| Coordonnées et réseaux sociaux | Courriel, téléphones, liens des réseaux, partout sur le site | `contenu/donnees/site.yml` |

Les photos ajoutées depuis l'éditeur vont dans `img/actualites/` et sont réduites automatiquement.
Une actualité cochée « Brouillon » n'est pas publiée.

## Modifier le site (personne technique)

Les pages à la racine sont **générées** : ne les modifiez pas directement.

- Textes des pages : `contenu/pages/<page>.html`. La première ligne contient les informations de
  la page (titre, description, photo d'en-tête, page suivante). Les repères `{{...}}` sont remplacés
  par les contenus de l'éditeur visuel.
- En-tête, menu, pied de page, métadonnées et rendu des contenus : `outils/construire.py`.
- Styles : `assets/css/dusol.css`. Comportements (jeu de semis, carte, ODD, module de don…) : `assets/js/dusol.js`.

Pour vérifier en local :

```bash
pip install -r outils/requirements.txt
python3 outils/construire.py
```

Il n'est pas obligatoire de reconstruire avant d'envoyer : l'action GitHub **Construire le site**
(`.github/workflows/construire.yml`) reconstruit les pages à chaque modification de `main`.
Si la construction échoue (par exemple une date mal saisie), le site en ligne reste inchangé
et l'erreur est visible dans l'onglet **Actions**.

Carte du Togo : limites régionales geoBoundaries, d'après © contributeurs d'OpenStreetMap (ODbL).

## Nom de domaine personnalisé

1. Acheter le domaine, puis créer chez le bureau d'enregistrement :
   - quatre enregistrements `A` pour `@` : `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153` ;
   - un enregistrement `CNAME` pour `www` : `christiantekolo.github.io`.
2. Dans GitHub : Settings → Pages → Custom domain, saisir le domaine et enregistrer.
   GitHub ajoute un fichier `CNAME` au dépôt.
3. L'action reconstruit alors le site avec la nouvelle adresse (liens de partage, sitemap, page 404).
4. Une fois le certificat émis, cocher **Enforce HTTPS**.

## À compléter

- Adresses Instagram et TikTok (rubrique « Coordonnées et réseaux sociaux »).
- Coûts unitaires du module de don (`CAUSES` dans `assets/js/dusol.js`), aujourd'hui indicatifs.
- Présentation du programme SolVie et titres des vidéos Facebook.

## Publication avec GitHub Pages

Settings → Pages → « Deploy from a branch », branche `main`, dossier `/ (root)`.
