---
name: style-youtube
description: Style de montage par defaut de toutes les videos YouTube longues 16:9 - melange "Vignettes" (extraits plein ecran, gros titres blanc et jaune, tableaux sombres a vignettes lumineuses, fiches perso, jauges, personnage presentateur) et "Ryuga" (titres de feu, plaques colorees, cartes, objet 3D). Utiliser des que l'utilisateur envoie un audio pour une video YouTube longue ou horizontale. Pas pour le TikTok vertical (skill style-objets).
---
# Style YouTube = Vignettes + Ryuga (16:9 uniquement)

## Regles
- Base Vignettes (environ 70 %) : extraits de l'anime plein ecran, 1,5 a 3 s, coupes franches, zoom ou glisse lente. L'image montre exactement ce qui est dit. Sujet entier, pas trop zoome.
- Touches Ryuga (environ 30 %) aux moments forts : titre de feu pour le mot choc, plaque coloree, combat, comparaison, objet 3D du sujet. Jamais deux tableaux du meme type a la suite.
- Un seul systeme de texte par scene : soit Vignettes, soit Ryuga. Pas de sous-titres, pas de bandeau, pas de HUD.
- Un titre "SUSPECT 1 : *NOM*" ou "MA *THEORIE*" ouvre chaque partie. Un tableau toutes les 8 a 15 s.
- Un personnage presentateur de la serie (celui qui enquete ou raconte) revient entre les arguments, 4 a 6 fois.
- Son : pas de musique ; bruitages varies et doux, au moins 6 dB sous la voix ; quelques swoosh legers sur les tableaux, jamais sur les coupes d'extraits ; -14 LUFS.
- Brouillon 720p complet valide par l'utilisateur, puis 1080p. Ne jamais reprendre les images ou le pseudo du createur modele.

## Quel visuel pour quelle phrase
| Ce qui est dit | Scene |
|---|---|
| Action, emotion, moment de l'episode | `F` extrait plein ecran |
| Nouvelle partie | `T` titre sur fond floute |
| Presentation d'un personnage | `FICHE` infos une par une |
| Enumeration, suspects | `BD` places `q0-q3`, `t0-t2` ou `g0-g3` avec `slots` |
| Lien, cause, heritage | `BD` places `L` et `Rr` avec `links` |
| Dilemme, comparaison | `BD` avec `div=1` (ligne centrale) |
| Quelque chose monte ou baisse | `BARRES` |
| Elimination, un seul reste | `dim=instant` sur les cartes eliminees |
| Mot choc, combat, revelation | `RY` avec `FEU` ou `PL` |
| Objet introuvable en image | objet 3D (voir skill style-ryuga), puis extrait |

## Animations maison (`moteur/anim.js`, scene `A(t, nom, ...)` dans plan.py)
L'utilisateur les aime : en mettre 10 a 20 sur une video longue, une toutes les 20 a 40 s, sur les idees sans image possible.
| Nom | Sert a | Parametres |
|---|---|---|
| `chaines` | prisonnier, esclave | `tt`, `txt` |
| `laisse` | regles qui limitent un personnage | `L=[(texte, instant)]` |
| `saisons` | cartes par saison, puis chaines | `t0, pas, I=[(image, cadrage 0-1)]` |
| `roue` | cycle, liste de porteurs ; `brise=instant` le fait exploser | `N=[(image, nom, instant)], txt, fin` |
| `frise` | temps qui passe | `titre, M=[(texte, instant, couleur)]` |
| `nuee` | foule de papillons ou d'akumas | `txt, tt, rouge, poids, broche` |
| `virus` | contamination, reseau, influence | `N=[(image, nom, x, y, instant)], de, tb, txt` |
| `jauge` | urgence, danger | `txt, t0, t1, fin` |
| `ancre` / `cosmos` | lien brise / liberation | `casse, txt, fin` / `txt, tt` |
| `fissure`, `cata`, `contenir` | objet qui casse, frappe, explosion retenue | `c` ou `hit`, `txt, fin` |
| `poussiere`, `envol` | objet ou personnage qui se dissout en poussiere ou papillons | `txt, tt` |
- Personnages detoures attendus dans `cut/*.png` (noo, noo2, noo3, noo4, plagg4) : changer les noms dans anim.js pour un autre sujet ; detourage avec `moteur/exemple/detourer.py` (modele isnet general, pas la version anime).
- Bruitages a poser soi-meme dans `BRUITS` sur chaque impact.
- `CROP=dict(nom="iw*0.8:ih*0.8:iw*0.1:ih*0.08")` dans plan.py recadre un episode qui a des sous-titres incrustes.
- `planche.sh NOM` : planche exacte d'un episode toutes les 3 s (lit `src/NOM.mp4`, ecrit `ex/`). `scenes_vues.sh` : une image par plan (serveur sur 8744 lance).

## Faire une video
1. `bash moteur/nouveau.sh DOSSIER` copie les deux moteurs. Ajouter `voix.mp3`, `clips/nom.mp4`, `raw/0012.img`, `free/nom.jpg`.
2. `python transcrire.py voix.mp3 words.json`, puis reperer les plans sur planches contact.
3. Ecrire `plan.py` : vocabulaire dans `outils.py`, exemple dans `moteur/exemple/plan.py`. Sources : `"nom:12.5"` (extrait a 12,5 s), `"i12"`, `"k12"`, `"nom"` (images fixes). `DUR` = duree de la voix, `BRUITS` = sons poses sur le sens (photo, grave, coeur, ding, boum, papier, faux, swoosh).
4. `PY=python bash moteur/rendu.sh DOSSIER sortie.mp4` (720p) ou `... HD` (1080p). `PY` doit avoir numpy, scipy, pillow. `prep.py` evite les coupes internes des episodes et signale les plans trop courts : changer la source si une coupe gene.
5. Verifier avant l'envoi : planche d'une image par scene, `blackdetect` et `freezedetect`, volume -14 LUFS. Un tableau dont la premiere carte arrive apres 0,3 s doit avoir `slots`, sinon il parait vide.
6. Apres un changement de `plan.py`, effacer seulement les morceaux touches (`partsLARGEUR/N.mp4`, N = image de depart, 120 images par morceau).
