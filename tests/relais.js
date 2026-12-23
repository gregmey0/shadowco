const aedes=require('aedes')();const http=require('http').createServer();const ws=require('websocket-stream');
let bytes=0,n=0;const ret={};
aedes.on('publish',(p,c)=>{if(!c)return;n++;bytes+=p.payload.length;if(p.retain){if(p.payload.length)ret[p.topic]=p.payload.length;else delete ret[p.topic]}});
ws.createServer({server:http,handleProtocols:()=>'mqtt'},aedes.handle);
http.on('request',(q,r)=>{r.setHeader('access-control-allow-origin','*');r.setHeader('content-type','application/json');r.end(JSON.stringify({n,bytes,ret}))});
http.listen(8899,()=>console.log('broker 8899'));
