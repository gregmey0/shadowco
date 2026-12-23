#!/bin/bash
# Tests des deux applications (Shadow CO et O'Guide) avec un relais local, un GPS simulé et des coupures de réseau.
# Prérequis : les dépôts shadowco et oguide côte à côte, Node, Google Chrome, pip install playwright
# Usage : bash tests/lancer.sh [t1_reseau.py og …]     (sans argument : tous les tests)
# Les tests affichent ce qui se passe à l'écran : lire la sortie, « erreurs JS » doit indiquer « aucune ».
cd "$(dirname "$0")" || exit 1
[ -d node_modules ] || npm install --no-audit --no-fund
R=$(cd ../.. && pwd); mkdir -p out srv/old/shadowco srv/old/oguide
ln -sfn "$R/shadowco/docs" srv/shadowco; ln -sfn "$R/oguide/docs" srv/oguide; ln -sfn "$R/shadowco/www" srv/shadowco-app; ln -sfn "$R/oguide/www" srv/oguide-app
# anciennes versions, pour vérifier que les téléphones pas encore à jour restent compatibles (1.5.0 et 1.8.0)
git -C "$R/shadowco" show a9b9c2f:docs/index.html > srv/old/shadowco/index.html; git -C "$R/oguide" show 70becbc:docs/index.html > srv/old/oguide/index.html
node relais.js & node coupure.js & python3 -m http.server 8700 -d srv 2>/dev/null & trap 'kill $(jobs -p)' EXIT; sleep 2
if [ $# -gt 0 ]; then python3 -u "$@"; exit; fi
for a in sh og; do python3 -u t1_reseau.py $a; python3 -u t2_voix_horloge_natif.py $a; python3 -u t3_retour_coorga.py $a; done
python3 -u t4_interop.py; python3 -u t5_charge.py; python3 -u t6_accessibilite.py
