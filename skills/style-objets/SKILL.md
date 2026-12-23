---
name: style-objets
description: Style de montage par defaut des videos TikTok verticales (1080x1920) - vrais objets animes sur fond bleu nuit, sous-titres mot par mot, scene continue. Deux variantes a cumuler (A - livre, compteur, loupe, branches, tampon ; B - plaque a billes, pellicule, cloches de verre, main qui compte, gros bouton, polaroids, chiffres geants). Utiliser des que l'utilisateur envoie un audio pour une video TikTok, Reels ou verticale. Pas pour le YouTube long 16:9.
---
# Style objets (TikTok vertical uniquement)

## Regles du style
- Fond #050a14 presque noir. Contenu entre 28 et 86 % de la hauteur, bas vide. Mouvements continus avec flou de mouvement, pas de coupe seche, pas de cadre neon, pas d'avatar.
- Sous-titres a 19 % de la hauteur, Saira ExtraCondensed, 1-2 lignes, mot par mot avec flou d'entree : gris-violet #7a7c96 = deja dit, blanc = en cours, turquoise #6ff5e0 = mots-cles.
- Pas de musique, pas de swoosh, bruitages doux et rares, -14 LUFS.
- Vraies images et extraits de l'episode, qui correspondent a ce qui est dit. Personnages detoures avec la tete entiere.
- Ne jamais reprendre le pseudo, le filigrane ou les images du createur modele.

## Cumuler les deux variantes dans une meme video
Choisir pour chaque phrase l'objet qui illustre l'idee, en alternant A et B, jamais deux fois de suite le meme :

| Ce qui est dit | Objet | Variante |
|---|---|---|
| sujet principal | 1 objet-metaphore cree pour le sujet, qui revient toute la video | A et B |
| extrait, scene precise | pellicule qui defile puis se cale (titre + saison au-dessus) | B |
| detail a regarder | loupe ronde | A |
| histoire, chapitre, episode | livre ouvert, page qui tourne, case N&B qui passe en couleur | A |
| nombre qui monte | compteur chrome | A |
| quantite, total, "tous" | plaque a billes qui se remplit + zoom arriere | B |
| chiffre cle | chiffre blanc geant | B |
| enumeration de 2 a 5 | main qui compte, une cloche de verre par doigt | B |
| suspects, liens | cartes "?" sur les branches qui se retournent | A |
| personne citee | polaroid qui se pose | B |
| mort, danger | personnage qui devient pierre, halo rouge | A et B |
| alerte, declencheur, spoiler | gros bouton rouge (B) ou tampon sur papier (A) | A et B |
| fin | tous les objets reunis dans le meme plan | A et B |

## Fabriquer une video
1. Copier `moteur/` dans le dossier du projet ; `npm i three` seulement pour creer de nouveaux objets 3D.
2. `transcrire.py voix.mp3 mots.json` donne le temps de chaque mot.
3. Partir de `scene.html` (A) ou `variante.html` (B) : ce sont des exemples complets de 14,9 s. Adapter `G` (sous-titres : `*` mot-cle, `|` retour a la ligne), `E` (positions dans le temps), `VIS` (visibilite), et `seek(t)`. Pour cumuler, copier les blocs HTML et les lignes de `seek` de l'autre fichier.
4. Images a fournir (non incluses, droits de la serie) : `a/nath.png`, `a/adri.png`, `a/D_*.png` detoures avec `cut.py` ; `a/P_*.jpg`, `a/p_*.jpg` portraits carres ; `clips/<nom>/001.jpg...` extraits en 960x540 a 30 i/s ; pages du livre avec `book.py`.
5. Nouvel objet : l'ajouter dans `obj.html`, puis `node shot.js nom` (PNG transparent, gratuit).
6. `python srv.py &` puis brouillon : `PAGE=variante.html node cap.js g 1 0 447 13` et `sheet.py g planche.jpg`. Verifier la planche.
7. Rendu : 4 `cap.js` en parallele a l'echelle 2 (`PAGE=... node cap.js f 2 debut fin`), `son.py` ou `son_b.py voix.mp3 duree`, `fin.sh f son.wav sortie.mp4`. Arreter le serveur.
8. Controler : -14 LUFS, blackdetect, freezedetect, planche contact, sous-titres jamais recouverts.

Prerequis : Playwright + Chromium, ffmpeg, Python avec numpy, scipy, Pillow, onnxruntime. Compter 1 a 2 min de rendu pour 15 s.

## Credits des images incluses
- `a/main4.png` : main photographiee par Basile Morin, Wikimedia Commons, CC BY-SA 4.0 (detouree, un doigt retire). A crediter dans la description de la video.
- `a/main1.png` : image generee. Autres objets : crees en code. Polices : OFL.
