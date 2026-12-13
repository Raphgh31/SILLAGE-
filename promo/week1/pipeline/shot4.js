const { chromium } = require('playwright'); const fs=require('fs');
const DIR = process.env.PROMO_DIR || __dirname + '/travail';  // jeu servi sur le port 3000 (voir CLAUDE.md)
(async () => {
  const b = await chromium.launch();
  for (let pal=0; pal<=6; pal++){
    const p = await b.newPage({ viewport: { width: 1280, height: 708 } });
    await p.goto(`http://localhost:3000/?palette=${pal}`); await p.waitForTimeout(1200);
    const frames = await p.evaluate(() => new Promise(res => {
      const c=document.querySelector('canvas'); const out=[]; const t=document.createElement('canvas'); t.width=240;t.height=200; const x=t.getContext('2d');
      function step(){ x.clearRect(0,0,240,200); x.drawImage(c,520,350,240,200,0,0,240,200); out.push(t.toDataURL('image/png')); if(out.length<150) requestAnimationFrame(step); else res(out); }
      requestAnimationFrame(step);
    }));
    fs.mkdirSync(`${DIR}/idle/p${pal}`,{recursive:true});
    frames.forEach((u,i)=>fs.writeFileSync(`${DIR}/idle/p${pal}/${String(i).padStart(3,'0')}.png`, Buffer.from(u.split(',')[1],'base64')));
    await p.close();
  }
  await b.close();
})();
