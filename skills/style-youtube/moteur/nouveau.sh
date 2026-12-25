#!/bin/bash
# nouveau.sh DOSSIER : prépare un projet (moteur Vignettes + moteur Ryuga). Ne remplace jamais un plan.py existant.
H="$(cd "$(dirname "$0")" && pwd)"; R="$H/../../style-ryuga/moteur"; D="$1"; mkdir -p "$D"/{fonts,src,ex,cut,clips,raw,raw3,free}
cp "$H"/{anim.js,planche.sh,scenes_vues.sh,page.html,vues.js,morceau.js,fond.py,outils.py,prep.py,son.py} "$R"/{style_combat.py,hd_shim.py,transcrire.py} "$D"/; cp "$H"/fonts/* "$R"/fonts/* "$D"/fonts/
[ -e "$D/plan.py" ] || cp "$H/exemple/plan.py" "$D/plan.py"; echo "pret : $D"
