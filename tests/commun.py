import asyncio, math, json, urllib.request
from playwright.async_api import async_playwright
SH="http://localhost:8700/shadowco/index.html"; OG="http://localhost:8700/oguide/index.html"
A=(43.95,4.80)
def mv(p,brg,d): return (p[0]+d*math.cos(math.radians(brg))/111320,p[1]+d*math.sin(math.radians(brg))/(111320*math.cos(math.radians(p[0]))))
def course(mode='free'):
    C1=mv(A,0,120);C2=mv(C1,90,120)
    pts=[("start",A),("control",C1),("control",C2),("finish",A)]
    return {"id":"c1","name":"Stade","created":"2026-12-01T10:00:00Z","mode":mode,"timeLimit":45,"penalty":10,"points":[{"id":f"p{i}","lat":p[0],"lon":p[1],"type":t,"name":{"start":"Départ","finish":"Arrivée"}.get(t,f"Balise {i}"),"desc":""} for i,(t,p) in enumerate(pts)],"track":[]}
errs=[]
async def launch(pw): return await pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--autoplay-policy=no-user-gesture-required"])
async def ctxp(br,mobile=True,geo=None,port=8899,extra="",ui='dv'):
    ctx=await br.new_context(viewport={"width":390,"height":844} if mobile else {"width":1100,"height":900},has_touch=mobile,is_mobile=mobile,permissions=["geolocation"],geolocation={"latitude":(geo or A)[0],"longitude":(geo or A)[1],"accuracy":4},accept_downloads=True)
    await ctx.add_init_script(f"""try{{localStorage.setItem('shco.testbroker',JSON.stringify('ws://localhost:{port}'));const k='oguide.settings.v1',s=JSON.parse(localStorage.getItem(k)||'{{}}');if(!s.uiMode){{s.uiMode='{ui}';localStorage.setItem(k,JSON.stringify(s))}}}}catch(e){{}}
      window.__spk=[];try{{const sy=window.speechSynthesis;let cur=null;Object.defineProperty(sy,'speaking',{{get:()=>!!cur}});Object.defineProperty(sy,'pending',{{get:()=>false}});
        sy.speak=u=>{{const e={{t:u.text,at:Date.now(),dur:Math.max(300,u.text.length*62),cut:false}};window.__spk.push(e);cur=e;e.h=setTimeout(()=>{{if(cur===e)cur=null;e.done=true;u.onend&&u.onend()}},e.dur)}};
        sy.cancel=()=>{{if(cur){{cur.cut=true;cur.after=Date.now()-cur.at;clearTimeout(cur.h);cur=null}}}};}}catch(e){{}}
      {extra}""")
    await ctx.route(lambda u:not u.startswith("http://localhost"),lambda r:r.fulfill(status=200,content_type="image/png",body=b""))
    p=await ctx.new_page();p.on("pageerror",lambda e:errs.append(str(e)));return ctx,p
def net(m): urllib.request.urlopen(f"http://localhost:8897/{m}").read()
def relay(): return json.load(urllib.request.urlopen("http://localhost:8899/"))
async def org_new(p,url,ns,key,mode='free',start='mass'):
    await p.goto(url);await p.evaluate("([k,c])=>localStorage.setItem(k,JSON.stringify([c]))",[key,course(mode)]);await p.reload()
    await p.click("#hOrg");await p.click("#libList [data-org]");await p.select_option("#osStart",start);await p.click("#osCreate")
    await p.wait_for_selector("#sheet:not([hidden]) .qr svg",timeout=15000);await p.click("#sheet .sheetClose");return await p.evaluate(f"{ns}.Org.o.code")
async def join(p,url,code,name):
    await p.goto(url+"#join-"+code);await p.wait_for_selector("#jConfirm:not([hidden])",timeout=20000);await p.fill("#jName",name);await p.click("#jGo");await p.wait_for_selector("#run.active")
async def hold(p,sel,ms=1300):
    await p.hover(sel);await p.mouse.down();await p.wait_for_timeout(ms);await p.mouse.up()
async def launchrace(org,p,ns):
    await org.wait_for_function("document.querySelectorAll('#orgList .runner').length>=1",timeout=15000);await org.click("#orgLaunch");await org.click("#modalBtns button.primary")
