// attente du personnage dans les 7 palettes, à l'échelle entière 2 (hauteur 928 = 464 x 2)
const { chromium } = require('playwright'); const fs=require('fs');
const DIR = process.env.PROMO_DIR || __dirname + '/travail';
(async () => {
  const b = await chromium.launch();
  for (let pal=0; pal<=6; pal++){
    const p = await b.newPage({ viewport: { width: 1400, height: 928 } });
    await p.goto(`http://localhost:3000/?palette=${pal}`); await p.waitForTimeout(1200);
    const frames = await p.evaluate(() => new Promise(res => {
      const c=document.querySelector('canvas'); const out=[]; const t=document.createElement('canvas'); t.width=400;t.height=300; const x=t.getContext('2d');
      function step(){ x.clearRect(0,0,400,300); x.drawImage(c,c.width/2-260,c.height-420,400,300,0,0,400,300); out.push(t.toDataURL('image/png')); if(out.length<150) requestAnimationFrame(step); else res([out, c.width, c.height]); }
      requestAnimationFrame(step);
    }));
    fs.mkdirSync(`${DIR}/idle2/p${pal}`,{recursive:true});
    frames[0].forEach((u,i)=>fs.writeFileSync(`${DIR}/idle2/p${pal}/${String(i).padStart(3,'0')}.png`, Buffer.from(u.split(',')[1],'base64')));
    if(pal==0) console.log('canvas', frames[1], frames[2]);
    await p.close();
  }
  await b.close();
})();
