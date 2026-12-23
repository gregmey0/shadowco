// QR codes et icône des guides : node guide/qr.js <dépôt> <nom de l'apk>
const fs=require('fs'),path=require('path'),q=require(path.join(__dirname,'../node_modules/qrcode-generator'));const [,,repo,apk]=process.argv,out=path.join(__dirname,'../../',repo,'guide/img');
const mk=(u,f)=>{const c=(q.default||q)(0,'M');c.addData(u);c.make();fs.writeFileSync(path.join(out,f),c.createSvgTag({cellSize:6,margin:2,scalable:true}))};
mk(`https://github.com/gregmey0/${repo}/releases/latest/download/${apk}`,'qr_apk.svg');mk(`https://gregmey0.github.io/${repo}/`,'qr_web.svg');fs.copyFileSync(path.join(__dirname,'../../',repo,'docs/icon-512.png'),path.join(out,'icon.png'));
