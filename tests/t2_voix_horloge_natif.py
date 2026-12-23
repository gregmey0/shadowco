from commun import *
import sys
og=len(sys.argv)>1 and sys.argv[1]=="og"
ns,url,key=("OGuide",OG,"oguide.courses.v1") if og else ("ShadowCO",SH,"shco.courses.v1")
NAT="""window.__n=[];window.__tick=[];{const mk=n=>new Proxy({},{get:(_,k)=>k==='then'?undefined:(async(...a)=>{if(n!=='TextToSpeech'&&k!=='addListener')window.__n.push([n,k,JSON.stringify(a[0]||null)]);
  if(n==='KeepAlive'&&k==='addListener'){window.__tick.push(a[1]);return{remove(){}}}
  if(k==='battery')return{ok:!!window.__bat};if(k==='addWatcher'){window.__w=a[1];return 'w1'}if(/ermission/.test(k))return{display:'granted'};if(k==='getLaunchUrl')return null;return{}})});
  const C={};for(const[k,v]of Object.entries({isNativePlatform:()=>true,getPlatform:()=>'android',registerPlugin:mk}))Object.defineProperty(C,k,{get:()=>v,set(){}});Object.defineProperty(window,'Capacitor',{get:()=>C,set(){}});const X={registerPlugin:mk,Capacitor:C};Object.defineProperty(window,'capacitorExports',{get:()=>X,set(){}})}"""
async def nat(br):
    print("== 5. organisateur Android (natif simulé)")
    oc,org=await ctxp(br,True,extra=NAT);nurl=url.replace('/index.html','-app/index.html');code=await org_new(org,nurl,ns,key,'ordered' if og else 'free');await org.wait_for_timeout(700)
    print("  appels:",[x for x in await org.evaluate("__n") if x[0] in("KeepAlive",) or x[1]=="createChannel"]);print("  rappel batterie:",(await org.inner_text("#orgBg")).replace("\n"," "));await org.screenshot(path=f"out/bg_{ns}.png")
    rc,r=await ctxp(br,True);await join(r,url,code,"Zoé");await launchrace(org,r,ns);await r.wait_for_timeout(1500)
    await org.evaluate("()=>{Object.defineProperty(document,'visibilityState',{get:()=>'hidden',configurable:true});Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));window.__n=[]}")
    await r.click("#run .pmsgBtn");await r.fill("#pmIn","J'ai mal à la cheville");await r.click("#pmForm button");await r.click("#sheet .chatquick [data-q='5']") if await r.locator("#sheet .chatquick [data-q='5']").count() else None;await r.click("#modalBtns button.danger");await org.wait_for_timeout(2000)
    print("  écran éteint, notifications:",[x[2][:190] for x in await org.evaluate("__n") if x[1]=="schedule"])
    await org.evaluate("()=>{window.__n=[];const D=Date.now.bind(Date);Date.now=()=>D()+35000;__tick.forEach(f=>f({}))}");await org.wait_for_timeout(700);print("  battement (tick) 35 s plus tard, SOS non traité → nouvelle alerte:",[x[2][:120] for x in await org.evaluate("__n") if x[1]=="schedule"])
    await org.evaluate("()=>{window.__n=[];window.__bat=true}");await org.evaluate(f"history.back()");await org.wait_for_timeout(500);print("  sortie du tableau:",[x[:2] for x in await org.evaluate("__n") if x[0]=="KeepAlive"],"| écran",await org.evaluate("document.querySelector('.screen.active').id"),"| fenêtre:",await org.evaluate("document.querySelector('#modal').classList.contains('show')&&document.querySelector('#modal').innerText.replace(/\\n+/g,' | ')"),"| toast:",await org.inner_text("#toast"))
    await oc.close();await rc.close()
    oc,org=await ctxp(br,False,extra="window.__wl=0;try{const w=navigator.wakeLock;w.request=async t=>{window.__wl++;return{released:false,release:async()=>{},addEventListener(){}}}}catch(e){}");await org_new(org,url,ns,key,'ordered' if og else 'free');print("  organisateur sur navigateur : écran gardé allumé, demandes:",await org.evaluate("__wl"),"| rappel:",(await org.inner_text("#orgBg")).replace("\n"," "))
async def main():
  async with async_playwright() as pw:
    br=await launch(pw);net("up")
    if "nat" in sys.argv: await nat(br);print("erreurs JS:",errs or "aucune");await br.close();return
    print("== 18. horloges : coureur en avance de 2 min, organisateur à l'heure")
    oc,org=await ctxp(br,False);code=await org_new(org,url,ns,key,'ordered' if og else 'free')
    rc,r=await ctxp(br,True,extra="{const D=Date.now.bind(Date);Date.now=()=>D()+120000;}");await join(r,url,code,"Tom");await r.wait_for_timeout(1500);await launchrace(org,r,ns);await r.wait_for_timeout(3000)
    q="#runChrono" if not og else None
    print("  chrono coureur:",await r.evaluate(f"(()=>{{const R={ns}.Run;return Math.round((Date.now()-(R.startAt||R.t0))/1000)+' s'}})()"),"| affiché:",await r.evaluate("(document.querySelector('#runChrono')||{innerText:'-'}).innerText"),"| orga:",(await org.inner_text("#orgList .runner")).replace("\n"," · ")[:110])
    await r.evaluate(f"()=>{{const R={ns}.Run;"+("R.validate('auto')" if og else "R.validate(R.pts.find(p=>p.type==='control'),'auto')")+"}");await r.wait_for_timeout(1500)
    await r.click("#run .pmsgBtn");await r.fill("#pmIn","Tout va bien ici");await r.click("#pmForm button");await r.click("#sheet .sheetClose");await org.wait_for_timeout(1000)
    print("  heures vues par l'orga (écart en s avec maintenant):",await org.evaluate(f"(()=>{{const O={ns}.Org,s=Object.values(O.runners)[0],m=[...O.omsgs.values()].pop(),n=Date.now();return JSON.stringify({{maj:Math.round((n-s.upd)/1000),pos:s.pos&&Math.round((n-s.pos.t)/1000),msg:m&&Math.round((n-m.t)/1000),poste:s.visited.map(v=>Math.round(v.el/1000))}})}})()"))
    print("== 15. lecteur d'écran (clic simple) et appui court")
    for s in (["#runValidate","#runFinish","#runQuit"] if not og else ["#runValidate","#runSkip","#runQuit"]):
        await r.evaluate("s=>{const b=document.querySelector(s);b.focus();b.click()}",s);await r.wait_for_timeout(350)
        op=await r.evaluate("document.querySelector('#modal').classList.contains('show')");t=await r.evaluate("document.querySelector('#modal').innerText.replace(/\\n+/g,' | ').slice(0,170)") if op else ""
        foc=await r.evaluate("!!document.activeElement.closest('#modal')");inert=await r.evaluate("document.querySelector('.screen.active').closest('[inert]')!==null||document.querySelector('.screen.active').inert")
        await r.keyboard.press("Escape");await r.wait_for_timeout(200);print("  ",s,"→ confirmation:",op,"|",t,"| focus dedans:",foc,"| fond inerte:",inert,"| Échap ferme:",not await r.evaluate("document.querySelector('#modal').classList.contains('show')"),"| focus rendu:",await r.evaluate("s=>document.activeElement===document.querySelector(s)",s),"| toast:",await r.inner_text("#toast"))
    b=await r.evaluate("(()=>{const r=document.querySelector('#runQuit').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]})()");await r.touchscreen.tap(*b);await r.wait_for_timeout(300);print("   appui court au doigt: fenêtre",await r.evaluate("document.querySelector('#modal').classList.contains('show')"),"| toast:",await r.inner_text("#toast"))
    await rc.close();await oc.close()
    print("== 6. messages vocaux et guidage")
    oc,org=await ctxp(br,False);code=await org_new(org,url,ns,key,'ordered')
    rc,r=await ctxp(br,geo=mv(A,200,5))
    if og: await r.goto(url);await r.evaluate("()=>{const k='oguide.settings.v1',s=JSON.parse(localStorage.getItem(k)||'{}');s.interval=15;localStorage.setItem(k,JSON.stringify(s))}")
    await join(r,url,code,"Léa");await launchrace(org,r,ns)
    await rc.set_geolocation({"latitude":mv(A,0,10)[0],"longitude":A[1],"accuracy":4});await r.wait_for_timeout(3500)
    txt="Attention, un arbre est tombé sur le chemin après la balise 2, passez par la gauche en longeant le mur et attendez-moi au banc"
    for i in range(6):
        await org.evaluate("([ns,t])=>window[ns].Org.sendMsg('all',t)",[ns,f"{txt} ({i+1})"]);await r.wait_for_timeout(9500+i*700)
    sp=await r.evaluate("window.__spk.filter(e=>/Message de/.test(e.t))");nb=await r.evaluate("window.__spk.filter(e=>!/Message de/.test(e.t)).length");print("  messages lus:",len(sp),"| coupés:",[round(e['after']/e['dur']*100) for e in sp if e['cut']],"| annonces de guidage entre-temps:",nb)
    await org.evaluate("([ns,t])=>window[ns].Org.sendMsg('all',t)",[ns,"Message interrompu par une balise"+" bla"*20]);await r.wait_for_timeout(1500)
    await r.evaluate(f"()=>{{const R={ns}.Run;"+("R.validate('auto')" if og else "R.validate(R.pts.find(p=>p.type==='control'),'auto')")+"}");await r.wait_for_timeout(16000)
    print("  balise validée pendant un message:",await r.evaluate("window.__spk.slice(-4).map(e=>e.t.slice(0,48)+(e.cut?' [COUPÉ]':''))"))
    await r.click("#run .pmsgBtn");vis=await r.is_visible("#pmReplay");n=await r.evaluate("__spk.length");
    if vis: await r.click("#pmReplay")
    await r.wait_for_timeout(1200);print("  bouton Réécouter:",vis,"→",(await r.evaluate("n=>__spk.slice(n).map(e=>e.t.slice(0,50))",n)));await rc.close();await oc.close()
    await nat(br)
    print("erreurs JS:",errs or "aucune");await br.close()
asyncio.run(main())
