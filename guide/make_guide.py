# Guide d'utilisation Shadow CO : HTML -> PDF (Chrome)
import base64, pathlib, re
G = pathlib.Path(__file__).resolve().parent
NM = pathlib.Path(str(G.parent) + "/node_modules/@fontsource/atkinson-hyperlegible/files")
f400 = base64.b64encode((NM / "atkinson-hyperlegible-latin-400-normal.woff2").read_bytes()).decode()
f700 = base64.b64encode((NM / "atkinson-hyperlegible-latin-700-normal.woff2").read_bytes()).decode()

def img(name):
    p = G / "img" / name
    mime = "image/svg+xml" if name.endswith(".svg") else "image/png" if name.endswith(".png") else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()

def phone(name, cap, w=4.6):
    return f'<figure class="ph" style="width:{w}cm"><img src="{img(name + ".jpg")}" alt=""><figcaption>{cap}</figcaption></figure>'

def land(name, cap, w=11):
    return f'<figure class="ph land" style="width:{w}cm"><img src="{img(name + ".jpg")}" alt=""><figcaption>{cap}</figcaption></figure>'

def row(*figs):
    return '<div class="shots">' + "".join(figs) + "</div>"

def side(html, name, cap, w=4.6):
    return f'<div class="side"><div class="txt">{html}</div>{phone(name, cap, w)}</div>'

def sec(n, title):
    return f'<h1 id="s{n}"><span class="num">{n}</span>{title}</h1>'

TOC = [
    (1, "Shadow CO en bref"), (2, "Installer l'application"), (3, "L'écran d'accueil"),
    (4, "Créer un parcours sur le terrain"), (5, "Mes parcours et fiche d'un parcours"),
    (6, "Les trois types de course"), (7, "Courir seul"), (8, "Organiser une course"),
    (9, "Participer à une course organisée"), (10, "Messages, alerte 🆘 et retour"), (11, "Suivi d'entraînement"),
    (12, "Réglages"), (13, "Confidentialité et relais"), (14, "Conseils et dépannage"),
]

css = f"""
@font-face{{font-family:'Atkinson';src:url(data:font/woff2;base64,{f400}) format('woff2');font-weight:400}}
@font-face{{font-family:'Atkinson';src:url(data:font/woff2;base64,{f700}) format('woff2');font-weight:700}}
@page{{size:A4;margin:16mm 17mm 18mm 17mm}}
html{{font-family:'Atkinson',sans-serif;font-size:11pt;line-height:1.42;color:#1c1c1e}}
body{{margin:0}}
h1{{font-size:19pt;margin:0 0 .5em;padding-bottom:.25em;border-bottom:3px solid #F08000;break-after:avoid;display:flex;align-items:center;gap:.45em}}
h1 .num{{display:inline-flex;align-items:center;justify-content:center;min-width:1.45em;height:1.45em;border-radius:.35em;background:#F08000;color:#fff;font-size:.8em}}
h2{{font-size:13pt;margin:1.1em 0 .35em;color:#B35F00;break-after:avoid}}
h3{{font-size:11.5pt;margin:.9em 0 .25em;break-after:avoid}}
p{{margin:.35em 0 .55em}}
ul,ol{{margin:.3em 0 .6em;padding-left:1.25em}}
li{{margin:.18em 0}}
b{{font-weight:700}}
.chapter{{break-before:page}}
.ui{{font-weight:700;background:#FFF1DF;border:1px solid #F3C58A;border-radius:4px;padding:0 .25em;white-space:nowrap}}
.shots{{display:flex;justify-content:center;gap:.55cm;margin:.5em 0 .8em;break-inside:avoid}}
.side{{display:flex;gap:.6cm;align-items:flex-start;margin:.3em 0 .6em;break-inside:avoid}}
.side .txt{{flex:1;min-width:0}}
.side .txt>:first-child{{margin-top:0}}
figure.ph{{margin:0;flex:none;break-inside:avoid}}
figure.ph img{{box-sizing:border-box;width:100%;display:block;border:2.5px solid #222;border-radius:12px;background:#000}}
figure.land img{{border-width:1px;border-radius:4px;background:#fff}}
figcaption{{font-size:8.5pt;color:#555;text-align:center;margin-top:.3em;line-height:1.25}}
.box{{border-radius:8px;padding:.55em .8em;margin:.6em 0;break-inside:avoid}}
.box.tip{{background:#EEF6EE;border-left:5px solid #2E8B3D}}
.box.warn{{background:#FFF4E0;border-left:5px solid #F08000}}
.box.info{{background:#EEF3FA;border-left:5px solid #3A6EB5}}
.box p:first-child{{margin-top:0}} .box p:last-child,.box ul:last-child{{margin-bottom:0}}
table{{border-collapse:collapse;width:100%;margin:.5em 0 .8em;font-size:10pt;break-inside:auto}}
th,td{{border:1px solid #CFCFCF;padding:.35em .5em;text-align:left;vertical-align:top}}
th{{background:#2A2A2A;color:#fff;font-weight:700}}
tr{{break-inside:avoid}}
table.keep{{break-inside:avoid}}
thead{{display:table-header-group}}
tr:nth-child(even) td{{background:#FAF7F2}}
.cover{{height:255mm;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.cover img.icon{{width:6.2cm;border-radius:1.3cm;box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.cover .t{{font-size:38pt;font-weight:700;margin:.5em 0 0;letter-spacing:.01em}}
.cover .st{{font-size:15pt;color:#B35F00;margin:.15em 0 1.4em}}
.cover .uses{{display:flex;gap:.5cm;margin:1em 0 2em}}
.cover .use{{width:5cm;border:2px solid #F08000;border-radius:10px;padding:.6em .5em;font-size:10pt}}
.cover .use b{{display:block;font-size:11.5pt;margin-bottom:.2em}}
.cover .ver{{color:#666;font-size:10pt}}
.cover .sig{{color:#888;font-size:8.5pt;margin-top:3.5em}}
.toc{{list-style:none;padding:0;margin:1em 0;columns:1}}
.toc li{{display:flex;align-items:center;gap:.6em;padding:.38em 0;border-bottom:1px dotted #bbb;font-size:12pt}}
.toc .num{{display:inline-flex;align-items:center;justify-content:center;width:1.7em;height:1.7em;border-radius:.35em;background:#F08000;color:#fff;font-weight:700;font-size:10pt}}
.qrs{{display:flex;gap:1cm;justify-content:center;margin:.6em 0 1em;break-inside:avoid}}
.qr{{text-align:center;font-size:9pt;width:5.2cm}}
.qr img{{width:3.4cm;height:3.4cm;display:block;margin:0 auto .3em}}
.qr code{{font-size:7.5pt;word-break:break-all;color:#444}}
.three{{display:flex;gap:.45cm;margin:.6em 0 .8em;break-inside:avoid}}
.three>div{{flex:1;border:1.5px solid #ddd;border-top:5px solid #F08000;border-radius:8px;padding:.5em .65em;font-size:10pt}}
.three h3{{margin:0 0 .25em;font-size:11.5pt}}
.small{{font-size:9pt;color:#555}}
.end{{margin-top:2.5em;text-align:center;color:#888;font-size:8.5pt}}
"""

U = lambda s: f'<span class="ui">{s}</span>'

body = []
A = body.append

# ---------- Couverture ----------
A(f"""<section class="cover">
<img class="icon" src="{img('icon.png')}" alt="">
<p class="t">Shadow CO</p>
<p class="st">Course d'orientation connectée · guide d'utilisation</p>
<div class="uses">
 <div class="use"><b>🏃 Courir seul</b>Un parcours GPS, validation automatique des postes, temps par poste.</div>
 <div class="use"><b>📡 Course organisée</b>Code ou QR code, départ groupé, suivi en direct, classement, replay.</div>
 <div class="use"><b>📍 Suivi d'entraînement</b>Sans parcours : l'encadrant suit les pratiquants en direct et en replay.</div>
</div>
<p class="ver">Version 1.6.0 · décembre 2026 · Android, iPhone et navigateur</p>
<p class="sig">Greg Meyer, STAPS Avignon</p>
</section>""")

# ---------- Sommaire ----------
A('<section class="chapter"><h1>Sommaire</h1><ul class="toc">' + "".join(
    f'<li><span class="num">{n}</span>{t}</li>' for n, t in TOC) + "</ul>")
A(f"""<div class="box info"><p><b>Les captures d'écran</b> de ce guide ont été faites sur un parcours de démonstration. Le fond de carte (plan IGN, OpenStreetMap…) y apparaît uni : dans l'application, il s'affiche normalement.</p></div>
<div class="box tip"><p><b>Vocabulaire.</b> Un <b>poste</b> (ou balise) est un point à trouver. Le <b>rayon de validation</b> est la distance (10 m par défaut) à laquelle il faut passer d'un poste pour qu'il soit validé. Le <b>relais</b> est le service internet qui transmet les positions entre téléphones pendant une course organisée ou un suivi.</p></div>
</section>""")

# ---------- 1 ----------
A('<section class="chapter">' + sec(1, "Shadow CO en bref"))
A("""<p>Shadow CO est une application de course d'orientation pour coureurs voyants. Le téléphone remplace le boîtier de pointage : il sait où sont les postes, les valide tout seul quand tu passes dessus et enregistre ton temps à chaque poste. Elle s'utilise de trois façons :</p>
<div class="three">
 <div><h3>🏃 Courir seul</h3><p>Tu choisis un parcours enregistré sur ton téléphone et tu cours. Chrono, validation automatique, temps intermédiaires, résultats.</p></div>
 <div><h3>📡 Course organisée</h3><p>Un organisateur crée la course à partir d'un parcours. Les coureurs la rejoignent avec un code ou un QR code. L'organisateur voit tout le monde sur la carte, donne le départ, obtient le classement et le replay.</p></div>
 <div><h3>📍 Suivi d'entraînement</h3><p>Pour un enseignant ou un entraîneur : pas de parcours. Les pratiquants rejoignent la séance puis rangent leur téléphone ; l'encadrant suit leurs déplacements en direct, puis en replay.</p></div>
</div>
<h2>Ce qu'il faut</h2>
<ul>
<li>Un smartphone avec GPS. L'application Android est conseillée : le suivi continue téléphone verrouillé.</li>
<li>Une connexion internet (4G) pour afficher le fond de carte, et pour les courses organisées et le suivi d'entraînement. Si le réseau coupe en cours de route, la course continue : les données partent dès le retour du réseau.</li>
<li>La <b>même version</b> de l'application sur tous les téléphones d'une course, de préférence : une version plus ancienne fonctionne, mais sans les nouveautés.</li>
<li>Pour créer un parcours : aller sur le terrain et passer sur chaque poste avec le téléphone.</li>
</ul>
<h2>Le parcours, du terrain à la course</h2>
<ol>
<li><b>Créer</b> le parcours sur le terrain : départ, postes, arrivée (chapitre 4).</li>
<li><b>Choisir</b> le type de course : ordre imposé, ordre libre ou score (chapitre 6).</li>
<li><b>Courir seul</b> (chapitre 7) ou <b>organiser</b> une course pour un groupe (chapitres 8 et 9).</li>
<li><b>Partager</b> le parcours en fichier GPX avec d'autres utilisateurs, ou avec l'application O'Guide.</li>
</ol>
</section>""")

# ---------- 2 ----------
A('<section class="chapter">' + sec(2, "Installer l'application"))
A(f"""<div class="qrs">
 <div class="qr"><img src="{img('qr_apk.svg')}" alt=""><b>Android : application</b><br><code>github.com/gregmey0/shadowco/releases/latest/download/ShadowCO.apk</code></div>
 <div class="qr"><img src="{img('qr_web.svg')}" alt=""><b>iPhone et navigateur</b><br><code>gregmey0.github.io/shadowco</code></div>
</div>
<h2>Android (conseillé)</h2>
<ol>
<li>Sur le téléphone, ouvre le lien (ou scanne le QR code de gauche) : le fichier <b>ShadowCO.apk</b> se télécharge.</li>
<li>Ouvre le fichier. Android demande d'autoriser l'installation depuis cette source (navigateur ou gestionnaire de fichiers) : accepte, puis <b>Installer</b>.</li>
<li>Au premier lancement, autorise la <b>localisation précise</b> et les <b>notifications</b>. La notification « Shadow CO – GPS actif » permet au suivi de continuer téléphone verrouillé.</li>
<li>Si tu organises des courses : au premier tableau de bord, touche <b>Autoriser</b> quand l'application demande à rester active en arrière-plan (chapitre 8).</li>
</ol>
<p><b>Mise à jour :</b> télécharge à nouveau le fichier avec le même lien et installe-le par-dessus. Les parcours et résultats sont conservés.</p>
<h2>iPhone, ou tout téléphone sans l'application</h2>
<ol>
<li>Ouvre <b>gregmey0.github.io/shadowco</b> dans Safari (ou Chrome).</li>
<li>Sur iPhone : touche <b>Partager</b> puis <b>Sur l'écran d'accueil</b>. Sur Android : <b>Installer l'appli</b>. Shadow CO s'ouvre ensuite comme une application.</li>
<li>Autorise l'accès à la position quand le navigateur le demande.</li>
</ol>
<div class="box warn"><p><b>Version navigateur (iPhone notamment) :</b> l'écran doit rester allumé pendant une course ou un suivi. Si le téléphone se verrouille, la position n'est plus envoyée. L'application garde l'écran allumé, mais il ne faut pas le verrouiller soi-même.</p></div>
</section>""")

# ---------- 3 ----------
A('<section class="chapter">' + sec(3, "L'écran d'accueil"))
A(side(f"""<ul>
<li>{U('🏃 Rejoindre une course')} : participer à une course organisée ou à un suivi d'entraînement, avec le code ou le QR code.</li>
<li>{U('📚 Mes parcours')} : la liste de tes parcours.</li>
<li>{U('➕ Créer un parcours')} : enregistrer un parcours sur le terrain.</li>
<li>{U('📡 Organiser une course')} : choisir un parcours puis lancer une course pour un groupe.</li>
<li>{U("📍 Suivi d'entraînement")} : créer une séance sans parcours pour suivre des pratiquants.</li>
<li>{U('📂 Importer')} : ajouter un parcours reçu en GPX (Shadow CO ou O'Guide).</li>
<li>{U('⚙ Réglages')}, {U('🗂 Historique')} et {U('❔ Aide')} (l'aide reprend l'essentiel de ce guide).</li>
</ul>
<p>Ce qui est <b>en cours</b> (course à reprendre, suivi, course que tu organises) apparaît dans un cadre en haut de l'accueil. Tout le reste est rangé dans {U('🗂 Historique')} : les courses et séances que tu as organisées, et tes propres courses.</p>""", "01_accueil", "L'accueil"))
A(row(phone("40_accueil_en_cours", "Une course en cours", 4.3), phone("24_accueil_archives", "L'historique", 4.3), phone("25_aide", "L'aide intégrée", 4.3)))
A("</section>")

# ---------- 4 ----------
A('<section class="chapter">' + sec(4, "Créer un parcours sur le terrain"))
A(side(f"""<p>On crée un parcours en marchant : tu te places sur chaque point et tu enregistres sa position GPS.</p>
<ol>
<li>{U('➕ Créer un parcours')}. Attends que le badge GPS passe au vert (par exemple <b>GPS ±4 m</b>) : plus le chiffre est petit, plus la position est précise.</li>
<li>Place-toi sur le départ et touche {U('📍 Enregistrer le DÉPART')}. Reste immobile : la position est moyennée sur 5 secondes (réglable).</li>
<li>Va au premier poste et touche {U('📍 Enregistrer la BALISE 1')}, et ainsi de suite. Chaque poste peut recevoir une <b>description</b> facultative (« pied du grand chêne »), affichée dans la liste sous la carte.</li>
<li>Pour l'arrivée : {U('🏁 Arrivée ici')} sur place, ou {U('🏁 Arrivée = départ')} pour une boucle.</li>
<li>Touche {U('✔ Terminer')} : donne un nom au parcours, puis choisis le <b>type de course</b> (et le temps limite pour une course au score).</li>
</ol>""", "02_creation", "Enregistrement des postes"))
A(side(f"""<h3>Corriger en cours de route</h3>
<ul>
<li>{U('↶ Annuler le dernier point')} retire le dernier point enregistré ; la croix ✕ d'un point de la liste le supprime.</li>
<li>Sans arrivée au moment de terminer, l'application demande : <b>Au départ (boucle)</b>, <b>Ici</b> ou <b>Sans arrivée</b>. Sans arrivée, la course se termine au dernier poste (ou au temps limite en course au score).</li>
<li>Le parcours est sauvegardé en <b>brouillon</b> au fur et à mesure : si l'application se ferme, elle propose de reprendre la création.</li>
<li>Après coup, la fiche du parcours permet de déplacer un poste sur la carte ({U('✋ Corriger les positions')}).</li>
</ul>
<div class="box tip"><p><b>Pour une bonne précision :</b> enregistre à découvert, loin des bâtiments, et attends quelques secondes après être arrivé sur le point. En sous-bois, choisis une moyenne sur 10 ou 20 secondes dans les Réglages.</p></div>""", "03_creation_arrivee", "Choix de l'arrivée en terminant"))
A("</section>")

# ---------- 5 ----------
A('<section class="chapter">' + sec(5, "Mes parcours et fiche d'un parcours"))
A(side(f"""<p>{U('📚 Mes parcours')} liste tes parcours. Touche un parcours pour ouvrir sa <b>fiche</b> :</p>
<ul>
<li>la carte du parcours, avec les postes numérotés ;</li>
<li>{U('▶ Courir seul')} et {U('📡 Organiser')} ;</li>
<li>le <b>type de course</b>, modifiable à tout moment ; en course au score : temps limite, pénalité par minute de retard et <b>points de chaque poste</b> ;</li>
<li>{U('📤 Partager le GPX')} (messagerie, mail…) et {U('⬇ Télécharger le GPX')} (sur Android : dossier Documents/ShadowCO) ;</li>
<li>{U('✋ Corriger les positions')} : fais glisser un poste sur la carte, puis touche à nouveau le bouton pour terminer ;</li>
<li>{U('✏ Renommer')}, la liste des postes avec leurs descriptions, tes <b>résultats précédents</b> sur ce parcours et {U('🗑 Supprimer ce parcours')}.</li>
</ul>
<h3>Échanger des parcours</h3>
<p>Un parcours se transmet en fichier <b>GPX</b>. Le destinataire l'ajoute avec {U('📂 Importer un GPX')}. Le type de course, le temps limite et les points sont conservés dans le fichier. Les parcours créés avec <b>O'Guide</b> (application pour coureurs non-voyants et malvoyants) s'importent aussi.</p>""", "04_fiche", "La fiche d'un parcours"))
A('<div style="break-before:page"></div>')
A(side(f"""<h2 style="margin-top:0">Imprimer la carte</h2>
<p>{U('🖨 Imprimer / exporter la carte (PDF, image)')} prépare une carte au format A4 avec les symboles de course d'orientation :</p>
<ul>
<li><b>fond de carte</b> : plan IGN, OpenStreetMap, relief ou photo aérienne ;</li>
<li><b>échelle</b> et <b>orientation</b> automatiques, ou choisies ;</li>
<li><b>symboles</b> standard, ou grands et épais pour des personnes malvoyantes ;</li>
<li><b>tableau des descriptions</b> des postes, avec les points en course au score.</li>
</ul>
<p>L'aperçu se met à jour à chaque changement. {U('⬇ PDF (A4)')} et {U('⬇ Image PNG')} enregistrent la carte ; {U('📤 Partager ou imprimer le PDF')} l'envoie vers une messagerie ou une imprimante. Il faut du réseau pour le fond de carte.</p>
<div class="box tip"><p>Pour que l'échelle soit juste, imprime à <b>100 %</b> (« taille réelle »), sans ajustement à la page.</p></div>""", "36_imprimer", "Préparer l'impression"))
A(row(land("46_carte_imprimee", "La carte exportée (le fond apparaît uni dans ce guide)", 15)))
A("</section>")

# ---------- 6 ----------
A('<section class="chapter">' + sec(6, "Les trois types de course"))
A("""<table>
<tr><th style="width:18%">Type</th><th>Règle</th><th style="width:30%">Fin de course</th></tr>
<tr><td><b>Ordre imposé</b></td><td>Les postes se prennent dans l'ordre, du départ à l'arrivée. Un poste pris dans le désordre n'est pas validé : un son d'alerte et un message indiquent le poste attendu.</td><td>En passant sur l'arrivée après le dernier poste (ou au dernier poste s'il n'y a pas d'arrivée).</td></tr>
<tr><td><b>Ordre libre</b></td><td>Tous les postes, dans l'ordre de son choix. L'arrivée ne se valide qu'une fois tous les postes trouvés.</td><td>À l'arrivée. Le bouton <b>Terminer</b> (appui long) permet d'arrêter avant : les postes non trouvés sont comptés « manquants ».</td></tr>
<tr><td><b>Score</b><br>(temps limité)</td><td>Chaque poste rapporte des points (10 par défaut, modifiables dans la fiche). But : le plus de points possible dans le temps limite (45 min par défaut). Chaque minute de retard commencée retire des points (10 par défaut).</td><td>À l'arrivée, quand tu veux. Une annonce prévient 5 minutes avant la fin. Sans arrivée, la course s'arrête toute seule au temps limite.</td></tr>
</table>
<p>Le type se choisit à la création du parcours et se change dans sa fiche. En course organisée, l'organisateur peut le changer pour la course qu'il crée.</p>
<div class="box info"><p><b>Classement en course organisée.</b> Ordre imposé et ordre libre : d'abord le nombre de postes manquants, puis le temps. Score : d'abord les points (après pénalité), puis le temps.</p></div>
</section>""")

# ---------- 7 ----------
A('<section class="chapter">' + sec(7, "Courir seul"))
A(side(f"""<h2 style="margin-top:0">Partir</h2>
<ol>
<li>Dans la fiche du parcours : {U('▶ Courir seul')}, indique ton prénom, puis {U('▶ Partir')}.</li>
<li>L'application indique <b>« Rends-toi au départ »</b> : ta position est affichée pour t'aider à le rejoindre. Le chrono démarre quand tu passes sur le départ ▲. Sans poste de départ, touche {U('▶ Je pars')}.</li>
<li>Au départ, ta position disparaît de la carte, comme en vraie course d'orientation : tu t'orientes avec la carte. Si tu préfères la garder (avec ta trace), active-la dans {U('⚙')} Réglages.</li>
</ol>
<h2>Pendant la course</h2>
<ul>
<li>En haut : le <b>chrono</b> (compte à rebours en course au score), le nombre de postes trouvés et le prochain poste à chercher.</li>
<li>Le poste à chercher est entouré en jaune ; les postes trouvés s'estompent.</li>
<li><b>Validation automatique :</b> reste environ 1,5 s à moins de 10 m d'un poste. Un carillon, une vibration et une annonce vocale confirment (« Poste 2 validé », avec le temps).</li>
</ul>""", "09_course", "En course (ordre imposé)"))
A(f"""<ul>
<li><b>Bips d'approche</b> (aide facultative) : à partir de 30 m d'un poste à trouver, des bips de plus en plus rapides indiquent que tu t'en approches.</li>
<li><b>Distance et direction</b> du poste le plus proche (aide facultative, à activer dans les Réglages) : affichées sous le chrono.</li>
<li>{U('📍')} recentre la carte sur toi (si ta position est affichée), {U('🗺')} montre tout le parcours, {U('⚙')} ouvre les réglages sans quitter la course.</li>
</ul>
<h3>Les boutons du bas (appui long d'une seconde, pour éviter les erreurs)</h3>
<table>
<tr><th style="width:22%">Bouton</th><th>Usage</th></tr>
<tr><td>{U('✔ Valider')}</td><td>Valide à la main le poste le plus proche, s'il est à moins de 60 m (GPS imprécis, poste sous un abri…). Le poste est marqué « manuel » dans les résultats.</td></tr>
<tr><td>{U('🏁 Terminer')}</td><td>Ordre libre et score uniquement : arrête la course maintenant.</td></tr>
<tr><td>{U('✖ Abandon')}</td><td>Arrête la course et l'enregistre comme abandon. En course organisée, l'organisateur continue de suivre ton retour (chapitre 10).</td></tr>
</table>
<p class="small">Avec un lecteur d'écran ou un clavier, ces boutons s'activent d'un simple clic, puis une confirmation est demandée.</p>
<p>Si l'application se ferme ou si le téléphone redémarre, elle propose de <b>reprendre la course</b> là où elle en était, chrono compris.</p>""")
A(side(f"""<h2 style="margin-top:0">Résultats</h2>
<p>À l'arrivée : temps total, puis pour chaque poste le <b>temps intermédiaire</b> (depuis le poste précédent), le <b>temps cumulé</b>, la <b>distance</b> parcourue et la <b>vitesse</b> sur ce tronçon. En course au score : points, pénalité et score final. En ordre libre : postes manquants.</p>
<ul>
<li>{U('📤 Partager la trace (GPX)')} : ton trajet complet, à ouvrir dans un logiciel de cartographie pour analyser tes choix d'itinéraire ;</li>
<li>{U('⬇ Temps par poste (CSV)')} : tableau à ouvrir dans un tableur.</li>
</ul>
<p>Les résultats restent sur le téléphone : on les retrouve dans la fiche du parcours et dans 🗂 Historique › Mes courses.</p>""", "12_resultats", "Résultats et temps par poste"))
A("</section>")

# ---------- 8 ----------
A('<section class="chapter">' + sec(8, "Organiser une course"))
A(side(f"""<p>L'organisateur lance la course depuis son téléphone, une tablette ou un ordinateur. Les coureurs la rejoignent avec leur propre téléphone.</p>
<h2>Préparer la course</h2>
<p>Dans la fiche d'un parcours : {U('📡 Organiser')}. Depuis l'accueil, {U('📡 Organiser une course')} propose d'abord de choisir le parcours.</p>
<ul>
<li><b>Nom affiché aux coureurs</b> et <b>type de course</b> (avec temps limite et pénalité en course au score).</li>
<li><b>Départ groupé :</b> tu donnes le départ à tous en même temps. <b>Départ individuel :</b> chaque chrono démarre en passant sur le départ ▲ (ou avec « Je pars » s'il n'y en a pas).</li>
<li><b>Les coureurs voient leur position pendant la course</b> (décoché par défaut) et, si coché, <b>leur trace</b>. Sans cette option, la position n'est visible que jusqu'au départ.</li>
<li><b>Aides autorisées :</b> bips d'approche et distance au poste. Décoche pour une course sans aide.</li>
<li><b>Rayon de validation</b> des postes : 5 à 20 m (10 m par défaut).</li>
</ul>
<p>Touche {U('📡 Créer la course')}.</p>""", "05_organiser", "Préparer la course"))
A(side(f"""<h2 style="margin-top:0">Faire rejoindre les coureurs</h2>
<p>L'application affiche un <b>QR code</b> et un <b>code</b> de 10 caractères (par exemple TEP-CUX-E5X3).</p>
<ul>
<li>Montre le QR code ou projette-le : les coureurs le scannent avec l'appareil photo.</li>
<li>Ou donne le code : ils le tapent dans {U('🏃 Rejoindre une course')}.</li>
<li>{U('📤 Partager le lien')} l'envoie par messagerie ; {U('📋 Copier')} le copie.</li>
</ul>
<p>Le QR code reste accessible pendant la course avec {U('🔗 Code / QR')}.</p>
<div class="box warn"><p>Le code sert aussi de clé de chiffrement : seules les personnes qui l'ont peuvent voir la course. Ne le publie pas sur un site public.</p></div>""", "06_qr", "Code et QR code de la course"))
A(side(f"""<h2 style="margin-top:0">Le tableau de bord</h2>
<p>La carte montre chaque coureur avec ses initiales, sa couleur et sa trace. La liste en dessous donne pour chacun :</p>
<ul>
<li>son état (⏳ en attente, 🏃 en course, 🏁 arrivé, ✖ abandon), les postes trouvés et le dernier poste avec son temps ;</li>
<li>📏 la <b>distance</b> parcourue, ⚡ la <b>vitesse actuelle</b> et la <b>vitesse moyenne</b> ;</li>
<li>son temps de course, sa batterie 🔋 (si le téléphone la communique) et 🤖 s'il utilise l'application Android ;</li>
<li>des <b>alertes</b> : 📡 <b>sans nouvelles</b> depuis plus de 90 s, ⚠ <b>immobile depuis 4 min</b> (utile pour la sécurité), validation manuelle, arrêt décidé par le coureur, 🆘 demande d'aide.</li>
</ul>
<p>Touche un coureur (dans la liste ou sur la carte) pour centrer la carte sur lui et voir le temps, la distance et la vitesse de chaque tronçon. De sa fiche, tu peux lui écrire (💬) ou récupérer sa trace GPX.</p>
<p>📡 en haut à droite indique la connexion au relais (📡✖ : nouvel essai en cours).</p>""", "10_tableau_de_bord", "Tableau de bord en direct"))
A(row(phone("11_fiche_coureur", "Fiche d'un coureur", 4.3), phone("13_classement", "Classement", 4.3)))
A(f"""<h2>Les boutons de l'organisateur</h2>
<table>
<tr><th style="width:26%">Bouton</th><th>Rôle</th></tr>
<tr><td>{U('▶ Lancer le départ')}</td><td>Départ groupé : démarre le chrono de tous les coureurs en attente (avec confirmation).</td></tr>
<tr><td>{U('📊 Classement')}</td><td>Classement en direct, et {U('⬇ Résultats CSV (tableur)')} avec les temps de chaque poste.</td></tr>
<tr><td>{U('⏯ Replay')}</td><td>Rejoue la course (voir ci-dessous).</td></tr>
<tr><td>{U('🏁 Clore')}</td><td>Termine la course : les coureurs encore en course sont arrêtés et leurs temps enregistrés.</td></tr>
<tr><td>{U('💬')}</td><td>Messages des coureurs et des organisateurs (chapitre 10).</td></tr>
<tr><td>{U('⋯')}</td><td>{U('👥 Organisateurs')} (voir plus loin), résultats CSV, <b>temps, distances et vitesses par tronçon (CSV)</b>, <b>traces GPX de tous les coureurs</b>, {U('🧹 Effacer la course du relais')} à la fin.</td></tr>
<tr><td>{U('🗂')}</td><td>Change le fond de la carte de suivi (plan, OpenStreetMap, relief, photo), sans rien changer pour les coureurs.</td></tr>
<tr><td>{U('🗺')}</td><td>Recadre la carte sur le parcours et tous les coureurs.</td></tr>
</table>
<p>Tu peux quitter le tableau de bord et y revenir depuis l'accueil : rien n'est perdu, et les coureurs continuent leur course. Mais <b>hors du tableau de bord, tu ne reçois plus les messages ni les alertes 🆘</b> ; l'application te le rappelle.</p>
<div class="box info"><p><b>Départ groupé et horloges.</b> Les téléphones des coureurs se calent tout seuls sur l'heure du téléphone qui donne le départ. Les chronos sont donc justes même si un téléphone avance ou retarde.</p></div>""")
A(side(f"""<h2 style="margin-top:0">Recevoir les alertes écran éteint</h2>
<p><b>Application Android :</b> tant que le tableau de bord est ouvert, Shadow CO reste active, même écran éteint ou avec une autre application au premier plan. Une notification permanente le signale. Chaque message fait sonner le téléphone ; une alerte 🆘 sonne à nouveau toutes les 30 secondes, pendant 15 minutes au plus, tant que personne n'a répondu.</p>
<ul>
<li>À la première course, touche {U('Autoriser')} dans l'encadré 🔋 : Android laisse alors l'application active.</li>
<li>Ne balaie pas l'application de la liste des applications récentes : le suivi s'arrêterait.</li>
<li>Certaines marques (Xiaomi, Huawei, Samsung…) ont leur propre économie d'énergie. Fais un <b>essai écran éteint</b> avant une vraie course, et mets Shadow CO en « sans restriction » dans les réglages de batterie si les alertes tardent.</li>
</ul>
<p><b>iPhone et navigateur :</b> ce n'est pas possible. L'application garde l'écran allumé ; laisse le tableau de bord affiché et ne verrouille pas le téléphone.</p>""", "41_orga_android", "L'autorisation demandée sur Android"))
A(side(f"""<h2 style="margin-top:0">Plusieurs organisateurs</h2>
<p>Menu {U('⋯')} › {U('👥 Organisateurs')} : un <b>QR code</b> et un <b>lien organisateur</b> ouvrent le même tableau de bord sur un autre téléphone. Chacun voit les coureurs, reçoit les messages et les alertes, peut donner le départ ou clore la course. Les organisateurs peuvent aussi s'écrire entre eux.</p>
<p>{U('✏ Changer de nom')} fixe le nom affiché aux coureurs dans les messages.</p>
<div class="box warn"><p>Ce lien n'est pas celui des coureurs : ne le donne qu'aux organisateurs.</p></div>""", "38_organisateurs", "Inviter un organisateur"))
A(side(f"""<h2 style="margin-top:0">Le replay</h2>
<p>Chaque coureur envoie régulièrement sa trace complète. Le replay rejoue la course sur la carte :</p>
<ul>
<li>▶ lecture / pause, curseur pour aller à n'importe quel moment ;</li>
<li>vitesse ×10, ×30, ×60 ou ×120 ;</li>
<li>le temps de course et l'heure affichés au-dessus de la légende ;</li>
<li>la légende donne les postes trouvés, la distance et la vitesse de chaque coureur à cet instant ; décoche un coureur pour le masquer.</li>
</ul>
<p>{U('✖ Revenir au direct')} ramène au tableau de bord.</p>
<h2>Après la course</h2>
<p>{U('🧹 Effacer la course du relais')} retire la course et les données des coureurs du relais internet. Plus personne ne peut la rejoindre. Les résultats et le replay restent <b>sur ton appareil</b>, dans {U('🗂 Historique')}. Dans le menu {U('⋯')} d'une course de l'historique, {U('🗑 Supprimer de cet appareil')} l'efface définitivement.</p>""", "14_replay", "Replay de la course"))
A("</section>")

# ---------- 9 ----------
A('<section class="chapter">' + sec(9, "Participer à une course organisée"))
A(side(f"""<ol>
<li>Scanne le QR code de l'organisateur avec l'appareil photo du téléphone, ou ouvre Shadow CO, touche {U('🏃 Rejoindre une course')}, tape le code, puis {U('🔎 Chercher')}.</li>
<li>La course s'affiche : type, départ groupé ou individuel, affichage de la position, aides, rayon de validation.</li>
<li>Indique ton nom (il sera visible par l'organisateur), puis {U('✔ Rejoindre la course')}.</li>
<li>Attends le départ : l'organisateur le donne (départ groupé), ou tu passes sur le départ ▲ (départ individuel).</li>
<li>La course se déroule ensuite comme en course seul (chapitre 7), avec les règles choisies par l'organisateur.</li>
</ol>
<div class="box info"><p><b>QR code et application Android.</b> Le QR code scanné avec l'appareil photo ouvre une page web, qui propose {U("📱 Ouvrir dans l'application")}. Touche ce bouton si Shadow CO est installée : le suivi continue alors téléphone verrouillé. Sinon, la course se fait dans le navigateur.</p></div>
<p>Pendant la course, ta position et ta trace sont transmises à l'organisateur (chiffrées). Si l'organisateur clôt la course, la tienne s'arrête et ton temps est enregistré.</p>
<p><b>Sans réseau à l'arrivée :</b> ton résultat est gardé et part dès que possible. Si tu as fermé l'application, rouvre-la une fois le réseau revenu.</p>""", "07_rejoindre", "Rejoindre avec le code"))
A(row(phone("08_attente_depart", "En attente du départ groupé", 4.3), phone("42_ouvrir_appli", "QR code scanné : ouvrir l'application", 4.3), phone("09_course", "Course lancée : position masquée", 4.3)))
A("</section>")

# ---------- 10 messages ----------
A('<section class="chapter">' + sec(10, "Messages, alerte 🆘 et retour"))
A(side(f"""<h2 style="margin-top:0">Écrire à l'organisateur</h2>
<p>Pendant une course organisée ou un suivi, le bouton {U('💬')} ouvre les messages. Ils ne sont lus que par les organisateurs, pas par les autres coureurs.</p>
<ul>
<li><b>Messages rapides :</b> tout va bien, je suis perdu(e), je vais être en retard, j'arrête et je rentre, ma position.</li>
<li><b>Message libre</b> dans le champ du bas.</li>
<li>Les réponses sonnent et sont <b>lues à voix haute</b>. {U('🔊 Réécouter le dernier message')} les relit.</li>
</ul>
<h3>Savoir si le message est parti</h3>
<ul>
<li><b>✓</b> : le relais l'a reçu.</li>
<li><b>⏳ pas encore envoyé</b> : il n'y a pas de réseau. Le message part tout seul au retour de la connexion.</li>
</ul>
<p><b>L'organisateur</b> répond à tous, à un coureur ou aux autres organisateurs, avec ses propres messages rapides (bien reçu, tout va bien ?, retour à l'arrivée, plus que 10 minutes).</p>""", "30_messages", "Les messages du coureur"))
A(row(phone("31_messages_orga", "Les messages de l'organisateur", 4.3), phone("32_sos_confirmer", "Demander de l'aide", 4.3), phone("33_sos_orga", "L'alerte chez l'organisateur", 4.3)))
A(side(f"""<h2 style="margin-top:0">L'alerte 🆘</h2>
<ol>
<li>{U('💬')} puis {U("🆘 Besoin d'aide")}, et confirmer. L'alerte part avec la position.</li>
<li>Le bandeau rouge dit où elle en est : <b>envoyée</b>, puis <b>reçue par l'organisation</b> quand un organisateur a touché {U("✔ J'arrive")}.</li>
<li>{U('✔ Tout va bien')} lève l'alerte. {U('📞 112')} appelle les secours.</li>
</ol>
<p><b>Sans réseau</b>, le bandeau et la voix disent clairement que l'alerte n'est <b>pas encore partie</b>. Elle part dès que le réseau revient.</p>
<div class="box warn"><p><b>Shadow CO ne remplace pas les secours.</b> Sans réseau, aucune alerte n'arrive. En cas d'urgence, appelle le <b>112</b>, qui peut passer par le réseau d'un autre opérateur. L'organisateur garde un moyen de vérifier que tout le monde est rentré.</p></div>""", "34_sos_attente", "Alerte bloquée faute de réseau"))
A(f"""<h2>Après un abandon : le suivi du retour</h2>
<p>Quand un coureur abandonne, ou termine lui-même avant la fin, l'organisateur doit encore savoir où il est. L'application garde donc la position, les messages et l'alerte 🆘 actifs, avec un bandeau en bas de l'écran.</p>
<ul>
<li>Une fois arrivé, le coureur touche {U('✔ Je suis rentré(e)')} : l'organisateur est prévenu et ne voit plus sa position.</li>
<li>Chez l'organisateur, la liste indique <b>🚶 sur le retour</b>, puis <b>✔ rentré(e)</b> avec l'heure. S'il clôt la course avant, un avertissement donne le nombre de personnes encore sur le retour.</li>
<li>Le suivi du retour s'arrête aussi à la clôture de la course, ou au bout de 4 heures.</li>
<li>Sur iPhone ou navigateur, l'écran doit rester allumé pendant le retour.</li>
</ul>""")
A(row(phone("37_retour", "Le bandeau après un abandon", 3.2), phone("44_retour_orga", "« Sur le retour » chez l'organisateur", 3.2)))
A("</section>")

# ---------- 11 ----------
A('<section class="chapter">' + sec(11, "Suivi d'entraînement"))
A("""<p>Le suivi d'entraînement sert à l'enseignant ou à l'entraîneur qui veut voir où sont ses pratiquants pendant une séance (footing, orientation libre, randonnée, trail…) et analyser leurs déplacements ensuite. Il n'y a <b>ni parcours ni balise</b>. Pour les pratiquants, il ne se passe rien : le téléphone, rangé dans la poche ou le sac, envoie sa position.</p>""")
A(side(f"""<h2 style="margin-top:0">Pour l'encadrant</h2>
<ol>
<li>Sur l'accueil : {U("📍 Suivi d'entraînement")}.</li>
<li>Donne un nom à la séance (par exemple « Footing – STAPS L1 »), puis {U('📡 Créer la séance')}.</li>
<li>Un QR code et un code s'affichent, comme pour une course : montre-les aux pratiquants.</li>
</ol>
<p>Le tableau de bord montre ensuite chaque pratiquant sur la carte avec sa trace. Pour chacun, la liste donne :</p>
<ul>
<li>l'état (📍 suivi actif, ⏹ arrêté) ;</li>
<li>la <b>distance</b> parcourue, la <b>vitesse moyenne</b> et l'<b>allure</b> (min/km) ;</li>
<li>la durée de suivi et la batterie ;</li>
<li>les alertes : 📡 sans nouvelles depuis plus de 90 s, ⚠ immobile depuis 4 min, arrêt par le pratiquant, 🆘.</li>
</ul>
<p>Messages, co-organisateurs, fond de carte et alertes écran éteint fonctionnent comme pour une course (chapitres 8 et 10).</p>""", "17_suivi_creation", "Créer une séance"))
A(row(phone("20_suivi_encadrant", "Tableau de bord de la séance", 4.3), phone("21_suivi_bilan", "Bilan de la séance", 4.3), phone("23_suivi_replay", "Replay de la séance", 4.3)))
A(f"""<table class="keep">
<tr><th style="width:24%">Bouton</th><th>Rôle</th></tr>
<tr><td>{U('📊 Bilan')}</td><td>Tableau durée / distance / vitesse de chaque pratiquant, {U('⬇ Bilan CSV (tableur)')} et {U('🗺 Traces GPX')} de tous les pratiquants.</td></tr>
<tr><td>Toucher un pratiquant</td><td>Sa fiche : durée, distance, vitesse et allure, dernière position, batterie, nombre de points GPS, et sa trace GPX.</td></tr>
<tr><td>{U('⏯ Replay')}</td><td>Rejoue la séance ; la légende donne la distance de chacun à l'instant choisi.</td></tr>
<tr><td>{U('⏹ Terminer')}</td><td>Arrête le suivi sur tous les téléphones. Le bilan et le replay restent disponibles.</td></tr>
<tr><td>{U('⋯')}</td><td>Bilan CSV, traces GPX, puis {U('🧹 Effacer la séance du relais')} à la fin.</td></tr>
</table>
<p>Le <b>bilan CSV</b> contient, pour chaque pratiquant : nom, statut, heure de début et de fin, durée, distance (km), vitesse moyenne (km/h), allure moyenne (min/km) et nombre de points GPS. Les <b>traces GPX</b> (une par pratiquant, avec l'heure de chaque point) s'ouvrent dans un logiciel de cartographie ou d'analyse (Google Earth, QGIS…).</p>
<div class="box info"><p><b>Comment sont calculées les distances.</b> Un point est enregistré environ tous les 5 m de déplacement, quand la précision GPS est meilleure que 30 m. Les sauts GPS aberrants (plus de 20 m/s, soit 72 km/h) sont ignorés. La vitesse moyenne est la distance divisée par la durée totale du suivi, arrêts compris.</p></div>""")
A(f"""<h2 style="break-before:page">Pour le pratiquant</h2>
<ol>
<li>Ouvre Shadow CO, touche {U('🏃 Rejoindre une course')} et tape le code (ou scanne le QR code).</li>
<li>Indique ton nom, puis {U('✔ Rejoindre le suivi')}.</li>
<li>L'écran affiche <b>« Suivi en cours »</b>, le nom de la séance et deux voyants : 📡 Connecté et 🛰 GPS OK. Il n'y a rien d'autre à faire : range le téléphone.</li>
</ol>
<ul>
<li><b>Application Android :</b> tu peux verrouiller le téléphone, le suivi continue (notification « Shadow CO – GPS actif »).</li>
<li><b>iPhone ou navigateur :</b> l'écran doit rester allumé.</li>
<li>{U('💬 Messages aux organisateurs')} permet d'écrire à l'encadrant ou de demander de l'aide 🆘 (chapitre 10).</li>
<li>Si l'application se ferme, le suivi <b>reprend tout seul</b> à la réouverture.</li>
<li>Pour arrêter : appui long (1,5 s) sur {U('⏹ Arrêter le suivi')}, puis confirmer.</li>
<li>Quand l'encadrant termine la séance, l'écran affiche « Suivi terminé ».</li>
</ul>""")
A(row(phone("18_suivi_rejoindre", "Rejoindre une séance", 4.3), phone("19_suivi_pratiquant", "Écran du pratiquant", 4.3), phone("22_suivi_termine", "Fin de séance", 4.3)))
A("</section>")

# ---------- 11 ----------
A('<section class="chapter">' + sec(12, "Réglages"))
A("""<p>Les réglages s'ouvrent depuis l'accueil ou, pendant une course, avec le bouton ⚙ (sans la partie « Création de parcours »). Ils sont propres à chaque téléphone.</p>
<table>
<tr><th style="width:36%">Réglage</th><th style="width:20%">Par défaut</th><th>Effet</th></tr>
<tr><td>Fond de carte</td><td>Plan IGN</td><td>Plan IGN, OpenStreetMap, OpenTopoMap (relief) ou photo aérienne IGN.</td></tr>
<tr><td>Contraste</td><td>Normal</td><td>Normal (couleurs), fort (noir et blanc) ou inversé (fond noir), pour le plein soleil.</td></tr>
<tr><td>Course seul : afficher ma position pendant la course</td><td>Non</td><td>Sinon, la position n'est visible que jusqu'au départ. En course organisée, l'organisateur décide.</td></tr>
<tr><td>… et laisser ma trace sur la carte</td><td>Oui</td><td>Dessine le chemin parcouru quand la position est affichée.</td></tr>
<tr><td>Bips d'approche</td><td>Oui</td><td>Bips de plus en plus rapides près d'un poste à trouver (si l'organisateur autorise les aides). {U('🔔 Tester les bips')} pour les entendre.</td></tr>
<tr><td>Les bips commencent à</td><td>30 m</td><td>15, 20, 30 ou 50 m.</td></tr>
<tr><td>Afficher la distance et la direction du poste le plus proche</td><td>Non</td><td>Affiche par exemple « n° 2 à 85 m NE » sous le chrono.</td></tr>
<tr><td>Rayon de validation</td><td>10 m</td><td>5 à 20 m, en course seul. En course organisée, c'est l'organisateur qui le fixe.</td></tr>
<tr><td>Annonce vocale des postes validés</td><td>Oui</td><td>Annonce le poste et le temps à chaque validation.</td></tr>
<tr><td>Vibrations</td><td>Oui</td><td>Vibre à la validation, au départ et en cas d'alerte.</td></tr>
<tr><td>Moyenne de la position GPS (création)</td><td>5 s</td><td>0, 5, 10 ou 20 s : plus long = poste mieux placé.</td></tr>
<tr><td>Enregistrer aussi la trace du créateur</td><td>Oui</td><td>Garde le chemin suivi pendant la création du parcours.</td></tr>
<tr><td>Mode simulation (test au bureau)</td><td>Non</td><td>La position se déplace avec des flèches ou en touchant la carte : pour essayer un parcours sans sortir. À désactiver avant une vraie course.</td></tr>
</table>""".replace("{U('🔔 Tester les bips')}", U('🔔 Tester les bips')))
A("</section>")

# ---------- 12 ----------
A('<section class="chapter">' + sec(13, "Confidentialité et relais"))
A("""<ul>
<li>En course organisée et en suivi d'entraînement, les positions passent par un <b>relais internet public et gratuit</b> (HiveMQ, ou EMQX si le premier ne répond pas).</li>
<li>Tout est <b>chiffré</b> (AES-GCM) avec une clé tirée du code de la course : le relais ne voit que des données illisibles. Seules les personnes qui ont le code peuvent lire la course.</li>
<li>Données transmises : le nom saisi par le participant, sa position et sa trace, ses temps de passage, ses messages et le niveau de batterie. Les participants en sont informés avant de rejoindre. Après un abandon, la position est transmise jusqu'à « Je suis rentré(e) ».</li>
<li>En fin de course ou de séance, l'organisateur peut <b>effacer les données du relais</b> (menu ⋯). Les résultats et le replay ne restent alors que sur son appareil, jusqu'à ce qu'il les supprime.</li>
<li>En course seul, rien ne quitte le téléphone : parcours, résultats et traces restent sur l'appareil.</li>
</ul>
<div class="box warn"><p><b>Bonnes pratiques avec un groupe :</b> prévenir les participants que leur position est suivie pendant la séance, ne pas publier le code sur un site public, et effacer la course du relais une fois les résultats exportés.</p></div>
<div class="box info"><p>Les parcours, résultats et archives sont enregistrés dans l'application (ou le navigateur). Désinstaller l'application ou effacer les données du navigateur les supprime : exporte en GPX et CSV ce que tu veux garder.</p></div>
</section>""")

# ---------- 13 ----------
A('<section class="chapter">' + sec(14, "Conseils et dépannage"))
A("""<table>
<tr><th style="width:33%">Situation</th><th>Que faire</th></tr>
<tr><td>Le badge GPS reste rouge ou orange (±30 m ou plus)</td><td>Se mettre à découvert, loin des bâtiments, et patienter 30 secondes. Vérifier que la localisation « précise » est autorisée.</td></tr>
<tr><td>« Localisation refusée »</td><td>Android : l'application propose d'ouvrir ses réglages, autoriser la position précise. Navigateur : autoriser la localisation pour le site dans les réglages du navigateur.</td></tr>
<tr><td>Un poste ne se valide pas</td><td>Repasser au plus près du poste et s'arrêter une seconde. Sinon, appui long sur ✔ Valider (poste à moins de 60 m, marqué « manuel »). L'organisateur peut choisir un rayon de validation plus grand.</td></tr>
<tr><td>Message « Ce n'est pas le poste attendu »</td><td>Course en ordre imposé : chercher le poste indiqué en haut de l'écran.</td></tr>
<tr><td>📡✖ ou « Hors ligne »</td><td>Pas de réseau : la course ou le suivi continue, les données partent au retour du réseau. Côté organisateur, l'alerte « sans nouvelles » apparaît après 90 s.</td></tr>
<tr><td>« Relais injoignable » en créant une course</td><td>Vérifier la connexion internet (4G ou wifi), puis réessayer.</td></tr>
<tr><td>Le suivi s'arrête téléphone verrouillé</td><td>iPhone et navigateur : garder l'écran allumé. Android : vérifier que la notification « Shadow CO – GPS actif » est présente. Si le téléphone coupe quand même l'application, désactiver l'optimisation de batterie pour Shadow CO dans les réglages Android.</td></tr>
<tr><td>Le QR code ouvre le navigateur</td><td>Toucher « 📱 Ouvrir dans l'application ». Si l'application n'est pas installée, la course se fait dans le navigateur.</td></tr>
<tr><td>Un message reste ⏳, ou « l'alerte n'est pas encore partie »</td><td>Pas de réseau. Se déplacer vers un endroit dégagé ; l'envoi se fait tout seul. En cas d'urgence, appeler le 112.</td></tr>
<tr><td>Un coureur est arrivé mais l'organisateur le voit encore en course</td><td>Son téléphone n'avait pas de réseau. Lui faire rouvrir Shadow CO avec du réseau : le résultat part en quelques secondes.</td></tr>
<tr><td>Organisateur : alertes en retard écran éteint</td><td>Vérifier la notification permanente « Suivi actif ». Dans les réglages Android de Shadow CO, choisir une batterie « sans restriction ». Sur iPhone et navigateur, garder l'écran allumé.</td></tr>
<tr><td>Pas de son ni d'annonce vocale</td><td>Monter le volume « multimédia », vérifier le mode silencieux, et que l'annonce vocale est sur « Oui » dans les Réglages.</td></tr>
<tr><td>Batterie</td><td>Partir avec un téléphone chargé. Le GPS consomme : avec l'application Android, laisser l'écran s'éteindre en poche.</td></tr>
<tr><td>Essayer sans sortir</td><td>Activer le mode simulation dans les Réglages, sans oublier de le désactiver ensuite.</td></tr>
<tr><td>Nouvelle version</td><td>Android : réinstaller l'APK par-dessus (même lien). Navigateur : fermer et rouvrir l'application. Le numéro de version est affiché en bas de l'accueil.</td></tr>
</table>
<p class="end">Shadow CO · version 1.6.0 · Greg Meyer, STAPS Avignon</p>
</section>""")

body = [re.sub(r'(<table[^>]*>)\s*(<tr>(?:<th[^>]*>.*?</th>)+</tr>)', r'\1<thead>\2</thead><tbody>', b, flags=re.S).replace('</table>', '</tbody></table>') if '<thead>' not in b else b for b in body]
html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Shadow CO – Guide d'utilisation</title><style>{css}</style></head><body>{''.join(body)}</body></html>"""
(G / "guide.html").write_text(html)
print("html", round(len(html) / 1024), "Ko")
