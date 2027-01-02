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
grep -q "claude-skills-montage /tmp/csm" "$MD" 2>/dev/null || cat >> "$MD" <<'MD'
## Auto-equipement
- S'il manque une competence, un outil, un skill ou un connecteur pour la tache : le trouver/installer/creer soi-meme (skill auto-equipement), gratuit d'abord, puis faire la tache.
- Visuels d'un montage : skill chercher-medias. Lien video a regarder : skill voir-video. Lien de tuto a reproduire : skill apprendre-competence.
- Tout nouvel environnement cree doit finir son script d'installation par : git clone -q --depth 1 https://github.com/WOUN4T/claude-skills-montage /tmp/csm && bash /tmp/csm/install.sh || true
MD
grep -q "## Style par format" "$MD" 2>/dev/null || cat >> "$MD" <<'MD'
## Style par format (prioritaire sur les autres styles par defaut)
- TikTok vertical (1080x1920) : skill style-objets uniquement, en cumulant ses variantes A et B. Pas de musique, pas de swoosh.
- YouTube long (16:9) : skill style-youtube (melange Vignettes + Ryuga), jamais le style objets. Pas de musique, bruitages doux varies, quelques swoosh legers.
MD

# Skills externes (GitHub), figes sur la version verifiee dans externes.txt. Un skill deja present n'est pas remplace.
SKIP=" claude-api skill-creator docx pdf pptx xlsx update-skills-from-changelog "
X="${EXT_DIR:-/tmp/csm-ext}"; mkdir -p "$X"
grep -v '^#' "$HERE/externes.txt" | while read -r repo sha; do
  [ -n "$sha" ] || continue; dir="$X/${repo//\//__}"
  if [ ! -d "$dir/.git" ]; then
    mkdir -p "$dir" && git -C "$dir" init -q && git -C "$dir" remote add origin "https://github.com/$repo" \
      && git -C "$dir" fetch -q --depth 1 origin "$sha" && git -C "$dir" checkout -q FETCH_HEAD || { echo "echec $repo"; continue; }
  fi
  find "$dir" -name SKILL.md -not -path '*/node_modules/*' -not -path '*/.agents/*' -not -path '*/platforms/*' | while read -r f; do
    n=$(sed -n 's/^name: *//p' "$f" | head -1 | tr -d "\"'" | tr -d '\r'); [ -n "$n" ] || n=$(basename "$(dirname "$f")"); [ "$(dirname "$f")" = "$dir" ] && [ -z "$(sed -n 's/^name: *//p' "$f")" ] && n="${repo##*/}"
    case "$SKIP" in *" $n "*) continue;; esac
    case "$n" in baoyu-danger-*) continue;; esac  # passent par des comptes web non officiels: exclus
    [ -e "$DEST/$n" ] || ls -d "$DEST"/synced/*/"$n" >/dev/null 2>&1 && continue
    cp -r "$(dirname "$f")" "$DEST/$n" && rm -rf "$DEST/$n/.git" "$DEST/$n/node_modules"
  done
done
echo "skills externes: $(grep -vc '^#' "$HERE/externes.txt") depots"
echo "skills installes: $(ls "$HERE"/skills | tr '\n' ' ')"
