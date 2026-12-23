---
name: style-ryuga
description: Style de montage par defaut des videos YouTube longues 16:9 (style "Ryuga") - une image ou un extrait par phrase, coupes nettes sans transition, plaques colorees, titres de feu, barres, cartes, fiches et animations 3D. Utiliser des que l'utilisateur envoie un audio pour une video YouTube longue ou horizontale, ou dit "style Ryuga". Pas pour le TikTok vertical (skill style-objets).
---
# Style Ryuga (YouTube long 16:9 uniquement)

## Regles du style
- Une nouvelle image ou un nouvel extrait toutes les 1,5 a 3 s, qui montre exactement ce qui est dit. Jamais de plan fixe : zoom ou glisse lente sur les images.
- Coupes nettes, aucune transition, aucun swoosh. Pas de sous-titres mot a mot (`SOUS_TITRES = False`).
- Images peu zoomees, sujet entier. Beaucoup d'extraits de l'anime. Doublons permis seulement si necessaire.
- Texte court (30 caracteres max) : plaque `p` (rouge, bleu, or, violet), titre de feu `f` pour le mot fort, barre `b` pour une valeur.
- Bandeau en haut a gauche = le chapitre. Musique sombre a 0.10, 3 ou 4 bruitages doux, voix -14 LUFS.
- Brouillon 720p valide par l'utilisateur, puis version finale 1080p.

## Faire une video
1. Dossier du projet : `voix.mp3`, `fonts/`, `raw/0012.img` (images du wiki, `fetch_fandom.py`), `free/nom.jpg` (images libres), `clips/nom.mp4` (extraits).
2. `python transcrire.py voix.mp3 words.json` (faster-whisper) donne le temps de chaque mot.
3. Chercher partout : wiki Fandom, archive.org, iNaturalist (animaux), Cleveland Museum et Art Institute of Chicago (CC0), videos NPS (domaine public). Verifier sur planches, noter les credits.
4. Ecrire `scenes.py` : `DUR`, `FIX`, `SC = [(debut, visuel, "BANDEAU", [elements], {options}), ...]`. Voir `moteur/exemple/scenes.py`.
5. Verifier : `python style_combat.py planche.jpg --sheet 0 40` (fin de chaque scene), `--clips 0 20` (debut, milieu, fin des extraits), `OUT --at 12.5 30`.
6. Rendu : `bash rendu_combat.sh DOSSIER sortie.mp4` (720p) ou `... sortie.mp4 HD` (1080p). 12 morceaux, reprenable : supprimer `parts/N.mp4` pour refaire un morceau. Variable `PY` = python a utiliser (numpy, scipy, pillow).

## Visuels disponibles
| Ecriture | Effet |
|---|---|
| `12`, `"k12"`, `"nom"` | image plein ecran de raw/, raw3/ ou free/ ; options `z`, `cx`, `cy`, `dark`, `ecl` (eclairs) |
| `("v", "nom", position, {"b": 1.1, "vf": "filtre"})` | extrait video |
| `("sq", image)` | image encadree, pour les formats portrait |
| `("cards", fond, [(image, nom, couleur, instant)])` | 2 a 4 cartes |
| `("grid", fond, [(image, nom, instant)])` | enumeration, 5 par ligne |
| `("fiche", image, "TITRE", [("ARME", "valeur", instant)])` | fiche recapitulative |
| `(imageA, imageB)` | ecran partage ; options `ca`, `cb` |
| `("box", fond, {"lit":..., "ani":..., "tir":...})` | schema d'une boite vue du dessus (definir `AN`) |

## Objet 3D du sujet
Pour un objet qui n'existe pas en image, le construire en 3D (gratuit) : `moteur/boite3d/boite.html` est un coffret octogonal complet (rosace, tiroirs, medaillons) pilote par `seek(t)`. `npm i three`, mettre les images carrees dans `t/<nom>.jpg`, lancer `python3 -m http.server 8736 --bind 127.0.0.1`, puis `node capture.js boite 0 1050` et `node capture.js bijoux nom`. Assembler avec ffmpeg en `clips/boite.mp4` et l'utiliser comme un extrait.
