# claude-skills-montage
Skills Claude Code pour le montage video (TikTok/Reels) :
- `voir-video` : regarder/ecouter une video depuis un lien.
- `chercher-medias` : trouver images, extraits d'anime et videos libres pour chaque moment d'un audio, puis monter.
- `apprendre-competence` : apprendre une competence depuis un tuto video et la sauvegarder en skill.
- `style-objets` : style par defaut des videos TikTok verticales, variantes A et B, avec son moteur.
- `style-youtube` : style par defaut des videos YouTube longues 16:9 (melange Vignettes + Ryuga), avec son moteur et un exemple.
- `style-ryuga` : le style Ryuga seul, utilise par `style-youtube`, avec son moteur et un exemple d'objet 3D.
- `auto-equipement` : installer/creer soi-meme ce qui manque pour une tache.

Plus ~230 skills externes (marketing, hooks viraux, design, miniatures, images/videos IA, ElevenLabs, HeyGen, Remotion, pixel FX...), listes et versions verifiees dans `externes.txt`.

Installation (a la fin du script d'installation de chaque environnement) :
```bash
git clone --depth 1 https://github.com/WOUN4T/claude-skills-montage /tmp/csm && bash /tmp/csm/install.sh
```
