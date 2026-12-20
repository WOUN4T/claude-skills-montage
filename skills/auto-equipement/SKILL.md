---
name: auto-equipement
description: Quand une tache demandee necessite une competence, un outil, un skill, un connecteur ou un plugin qui manque, le trouver et l'installer soi-meme (ou le creer) puis faire la tache, sans attendre qu'on le demande. Utilise ce skill des qu'il manque quelque chose pour accomplir une demande - commande introuvable, format inconnu, plateforme non geree, "je ne peux pas faire ca", besoin d'un nouveau service (voix, musique, images, upload, plateforme sociale) - ou quand l'utilisateur dit "installe ce qu'il faut", "debrouille-toi", "cree le skill qui manque".
---

# S'equiper soi-meme pour finir la tache

> Chemins : le skill peut etre dans `~/.claude/skills/<nom>` ou `~/.claude/skills/synced/*/<nom>` (skills du profil). Toujours commencer par definir :
> `SK() { ls -d ~/.claude/skills/$1 ~/.claude/skills/synced/*/$1 2>/dev/null | head -1; }`

L'utilisateur veut que Claude ne s'arrete pas sur "il me manque X". On cherche X dans l'ordre du moins cher au plus cher, on l'installe ou on le cree, on fait la tache, et on dit en une ligne ce qui a ete ajoute.

## Ordre de recherche (s'arreter au premier qui marche)
1. **Deja la ?** `ls ~/.claude/skills ~/.claude/skills/synced/*/` + grep dans les descriptions (`grep -il "<mot>" ~/.claude/skills/*/SKILL.md ~/.claude/skills/synced/*/*/SKILL.md`), outils CLI (`which`), connecteurs deja branches (outils mcp__* disponibles). Beaucoup de choses existent deja : editing, steal, voir-video, chercher-medias, hyperframes, ffmpeg-skill, media-use, real-sfx...
2. **Outil local gratuit** : installer avec `uv tool install`, `uv run --with <paquet>`, `npm i -g`, ou `apt-get install -y`. Modeles legers seulement (CPU).
3. **Skill existant sur GitHub** : skills `omni-github-skills` / `cli-skill-collector`, ou `gh search repos "<sujet> SKILL.md"` / `gh search code "<sujet>" --filename SKILL.md`. Lire le SKILL.md et les scripts avant d'installer (pas de code douteux, pas de cle exigee si une alternative gratuite existe), puis copier le dossier dans `~/.claude/skills/<nom>`.
4. **Plugin ou connecteur** : SearchPlugins puis SuggestPluginInstall ; SearchMcpRegistry / SuggestConnectors pour un service en ligne (l'utilisateur doit le connecter lui-meme sur claude.ai, Claude ne peut pas le faire a sa place : lui montrer la carte et continuer le reste en attendant). Cle API gratuite d'un service : request_credential.
5. **Creer le skill** : si rien n'existe, ecrire le script qui fait le travail, le tester sur la tache en cours, puis le figer en skill (format de `apprendre-competence` etape 4 : SKILL.md + scripts, empaquete en .skill et envoye avec SendUserFile pour qu'il soit garde dans tous les environnements).

## Garde-fous
- Gratuit d'abord ; tout ce qui coute des credits : prix annonce et "oui" de l'utilisateur avant.
- Si une installation ou un acces est refuse (permission, proxy, site qui bloque), ne pas le contourner par un autre chemin : prendre l'alternative suivante de la liste, ou expliquer en une ligne ce que l'utilisateur doit autoriser.
- Ne pas installer de doublons : enrichir un skill existant plutot qu'en creer un deuxieme qui fait pareil.
- Le conteneur cloud est ephemere : ce qui est installe a la main disparait a la fin de la session. Pour le rendre permanent : .skill envoye a l'utilisateur (profil), ou ligne ajoutee au script d'installation de l'environnement (le signaler a l'utilisateur si Claude ne peut pas modifier cet environnement lui-meme).
- Bilan en une ligne : "Ajoute : <outil/skill> (gratuit) pour <raison>."
