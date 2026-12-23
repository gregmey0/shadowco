// /down coupe net ; /hole zone blanche : les données sont retenues (comme TCP) puis livrées au retour si la connexion existe encore ; /up
const net=require('net'),http=require('http');let mode='up';const S=new Set();
net.createServer(c=>{if(mode==='down'){c.destroy();return}const q=[];const u=net.connect(8899,'127.0.0.1');const o={c,u,q};S.add(o);
 const pipe=(a,b)=>a.on('data',d=>{if(mode==='hole')q.push([b,d]);else b.write(d)});pipe(c,u);pipe(u,c);
 const end=()=>{o.q.length=0;c.destroy();u.destroy();S.delete(o)};[c,u].forEach(x=>{x.on('close',end);x.on('error',end)})}).listen(8898);
http.createServer((q,r)=>{mode=q.url.slice(1)||mode;if(mode==='down')S.forEach(o=>{o.c.destroy()});if(mode==='up')S.forEach(o=>{o.q.splice(0).forEach(([b,d])=>b.write(d))});r.end(mode)}).listen(8897);
