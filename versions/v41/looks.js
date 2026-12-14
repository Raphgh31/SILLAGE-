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
 </style><section><h1>Sillage · Nuancier</h1><p>Choisis une ligne pour jouer avec cette tenue. R2 ou U active la même Fury pour toutes les variantes.</p></section>`
 document.body.append(panel)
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
