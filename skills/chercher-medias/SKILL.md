---
name: chercher-medias
description: Trouve et telecharge tout seul les images et videos qui illustrent chaque moment d'un montage - a partir d'un audio (voix off generee par l'utilisateur), d'un script ou d'un brouillon video - y compris images officielles et extraits de dessins animes/anime (personnages, episodes, scenes), photos et videos libres (Wikimedia, Archive.org, NASA, Openverse, Dailymotion, Pexels/Pixabay si cle), puis monte la video verticale 1080x1920 avec sous-titres mot par mot. Utilise ce skill des que l'utilisateur envoie un audio ou une voix off a mettre en images, demande d'ajouter des images/extraits/B-roll/visuels, se plaint qu'il "ne voit rien de recherche sur le net", ou parle d'un personnage de dessin anime a montrer, meme sans dire "cherche".
---

# Chercher les visuels d'un montage soi-meme

> Chemins : le skill peut etre dans `~/.claude/skills/<nom>` ou `~/.claude/skills/synced/*/<nom>` (skills du profil). Toujours commencer par definir :
> `SK() { ls -d ~/.claude/skills/$1 ~/.claude/skills/synced/*/$1 2>/dev/null | head -1; }`

L'utilisateur genere sa voix off et veut recevoir une video ou chaque phrase montre ce qui est dit : le personnage cite, la scene de l'anime, l'objet, le lieu. Le travail lourd est fait par des scripts ; Claude ne fait que choisir les mots-cles et valider les vignettes sur une planche basse resolution.

Scripts dans `$(SK chercher-medias)/scripts/` (appeler python avec `-I`, chemin complet : `S=$(SK chercher-medias)/scripts`). Transcription : `uv run -q --with faster-whisper --with numpy python3 transcrire.py`.

## Etapes

1. **Ecouter** : `transcrire.py audio.mp3 work --model small --lang fr` -> `work/transcript.json`.
   (Brouillon video deja monte : meme commande sur la video.)
2. **Decouper en moments** : `moments.py work/transcript.json work/moments.json` (1,5 a 4 s par moment, cale sur la ponctuation ; rythme rapide TikTok).
3. **Choisir quoi montrer** pour chaque moment : remplir `requete` et `type` dans moments.json. Regles :
   - Personnage nomme (anime, dessin anime, jeu) -> `perso` avec son nom complet (image officielle AniList), ou `clip` avec "<serie> <personnage/episode> extrait" pour une scene qui bouge.
   - Action d'une serie ("Chat Noir attaque", "transformation") -> `clip`.
   - Objet, animal, lieu, notion reelle -> `image` ou `video` avec mots-cles en anglais (plus de resultats).
   - Concept abstrait, chiffre, liste -> pas de recherche : animation code (hyperframes-registry : texte cinetique, compteur, schema).
   - Varier : alterner clip / image / animation, jamais le meme visuel 2 fois de suite.
4. **Chercher** (lancer plusieurs moments en parallele) :
   `chercher.py "<requete>" --type <type> --n 8 --out work/c03` -> `planche.jpg` numerotee + `candidats.json`.
   Regarder la planche (Read), choisir le numero qui colle le mieux au texte du moment. Rien ne colle -> reformuler une fois, sinon animation code.
5. **Prendre** : `prendre.py work/c03/candidats.json 5 work/medias/m03.mp4 --debut 42 --duree 3` (clip : seulement la section utile ; image -> .jpg). Les credits s'ajoutent dans `work/medias/credits.txt`.
   `SOURCE_BLOQUEE` (YouTube depuis le cloud) -> prendre un autre numero (Dailymotion en premier) ; pour un extrait precis introuvable, demander a l'utilisateur le clip ou une capture.
   Pour trouver le bon instant dans un long clip : `voir-video` sur ce clip puis lire sa planche.
6. **Monter** :
   - Audio seul -> `monter_audio.py audio.mp3 work/moments.json sortie.mp4 --transcript work/transcript.json --brouillon` (540x960 rapide), validation par l'utilisateur, puis meme commande sans `--brouillon` (1080x1920, -14 LUFS, sous-titres mot par mot).
   - Brouillon deja monte avec carte centrale -> `integrer_medias.py brouillon.mp4 cues.json sortie.mp4` (cues = moments avec `file`).
   - Montage plus riche demande (zooms, transitions, bruitages) -> passer moments.json + medias a short-editing / hyperframes.
7. Envoyer le brouillon + la liste des credits.

## Sources et bascule
- Toutes gratuites sans cle : Wikimedia Commons, Openverse, NASA, Archive.org, AniList (persos/affiches anime), Dailymotion (extraits), recherche YouTube/Bilibili (souvent non telechargeable depuis le cloud).
- Avec cle gratuite (si l'utilisateur la fournit, via request_credential ou variable `PEXELS_API_KEY` / `PIXABAY_API_KEY`) : Pexels, Pixabay - meilleures videos B-roll verticales.
- Une source en 429/erreur est sautee automatiquement ("source indisponible"). Ne pas boucler dessus, ne pas contourner les limites.
- Dernier recours pour un plan cle impossible : generation IA DaVinci, prix annonce et accord de l'utilisateur avant.

## Droits
Images libres : noter licence et auteur (credits.txt). Extraits d'anime/dessins animes : extraits courts (2-4 s), transformes (recadres, sous-titres, voix off), crediter la serie ; prevenir l'utilisateur qu'une plateforme peut quand meme les signaler.
