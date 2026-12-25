# scenes_vues.sh : une image par plan (75 % du plan) dans PV/, 4 navigateurs
rm -rf PV; T=$(python3 -c "
import json
print(' '.join(f\"{s['t']+.75*(min(s['e'],517.07)-s['t']):.2f}\" for s in json.load(open('edl.json'))))")
[ -n "$1" ] && T="$*"
echo $T | xargs -n 15 -P4 node vues.js PV page.html
