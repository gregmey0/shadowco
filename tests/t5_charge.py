from commun import *
async def main():
  async with async_playwright() as pw:
    br=await launch(pw);net("up")
    for mobile in (True,False):
      oc,org=await ctxp(br,mobile);code=await org_new(org,SH,"ShadowCO","shco.courses.v1")
      await org.evaluate("""()=>{const O=ShadowCO.Org,t0=Date.now()-3600000;O.o.startAt=t0;O.o.status='started';window.__sel=0;const sr=O.showRunner.bind(O);O.showRunner=s=>{window.__sel++};window.__rt=[];const rd=O.render.bind(O);O.render=()=>{const a=performance.now();rd();window.__rt.push(performance.now()-a)};
        const st=i=>({pid:'r'+i,name:'Coureur '+i,status:'running',startAt:t0,visited:[{id:'p1',el:6e5,leg:6e5,m:'auto',d:900}],score:0,pen:0,net:0,dist:5000,spd:2,pos:{lat:43.95+i*1e-4,lon:4.8+(Date.now()%1000)*1e-7,acc:5,t:Date.now()},bat:80,app:'web',upd:Date.now()});
        for(let i=0;i<30;i++){const tr=[];for(let k=0;k<1500;k++)tr.push([43.95+i*1e-4+Math.sin(k/40)*1e-3,4.8+Math.cos(k/60)*1e-3,t0+k*2400]);O.tracks['r'+i]=tr;O.onRunner(st(i))}
        let n=0;setInterval(()=>O.onRunner(st(n++%30)),5000/30)}""")
      await org.wait_for_timeout(3000)
      cdp=await oc.new_cdp_session(org);await cdp.send("Emulation.setCPUThrottlingRate",{"rate":4 if mobile else 1});await org.evaluate("window.__rt=[]");await org.wait_for_timeout(6000)
      rt=await org.evaluate("({n:__rt.length,moy:Math.round(__rt.reduce((a,b)=>a+b,0)/__rt.length),charge:Math.round(__rt.reduce((a,b)=>a+b,0)/60)})")
      print(("téléphone (processeur ralenti ×4)" if mobile else "ordinateur"),"| 30 coureurs, 1 h de trace | rendus en 6 s:",rt["n"],"| ms par rendu:",rt["moy"],"| % du temps occupé:",rt["charge"])
      await cdp.send("Emulation.setCPUThrottlingRate",{"rate":1});ok=0;N=20;await org.evaluate("window.__sel=0")
      for i in range(N):
        await org.evaluate("()=>{ShadowCO.Org.focus=null;document.querySelector('#orgList .runner').scrollIntoView({block:'center'})}");b=await org.evaluate("()=>{const r=document.querySelector('#orgList .runner').getBoundingClientRect();return[r.x+r.width/2,r.y+r.height/2]}")
        if mobile:
          await cdp.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":b[0],"y":b[1]}]});await org.wait_for_timeout(110);await cdp.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]})
        else: await org.mouse.move(*b);await org.mouse.down();await org.wait_for_timeout(110);await org.mouse.up()
        await org.wait_for_timeout(260+i*7)
      print("   appuis sur un coureur pris en compte:",await org.evaluate("__sel"),"/",N)
      if not mobile:
        await org.evaluate("document.querySelector('#orgList .runner').focus()");await org.wait_for_timeout(1500);print("   focus clavier/lecteur d'écran conservé après 1,5 s:",await org.evaluate("document.activeElement.classList.contains('runner')"))
      await oc.close()
    print("erreurs JS:",errs or "aucune");await br.close()
asyncio.run(main())
