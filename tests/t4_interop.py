from commun import *
OLDS="http://localhost:8700/old/shadowco/index.html";OLDO="http://localhost:8700/old/oguide/index.html"
async def main():
  async with async_playwright() as pw:
    br=await launch(pw);net("up")
    print("== interop et anciennes versions")
    for lab,ou,ons,okey,ru,rns in (("orga Shadow CO 1.6 / coureur O'Guide 1.9",SH,"ShadowCO","shco.courses.v1",OG,"OGuide"),("orga O'Guide 1.9 / coureur Shadow CO 1.6",OG,"OGuide","oguide.courses.v1",SH,"ShadowCO"),
                         ("orga Shadow CO 1.6 / coureur Shadow CO 1.5",SH,"ShadowCO","shco.courses.v1",OLDS,"ShadowCO"),("orga Shadow CO 1.5 / coureur Shadow CO 1.6",OLDS,"ShadowCO","shco.courses.v1",SH,"ShadowCO"),("orga O'Guide 1.8 / coureur O'Guide 1.9",OLDO,"OGuide","oguide.courses.v1",OG,"OGuide")):
        oc,org=await ctxp(br,False);code=await org_new(org,ou,ons,okey,'ordered');rc,r=await ctxp(br,True)
        await join(r,ru,code,"Tom");await launchrace(org,r,ons);await r.wait_for_timeout(2500)
        await r.click("#run .pmsgBtn");await r.click("#sheet .chatquick [data-q='5']");await r.click("#modalBtns button.danger");await r.wait_for_timeout(1200);sos=await org.is_visible("#orgSos")
        await org.click("#orgSos [data-sosack]");await r.wait_for_timeout(1200);ack="reçue" in await r.inner_text("#runSos")
        await r.evaluate(f"()=>{{const R={rns}.Run;"+("for(let i=0;i<4&&!R.ended;i++)R.validate('auto')" if rns=="OGuide" else "R.pts.filter(p=>p.type!=='start').forEach(p=>R.validate(p,'auto'))")+"}");await r.wait_for_timeout(2500)
        print(f"  {lab}: SOS {sos} | accusé {ack} | résultat:",(await org.inner_text("#orgList .runner")).split("\n")[2][:60]);await rc.close();await oc.close()
    print("== O'Guide : options, mode poche, passer, valider à 40 m, répéter")
    oc,org=await ctxp(br,False);code=await org_new(org,OG,"OGuide","oguide.courses.v1",'ordered');rc,r=await ctxp(br,True);await join(r,OG,code,"Léa");await launchrace(org,r,"OGuide");await r.wait_for_timeout(2500)
    await r.click("#runOpts");await r.wait_for_timeout(200);print("  options: fond inerte",await r.evaluate("document.querySelector('.screen.active').closest('[inert]')!==null"));await r.keyboard.press("Escape");await r.wait_for_timeout(200);print("  Échap ferme:",await r.evaluate("document.querySelector('#runOptsSheet').hidden"),"| focus rendu:",await r.evaluate("document.activeElement.id"),"| réglages remis en place:",await r.evaluate("!!document.querySelector('#setup #settingsBox')"))
    await r.click("#runLock");await r.wait_for_timeout(300);print("  poche: boutons inertes",await r.evaluate("document.querySelector('.run-bar').inert"));await r.touchscreen.tap(200,400);await r.wait_for_timeout(300);print("   appui court: toujours verrouillé",await r.evaluate("OGuide.Lock.on"),"fenêtre",await r.evaluate("document.querySelector('#modal').classList.contains('show')"))
    await r.evaluate("document.querySelector('#lock').click()");await r.wait_for_timeout(200);print("   lecteur d'écran:",(await r.inner_text("#modal")).replace("\n"," "));await r.click("#modalBtns button.primary");await r.wait_for_timeout(200);print("   déverrouillé:",not await r.evaluate("OGuide.Lock.on"),"| boutons actifs:",not await r.evaluate("document.querySelector('.run-bar').inert"))
    await r.click("#runLock");await r.mouse.move(200,400);await r.mouse.down();await r.wait_for_timeout(3300);await r.mouse.up();print("   appui 3 s: déverrouillé",not await r.evaluate("OGuide.Lock.on"))
    await rc.set_geolocation({"latitude":mv(A,0,80)[0],"longitude":A[1],"accuracy":4});await r.wait_for_timeout(1500);await hold(r,"#runValidate",1500);await r.wait_for_timeout(300);print("  validation à 40 m:",await r.evaluate("OGuide.Run.splits.map(s=>s.name+':'+s.mode)"))
    await r.evaluate("document.querySelector('#runSkip').click()");await r.wait_for_timeout(200);await r.click("#modalBtns button.danger");await r.wait_for_timeout(300);print("  passer:",await r.evaluate("OGuide.Run.splits.map(s=>s.name+':'+s.mode)"))
    await org.evaluate("OGuide.Org.sendMsg('all','Rendez-vous au parking')");await r.wait_for_timeout(6500);await r.click("#runTap");await r.wait_for_timeout(300);print("  toucher pour répéter:",await r.evaluate("__spk.slice(-1)[0].t"))
    await r.evaluate("OGuide.GPS.last.t-=70000");await hold(r,"#runValidate",1500);await r.wait_for_timeout(300);print("  sans GPS depuis 70 s, validation à 100 m acceptée:",await r.evaluate("OGuide.Run.ended||OGuide.Run.splits.length"))
    print("erreurs JS:",errs or "aucune");await br.close()
asyncio.run(main())
