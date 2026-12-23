from commun import *
AXE=open("node_modules/axe-core/axe.min.js").read()
async def scan(p,lbl,agg):
    await p.evaluate(AXE) if not await p.evaluate("!!window.axe") else None
    r=await p.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa'],resultTypes:['violations']}).then(r=>r.violations.map(v=>({id:v.id,imp:v.impact,n:v.nodes.length,ex:v.nodes.slice(0,2).map(n=>n.target.join(' ')+' '+((n.any[0]||{}).message||'').slice(0,110))})))")
    s=await p.evaluate("""()=>{const v=[...document.querySelectorAll('.screen.active button,.screen.active a,.screen.active input,.screen.active select')].filter(e=>e.offsetParent&&e.type!=='hidden');const sm=v.filter(e=>{const r=e.getBoundingClientRect();return r.height<44||r.width<44}).map(e=>(e.id||e.className||e.tagName)+' '+Math.round(e.getBoundingClientRect().width)+'×'+Math.round(e.getBoundingClientRect().height));return{petits:sm.slice(0,6),nb:sm.length,deborde:document.documentElement.scrollWidth-innerWidth}}""")
    print(f"  [{lbl}]",[(x['id'],x['imp'],x['n']) for x in r] or "rien","| cibles <44px:",s['nb'],s['petits'] if s['nb'] else "","| débord:",s['deborde'])
    for x in r:agg.setdefault(x['id'],x['ex'])
async def main():
  async with async_playwright() as pw:
    br=await launch(pw);net("up")
    for name,url,ns,key,uis in (("Shadow CO",SH,"ShadowCO","shco.courses.v1",[""]),("O'Guide",OG,"OGuide","oguide.courses.v1",["dv","acc"])):
      for ui in uis:
        agg={};print("==",name,ui);c,p=await ctxp(br,ui=ui or 'dv');await p.goto(url);await p.evaluate("([k,c])=>localStorage.setItem(k,JSON.stringify([c]))",[key,course('ordered')]);await p.reload();await p.wait_for_timeout(500)
        await scan(p,"accueil",agg)
        for b,s,l in (("#hLib","library","parcours"),("#hCreate","create","création"),("#hHist","history","historique"),("#hJoin","join","rejoindre"),("#hHelp","help","aide")):
            await p.click(b);await p.wait_for_selector(f"#{s}.active");await p.wait_for_timeout(300);await scan(p,l,agg);await p.evaluate("()=>{history.back()}");await p.wait_for_timeout(400)
            if await p.evaluate("document.querySelector('#modal').classList.contains('show')"):await p.evaluate("[...document.querySelectorAll('#modalBtns button')].pop().click()");await p.wait_for_timeout(200)
            if not await p.is_visible("#home.active"):await p.reload();await p.wait_for_timeout(400)
        await p.click("#hSettings");await p.wait_for_timeout(300);await scan(p,"réglages",agg);await p.reload();await p.wait_for_timeout(400)
        # modale : le focus reste-t-il dans la fenêtre ?
        await p.click("#hTrain");await p.wait_for_timeout(300);foc=[]
        for _ in range(8):await p.keyboard.press("Tab");foc.append(await p.evaluate("!!document.activeElement.closest('#modal')"))
        await p.keyboard.press("Escape");await p.wait_for_timeout(200)
        print("  fenêtre de dialogue: focus piégé:",all(foc),"| arrière-plan inerte:",await p.evaluate("!!document.querySelector('.screen.active').closest('[inert],[aria-hidden=true]')||document.querySelector('.screen.active').inert===true"),"| Échap ferme:",not await p.evaluate("document.querySelector('#modal').classList.contains('show')"))
        for k,v in agg.items():print("   ·",k,"→",v)
        await c.close()
      # petit écran 320 px et texte agrandi
      c=await br.new_context(viewport={"width":320,"height":568});await c.add_init_script("try{localStorage.setItem('oguide.settings.v1',JSON.stringify({uiMode:'dv'}))}catch(e){}");p=await c.new_page();await p.goto(url);await p.wait_for_timeout(400);print("  320 px: débord horizontal",await p.evaluate("document.documentElement.scrollWidth-innerWidth"),"px");await c.close()
    print("erreurs JS:",errs or "aucune");await br.close()
asyncio.run(main())
