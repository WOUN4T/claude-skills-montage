---
name: voir-video
description: Voir et ecouter n'importe quelle video a partir de son lien (TikTok, Instagram Reels, YouTube/Shorts, X, Facebook, Dailymotion, Vimeo, Bilibili, lien direct .mp4) ou d'un fichier envoye - telecharge, transcrit (sous-titres de la plateforme ou whisper local gratuit), fait des planches contact horodatees basse resolution, mesure le rythme de montage (coupes/s) et le volume. Utilise ce skill des que l'utilisateur colle un lien video ou envoie une video et demande ce qu'elle contient, de la resumer, de la regarder, de l'analyser, d'en copier le style, d'en tirer un script, ou quand un autre skill (steal, apprendre-competence, outliers) a besoin du contenu d'une video, meme s'il ne dit pas "regarde".
---

# Voir et ecouter une video depuis un lien

> Chemins : le skill peut etre dans `~/.claude/skills/<nom>` ou `~/.claude/skills/synced/*/<nom>` (skills du profil). Toujours commencer par definir :
> `SK() { ls -d ~/.claude/skills/$1 ~/.claude/skills/synced/*/$1 2>/dev/null | head -1; }`

Le but : comprendre une video comme un humain qui la regarde (images + son + rythme) en depensant le moins de tokens possible. On ne lit jamais les frames une par une : une ou deux planches contact 320px suffisent, plus la transcription texte.

## Lancer

```bash
bash "$(SK voir-video)/scripts/voir.sh" "<lien ou fichier>" <dossier_sortie> [base|small]
```
- `base` pour une video longue (> 5 min) ou si seul le sens compte ; `small` (defaut) pour une bonne transcription francaise.
- Sorties dans le dossier : `info.txt` (titre, auteur, vues, likes, duree, format, coupes/s, loudness), `transcript.txt` (+ `transcript.json` avec mots horodates si whisper), `planche_01.jpg`... (6x4 vignettes horodatees), `coupes.txt` (instants des changements de plan), `video.mp4`.

## Lire le resultat (ordre economique)
1. `cat info.txt` et `transcript.txt` (texte, pas cher).
2. Regarder `planche_01.jpg` avec Read ; les suivantes seulement si necessaire.
3. Besoin d'un detail precis a un instant T : extraire une seule image `ffmpeg -ss T -i video.mp4 -frames:v 1 -vf scale=480:-2 f.jpg`.

Puis repondre a la vraie question de l'utilisateur (resume, hook, structure, style, idee a reprendre) en quelques lignes.

## Quand le telechargement echoue
Le script renvoie `ECHEC_TELECHARGEMENT` avec la raison. Cas frequents dans le cloud :
- YouTube "Sign in to confirm you're not a bot" / "not available" : les IP cloud sont bloquees. Ne pas chercher a contourner (pas d'usurpation de navigateur, pas de faux user-agent, pas de cookies d'autrui).
- Instagram/TikTok prives ou demandant connexion.
Alors, dans cet ordre : chercher la meme video ailleurs (meme titre sur Dailymotion/TikTok/X via `chercher-medias --type clip`), sinon demander a l'utilisateur d'envoyer le fichier (ou une capture d'ecran) ou de relier son ordinateur (Remote Control) ou yt-dlp marche avec sa connexion.

## Notes
- Video muette ou musique seule : transcription vide, c'est normal ; decrire alors la musique/les sons a partir du loudness et des planches.
- Plusieurs videos a analyser (ex. 3 videos virales) : lancer les scripts en parallele, puis comparer `info.txt` (coupes/s, duree, vues) dans un petit tableau.
