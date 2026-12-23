/* ---------------- Relais chiffré (MQTT sur WebSocket) ----------------
   Les messages passent par un relais public ; ils sont chiffrés (AES-GCM) avec une clé dérivée du code
   de la course (PBKDF2), et le nom du canal est lui aussi dérivé du code : sans le code, rien n'est lisible. */
const BROKERS={H:'wss://broker.hivemq.com:8884/mqtt',E:'wss://broker.emqx.io:8084/mqtt'};
(()=>{const t=store.get('shco.testbroker',null);if(t)BROKERS.T=t})();
const CODE_ABC='23456789ABCDEFGHJKMNPQRSTUVWXYZ';
const WEB_URL='https://gregmey0.github.io/shadowco/';
/* ouverture de l'application Android depuis la page web (QR code scanné avec l'appareil photo) */
const APP={name:'Shadow CO',scheme:'shadowco',pkg:'org.shadowco.app',apk:'https://github.com/gregmey0/shadowco/releases/latest/download/ShadowCO.apk'};
function appIntent(code,kind,token){const h=kind==='orga'?`orga-${code}.${token}`:'join-'+code,fb=location.origin+location.pathname+'?noapp=1#'+h;
  return`intent://${h}#Intent;scheme=${APP.scheme};package=${APP.pkg};S.browser_fallback_url=${encodeURIComponent(fb)};end`}
function newCode(b){const r=crypto.getRandomValues(new Uint8Array(9));return b+[...r].map(x=>CODE_ABC[x%CODE_ABC.length]).join('')}
function normCode(s){const m=/join-([0-9A-Z-]+)/i.exec(String(s||''));return(m?m[1]:String(s||'')).toUpperCase().replace(/[^0-9A-Z]/g,'')}
function validCode(c){return c.length===10&&!!BROKERS[c[0]]&&[...c.slice(1)].every(ch=>CODE_ABC.includes(ch))}
const fmtCode=c=>c.slice(0,3)+'-'+c.slice(3,6)+'-'+c.slice(6);
function joinURL(code){const base=NATIVE||!/^https?:/.test(location.protocol)?WEB_URL:location.origin+location.pathname;return base+'#join-'+code}
async function deriveRace(code){
  const enc=new TextEncoder(),base=await crypto.subtle.importKey('raw',enc.encode(code),'PBKDF2',false,['deriveBits']);
  const bits=new Uint8Array(await crypto.subtle.deriveBits({name:'PBKDF2',salt:enc.encode('shadowco-v1'),iterations:150000,hash:'SHA-256'},base,384));
  const key=await crypto.subtle.importKey('raw',bits.slice(0,32),'AES-GCM',false,['encrypt','decrypt']);
  return{key,tid:[...bits.slice(32,44)].map(b=>b.toString(16).padStart(2,'0')).join('')};
}
async function seal(key,obj){const iv=crypto.getRandomValues(new Uint8Array(12));
  const ct=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},key,new TextEncoder().encode(JSON.stringify(obj))));
  const o=new Uint8Array(12+ct.length);o.set(iv);o.set(ct,12);return o}
async function unseal(key,b){const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b.slice(0,12)},key,b.slice(12));return JSON.parse(new TextDecoder().decode(pt))}

/* Client MQTT 3.1.1 minimal, messages retenus.
   Chaque envoi est confirmé par le relais (QoS 1) : sans confirmation il est renvoyé, même après une coupure.
   Une connexion muette (zone blanche) est abandonnée en une dizaine de secondes puis rétablie. */
class Mqtt{
  constructor(url){this.url=url;this.subs=new Set();this.handlers=[];this.pending=new Map();this.connected=false;this.closed=false;this.nid=1;this.retry=0;this.onstate=null;
    this.ws=null;this.lastRx=0;this.waitT=0;this.nextTry=0;Mqtt.all.add(this)}
  static str(s){const b=new TextEncoder().encode(s),o=new Uint8Array(2+b.length);o[0]=b.length>>8;o[1]=b.length&255;o.set(b,2);return o}
  static pkt(h,parts){const len=parts.reduce((a,p)=>a+p.length,0),lb=[];let x=len;do{let d=x%128;x=Math.floor(x/128);if(x>0)d|=128;lb.push(d)}while(x>0);
    const o=new Uint8Array(1+lb.length+len);o[0]=h;o.set(lb,1);let k=1+lb.length;for(const p of parts){o.set(p,k);k+=p.length}return o}
  static id2(n){return new Uint8Array([n>>8,n&255])}
  connect(){
    if(this.closed||this.ws)return;clearTimeout(this.rt);
    if(!this.ka)this.ka=setInterval(()=>this.check(),1500);
    let ws;try{ws=new WebSocket(this.url,['mqtt'])}catch(e){this._later();return}
    ws.binaryType='arraybuffer';this.ws=ws;this.buf=new Uint8Array(0);this.connT=Date.now();this.waitT=0;
    ws.onopen=()=>{this._send(Mqtt.pkt(0x10,[Mqtt.str('MQTT'),new Uint8Array([4,2,0,90]),Mqtt.str('shco_'+Math.random().toString(36).slice(2,12))]))};
    ws.onmessage=e=>{if(this.ws===ws)this._feed(new Uint8Array(e.data))};
    ws.onclose=ws.onerror=()=>{if(this.ws===ws)this._drop()};
  }
  _drop(){
    const ws=this.ws,was=this.connected;this.ws=null;this.connected=false;this.waitT=0;this.pending.forEach(m=>{m.id=0});
    if(ws){ws.onopen=ws.onmessage=ws.onclose=ws.onerror=null;try{ws.close()}catch(e){}}
    if(was&&this.onstate)this.onstate(false);this._later();
  }
  _later(){if(this.closed)return;const d=Math.min(12000,800*Math.pow(1.7,this.retry++));this.nextTry=Date.now()+d;clearTimeout(this.rt);this.rt=setTimeout(()=>this.connect(),d)}
  /* surveillance : toutes les 1,5 s, et par le service Android quand l'écran est éteint */
  check(){
    if(this.closed)return;const n=Date.now();
    if(!this.ws){if(n>=this.nextTry)this.connect();return}
    if(!this.connected){if(n-this.connT>12000)this._drop();return}
    if(this.waitT){let out=0;this.pending.forEach(m=>{if(m.id)out+=m.payload.length});if(n-this.waitT>9000+out/2)this._drop();return}
    if(n-this.lastRx>15000){this.waitT=n;this._send(new Uint8Array([0xC0,0]))}
  }
  _send(b){try{if(this.ws&&this.ws.readyState===1){this.ws.send(b);return true}}catch(e){}return false}
  _feed(chunk){
    const nb=new Uint8Array(this.buf.length+chunk.length);nb.set(this.buf);nb.set(chunk,this.buf.length);this.buf=nb;
    for(;;){const b=this.buf;if(b.length<2)return;let i=1,mult=1,rem=0,c;
      do{if(i>=b.length)return;c=b[i++];rem+=(c&127)*mult;mult*=128}while(c&128&&i<5);
      if(b.length<i+rem)return;this._handle(b[0],b.slice(i,i+rem));if(!this.ws)return;this.buf=b.slice(i+rem)}
  }
  _handle(h,body){
    const t=h>>4;this.lastRx=Date.now();
    if(t===2){if(body[1]!==0){this._drop();return}
      this.connected=true;this.retry=0;this.waitT=0;this.subs.forEach(s=>this._sub(s));this._flush();if(this.onstate)this.onstate(true);return}
    if(t===4){const id=(body[0]<<8)|body[1];
      for(const[k,m]of this.pending)if(m.id===id){this.pending.delete(k);m.cbs.forEach(f=>{try{f()}catch(e){console.error(e)}});break}}
    this.waitT=[...this.pending.values()].some(m=>m.id)?Date.now():0;
    if(t===3){const q=(h>>1)&3,tl=(body[0]<<8)|body[1],topic=new TextDecoder().decode(body.slice(2,2+tl));let j=2+tl;if(q>0)j+=2;
      const pl=body.slice(j);this.handlers.forEach(fn=>{try{fn(topic,pl,!!(h&1))}catch(e){console.error(e)}})}
  }
  _id(){this.nid=this.nid%65000+1;return this.nid}
  onMessage(fn){this.handlers.push(fn)}
  subscribe(t){this.subs.add(t);if(this.connected)this._sub(t)}
  _sub(t){this._send(Mqtt.pkt(0x82,[Mqtt.id2(this._id()),Mqtt.str(t),new Uint8Array([0])]))}
  /* un seul envoi en attente par canal (le plus récent) ; cb est appelé quand le relais l'a bien reçu */
  publish(t,payload,retain,cb){const p=this.pending.get(t),cbs=p?p.cbs:[];if(cb)cbs.push(cb);this.pending.set(t,{payload,retain,cbs,id:0});if(this.connected)this._flush()}
  _flush(){for(const[t,m]of this.pending){if(m.id)continue;const id=this._id();if(!this._send(Mqtt.pkt(0x32|(m.retain?1:0),[Mqtt.str(t),Mqtt.id2(id),m.payload])))return;m.id=id;if(!this.waitT)this.waitT=Date.now()}}
  waitConnected(ms){return new Promise(res=>{if(this.connected)return res(true);const t0=Date.now(),i=setInterval(()=>{if(this.connected||Date.now()-t0>ms){clearInterval(i);res(this.connected)}},100)})}
  close(){this.closed=true;Mqtt.all.delete(this);clearTimeout(this.rt);clearInterval(this.ka);const ws=this.ws;this._send(new Uint8Array([0xE0,0]));this.connected=false;this.ws=null;if(ws){ws.onopen=ws.onmessage=ws.onclose=ws.onerror=null;try{ws.close()}catch(e){}}}
}
Mqtt.all=new Set();
window.addEventListener('online',()=>Mqtt.all.forEach(m=>{m.retry=0;m.nextTry=0;if(!m.ws)m.connect()}));
window.addEventListener('offline',()=>Mqtt.all.forEach(m=>{if(m.ws)m._drop()}));

/* Trace compacte : différences entières (1e-5 degré ≈ 1 m, secondes) */
function encTrack(tr){if(!tr||!tr.length)return null;const t0=tr[0][2];let a0=0,b0=0,c0=0;const d=[];
  for(const q of tr){const a=Math.round(q[0]*1e5),b=Math.round(q[1]*1e5),c=Math.round((q[2]-t0)/1000);d.push(a-a0,b-b0,c-c0);a0=a;b0=b;c0=c}return{t0,d}}
/* distance d'une trace [lat,lon,t] en ignorant les sauts GPS (> 20 m/s) */
function trackDist(tr){let d=0;for(let i=1;i<tr.length;i++){const a=tr[i-1],b=tr[i],s=dist({lat:a[0],lon:a[1]},{lat:b[0],lon:b[1]}),dt=Math.max(1,(b[2]-a[2])/1000);if(s/dt<20)d+=s}return d}
function mergeTracks(a,b){const m=new Map();(a||[]).concat(b||[]).forEach(q=>m.set(q[2],q));return[...m.values()].sort((x,y)=>x[2]-y[2])}
function decTrack(e){const o=[];if(!e||!e.d)return o;let a=0,b=0,c=0;for(let i=0;i+2<e.d.length;i+=3){a+=e.d[i];b+=e.d[i+1];c+=e.d[i+2];o.push([a/1e5,b/1e5,e.t0+c*1000])}return o}

/* Lien coureur ↔ course.
   off : avance de l'horloge de ce téléphone sur celle de l'organisateur (ms). Les heures sont converties à l'envoi et à la
   réception : le départ groupé et les chronos sont justes même si un téléphone n'est pas à l'heure.
   q/<n> demande d'heure d'un coureur, a/<n> réponse de l'organisateur (messages non retenus). */
const RaceLink={
  async connect(code,{silent}={}){
    code=normCode(code);if(!validCode(code))return null;
    const{key,tid}=await deriveRace(code),base='shco/v1/'+tid,m=new Mqtt(BROKERS[code[0]]),qn=uid(),seq={};
    let raw=null,busy=0,askT=0,ask=null;const clk={};
    const loc=r=>r&&r.startAt&&link.off?Object.assign({},r,{startAt:r.startAt+link.off}):r;
    const out=(t,obj,retain,cb)=>{busy++;seq[t]=(seq[t]||Promise.resolve()).then(()=>seal(key,obj)).then(b=>m.publish(base+t,b,retain,cb)).catch(e=>console.error(e)).then(()=>{busy--})};
    const link={code,key,base,m,race:null,connected:false,onRace:null,onClock:null,ownedByRun:true,off:0,synced:false,
      publishState(st,cb){const o=this.off,s=Object.assign({v:1,type:'p'},st,{k:st.upd||Date.now(),si:st.sos||undefined});
        if(o){['startAt','finishAt','upd','sos','back'].forEach(k=>{if(s[k])s[k]-=o});if(s.pos)s.pos=Object.assign({},s.pos,{t:s.pos.t-o})}
        out('/p/'+st.pid,s,true,cb);if(!this.synced&&Date.now()-askT>15000)this.askClock()},
      publishTrack(pid,name,e){out('/t/'+pid,Object.assign({v:1,type:'t',pid,name},e,{t0:e.t0-this.off}),true)},
      publishMsgs(pid,list,cb){out('/m/'+pid,{v:1,type:'m',pid,list:list.map(x=>{const y=Object.assign({},x,{t:x.t-this.off});delete y.ok;return y})},true,cb)},
      onOrgMsgs:null,listenOrg(){if(this._lo)return;this._lo=1;m.subscribe(base+'/mo/+')},
      idle(){return!busy&&!m.pending.size},
      askClock(){if(!m.connected)return;askT=Date.now();ask=askT;m.subscribe(base+'/a/'+qn);out('/q/'+qn,{v:1,type:'q',t1:askT},false)},
      close(){m.close()}};
    const clock=d=>{
      const t4=Date.now(),rtt=t4-d.t1;if(d.t1!==ask||rtt<0||rtt>4000)return;
      let o=Math.round((d.t1+t4)/2-d.t);if(Math.abs(o)<=rtt/2+60)o=0;clk[d.oid]=o;
      const src=raw&&raw.src,v=src&&clk[src]!=null?clk[src]:o;link.synced=!src||clk[src]!=null;
      if(setOff(v)&&link.onClock)link.onClock();
    };
    const setOff=v=>{if(Math.abs(v-link.off)<200&&!(v===0&&link.off))return false;link.off=v;link.race=loc(raw);return true};
    let waiter=null;
    m.onstate=c=>{link.connected=c;if(current==='run')Run.render();if(current==='follow')Follow.render();if(Retour.on)Retour.render()};
    m.onMessage(async(topic,pl)=>{
      if(topic===base+'/a/'+qn){if(pl.length)try{const d=await unseal(key,pl);if(d&&d.t)clock(d)}catch(e){}return}
      if(topic.startsWith(base+'/mo/')){if(!pl.length||!link.onOrgMsgs)return;try{const d=await unseal(key,pl);if(d&&d.list)link.onOrgMsgs(d.list.map(x=>x&&x.t?Object.assign({},x,{t:x.t+link.off}):x))}catch(e){}return}
      if(topic!==base+'/race')return;
      if(!pl.length){raw=null;link.race={status:'deleted'};if(link.onRace)link.onRace(link.race);if(waiter)waiter(link.race);return}
      try{const r=await unseal(key,pl);raw=r;if(r.src){if(clk[r.src]!=null)setOff(clk[r.src]);else{link.synced=false;if(Date.now()-askT>1500)link.askClock()}}link.race=loc(r);if(link.onRace)link.onRace(link.race);if(waiter){waiter(link.race);waiter=null}}catch(e){}
    });
    m.subscribe(base+'/race');m.connect();
    const r=await new Promise(res=>{waiter=res;setTimeout(()=>res(null),12000)});waiter=null;
    if(!r&&!silent){m.close();return null}
    return link;
  }
};

/* ---------------- Rejoindre une course ---------------- */
const Join={link:null,stream:null,
  open(code){
    show('join');this.appBtn(code);$('#jCode').value=code?fmtCode(normCode(code)):'';$('#jName').value=store.get(K.me,'');
    $('#jInfo').innerHTML='';$('#jConfirm').hidden=true;$('#jScan').hidden=!('BarcodeDetector' in window&&navigator.mediaDevices&&navigator.mediaDevices.getUserMedia);
    if(code)this.lookup();
  },
  /* page web sur Android : proposer d'ouvrir l'application (suivi téléphone verrouillé) */
  appBtn(code){
    const c=normCode(code||''),noapp=/[?&]noapp=1/.test(location.search),ok=!NATIVE&&ANDROID&&validCode(c);
    $('#jApp').hidden=!ok||noapp;$('#jAppNo').hidden=!ok||!noapp;
    if(ok)$('#jApp').onclick=()=>{location.href=appIntent(c)};
  },
  leave(){this.stopScan();if(this.link){this.link.close();this.link=null}},
  async lookup(){
    const code=normCode($('#jCode').value);
    if(!validCode(code)){toast('Code invalide : 10 caractères, par exemple HK7-Q4M-ZP2D',true);return}
    $('#jCode').value=fmtCode(code);$('#jConfirm').hidden=true;this.appBtn(code);$('#jInfo').innerHTML='<p class="card">⏳ Recherche de la course…</p>';
    if(this.link){this.link.close();this.link=null}
    let link=null;try{link=await RaceLink.connect(code)}catch(e){}
    if(current!=='join'){if(link)link.close();return}
    if(!link){$('#jInfo').innerHTML='<p class="warnbox">Course introuvable : vérifie le code et la connexion internet.</p>';return}
    const r=link.race;
    if(r.status==='closed'||r.status==='deleted'){link.close();$('#jInfo').innerHTML=`<p class="warnbox">${r.kind==='train'?'Cette séance est terminée.':'Cette course est close.'}</p>`;return}
    this.link=link;
    if(r.kind==='train'){
      $('#jInfo').innerHTML=`<section class="card"><h2>📍 ${esc(r.name)}</h2><p>Suivi d'entraînement : rien à faire, ton téléphone envoie ta position à l'encadrant pendant la séance.</p>
        <p class="hint">Rejoins, puis range le téléphone dans la poche ou le sac.</p><p class="hint web-only">Sur navigateur, l'écran doit rester allumé (le verrouiller coupe le suivi). Avec l'appli Android, tu peux le verrouiller.</p></section>
        <p class="hint">Ta position et ta trace sont transmises à l'encadrant (chiffrées) jusqu'à la fin de la séance.</p>`;
      $('#jGo').textContent='✔ Rejoindre le suivi';$('#jConfirm').hidden=false;setTimeout(()=>$('#jName').focus(),50);return}
    $('#jGo').textContent='✔ Rejoindre la course';
    const c=r.course;
    $('#jInfo').innerHTML=`<section class="card"><h2>${esc(r.name)}</h2><p>${MODES[c.mode].label}${c.mode==='score'?` · ${c.timeLimit} min`:''} · ${nControls(c.points)} postes</p>
      <p class="hint">${r.opts.startType==='mass'?'Départ groupé donné par l\'organisateur':'Départ individuel'}${r.opts.showMe?' · position visible pendant la course':' · position masquée après le départ'}${r.opts.beep?'':' · sans aides'} · validation à ${r.opts.radius} m${r.status==='started'?' · <b>course déjà lancée</b>':''}</p></section>`;
    $('#jInfo').insertAdjacentHTML('beforeend','<p class="hint">En rejoignant, ta position et ta trace sont transmises à l\'organisateur pendant la course (chiffrées).</p>');
    $('#jConfirm').hidden=false;setTimeout(()=>$('#jName').focus(),50);
  },
  async join(){
    const name=$('#jName').value.trim();if(!name){toast('Indique ton nom ou ton prénom',true);$('#jName').focus();return}
    if(!this.link){toast('Cherche d\'abord la course',true);return}
    store.set(K.me,name);
    if(this.link.race.kind==='train'){const link=this.link;this.link=null;Follow.begin({link,name});return}
    if(!await Run.checkActive())return;
    const link=this.link,r=link.race,c=r.course;this.link=null;
    Snd.unlock();Voice.unlock();Compass.enable();
    Run.begin({kind:'race',course:{id:'race-'+link.code,name:r.name,mode:c.mode,timeLimit:c.timeLimit,penalty:c.penalty,points:c.points,created:r.created},name,opts:r.opts,race:link});
    Run.onRace(r);
  },
  async scan(){
    try{
      const det=new BarcodeDetector({formats:['qr_code']}),v=$('#jVideo');
      this.stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});v.srcObject=this.stream;v.hidden=false;await v.play();
      $('#jScan').textContent='✖ Arrêter le scan';
      const loop=async()=>{if(!this.stream)return;try{const r=await det.detect(v);if(r.length){const code=normCode(r[0].rawValue);if(validCode(code)){this.stopScan();Snd.ok();$('#jCode').value=fmtCode(code);this.lookup();return}}}catch(e){}setTimeout(loop,300)};loop();
    }catch(e){this.stopScan();toast('Caméra indisponible : saisis le code à la main.',true)}
  },
  stopScan(){if(this.stream){this.stream.getTracks().forEach(t=>t.stop());this.stream=null}const v=$('#jVideo');v.hidden=true;v.srcObject=null;$('#jScan').textContent='📷 Scanner le QR'}
};
$('#jLookup').onclick=()=>Join.lookup();
$('#jCode').addEventListener('keydown',e=>{if(e.key==='Enter')Join.lookup()});
$('#jGo').onclick=()=>Join.join();
$('#jScan').onclick=()=>{if(Join.stream)Join.stopScan();else Join.scan()};
