---
name: apprendre-competence
description: Apprend une competence a partir du lien d'une video (tutoriel, demo, "comment j'ai fait", montage, effet, prompt, workflow, outil IA) et la reproduit - regarde et ecoute la video, extrait les etapes, outils, reglages et prompts, refait le resultat ici, puis la sauvegarde en nouveau skill reutilisable. Utilise ce skill des que l'utilisateur envoie un lien ou une video en disant "apprends", "fais pareil", "reproduis", "copie ce qu'il fait", "je veux savoir faire ca", "ajoute ca a tes competences", ou montre un tuto qu'il veut appliquer a ses propres videos.
---

# Apprendre une competence depuis une video

> Chemins : le skill peut etre dans `~/.claude/skills/<nom>` ou `~/.claude/skills/synced/*/<nom>` (skills du profil). Toujours commencer par definir :
> `SK() { ls -d ~/.claude/skills/$1 ~/.claude/skills/synced/*/$1 2>/dev/null | head -1; }`

Objectif : que l'utilisateur n'ait plus jamais a reexpliquer. On regarde la video une fois, on comprend la methode, on la prouve sur un vrai exemple, et on la fige dans un skill.

## 1. Regarder la video
`bash "$(SK voir-video)/scripts/voir.sh" "<lien>" work/tuto small`
Lire `info.txt` (la description contient souvent les liens, repos, prompts), `transcript.txt`, puis `planche_01.jpg`. Pour un passage cle (une commande a l'ecran, un reglage) extraire l'image a cet instant en 720px et la lire. Echec de telechargement : suivre la section "Quand le telechargement echoue" de voir-video.

## 2. Classer ce qu'il faut apprendre
- **Style de montage** (coupes, sous-titres, zooms, sons) -> utiliser le skill `steal` sur la video : il cree un style nomme que short-editing applique. Pas besoin d'un nouveau skill.
- **Technique faisable en code** (effet ffmpeg, animation, texte cinetique, transition, format de video) -> ecrire le script.
- **Outil/IA externe** (site, appli, modele) -> trouver l'equivalent : d'abord local gratuit, puis gratuit en ligne, puis connecteur deja branche (DaVinci, ElevenLabs), payant en dernier avec prix annonce.
- **Methode/strategie** (hook, structure de script, niche) -> regles ecrites dans le skill, avec un exemple.

Ecrire en 5-10 lignes : resultat vise, etapes, outils, reglages exacts, ce qu'on remplace et par quoi.

## 3. Reproduire
Refaire le resultat sur un petit exemple (fichier de l'utilisateur sinon media libre via chercher-medias), en brouillon basse resolution. Comparer avec la video source sur planche contact (cote a cote) et corriger 1-2 fois max. Montrer le brouillon a l'utilisateur.

## 4. Sauvegarder en skill
Si la competence resservira (presque toujours) :
- Avant d'ecrire, verifier qu'un skill installe ne fait pas deja ca (`ls ~/.claude/skills ~/.claude/skills/synced/*/`, grep sur les descriptions) ; si oui, l'enrichir plutot que dupliquer.
- Creer `~/.claude/skills/<nom-court>/SKILL.md` (frontmatter `name` + `description` precise et "insistante" avec les phrases que dirait l'utilisateur) + `scripts/` avec le code qui a marche a l'etape 3. Expliquer le pourquoi, pas des MUST.
- Credits : citer la video source dans le SKILL.md.
- Rendre permanent : empaqueter `cd "$(SK skill-creator)" && python -m scripts.package_skill ~/.claude/skills/<nom> /home/user` puis envoyer le `.skill` avec SendUserFile ; dire a l'utilisateur de cliquer "enregistrer" sur la carte pour l'avoir dans tous ses environnements (le dossier du conteneur disparait a la fin de la session).
- Une ligne de bilan : nom du skill, ce qu'il fait, comment le declencher.

## Limites honnetes
- Ce qu'on ne peut pas reproduire ici (logiciel payant sur PC, GPU lourd, compte de l'utilisateur) : le dire, proposer l'equivalent gratuit, ou l'ordinateur de l'utilisateur via Remote Control.
- Ne pas copier un contenu protege tel quel (musique, video, personnage d'un autre createur) : on apprend la methode, pas l'oeuvre.
