from commun import *
import sys
og=len(sys.argv)>1 and sys.argv[1]=="og"
ns,url,key=("OGuide",OG,"oguide.courses.v1") if og else ("ShadowCO",SH,"shco.courses.v1")
ui=sys.argv[2] if len(sys.argv)>2 else 'dv'
async def main():
  async with async_playwright() as pw:
    br=await launch(pw);net("up")
    print("== co-organisateur : horloge du 2e organisateur en retard de 90 s, c'est lui qui lance")
    oc,org=await ctxp(br,False);code=await org_new(org,url,ns,key,'ordered' if og else 'free');await org.wait_for_timeout(500);lien=url+'#orga-'+code+'.'+await org.evaluate(f"{ns}.Org.o.token")
    oc2,o2=await ctxp(br,False,extra="{const D=Date.now.bind(Date);Date.now=()=>D()-90000;}")
    if not lien: lien=await org.evaluate(f"{ns}.OrgJoin?JSON.stringify(Object.keys({ns}.OrgJoin)):null");print("  lien orga ?",lien)
    else:
      await o2.goto(lien);await o2.wait_for_timeout(2500);print("  écran:",await o2.evaluate("document.querySelector('.screen.active').id"))
      if await o2.is_visible("#modal.show"): 
        if await o2.locator("#modal input").count(): await o2.fill("#modal input","Paul")
        await o2.click("#modalBtns button.primary");await o2.wait_for_timeout(1500)
      print("  écran:",await o2.evaluate("document.querySelector('.screen.active').id"))
    rc,r=await ctxp(br,True,ui=ui);await join(r,url,code,"Tom");await r.wait_for_timeout(1500)
    L=o2 if await o2.evaluate("document.querySelector('.screen.active').id")=="org" else org
    await launchrace(L,r,ns);await r.wait_for_timeout(3500)
    el=f"(()=>{{const R={ns}.Run;return Math.round((Date.now()-(R.startAt||R.t0))/1000)}})()"
    print("  chrono coureur 3,5 s après:",await r.evaluate(el),"| off:",await r.evaluate(f"{ns}.Run.link.off"));print("  orga 1:",(await org.inner_text("#orgList .runner")).replace("\n"," · ")[:120]);print("  orga 2:",(await o2.inner_text("#orgList .runner")).replace("\n"," · ")[:120])
    print("== liste : co-orga voit un message, SOS reçu des deux côtés, acquitté par le 2e")
    await r.click("#run .pmsgBtn");await r.click("#sheet .chatquick [data-q='5']");await r.click("#modalBtns button.danger");await r.wait_for_timeout(1500);print("  SOS orga1/orga2:",await org.is_visible("#orgSos"),await o2.is_visible("#orgSos"))
    await o2.click("#orgSos [data-sosack]");await r.wait_for_timeout(1500);print("  coureur:",(await r.inner_text("#runSos")).splitlines()[0]);await r.click("#runSos [data-sosok]");await r.wait_for_timeout(1000)
    print("== reprise de course après fermeture de l'appli");await r.reload();await r.wait_for_timeout(1500)
    if await r.is_visible("#modal.show"): await r.click("#modalBtns button.primary");await r.wait_for_timeout(500)
    if not await r.evaluate("document.querySelector('.screen.active').id==='run'"):
      b=await r.evaluate("[...document.querySelectorAll('.screen.active button')].filter(b=>b.offsetParent).map(b=>b.innerText.replace(/\\n/g,' ')).slice(0,4)");print("  boutons:",b)
      await r.evaluate("[...document.querySelectorAll('.screen.active button')].find(b=>b.offsetParent&&/reprendre/i.test(b.innerText)).click()");await r.wait_for_timeout(2500)
    print("  écran:",await r.evaluate("document.querySelector('.screen.active').id"),"| chrono:",await r.evaluate(el),"| off:",await r.evaluate(f"{ns}.Run.link&&{ns}.Run.link.off"),"| sans clic, lié:",await r.evaluate(f"!!{ns}.Run.link&&{ns}.Run.link.connected"))
    print("== abandon puis clôture par l'organisateur : le suivi du retour s'arrête");await hold(r,"#runQuit",1500);await r.click("#modalBtns button.danger");await r.wait_for_timeout(1500)
    print("  barre:",await r.is_visible("#retBar"),"| orga:",(await org.inner_text("#orgList .runner")).split("\n")[2][:60],"| compteur:",(await org.inner_text("#orgCount") if await org.locator("#orgCount").count() else "-"))
    await rc.set_geolocation({"latitude":A[0]+.0009,"longitude":A[1],"accuracy":4});await r.wait_for_timeout(11500);print("  position suivie pendant le retour (m vers le nord):",await org.evaluate(f"Math.round((Object.values({ns}.Org.runners)[0].pos.lat-43.95)*111320)"))
    await r.screenshot(path=f"out/ret2_{ns}_{ui}.png");await org.screenshot(path=f"out/org2_{ns}.png")
    await org.click("#orgClose");await org.wait_for_timeout(400);print("  avertissement à la clôture:",(await org.inner_text("#modal")).replace("\n"," ")[:220]);await org.click("#modalBtns button.primary, #modalBtns button.danger");await r.wait_for_timeout(2500);print("  barre après clôture:",await r.is_visible("#retBar"),"| toast:",await r.inner_text("#toast"))
    await rc.close()
    print("== suivi d'entraînement hors réseau à l'arrêt");await org.reload();await org.wait_for_timeout(500)
    await org.click("#hTrain");await org.wait_for_timeout(300);print("  fenêtre:",(await org.inner_text("#modal")).replace("\n"," ")[:140]);await org.fill("#modal input","Séance test") if await org.locator("#modal input[type=text],#modal input:not([type])").count() else None
    await org.click("#modalBtns button.primary");await org.wait_for_selector("#sheet:not([hidden]) .qr svg",timeout=15000);await org.click("#sheet .sheetClose");code=await org.evaluate(f"{ns}.Org.o.code")
    rc,r=await ctxp(br,True,port=8898,ui=ui);await r.goto(url+"#join-"+code);await r.wait_for_selector("#jConfirm:not([hidden])",timeout=20000);await r.fill("#jName","Ana");await r.click("#jGo");await r.wait_for_selector("#follow.active");await r.wait_for_timeout(2000)
    net("down");await r.wait_for_timeout(2500);await hold(r,"#fwStop",1500);await r.wait_for_timeout(500)
    if await r.is_visible("#modal.show"): await r.click("#modalBtns button.danger")
    await r.wait_for_timeout(1500);print("  orga avant retour réseau:",(await org.inner_text("#orgList .runner")).replace("\n"," · ")[:70]);net("up");await org.wait_for_timeout(6000);print("  orga après:",(await org.inner_text("#orgList .runner")).replace("\n"," · ")[:70],"| en attente:",await r.evaluate(f"{ns}.Outbox.list().length"))
    print("erreurs JS:",errs or "aucune");await br.close()
asyncio.run(main())
