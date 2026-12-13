// Render comparisons with the exact game cells, without modifying saved data.
function showLooks(){
 const panel=document.createElement('main')
 panel.id='looks'
 panel.innerHTML=`<style>
 #looks{position:fixed;inset:0;z-index:1000;overflow:auto;background:#181922;color:#f4efe8;font:15px system-ui;text-align:left;touch-action:pan-y;user-select:text}
 #looks section{max-width:940px;padding:24px 18px 40px;margin:auto}
 #looks h1{font-size:26px;margin:0 0 6px;font-weight:650;letter-spacing:-.03em}
 #looks p{color:#c3bfce;margin:0 0 22px}
 #looks a{display:grid;grid-template-columns:26% 1fr 10%;align-items:center;color:inherit;text-decoration:none;background:#242530;margin-bottom:6px;border-radius:8px;overflow:hidden}
 #looks a:hover,#looks a:focus-visible{background:#39384a;outline:2px solid #ffc981}
 #looks strong{padding:10px 14px;font-weight:550;line-height:1.5}
 #looks small{display:block;color:#ffcb8f;font-size:11px;letter-spacing:.11em}
 #looks span{color:#ffd69b;text-align:center;font-size:14px}
 #looks canvas{width:100%;height:auto;display:block;image-rendering:pixelated}
 @media(max-width:670px){#looks a{grid-template-columns:1fr 70px}#looks canvas{grid-row:2;grid-column:1/3}#looks strong{padding:6px 12px;font-size:14px}#looks small{display:inline;margin-right:10px}}
 </style><section><h1>Sillage · Nuancier</h1><p>Choisis une ligne pour jouer avec cette tenue. Nacre est la tenue active par défaut.</p></section>`
 document.body.append(panel)
 if(paletteQuery.has('furies'))return furyBoard(panel)
 document.title='Sillage · Nuancier'
 for(const [n,[name]] of looks.entries()){
  const link=document.createElement('a')
  link.href='?mur&palette='+n
  link.innerHTML='<strong><small>'+(n?'0'+n:'V39 · RÉFÉRENCE')+'</small>'+name+'</strong><canvas width="306" height="92"></canvas><span>Jouer ›</span>'
  panel.querySelector('section').append(link)
  const c=link.querySelector('canvas').getContext('2d')
  c.fillStyle='#aaacae';c.fillRect(0,0,306,92)
  c.fillStyle='#646669';c.fillRect(0,85,306,7)
  palettes[0]=colorsFor(n);coloredCells[0].clear()
  ;[68,30,98,137,198].forEach((pose,i)=>{
   c.drawImage(tintedCell(pose,false),[32,86,147,205,269][i]-66,85-94)
  })
 }
}
// The board uses the game's actual sprites, filaments and ignition clock.
function furyBoard(panel){
 panel.querySelector('h1').textContent=document.title='Nacre · Les trois Fury'
 panel.querySelector('p').textContent='Choisis une ligne pour jouer. Active Fury avec R2 ou U. En plein saut, presse L2 ou I pour prendre ton impulsion.'
 const rows=['Nacre',...flares.map(v=>v[0])].map((name,n)=>{
  const a=document.createElement('a')
  a.href='?fury='+Math.max(1,n)
  a.innerHTML='<strong><small>'+(n?'FURY 0'+n:'AU REPOS')+'</small>'+name+'</strong><canvas width="345" height="96"></canvas><span>Jouer ›</span>'
  panel.querySelector('section').append(a)
  return {c:a.querySelector('canvas').getContext('2d'),cache:new Map()}
 })
 W.width=345;W.height=96;scale=1
 W.style.visibility='hidden'
 g.imageSmoothingEnabled=false
 function compare(ms){
  rows.forEach(({c,cache},n)=>{
   flare=flares[n-1]||flares[0]
   palettes[1]=lit(palettes[0],flare);coloredCells[1]=cache
   g.fillStyle='#9da0a4';g.fillRect(0,0,345,96)
   g.fillStyle='#53555b';g.fillRect(0,88,345,8)
   ;[68,30,AIR_FIRST+12,AIR_FIRST+30].forEach((id,j)=>{
    mode=j===0?'idle':j===1?'run':'air'
    runningJump=true;vx=350
    g.save();g.translate([40,122,208,298][j],88)
    if(n)embers(ms/1000+1)
    g.drawImage(tintedCell(id,!!n),-66,-94)
    g.restore()
   })
   c.drawImage(W,0,0)
  })
  requestAnimationFrame(compare)
 }
 compare(0)
}
