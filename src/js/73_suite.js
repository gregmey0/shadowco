/* ---------------- Fiabilité : arrière-plan, voix des messages, envois différés, suivi du retour ---------------- */
/* tutoiement dans Shadow CO, vouvoiement pour la voix d'O'Guide */
const tv=(tu,vous)=>APP.scheme==='oguide'?vous:tu;
/* information aussi dite à voix haute dans O'Guide */
const sayO=t=>{if(APP.scheme==='oguide')MsgVoice.say(t,false)};

/* Messages lus à voix haute : jamais coupés par le guidage. Ils attendent la fin de l'annonce en cours ; si une annonce
   importante (balise validée, départ…) les interrompt, ils sont relus ensuite. */
const MsgVoice={q:[],cur:null,last:null,lastT:0,iv:null,
  say(text,keep=true){if(keep){this.last=text;this.lastT=Date.now()}this.q.push({text,tries:0});this.q=this.q.slice(-5);if(!this.iv)this.iv=setInterval(()=>this.step(),250);this.step()},
  step(){
    const busy=Voice.busy(),c=this.cur;
    if(c){
      if(c.n!==Voice.seq){if(++c.tries<3)this.q.unshift(c);this.cur=null}
      else if(!busy&&Date.now()-c.t>(settings.voiceMode==='app'?900:Math.min(9000,c.text.length*55)))this.cur=null;
      return}
    if(!this.q.length){clearInterval(this.iv);this.iv=null;return}
    if(busy)return;const it=this.q.shift();Voice.say(it.text);it.n=Voice.seq;it.t=Date.now();this.cur=it;
  },
  /* alerte SOS partie ou bloquée : dite tout de suite ; un message en cours est relu ensuite */
  urgent(text){if(this.cur&&this.cur.n===Voice.seq)this.q.unshift(this.cur);Voice.say(text);this.cur={text,tries:0,n:Voice.seq,t:Date.now()};if(!this.iv)this.iv=setInterval(()=>this.step(),250)},
  active(){return!!(this.cur||this.q.length)},
  clear(){this.q=[];this.cur=null},
  /* dernier message, tant qu'il est récent : relu quand on demande la répétition du guidage */
  recent(ms=120000){return this.last&&Date.now()-this.lastT<ms?this.last:null},
  replay(){if(!this.last)return;this.clear();Voice.stop();setTimeout(()=>this.say(this.last,false),150)}
};

/* suit un envoi jusqu'à la confirmation du relais : ok() quand il est parti, late() si le réseau manque */
function watchSend(m,connected,ok,late){
  const t0=Date.now();let told=false;
  const iv=setInterval(()=>{
    if(m.ok){clearInterval(iv);ok(told);return}
    if(!told&&Date.now()-t0>(connected()?6000:700)){told=true;late()}
    if(Date.now()-t0>6*3600000)clearInterval(iv);
  },200);
}

/* ---------- appli active en arrière-plan (organisateur) ----------
   Android : service au premier plan qui garde la connexion écran éteint. Navigateur : écran gardé allumé. */
const Bg={on:false,lis:false,
  async start(title,text){
    if(this.on)return;this.on=true;
    if(!NATIVE||!P.keep){Wake.on();return}
    try{await this.channels();await P.keep.start({title,text});if(!this.lis){this.lis=true;P.keep.addListener('tick',()=>this.tick())}}
    catch(e){console.warn('KeepAlive',e);Wake.on()}
  },
  stop(){if(!this.on)return;this.on=false;Wake.off();if(NATIVE&&P.keep)P.keep.stop().catch(()=>{})},
  tick(){Mqtt.all.forEach(m=>m.check());if(Org.m)Org.beat()},
  /* canaux de notification : le SOS sonne et s'affiche même écran verrouillé */
  channels(){if(!NATIVE||!P.notif||!P.notif.createChannel)return Promise.resolve();
    return this._ch||(this._ch=(async()=>{try{
      await P.notif.createChannel({id:'sos',name:'Alertes SOS',description:'Demandes d\'aide des coureurs',importance:5,visibility:1,vibration:true,lights:true,lightColor:'#FF0000'});
      await P.notif.createChannel({id:'msg',name:'Messages',description:'Messages des coureurs et des organisateurs',importance:4,visibility:1,vibration:true});
    }catch(e){}})())},
  /* petit rappel sur le tableau de bord : autorisation Android, ou page à garder ouverte sur navigateur */
  async hint(){
    const el=$('#orgBg');if(!el)return;el.hidden=true;const k=APP.scheme+'.bghint.v1',ongoing=Org.o&&(Org.o.status==='open'||Org.o.status==='started');
    if(!ongoing||store.get(k,false))return;
    if(NATIVE){
      let ok=true;try{ok=(await P.keep.battery()).ok}catch(e){}if(ok)return;
      el.innerHTML='<span>🔋 Écran éteint, Android peut bloquer les alertes. Autorise l\'appli à rester active.</span><span class="sosbtns"><button type="button" class="mini primary" data-bg="ask">Autoriser</button><button type="button" class="mini" data-bg="no">Plus tard</button></span>';
    }else el.innerHTML='<span>📱 Sur navigateur, les alertes n\'arrivent que si cette page reste affichée. L\'écran reste allumé.</span><span class="sosbtns"><button type="button" class="mini" data-bg="no">Compris</button></span>';
    el.hidden=false;
    el.onclick=async e=>{const b=e.target.closest('[data-bg]');if(!b)return;if(b.dataset.bg==='ask'){try{await P.keep.askBattery()}catch(x){}setTimeout(()=>this.hint(),4000)}else store.set(k,true);el.hidden=true};
  }
};

/* ---------- envois différés ----------
   Le dernier état (arrivée, abandon, retour) est gardé jusqu'à ce que le relais l'ait reçu, même si l'appli est fermée. */
const Outbox={live:new Set(),
  key:()=>APP.scheme+'.outbox.v1',
  list(){return store.get(this.key(),[])},
  put(e){store.set(this.key(),this.list().filter(x=>x.pid!==e.pid).concat(e).slice(-6))},
  del(pid){const l=this.list().filter(x=>x.pid!==pid);if(l.length)store.set(this.key(),l);else store.del(this.key())},
  /* e : {code,pid,name,sname,st,trk,my} ; le lien est fermé une fois l'envoi confirmé */
  hold(link,e){
    e.t=e.t||Date.now();this.put(e);this.live.add(e.pid);const t0=Date.now();let told=false;
    const iv=setInterval(()=>{
      if(link.idle()&&Date.now()-t0>1200){clearInterval(iv);this.del(e.pid);this.live.delete(e.pid);setTimeout(()=>{try{link.close()}catch(x){}},1500);
        if(told)toast(`📡 ${e.sname||'Course'} : résultat transmis à l'organisateur`);return}
      if(!told&&Date.now()-t0>7000){told=true;toast('📡✖ Pas de réseau : ton résultat partira dès que possible.',true);sayO('Pas de réseau. Votre résultat partira dès que possible.')}
    },400);
  },
  send(link,e){link.publishState(e.st);if(e.trk)link.publishTrack(e.pid,e.name,e.trk);if(e.my&&e.my.length)link.publishMsgs(e.pid,e.my)},
  async flush(){
    if(this.busy)return;this.busy=true;
    try{for(const e of this.list()){
      if(this.live.has(e.pid))continue;if(Date.now()-e.t>3*86400000){this.del(e.pid);continue}
      const link=await RaceLink.connect(e.code,{silent:true});if(!link){this.del(e.pid);continue}
      if(!link.race){link.close();continue}
      if(link.race.status==='deleted'){this.del(e.pid);link.close();continue}
      link.off=e.off||0;this.send(link,e);this.hold(link,e);
    }}catch(x){console.error(x)}finally{this.busy=false}
  }
};
setInterval(()=>{if(Outbox.list().length&&navigator.onLine!==false)Outbox.flush()},60000);
window.addEventListener('online',()=>setTimeout(()=>Outbox.flush(),2500));

/* ---------- suivi du retour ----------
   Après un abandon ou un arrêt décidé par le coureur : position, messages et SOS restent actifs
   jusqu'à « Je suis bien rentré(e) » ou la clôture de la course. */
const RETOUR_MAX=4*3600000;
const Retour={on:false,
  key:()=>APP.scheme+'.retour.v1',
  start(o){
    Object.assign(this,{on:true,link:o.link,code:o.code,pid:o.pid,name:o.name,sname:o.sname||'',st:Object.assign({},o.st),track:(o.track||[]).slice(-3000),t0:o.t0||Date.now(),lastPub:0,lastTrk:0,lastSave:0});
    if(this.link)this.link.onRace=r=>this.onRace(r);
    const ch=()=>{this.save();this.publish(true);this.render()};
    if(o.msg)PMsg.start({link:this.link,pid:this.pid,name:this.name,saved:o.msg,onChange:ch});else PMsg.onChange=ch;
    GPS.start();this.unsub=GPS.on(f=>this.onFix(f));if(!NATIVE)Wake.on();
    clearInterval(this.tickI);this.tickI=setInterval(()=>this.tick(),1000);
    this.save();this.publish(true);this.render();PMsg.badge();
  },
  onFix(f){
    if(!this.on)return;if(f.acc<=30){const tr=this.track,l=tr[tr.length-1];if(!l||dist({lat:l[0],lon:l[1]},f)>=5)tr.push([+f.lat.toFixed(6),+f.lon.toFixed(6),Date.now()])}
    this.publish();
  },
  tick(){if(!this.on)return;if(Date.now()-this.t0>RETOUR_MAX){this.end('auto');return}this.publish();if(Date.now()-this.lastSave>30000)this.save()},
  state(end){const f=GPS.last,s=Object.assign({},this.st,{sos:PMsg.on&&PMsg.sosActive()||undefined,bat:Battery.level,upd:Date.now(),ret:end?undefined:1});
    if(f)s.pos={lat:+f.lat.toFixed(6),lon:+f.lon.toFixed(6),acc:f.sim?3:Math.round(f.acc),t:f.t,sim:f.sim?1:undefined};return s},
  publish(force){
    if(!this.link)return;const now=Date.now();if(!force&&now-this.lastPub<10000)return;this.lastPub=now;this.link.publishState(this.state());
    if(force||now-this.lastTrk>60000){this.lastTrk=now;const e=encTrack(this.track);if(e)this.link.publishTrack(this.pid,this.name,e)}
  },
  save(){if(!this.on)return;this.lastSave=Date.now();store.set(this.key(),{code:this.code,pid:this.pid,name:this.name,sname:this.sname,st:this.st,track:this.track.slice(-1500),t0:this.t0,off:this.link?this.link.off:0,msg:PMsg.snapshot()})},
  onRace(r){if(this.on&&r&&(r.status==='closed'||r.status==='deleted'))this.end('closed')},
  async askEnd(){
    const v=await modal({title:'Bien rentré(e) ?',body:'<p>L\'organisateur est prévenu et ne voit plus ta position.</p>',buttons:[{label:'✔ Oui, je suis rentré(e)',value:true,primary:true},{label:'Pas encore',value:false}]});
    if(v)this.end('ok');
  },
  end(how){
    if(!this.on)return;const link=this.link;
    if(how==='ok'){this.st.back=Date.now();PMsg.sos=null}
    const st=this.state(true),trk=encTrack(this.track),my=PMsg.my.slice(-30);
    this.on=false;clearInterval(this.tickI);if(this.unsub)this.unsub();this.unsub=null;store.del(this.key());PMsg.stop();GPS.stop();Wake.off();this.render();
    if(link){link.onRace=null;const e={code:this.code,pid:this.pid,name:this.name,sname:this.sname,st,trk,my,off:link.off};Outbox.send(link,e);Outbox.hold(link,e)}
    if(how==='ok'){Snd.ok();toast('✔ L\'organisateur est prévenu que tu es rentré(e)');Voice.say(tv('L\'organisateur est prévenu que tu es rentré.','L\'organisateur est prévenu que vous êtes rentré.'))}
    else if(how==='closed'){toast('L\'organisateur a clos la course : le suivi de ton retour est terminé.');sayO('L\'organisateur a clos la course. Le suivi de votre retour est terminé.')}
    else if(how==='auto'){toast('Suivi du retour arrêté après 4 heures.');sayO('Suivi du retour arrêté après 4 heures.')}
  },
  render(){
    const b=$('#retBar');if(!b)return;b.hidden=!this.on;document.body.classList.toggle('ret-on',this.on);if(!this.on)return;
    const n=$('#retNet'),t=this.link&&this.link.connected?'📡 connecté':'📡✖ hors réseau, envoi dès que possible';if(n.textContent!==t)n.textContent=t;
  },
  async resume(){
    const a=store.get(this.key(),null);if(!a||this.on)return;if(Date.now()-a.t0>RETOUR_MAX){store.del(this.key());return}
    const link=await RaceLink.connect(a.code,{silent:true});if(!link||this.on||(PMsg.on)){if(link)link.close();return}
    if(link.race&&(link.race.status==='closed'||link.race.status==='deleted')){store.del(this.key());link.close();return}
    link.off=a.off||0;this.start(Object.assign({},a,{link}));
  }
};
$('#retOk').onclick=()=>Retour.askEnd();

/* ---------- liste mise à jour sans être reconstruite : un clic ou le focus du lecteur d'écran n'est jamais perdu ---------- */
function syncRows(ul,rows,empty){
  if(!rows.length){if(ul._e!==empty||ul._m){ul._e=empty;ul._m=null;ul.innerHTML=empty}return}
  if(!ul._m){ul.innerHTML='';ul._m=new Map();ul._e=null}
  const foc=ul.contains(document.activeElement)?document.activeElement:null,seen=new Set();
  rows.forEach((r,i)=>{
    let li=ul._m.get(r.k);if(!li){li=document.createElement('li');const b=document.createElement('button');b.type='button';b.dataset.pid=r.k;li.appendChild(b);ul._m.set(r.k,li)}
    const b=li.firstChild;if(b.className!==r.cls)b.className=r.cls;if(b._h!==r.h){b._h=r.h;b.innerHTML=r.h}
    if(ul.children[i]!==li)ul.insertBefore(li,ul.children[i]||null);seen.add(r.k)});
  ul._m.forEach((li,k)=>{if(!seen.has(k)){li.remove();ul._m.delete(k)}});
  if(foc&&foc.isConnected&&document.activeElement!==foc)foc.focus({preventScroll:true});
}
