# Guide PDF

1. `bash tests/lancer.sh` prépare les serveurs locaux (relais, coupures, pages) ; ils doivent tourner pendant les captures.
2. `python3 guide/captures.py sh` (Shadow CO) ou `python3 guide/captures.py og` (O'Guide, images dans le dépôt oguide voisin).
3. `node guide/qr.js shadowco ShadowCO.apk` / `node guide/qr.js oguide OGuide.apk` : QR codes et icône.
4. `python3 guide/make_guide.py` puis `python3 guide/render.py guide Guide_Shadow_CO.pdf "Shadow CO · guide d'utilisation"`. Pour O'Guide, lancer `make_guide.py` du dépôt oguide.
