// Le Lagon du menu, au gros pixel du jeu (320 × 180). Les couches fixes viennent de
// vallee/menu320.py et portent des numéros de couleur : la palette reste celle du jeu, de nuit.
// Seules la brume et les lueurs sont douces et transparentes, à la demande de Raph.
function lagonHiver(c){
 const L=320,H=180,T=VDATA.menu.teintes,{floor,round,abs,sin,max,min}=Math
 const toile=document.createElement('canvas');toile.width=L;toile.height=H
 const k=toile.getContext('2d',{willReadFrequently:true})
 const couches=Object.fromEntries(VDATA.menu.couches.map(n=>{
  k.clearRect(0,0,L,H);k.drawImage(vImages['m:'+n],0,0)
  const d=k.getImageData(0,0,L,H).data,a=new Uint8Array(L*H).fill(255)
  for(let i=0;i<a.length;i++)if(d[i*4+3])a[i]=round(d[i*4]/8)
  return [n,a]
 }))
 // Fente éclairée du signe ouest : cherchée dans la peinture, jamais recopiée à la main.
 const SIGNE=(()=>{const a=couches.tours,ys=[];let x0=0
  for(let y=0;y<H/2;y++)for(let x=0;x<60;x++)if(a[y*L+x]===11){x0=x;ys.push(y)}
  return [x0,ys[0],ys.length]})()
 // La brume, elle, n'a pas de pixels : une densité continue, calculée en petit puis
 // étirée en douceur. Chaque voile est transparent ; c'est leur somme qui cache le sol.
 const PAS=2,BL=L/PAS,BH=H/PAS,TOUR=256,rideau=document.createElement('canvas')
 rideau.width=BL;rideau.height=BH
 const v=rideau.getContext('2d'),densite=v.createImageData(BL,BH)
 // Volutes périodiques en x, étirées par le vent : trois tailles superposées.
 function volutes(g){
  let s=g*7919+17
  const h=()=>(s=Math.imul(s,1103515245)+12345>>>0)/4294967296
  const o=new Float32Array(TOUR*BH),f=q=>q*q*(3-2*q)
  for(const [px,py,poids] of [[64,20,.5],[32,10,.3],[16,5,.2]]){
   const n=TOUR/px,t=Float32Array.from({length:n*(floor(BH/py)+2)},h)
   for(let y=0;y<BH;y++)for(let x=0;x<TOUR;x++){
    const i=floor(x/px),j=floor(y/py),a=f(x/px-i),b=f(y/py-j),z=(q,r)=>t[r*n+q%n]
    o[y*TOUR+x]+=poids*((z(i,j)*(1-a)+z(i+1,j)*a)*(1-b)+(z(i,j+1)*(1-a)+z(i+1,j+1)*a)*b)
   }
  }
  return o
 }
 const vagues=[volutes(3),volutes(11)]
 function lire(o,x,y){
  // Entre deux points : la dérive reste continue, sans à-coup.
  const i=floor(x),k=x-i,q=y*TOUR
  return o[q+((i%TOUR)+TOUR)%TOUR]*(1-k)+o[q+(((i+1)%TOUR)+TOUR)%TOUR]*k
 }
 // cotes et centre : hauteur où le voile commence. fondu : pixels pour atteindre sa densité.
 function voile(t,{cotes,centre,fondu,force,vent,teinte}){
  const d=densite.data
  for(let y=0,i=0;y<BH;y++)for(let x=0;x<BL;x++,i+=4){
   const haut=centre+(cotes-centre)*abs((x*PAS-160)/160)**1.2
   let q=(y*PAS-haut)/fondu+.55
   if(q<=0){d[i+3]=0;continue}
   const n=.6*lire(vagues[0],x+t*vent,y)+.4*lire(vagues[1],x*1.3-t*vent*.7+40,y)
   q=min(1,max(0,q-1.1*(.75-n)));q=q*q*(3-2*q)
   d[i]=teinte[0];d[i+1]=teinte[1];d[i+2]=teinte[2]
   d[i+3]=255*force*q*min(1,.5+max(0,n-.3)*1.6)
  }
  v.putImageData(densite,0,0)
  c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high'
  c.drawImage(rideau,0,0,960,540)
  c.imageSmoothingEnabled=false
 }
 const CLAIR=[176,205,224],BLEU=[128,164,194],NUIT=[44,72,104]
 const voiles=[
  {cotes:88,centre:126,fondu:46,force:.55,vent:1.1,teinte:BLEU},
  {cotes:100,centre:132,fondu:42,force:.86,vent:-1.5,teinte:BLEU},
  {cotes:118,centre:136,fondu:30,force:.72,vent:2.1,teinte:CLAIR},
  {cotes:130,centre:143,fondu:30,force:.66,vent:-2.6,teinte:CLAIR},
  {cotes:138,centre:149,fondu:30,force:.74,vent:3.2,teinte:BLEU},
  {cotes:160,centre:158,fondu:36,force:.8,vent:-3.8,teinte:NUIT}]
 function lueur(x,y,r,force){
  const g=c.createRadialGradient(x*3,y*3,0,x*3,y*3,r*3)
  for(const [p,a] of [[0,.75],[.18,.42],[.45,.15],[1,0]])g.addColorStop(p,`rgba(255,172,88,${a*force})`)
  c.globalCompositeOperation='screen';c.fillStyle=g
  c.fillRect((x-r)*3,(y-r)*3,r*6,r*6)
  c.globalCompositeOperation='source-over'
 }
 // Les couches peintes gardent leurs pixels francs.
 const [fond,tours,...rangs]=VDATA.menu.couches.map(n=>{
  const o=document.createElement('canvas');o.width=L;o.height=H
  const g=o.getContext('2d'),im=g.createImageData(L,H)
  const rang=VDATA.menu.rangs[Number(n.slice(4))]
  couches[n].forEach((q,i)=>{
   if(q===255)return
   // Le pied des lanternes se dissout dans la brume au lieu de s'arrêter net.
   let opaque=1
   if(n.startsWith('rang')){
    const x=abs(i%L-160),[,pied,h]=rang.reduce((a,b)=>abs(b[0]-x)<abs(a[0]-x)?b:a)
    opaque=min(1,max(0,(pied-1-floor(i/L))/(h*.52)))
   }
   im.data.set([...T[q],255*opaque],i*4)
  })
  g.putImageData(im,0,0)
  return o
 })
 const poser=o=>c.drawImage(o,0,0,960,540)
 return t=>{
  c.imageSmoothingEnabled=false
  poser(fond);voile(t,voiles[0])
  poser(tours)
  // Le signe de la tour ouest répond encore, par intermittence.
  c.globalAlpha=.5+.5*sin(t*.68)
  c.fillStyle='#527190';c.fillRect(SIGNE[0]*3,SIGNE[1]*3,3,SIGNE[2]*3)
  c.globalAlpha=1
  voile(t,voiles[1])
  VDATA.menu.rangs.forEach((rang,i)=>{
   poser(rangs[i]);voile(t,voiles[2+i])
   // La lumière traverse le voile : elle se pose par-dessus, large et douce.
   for(const [dx,y,h] of rang)for(const s of [-1,1])
    lueur(160+s*dx,y-h*.8,9+h*.85,.8+.09*sin(t*1.7+dx*s)+.05*sin(t*4.3+dx))
  })
  voile(t,voiles[5])
  for(let i=0;i<130;i++){
   const q=i%3,x=floor((i*127+t*(4+q*3)+3*sin(t*.8+i))%(L+4)),y=floor((i*i*31+t*(5+q*4))%(H+4))
   if(abs(x-160)<66&&y<172&&y>30)continue
   c.globalAlpha=[.35,.6,.9][q];c.fillStyle='#e8f4fb';c.fillRect(x*3,y*3,3,3)
  }
  c.globalAlpha=1
 }
}
