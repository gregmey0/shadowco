"""Captures d'écran des guides PDF (Shadow CO et O'Guide), avec un relais local et des coureurs simulés.
Lancer d'abord les serveurs : bash tests/lancer.sh  (ou voir ce fichier), puis : python3 guide/captures.py sh|og
Les images vont dans guide/img du dépôt de l'application."""
import asyncio, math, json, re, sys, pathlib, urllib.request, io
from PIL import Image
from playwright.async_api import async_playwright
APP=sys.argv[1] if len(sys.argv)>1 else "sh"; ONLY=set(sys.argv[2:])
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=ROOT/("shadowco" if APP=="sh" else "oguide")/"guide/img"; OUT.mkdir(parents=True,exist_ok=True)
BASE="http://localhost:8700/"+("shadowco" if APP=="sh" else "oguide")
NS="ShadowCO" if APP=="sh" else "OGuide"; KEY="shco" if APP=="sh" else "oguide"
A=(43.9578,4.7995)
def mv(p,brg,d): return (p[0]+d*math.cos(math.radians(brg))/111320,p[1]+d*math.sin(math.radians(brg))/(111320*math.cos(math.radians(p[0]))))
def dist(a,b): return math.hypot((a[0]-b[0])*111320,(a[1]-b[1])*111320*math.cos(math.radians(a[0])))
def brg(a,b): return math.degrees(math.atan2((b[1]-a[1])*math.cos(math.radians(a[0])),b[0]-a[0]))%360
C=[A];
for b,d in ((20,150),(75,170),(140,190),(215,180)): C.append(mv(C[-1],b,d))
DESC=["","au pied du grand chêne","banc au bord du chemin","fontaine","angle du mur"]
T='Balise'
PTS=[dict(id=f"p{i}",lat=round(p[0],6),lon=round(p[1],6),type="start" if i==0 else "control",name="Départ" if i==0 else f"{T} {i}",desc=DESC[i]) for i,p in enumerate(C)]
PTS.append(dict(id="p5",lat=PTS[0]["lat"],lon=PTS[0]["lon"],type="finish",name="Arrivée",desc=""))
def cr(i,name,mode="ordered",n=99): return dict(id=f"c{i}",name=name,created=f"2026-11-{20-i}T10:00:00Z",mode=mode,timeLimit=45,penalty=10,points=PTS if n==99 else PTS[:n]+PTS[-1:],track=[])
COURSES=[cr(3,"Campus Hannah Arendt","score"),cr(2,"Rocher des Doms","free",4),cr(1,"Parc de la Barthelasse")]
def tile():
    b=io.BytesIO();Image.new("RGB",(256,256),(232,239,220)).save(b,"PNG");return b.getvalue()
TILE=tile()
def paths():
    """chemins fictifs autour du parcours, au format de l'API Overpass"""
    n=[];w=[];
    def way(pts,tag):
        ids=[]
        for p in pts: n.append(dict(type="node",id=len(n)+1,lat=p[0],lon=p[1]));ids.append(len(n))
        w.append(dict(type="way",id=9000+len(w),nodes=ids,tags={"highway":tag}))
    for a,b in zip(C,C[1:]+[A]):
        m=mv(((a[0]+b[0])/2,(a[1]+b[1])/2),brg(a,b)+90,18);way([mv(a,brg(b,a),60),a,m,b,mv(b,brg(a,b),60)],"path")
    way([mv(A,250,300),mv(A,265,40),mv(A,85,140),mv(A,80,420)],"residential");way([mv(A,340,330),mv(A,350,60),mv(A,175,120),mv(A,170,330)],"footway");way([mv(C[2],330,160),C[2],mv(C[2],170,170),mv(C[2],200,320)],"track")
    return json.dumps(dict(elements=n+w))
OV=paths()
NAT=re.search(r'NAT="""(.*?)"""',(ROOT/"shadowco/tests/t2_voix_horloge_natif.py").read_text(),re.S).group(1)
errs=[]
class Phone:
    pages=[]
    @classmethod
    async def new(cls,br,url=None,port=8899,ui="dv",extra="",ua=None,settings=None,pos=A,courses=False,dpr=2):
        self=cls();self.pos=pos
        self.ctx=await br.new_context(viewport=dict(width=390,height=844),device_scale_factor=dpr,has_touch=True,is_mobile=True,permissions=["geolocation"],geolocation=dict(latitude=pos[0],longitude=pos[1],accuracy=4),accept_downloads=True,locale="fr-FR",timezone_id="Europe/Paris",**(dict(user_agent=ua) if ua else {}))
        st=dict(uiMode=ui,lastUi=ui if ui!="ask" else "dv",_v=3,avgSeconds=0,recordTrack=True) if APP=="og" else dict(avgSeconds=0)
        st.update(settings or {})
        await self.ctx.add_init_script(f"""{{const RD=Date,D=RD.now.bind(RD);let o=+(sessionStorage.getItem('__o')||0);class FD extends RD{{constructor(...a){{if(a.length)super(...a);else super(D()+o)}}static now(){{return D()+o}}}};window.Date=FD;window.__adv=m=>{{o+=m;sessionStorage.setItem('__o',o)}}}}
          try{{localStorage.setItem('shco.testbroker',JSON.stringify('ws://localhost:{port}'));if(!localStorage.getItem('{KEY}.settings.v1'))localStorage.setItem('{KEY}.settings.v1',{json.dumps(json.dumps(st))});
          {"if(!localStorage.getItem('"+KEY+".courses.v1'))localStorage.setItem('"+KEY+".courses.v1',"+json.dumps(json.dumps(COURSES))+");" if courses else ""}}}catch(e){{}}
          try{{const s=speechSynthesis;s.speak=()=>{{}};}}catch(e){{}}
          {extra}""")
        async def r(route):
            u=route.request.url
            if u.startswith("http://localhost"): await route.continue_()
            elif "overpass" in u or "osm/tools" in u: await route.fulfill(status=200,content_type="application/json",body=OV)
            else: await route.fulfill(status=200,content_type="image/png",body=TILE,headers={"access-control-allow-origin":"*"})
        await self.ctx.route("**/*",r)
        self.p=await self.ctx.new_page();self.p.on("pageerror",lambda e:errs.append(str(e)));await self.p.goto(url or BASE+"/index.html");await self.p.wait_for_timeout(500);cls.pages.append(self);return self
    def __getattr__(self,k): return getattr(self.__dict__["p"],k)
    async def go(self,pos): self.pos=pos;await self.ctx.set_geolocation(dict(latitude=pos[0],longitude=pos[1],accuracy=4))
    async def notoast(self): await self.p.evaluate("()=>{const t=document.querySelector('#toast');t.className='';t.style.transition='none'}")
    async def shot(self,name,toast=False,top=True,wait=350):
        await self.p.wait_for_timeout(wait)
        if not toast: await self.notoast();await self.p.wait_for_timeout(60)
        b=await self.p.screenshot(type="png");Image.open(io.BytesIO(b)).convert("RGB").save(OUT/f"{name}.jpg",quality=84,optimize=True);print("  ",name)
    async def close(self): Phone.pages.remove(self);await self.ctx.close()
    async def hold(self,sel,ms=1700): await self.p.hover(sel);await self.p.mouse.down();await self.p.wait_for_timeout(ms);await self.p.mouse.up()
async def adv(ms): await asyncio.gather(*[x.p.evaluate("m=>window.__adv&&__adv(m)",ms) for x in Phone.pages])
def net(m): urllib.request.urlopen(f"http://localhost:8897/{m}").read()
class Walk:
    """avance un téléphone le long d'une liste de points"""
    def __init__(s,ph,pts,v,wob=0): s.ph=ph;s.pts=pts;s.v=v;s.i=1;s.wob=wob;s.k=0
    async def step(s,dt):
        pos=getattr(s,"true",s.pts[0]);left=s.v*dt
        if any(dist(pos,c)<13 for c in C): left=min(left,5)   # ralentit au poste, le temps de la validation
        while left>0 and s.i<len(s.pts):
            d=dist(pos,s.pts[s.i])
            if d<=left: pos=s.pts[s.i];left-=d;s.i+=1
            else: pos=mv(pos,brg(pos,s.pts[s.i]),left);left=0
        s.true=pos;s.k+=1;near=s.i<len(s.pts) and dist(pos,s.pts[s.i])<25 or s.i and dist(pos,s.pts[s.i-1])<25
        await s.ph.go(pos if near or not s.wob else mv(pos,90,s.wob*math.sin(s.k/3)))
        return s.i>=len(s.pts)
async def walk(ws,steps,dt=4,real=130):
    for _ in range(steps):
        await adv(int(dt*1000));await asyncio.gather(*[w.step(dt) for w in ws]);await asyncio.sleep(real/1000)
R=[A]+C[1:]+[A]
def detour(k): 
    o=[]
    for a,b in zip(R,R[1:]): o+= [a,mv(((a[0]+b[0])/2,(a[1]+b[1])/2),brg(a,b)+90,k)]
    return o+[R[-1]]
async def join(ph,code,name,go=True):
    await ph.goto(BASE+"/index.html#join-"+code);await ph.wait_for_selector("#jConfirm:not([hidden])",timeout=20000);await ph.fill("#jName",name)
    if go: await ph.click("#jGo");await ph.wait_for_timeout(500)

async def commun(br,mode="ordered"):
    """parcours commun aux deux applications ; les noms d'images sont donnés par N"""
    og=APP=="og";N=(lambda s,o:o if og else s)
    P=lambda **k:Phone.new(br,courses=True,**k)
    # accueil, création, fiche, impression
    a=await P();await a.shot("01_accueil")
    await a.click("#hCreate");await a.wait_for_timeout(700)
    for i,pt in enumerate(C[:4]):
        await a.go(pt);await a.wait_for_timeout(500);await a.click("#crMain");await a.wait_for_timeout(700)
    await a.evaluate("()=>{const i=[...document.querySelectorAll('#crList input')];['au pied du grand chêne','banc au bord du chemin','fontaine'].forEach((t,k)=>{const e=i[i.length-3+k]||i[k];if(e){e.value=t;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}});scrollTo(0,0)}")
    for _ in range(2): await a.click("#createMap .leaflet-control-zoom-out");await a.wait_for_timeout(400)
    await a.shot("02_creation");await a.click("#crDone");await a.wait_for_timeout(300);await a.shot("03_creation_arrivee")
    await a.evaluate("()=>{localStorage.removeItem('%s.draft.v1')}"%KEY);await a.close()
    a=await P();await a.click("#hLib");await a.wait_for_timeout(300);await a.click("#libList li button, #libList .card button, #libList button");await a.wait_for_timeout(900)
    if await a.evaluate("document.querySelector('.screen.active').id")!="detail": print("fiche ?",await a.evaluate("document.querySelector('.screen.active').id"))
    await a.shot(N("04_fiche","03_fiche"),wait=1200)
    await a.click("#dtPrint");await a.shot("36_imprimer",wait=3500)
    btns=await a.evaluate("[...document.querySelectorAll('#sheetBody button')].map(b=>b.id+'|'+b.innerText)");print("   boutons impression:",btns)
    return a

async def qrpublic(a):
    """le QR code des captures ouvre le site public, pas l'adresse locale des tests"""
    await a.evaluate("(u)=>{const s=document.querySelector('#sheet'),x=[...s.querySelectorAll('p')].find(p=>/localhost/.test(p.textContent)),url=x.textContent.trim().replace(/^.*#/,u+'#'),q=qrcode(0,'M');q.addData(url);q.make();s.querySelector('.qr').innerHTML=q.createSvgTag({cellSize:6,margin:2,scalable:true});x.textContent=url}","https://gregmey0.github.io/%s/"%("oguide" if APP=="og" else "shadowco"))
async def organiser(br,og,a):
    """course organisée complète : organisateur a, coureurs j (Julie), t (Tom), k (Karim, derrière un relais que l'on peut couper)"""
    B="document.querySelector('.screen.active').id"
    await a.shot("05_organiser" if not og else "13_organiser") if False else None
    j=await Phone.new(br,settings=dict(profile="blind",interval=60) if og else dict(showMe=False));t=await Phone.new(br,settings=dict(profile="low") if og else {},pos=mv(A,250,14));k=await Phone.new(br,port=8898,pos=mv(A,180,12),settings=dict(profile="blind",interval=60) if og else {})
    await a.evaluate("()=>{const e=document.querySelector('#osCourse');document.querySelector('#osName').value=%s;scrollTo(0,0)}"%json.dumps("CO du 23 décembre"))
    await a.shot("13_organiser" if og else "05_organiser");await a.click("#osCreate");await a.wait_for_selector("#sheet:not([hidden]) .qr svg",timeout=15000);await qrpublic(a);await a.shot("14_qr" if og else "06_qr");await a.click("#sheet .sheetClose")
    code=await a.evaluate(NS+".Org.o.code");await a.evaluate(NS+".Org.o.oname='Greg'")
    await join(j,code,"Julie",False);await j.shot("15_rejoindre" if og else "07_rejoindre");await j.click("#jGo");await j.wait_for_timeout(1200)
    await join(t,code,"Tom");await join(k,code,"Karim");await adv(3000);await j.shot("16_attente_depart" if og else "08_attente_depart",wait=900)
    u=await Phone.new(br,url=BASE+"/index.html#join-"+code,ua="Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36",ui="acc");await u.wait_for_selector("#jConfirm:not([hidden])",timeout=20000);await u.shot("42_ouvrir_appli");await u.close()
    await a.wait_for_function("document.querySelectorAll('#orgList .runner').length>=3",timeout=15000)
    await a.click("#orgLaunch");await a.click("#modalBtns button.primary");await a.wait_for_timeout(900)
    WJ=Walk(j,detour(16),2.9);WT=Walk(t,[mv(A,250,14)]+detour(-22),2.3,3);WK=Walk(k,[mv(A,180,12)]+detour(9)[:4]+[mv(C[1],40,60)],1.7);ws=[WJ,WT,WK]
    await walk(ws,22)
    if og:
        await j.shot("05_epreuve_nonvoyant");await t.shot("10_epreuve_malvoyant",wait=2500)
    else: await j.shot("09_course")
    await walk(ws,12)
    # messages
    await a.evaluate(NS+".Org.sendMsg('all','Pluie annoncée à 11 h, pensez au coupe-vent')");await t.wait_for_timeout(900)
    await t.click("#run .pmsgBtn");await t.click("#sheet .chatquick [data-q='1']");await t.wait_for_timeout(800);
    if await t.evaluate("document.querySelector('#modal').classList.contains('show')"): await t.click("#modalBtns button.primary")
    pid=await a.evaluate("Object.values(%s.Org.runners).find(r=>r.name==='Tom').pid"%NS)
    await a.evaluate("([p,m])=>%s.Org.sendMsg(p,m)"%NS,[pid,"Suis le chemin jusqu'à la fontaine, elle est juste après"]);await t.wait_for_timeout(1200);await t.shot("30_messages");await t.click("#sheet .sheetClose")
    await a.click("#orgMsg");await a.shot("31_messages_orga",wait=600);await a.click("#sheet .sheetClose")
    # tableau de bord pendant la course, fiche, classement, accueil avec course en cours
    await walk(ws,14);await a.evaluate("()=>{const o=%s.Org;o.focus=null;o.fitAll();scrollTo(0,0)}"%NS);await a.evaluate("()=>{const b=document.querySelector('[data-bg=no]');b&&b.click()}");await a.shot("17_tableau_de_bord" if og else "10_tableau_de_bord",wait=1600)
    await a.click("#orgLayer");await a.shot("39_fond_carte");await a.evaluate("()=>document.querySelector('#modal').classList.contains('show')?[...document.querySelectorAll('#modalBtns button')].pop().click():document.querySelector('#sheet .sheetClose').click()");await a.wait_for_timeout(300)
    await a.evaluate("p=>%s.Org.select(p)"%NS,await a.evaluate("Object.values(%s.Org.runners).find(r=>r.name==='Julie').pid"%NS));await a.shot("18_fiche_coureur" if og else "11_fiche_coureur",wait=900)
    await a.evaluate("()=>{if(!document.querySelector('#sheet').hidden)document.querySelector('#sheet .sheetClose').click()}")
    await a.click("#orgRank");await a.shot("19_classement" if og else "13_classement");await a.click("#sheet .sheetClose")
    await a.click("#orgMore");await a.wait_for_timeout(200);await a.shot("43_menu_orga");await a.evaluate("[...document.querySelectorAll('#modalBtns button')].find(b=>/Organisateurs/.test(b.innerText)).click()");await a.wait_for_timeout(400);await a.shot("38_organisateurs");await a.click("#sheet .sheetClose")
    # SOS sans réseau puis reçu, abandon et suivi du retour
    net("down");await k.wait_for_timeout(2500);await k.click("#run .pmsgBtn");await k.wait_for_timeout(200);await k.click("#sheet .chatquick [data-q='5']");await k.shot("32_sos_confirmer");await k.click("#modalBtns button.danger");await k.shot("34_sos_attente",toast=True,wait=1500)
    net("up");await a.wait_for_selector("#orgSos:not([hidden])",timeout=40000);await a.evaluate("()=>{const o=%s.Org;o.focus=null;o.fitAll();scrollTo(0,0)}"%NS);await a.shot("33_sos_orga",wait=1500);await a.click("#orgSos [data-sosack]");await k.wait_for_function("document.querySelector('#runSos').textContent.includes('reçue')",timeout=9000);await k.shot("35_sos_recu");await k.click("#runSos [data-sosok]");await k.wait_for_timeout(1200)
    await k.hold("#runQuit");await k.click("#modalBtns button.danger");await k.wait_for_timeout(1200);await k.shot("37_retour")
    WR=Walk(k,[k.pos,C[1],A],1.6);await walk([WJ,WT,WR],10);await a.evaluate("()=>{const o=%s.Org;o.focus=null;o.fitAll();scrollTo(0,0);const l=document.querySelector('#orgList');l&&l.lastElementChild&&l.lastElementChild.scrollIntoView({block:'end'})}"%NS);await a.shot("44_retour_orga",wait=1200)
    b=await Phone.new(br,courses=True);await b.evaluate("([k,v])=>localStorage.setItem(k,v)",[KEY+".orgs.v1",await a.evaluate("localStorage.getItem('%s.orgs.v1')"%KEY)]);await b.reload();await b.wait_for_timeout(500);await b.shot("40_accueil_en_cours");await b.close()
    if og:
        # détails de l'épreuve sur le téléphone de Julie et de Tom
        pass
    while not (await WJ.step(0)) and WJ.i<len(WJ.pts):
        await walk([WJ,WT],6)
        if await j.evaluate(B)!="run": break
    for _ in range(12):
        if await t.evaluate(B)!="run": break
        await walk([WT],6)
    await j.wait_for_timeout(3000);print("   écrans:",await j.evaluate(B),await t.evaluate(B));
    x=j if await j.evaluate(B)=="results" else t
    if await x.evaluate(B)=="results": await x.shot("45_resultats_course" if og else "12_resultats")
    await k.click("#retOk");await k.click("#modalBtns button.primary");await a.wait_for_timeout(900)
    await a.click("#orgClose");await a.wait_for_timeout(300);await a.click("#modalBtns button.primary, #modalBtns button.danger");await a.wait_for_timeout(900);await a.evaluate("()=>{document.querySelector('#sheet').hidden||document.querySelector('#sheet .sheetClose').click();scrollTo(0,0)}")
    await a.click("#orgReplayBtn");await a.wait_for_timeout(500);await a.evaluate("()=>{const s=document.querySelector('#rpSlider');s.value=520;s.dispatchEvent(new Event('input',{bubbles:true}))}");await a.shot("20_replay" if og else "14_replay",wait=900);await a.click("#rpExit")
    for x in (j,t,k): await x.close()
    return a

async def suivi(br,og):
    """suivi sans parcours"""
    a=await Phone.new(br,courses=True);await a.click("#hTrain");await a.wait_for_timeout(300);nm="Footing – STAPS L1" if not og else "Marche au Rocher des Doms";await a.fill("#modalInput",nm);await a.shot("21_suivi_creation" if og else "17_suivi_creation")
    await a.click("#modalBtns button.primary");await a.wait_for_selector("#sheet:not([hidden]) .qr svg",timeout=15000);await a.click("#sheet .sheetClose");code=await a.evaluate(NS+".Org.o.code")
    ph=[];nms=("Inès","Hugo","Sara");
    for i,n in enumerate(nms):
        q=await Phone.new(br,pos=mv(A,120*i,15));ph.append(q);await join(q,code,n,i!=0)
        if i==0: await q.shot("22_suivi_rejoindre" if og else "18_suivi_rejoindre");await q.click("#jGo");await q.wait_for_timeout(700)
    ws=[Walk(ph[0],[ph[0].pos]+detour(25)*2,2.8,4),Walk(ph[1],[ph[1].pos]+detour(-30)[::-1]*2,2.4,3),Walk(ph[2],[ph[2].pos]+detour(60)*2,2.1,3)]
    await walk(ws,45);await ph[0].shot("23_suivi_pratiquant" if og else "19_suivi_pratiquant",wait=900)
    await a.evaluate("()=>{const o=%s.Org;o.fitAll();scrollTo(0,0)}"%NS);await a.evaluate("()=>{const b=document.querySelector('[data-bg=no]');b&&b.click()}");await a.shot("24_suivi_encadrant" if og else "20_suivi_encadrant",wait=1300)
    await a.click("#orgRank");await a.shot("25_suivi_bilan" if og else "21_suivi_bilan");await a.click("#sheet .sheetClose")
    await a.click("#orgClose");await a.wait_for_timeout(300);await a.click("#modalBtns button.primary, #modalBtns button.danger");await ph[0].wait_for_timeout(1500);await ph[0].shot("26_suivi_termine" if og else "22_suivi_termine")
    await a.evaluate("()=>{document.querySelector('#sheet').hidden||document.querySelector('#sheet .sheetClose').click();scrollTo(0,0)}");await a.click("#orgReplayBtn");await a.wait_for_timeout(400);await a.evaluate("()=>{const s=document.querySelector('#rpSlider');s.value=600;s.dispatchEvent(new Event('input',{bubbles:true}))}");await a.shot("29_suivi_replay" if og else "23_suivi_replay",wait=900);await a.click("#rpExit")
    for q in ph: await q.close()
    return a

async def carte(a):
    """carte imprimée : le fichier réellement exporté"""
    async with a.p.expect_download() as d: await a.click("#prPng")
    f=await (await d.value).path();i=Image.open(f).convert("RGB");i.thumbnail((1500,1500));i.save(OUT/"46_carte_imprimee.jpg",quality=86);print("   46_carte_imprimee",i.size);await a.click("#sheet .sheetClose")

async def natif(br,og):
    """organisateur sur l'application Android (plugins simulés)"""
    a=await Phone.new(br,url="http://localhost:8700/"+("oguide" if og else "shadowco")+"-app/index.html",extra=NAT,courses=True)
    await a.click("#hOrg");await a.wait_for_timeout(300);await a.click("#libList [data-org]");await a.click("#osCreate");await a.wait_for_selector("#sheet:not([hidden]) .qr svg",timeout=15000);await a.click("#sheet .sheetClose");await a.shot("41_orga_android",wait=1200);await a.close()

async def reglages(br,og):
    a=await Phone.new(br,courses=True)
    if not og:
        await a.click("#hSettings");await a.shot("15_reglages");await a.evaluate("scrollTo(0,760)");await a.shot("16_reglages_suite")
    await a.close();a=await Phone.new(br,courses=True);await a.click("#hHelp");await a.shot("28_aide" if og else "25_aide");await a.close()

async def historique(br,a,b,og):
    """historique : la course et la séance organisées, plus les résultats"""
    h=await Phone.new(br,courses=True);o=json.loads(await a.evaluate("localStorage.getItem('%s.orgs.v1')"%KEY))+json.loads(await b.evaluate("localStorage.getItem('%s.orgs.v1')"%KEY))
    await h.evaluate("([k,v])=>localStorage.setItem(k,v)",[KEY+".orgs.v1",json.dumps(o)]);await h.reload();await h.wait_for_timeout(400);await h.click("#hHist");await h.wait_for_timeout(200);await h.click("[data-ht=org]");await h.shot("27_accueil_archives" if og else "24_accueil_archives");await h.close()

async def oguide(br):
    a=await Phone.new(br,ui="ask");await a.wait_for_timeout(500);await a.shot("00_choix_interface");await a.close()
    a=await Phone.new(br,ui="acc",courses=True);await a.shot("01b_accueil_compact");await a.close()
    a=await Phone.new(br,courses=True,settings=dict(profile="blind",interval=60));await a.click("#hLib");await a.wait_for_timeout(300);await a.click("#libList button");await a.wait_for_timeout(800);await a.click("#dtRun");await a.wait_for_timeout(500);await a.shot("04_preparer")
    for n,h in (("04b_reglages_approche","Approche et validation"),("04c_reglages_carte","Carte (profil malvoyant)")):
        await a.evaluate("h=>{const e=[...document.querySelectorAll('#setup h2')].find(x=>x.innerText===h);scrollTo(0,e.getBoundingClientRect().top+scrollY-80)}",h);await a.shot(n)
    await a.fill("#partName","Julie");await a.click("#startRun");await a.wait_for_timeout(900);w=Walk(a,[A]+R,2.0);await walk([w],16);await a.shot("06_zone_approche",wait=700);await a.click("#runOpts");await a.shot("07_options",wait=500);await a.click("#runOptsSheet .runOptsClose");await a.click("#runLock");await a.shot("08_poche");await a.evaluate("OGuide.Lock.disable(true)")
    for _ in range(140):   # balise 2 validée à la main, balise 4 passée
        await walk([w],1)
        if await a.evaluate("document.querySelector('.screen.active').id")!="run": break
        await a.evaluate("()=>{const r=OGuide.Run,f=OGuide.GPS.last;if(r.ended||r.d==null)return;if(r.idx===2&&r.d<32)r.manual();else if(r.idx===4&&r.d<32)r.validate('skip')}")
    await a.wait_for_timeout(3200);await a.shot("09_resultats");await a.close()
    a=await Phone.new(br,courses=True,settings=dict(profile="low",mapStyle="paths-dark",showRoute=True));await a.click("#hLib");await a.wait_for_timeout(300);await a.click("#libList button");await a.wait_for_timeout(1500);await a.click("#dtRun");await a.wait_for_timeout(400);await a.click("#startRun");await a.wait_for_timeout(900);w=Walk(a,[A,A,C[1]],2.0);await walk([w],9);await a.shot("11_malvoyant_fond_noir",wait=4500);await a.close()

async def main():
  og=APP=="og"
  async with async_playwright() as pw:
    br=await pw.chromium.launch(executable_path="/usr/bin/google-chrome");net("up")
    a=await commun(br);await carte(a)
    if og: await oguide(br)
    if not og: await a.select_option("#dtMode","ordered")
    await a.click("#dtOrg");await a.wait_for_timeout(300);a=await organiser(br,og,a);b=await suivi(br,og);await historique(br,a,b,og);await a.close();await b.close()
    await reglages(br,og);await natif(br,og)
    print("erreurs JS:",errs or "aucune");await br.close()
if __name__=="__main__": asyncio.run(main())
