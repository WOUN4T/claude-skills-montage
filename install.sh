#!/usr/bin/env bash
# Installe les skills de montage dans ~/.claude/skills et ajoute la regle d'auto-equipement au CLAUDE.md global.
# Usage (script d'installation d'un environnement) :
#   git clone --depth 1 https://github.com/WOUN4T/claude-skills-montage /tmp/csm && bash /tmp/csm/install.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="${SKILLS_DIR:-$HOME/.claude/skills}"; MD="${CLAUDE_MD:-$HOME/.claude/CLAUDE.md}"
mkdir -p "$DEST" "$(dirname "$MD")"
for d in "$HERE"/skills/*/; do n=$(basename "$d"); rm -rf "$DEST/$n"; cp -r "$d" "$DEST/$n"; done
chmod +x "$DEST"/*/scripts/* 2>/dev/null || true
grep -q "## Auto-equipement" "$MD" 2>/dev/null || cat >> "$MD" <<'MD'
## Auto-equipement
- S'il manque une competence, un outil, un skill ou un connecteur pour la tache : le trouver/installer/creer soi-meme (skill auto-equipement), gratuit d'abord, puis faire la tache.
- Visuels d'un montage : skill chercher-medias. Lien video a regarder : skill voir-video. Lien de tuto a reproduire : skill apprendre-competence.
MD
grep -q "## Style par format" "$MD" 2>/dev/null || cat >> "$MD" <<'MD'
## Style par format (prioritaire sur les autres styles par defaut)
- TikTok vertical (1080x1920) : skill style-objets uniquement, en cumulant ses variantes A et B. Pas de musique, pas de swoosh.
- YouTube long (16:9) : skill style-youtube (melange Vignettes + Ryuga), jamais le style objets. Pas de musique, bruitages doux varies, quelques swoosh legers.
MD
echo "skills installes: $(ls "$HERE"/skills | tr '\n' ' ')"
