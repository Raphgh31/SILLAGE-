
// ---- Vallée des Dormeurs · prototype ?vallee (V11) -----------------------------
// Trois tableaux d'après les images de Raph : l'Arche, le Lagon, le Pont. Trois
// cadrages comparables à tout moment. Tout ce fichier est inerte sans ?vallee.
// Pour le retirer : supprimer vallee.js, sa ligne dans assemble.py et le bloc
// « vallée » de build.py. Géométrie : work/vallee/lieu.py · décor : work/vallee/peindre.py.
const VQ=new URLSearchParams(location.search)
const VALLEE=VQ.has('vallee')
const VDATA=@vallee@
// Le plus petit cadrage contient à la fois le lagon et le sommet du saut
// au col. Un texel de décor ou de personnage occupe un pixel du canvas.
// La vue D est l'image de jeu retenue avec Raph : 640 × 360, plans repeints en
// palette fixe, caméra qui suit le relief. A, B et C restent la V15.
// La vue E, par défaut, est la même quantité de monde à demi-grain : 320 × 180
// pixels de deux unités. Son décor et son rendu sont dans brut.js.
const VUES={A:[896,504],B:[960,540],C:[1088,612],D:[640,360],E:[320,180]}
const V_ANCRE=.56,V_PORTEE=2
// Montée et descente automatiques au sol : le dessus des neiges n'est pas plat.
const V_PAS=8
// vZoom : facteur imposé, quand l'image est taillée pour l'écran (premier chapitre).
let vZoom=0
let vAllege=false,vue='E',vEntier=!VQ.has('plein'),vGel=false,vPas=0,vRalenti=1,vCapture=VQ.has('capture')
let vSortie=0,vEclabousse=null,vTemps=0,vFacteur=1,vImages={},vTous=[],vSols=[],vVides=[]
let vSur=null
const V_PAD=[]
function valleeGeometry(){
 vTous=VDATA.lieu.blocs.map(b=>({l:b.l,r:b.r,t:b.t,b:b.b,m:b.m})).sort((a,b)=>a.l-b.l)
 // Sols fusionnés pour l'ombre portée : les colonnes voisines de même hauteur se rejoignent.
 vSols=[]
 for(const b of vTous){
  const s=vSols[vSols.length-1]
  if(s&&s.t===b.t&&b.l<=s.r)s.r=Math.max(s.r,b.r);else vSols.push({l:b.l,r:b.r,t:b.t})
 }
 vVides=VDATA.lieu.vides
 valleeCull(px)
}
// Le moteur parcourt tous les blocs à chaque pas : on ne lui donne que ceux du voisinage.
function valleeCull(x){
 blocks.length=0
 for(const b of vTous)if(b.r>x-620&&b.l<x+620)blocks.push(b)
}
function valleePlace(x,y,face,garder=true){
 vSortie=0
 const fury=furyLeft,rest=recharge
 // Les touches tenues restent tenues : on repart sans relâcher la direction.
 const held=[...keys],touch=[...pointers],stick=axis
 greyReset()
 if(garder){for(const key of held)keys.add(key);for(const [i,a] of touch)pointers.set(i,a);axis=stick}
 valleeGeometry()
 // Les pieds se posent sur la neige réelle, au plus près de la hauteur demandée.
 let top=Infinity
 for(const b of vTous)if(x+FOOT>b.l&&x-FOOT<b.r&&Math.abs(b.t-y)<=40&&b.b>b.t+1)top=Math.min(top,b.t)
 px=x;py=groundLevel=top===Infinity?y:top;dir=face
 valleeCull(px)
 scarabs=[]
 valleeCamera()
 if(garder){furyLeft=fury;recharge=rest}
 vSur={x,y,dir:face}
}
let greyReset=null
function valleeReset(){
 vEveils.clear()
 valleePlace(VDATA.lieu.depart[0],VDATA.lieu.depart[1],1,false);vSortie=0
}
// Caméra sans inertie ni décalage selon le sens de marche.
function valleeCamera(){
 cam=clamp(px,VDATA.lieu.camera[0]+wide/2,VDATA.lieu.camera[1]-wide/2)
 look=0
 base=vue==='E'?valleePalierCamera():vue==='D'?valleeRail():VDATA.lieu.hauteur
}
// Vue E : deux hauteurs fixes, l'aval et l'amont, reliées par la seule montée du pont.
// Ni un saut ni une marche ne déplacent le cadre en hauteur.
function valleePalierCamera(){
 const r=VDATA.brut.rail,k=clamp((px+20)/10,0,r.length-1.001),i=Math.floor(k)
 return Math.max(r[i]+(r[i+1]-r[i])*(k-i),py-150)
}
// Vue D : la hauteur ne dépend que de l'endroit, jamais du saut. Elle ne cède que
// si l'héroïne va sortir du cadre.
function valleeRail(){
 const r=VDATA.petit.rail,k=clamp((px+20)/10,0,r.length-1.001),i=Math.floor(k)
 const y=r[i]+(r[i+1]-r[i])*(k-i)
 return Math.max(Math.min(y,py+92),py-124)
}
// Le facteur entier évite d'alterner des pixels de largeurs différentes.
// Sur un petit écran, conserver le cadre entier si le 1:1 ne rentre pas.
function valleeResize(){
 const [vw,vh]=VUES[vue]
 W.width=vw;W.height=vh
 scale=vue==='E'?.5:1;wide=vw/scale;VIEW=vh/scale;g.imageSmoothingEnabled=false
 const ratio=devicePixelRatio||1,dw=innerWidth*ratio,dh=innerHeight*ratio
 let k=Math.min(dw/vw,dh/vh)
 const n=Math.floor(k+1e-6)
 if(n>=1&&(vEntier||n/k>=.92))k=n
 if(vZoom)k=vZoom
 vFacteur=k
 // Vue E : le canvas prend la finesse de l'écran (6 points par pixel au plus), pour
 // que les plans glissent. Le style ramène toujours l'image à 320 × 180 fois k.
 if(vue==='E'){
  brutK=Math.max(1,Math.ceil(k-1e-6))
  if(brutK>6)brutK=brutK%2?brutK:brutK/2
  if(vAllege)brutK=brutK%2?Math.ceil(brutK/2):brutK/2 // machine lente : même image, quatre fois moins de points
  W.style.imageRendering=vAllege&&k%brutK?'auto':''
  W.width=vw*brutK;W.height=vh*brutK;g.imageSmoothingEnabled=false
 }
 // Appliquer la mise à l'échelle en une fois. À 125 % ou 150 %, arrondir
 // d'abord la largeur CSS du canvas décale certaines colonnes d'un pixel.
 const x=Math.round((dw-vw*k)/2)/ratio,y=Math.round((dh-vh*k)/2)/ratio
 Object.assign(W.style,{position:'fixed',width:vw+'px',height:vh+'px',
  left:'0',top:'0',transformOrigin:'0 0',
  transform:'translate('+x+'px,'+y+'px) scale('+k/ratio+')'})
}
function valleeVue(v){
 if(!VUES[v])return
 vue=v
 valleeResize()
 valleeCamera()
 valleeLabel()
}
function valleeLabel(){
 const [vw,vh]=VUES[vue],k=vFacteur
 const f=Number.isInteger(+k.toFixed(4))?'×'+k:'×'+k.toFixed(2).replace('.',',')+' (fractionnaire)'
 const el=$('vueLabel')
 el.textContent=vue+' · '+vw+' × '+vh+' · écran '+f+(vGel?' · figé':'')+(vRalenti<1?' · ralenti ×¼':'')
 el.classList.add('on');clearTimeout(el.timer)
 el.timer=setTimeout(()=>el.classList.remove('on'),1300)
}
// Montée et descente douces au sol : les colonnes à moins de V_PAS px au-dessus des
// pieds ne font pas mur, et les pieds se reposent sur la neige sous eux.
let vBaseMoveX=null
function valleeMoveX(dx,h){
 if(!dx||!ground||vault||corner)return vBaseMoveX(dx,h)
 const reach=HALF+Math.abs(dx)+2,soft=[]
 for(let i=blocks.length-1;i>=0;i--){
  const b=blocks[i]
  // Pente : on accepte une montée de V_PAS px plus 1 px par px d'éloignement (45° au plus).
  const dist=Math.max(0,b.l-px,px-b.r)
  if(b.t<py&&py-b.t<=V_PAS+dist&&b.l<px+reach&&b.r>px-reach){soft.push(b);blocks.splice(i,1)}
 }
 const hit=vBaseMoveX(dx,h)
 for(const b of soft)blocks.push(b)
 let top=Infinity
 for(const b of blocks)if(px+FOOT>b.l&&px-FOOT<b.r&&b.t>=py-V_PAS&&b.t<=py+V_PAS&&b.b>b.t+1)top=Math.min(top,b.t)
 // Plafond seulement : un dessous de bloc entre la tête et les pieds (pas la pente devant soi).
 if(top!==Infinity&&top!==py&&!blocks.some(b=>px+HALF>b.l&&px-HALF<b.r&&b.b>top-BODY&&b.b<=top-V_PAS)){py=top;groundLevel=py}
 return hit
}
function valleeVide(){return vVides.find(v=>px>v.l-HALF&&px<v.r+HALF&&py>v.limite)}
function valleeTick(dt,baseTick){
 valleeCull(px)
 baseTick(dt)
 valleeCamera()
 vTemps+=dt
 valleeRelais()
 invuln=Math.max(0,invuln-dt)
 if(vEclabousse&&(vEclabousse.t+=dt)>.5)vEclabousse=null
 // Dernier appui sûr : un sol tenu, loin du bord.
 if(ground&&mode!=='dash'){
  const sous=blocks.filter(b=>Math.abs(b.t-py)<1&&b.b>py+10&&px>b.l-2&&px<b.r+2)
  const l=Math.min(...sous.map(b=>b.l)),r=Math.max(...sous.map(b=>b.r))
  let ok=sous.length>0
  for(const x of [px-22,px+22])if(!blocks.some(b=>x>=b.l&&x<b.r&&Math.abs(b.t-py)<=V_PAS))ok=false
  if(ok&&isFinite(l)&&isFinite(r))vSur={x:px,y:py,dir}
 }
 // Chute dans l'eau ou le gouffre : reprise immédiate sur le dernier appui sûr.
 // Filet de sécurité : jamais de chute sans fin.
 const v=valleeVide()||(py>VDATA.lieu.filet?{type:'gouffre',gauche:[px,py],droite:[px,py]}:null)
 if(v){
  if(v.type==='eau')vEclabousse={x:clamp(px,v.l+4,v.r-4),t:0}
  const s=vSur||{x:dir>0?v.gauche[0]:v.droite[0],y:dir>0?v.gauche[1]:v.droite[1],dir}
  valleePlace(s.x,s.y,s.dir)
  invuln=.45
  fx('land',.5)
 }
 if(!vSortie&&px>VDATA.lieu.sortie)vSortie=1e-6
 if(vSortie){
  vSortie+=dt
  if(vSortie>=.32&&vSortie-dt<.32)valleeReset(),vSortie=.32
  if(vSortie>=.64)vSortie=0
 }

}
// Les relais gardent la trace de la traversée, même après une chute.
// Les trois notes des piles reviennent une octave plus bas dans les machines.
const V_RELAIS=[[259,146.83],[905,293.66],[1070,440],[1217,493.88],[1782,146.83],
                [1975,220],[2712,246.94],[3656,293.66]]
const vEveils=new Map()
function valleeCloche(note){
 if(!mix||muted||document.hidden||ctx.state!=='running'||vGel)return
 const t=ctx.currentTime
 for(const [rapport,niveau,duree] of [[1,.043,2.4],[2.01,.018,1.67],[3.86,.008,.78],[6.36,.004,.39]]){
  const voix=ctx.createOscillator(),gain=ctx.createGain()
  voix.frequency.value=note*rapport
  gain.gain.setValueAtTime(0,t)
  gain.gain.linearRampToValueAtTime(niveau,t+.018)
  gain.gain.exponentialRampToValueAtTime(.00005,t+duree)
  voix.connect(gain).connect(mix.out)
  voix.start(t);voix.stop(t+duree)
 }
}
function valleeRelais(){
 for(const [x,note] of V_RELAIS){
  if(vEveils.has(x)||Math.abs(px-x)>55)continue
  vEveils.set(x,vTemps)
  valleeCloche(note)
 }
}
function valleeCharge(x,retard=0){
 return clamp((vTemps-(vEveils.get(x)??Infinity)-retard)*3.3,0,1)
}
// Les dégradés sont calculés une seule fois. Leurs centres suivent le plan
// qu'ils éclairent, sur des coordonnées entières du canvas de jeu.
const vHalos=new Map()
const vPaliers=new Map()
function valleePalier(x,y,rx,ry,c,force){
 // Trois ellipses pleines, au pixel : la lumière garde le grain du dessin.
 const cle=c+rx+','+ry
 if(!vPaliers.has(cle)){
  const a=document.createElement('canvas');a.width=2*rx+1;a.height=2*ry+1
  const m=a.getContext('2d');m.fillStyle=c
  for(const [k,alpha] of [[1,.2],[.66,.28],[.36,.42]]){
   m.globalAlpha=alpha
   const h=Math.round(ry*k)
   for(let j=-h;j<=h;j++){
    const w=Math.round(rx*k*Math.sqrt(Math.max(0,1-(j/(h+.5))**2)))
    m.fillRect(rx-w,ry+j,2*w+1,1)
   }
  }
  vPaliers.set(cle,a)
 }
 g.globalAlpha=clamp(Math.ceil(force*5)/5,0,1)
 g.drawImage(vPaliers.get(cle),Math.round(x)-rx,Math.round(y)-ry)
 g.globalAlpha=1
}
function valleeHalo(x,y,rx,ry,c,force){
 if(force<=0||x+rx<0||x-rx>wide||y+ry<0||y-ry>VIEW)return
 if(vue==='D')return valleePalier(x,y,Math.round(rx*.62),Math.round(ry*.62),c,force)
 const cle=c+','+rx+','+ry
 if(!vHalos.has(cle)){
  const a=document.createElement('canvas')
  a.width=2*rx;a.height=2*ry
  const m=a.getContext('2d')
  m.scale(rx,ry)
  const d=m.createRadialGradient(1,1,0,1,1,1)
  for(const [r,alpha] of [[0,'ff'],[.25,'ad'],[.55,'44'],[.83,'0a'],[1,'00']])d.addColorStop(r,c+alpha)
  m.fillStyle=d;m.fillRect(0,0,2,2)
  vHalos.set(cle,a)
 }
 g.globalAlpha=clamp(force,0,1)
 g.drawImage(vHalos.get(cle),Math.round(x)-rx,Math.round(y)-ry)
 g.globalAlpha=1
}
function valleeLumiere(){
 // En vue D, l'air et le couchant sont déjà peints dans les plans.
 if(vue==='D')return
 const [x,y]=planeOrigin(plane('vestiges'))
 const froid=clamp(1-Math.abs(cam-2600)/750,0,1)
 g.globalAlpha=.12+.36*froid
 valleeRect(0,0,wide,VIEW,'#24466b')
 g.globalAlpha=1
 valleeHalo(x+256,y-212,380,302,'#ffdea8',.39)
 valleeHalo(x+944,y-228,324,280,'#ffd3ab',.23)
 valleeHalo(x+1636,y-162,379,260,'#90ccdd',.34)
 valleeHalo(x+2182,y-232,354,256,'#ffdcac',.38)
}
function valleeFoyers(){
 const [x,y]=planeOrigin(plane('vestiges'))
 const arche=valleeCharge(259)
 if(vue==='D'){
  valleeClef(x+258,y-171,15,arche)
  const tempe=valleeCharge(1975,.32)
  valleeClef(x+712,y-164,15,tempe)
  return
 }
 valleeHalo(x+259,y-274,47,62,'#ffc079',.55*arche)
 g.globalAlpha=arche
 valleeRect(x+257,y-289,5,21,'#fff5ce')
 g.globalAlpha=1
 const tempe=valleeCharge(1975,.32)
 valleeHalo(x+865,y-190,70,70,'#f8af67',tempe*.52)
 valleeHalo(x+865,y-190,22,22,'#fff1c9',tempe*.95)
}
function valleeClef(x,y,h,k){
 if(!k)return
 valleeHalo(x,y,42,54,'#ffc46b',k*.8)
 const n=Math.round(h*k)
 for(let j=-n;j<=n;j++){
  const w=Math.round(4*(1-Math.abs(j)/h))
  valleeRect(x-w,y+j,2*w+1,1,'#ffc46b')
  if(w>1)valleeRect(x-w+2,y+j,2*w-3,1,'#fff0b8')
 }
}
function valleeMachines(ox,oy){
 for(const [u,v,r] of [[1782,-244,3],[1975,-254,8],[2712,-251,3]]){
  const k=valleeCharge(u)
  if(!k)continue
  const x=ox+u,y=oy+v
  valleeHalo(x,y,r*9,r*9,'#ff8336',k*(.74+.08*Math.sin(vTemps*3)))
  g.globalAlpha=k
  for(let i=-r+1;i<r;i++){
   const w=Math.round(Math.sqrt(r*r-i*i))
   valleeRect(x-w,y+i,2*w+1,1,'#ffedaa')
  }
  g.globalAlpha=1
 }
 if(ox+2760>0&&ox+2664<wide){
  for(let i=0;i<4;i++){
   const k=valleeCharge(2712,.065*i),x=ox+2674+i*20
   g.globalAlpha=.82*(1-k)
   valleeRect(x,oy-302,16,38,'#1b2b42')
   g.globalAlpha=1
   valleeHalo(x+8,oy-279,30,48,'#ffb146',k*.27)
  }
  valleeHalo(ox+2712,oy-278,105,82,'#ffb050',valleeCharge(2712,.12)*.18)
 }
 const seuil=valleeCharge(3656)
 if(vue==='D'){valleeHalo(ox+3656,oy-398,79,125,'#fff0b8',seuil*.6);return}
 valleeHalo(ox+3656,oy-390,180,180,'#ffbd68',.28+seuil*.38)
 valleeHalo(ox+3656,oy-398,79,125,'#fff7dd',.2+seuil*.75)
}
function valleeFeux(ox,oy){
 for(const [i,[x,h]] of [[905,-141],[1070,-163],[1217,-145]].entries()){
  const k=valleeCharge(x)
  if(!k)continue
  valleeHalo(ox+x,oy+h,32,28,'#ff913b',k*.61)
  for(let j=0;j<10;j++){
   const a=Math.sin(vTemps*2.7+j*7.7)
   g.globalAlpha=k*(1-j/10)*.39
   valleeRect(ox+x-8+4*a,oy+VDATA.lieu.eau+11+j*3,15+8*a,1,'#ffdf97')
  }
  g.globalAlpha=k
  for(let j=0;j<=i;j++)valleeRect(ox+x+4*j-2*i-1,oy+h,2,5,'#fff7cc')
  g.globalAlpha=1
 }
}
// ---- Rendu -----------------------------------------------------------------
function plane(name){return (vue==='D'?VDATA.petit.plans:VDATA.plans)[name]}
function planeOrigin(p){
 // Les plans au grain 2 se posent sur la grille de 2 px : leurs pixels ne se coupent jamais.
 const gr=p.grain||1
 return [gr*Math.round((wide/2-cam*p.fx)/gr),gr*Math.round((Math.round(VIEW*V_ANCRE)-base*p.fy)/gr)]
}
function drawPlane(name){
 const p=plane(name),im=vImages[vue==='D'?'d:'+name:name]
 if(!p||!im)return
 const gr=p.grain||1
 const [cx,cy]=planeOrigin(p)
 const x=cx+p.u,y=cy+p.v
 if(p.haut){g.fillStyle=p.haut;g.fillRect(0,0,W.width,Math.max(0,y))}
 // Morceau visible, en pixels de l'image (un pixel = gr pixels de l'héroïne).
 const sx=Math.max(0,Math.floor(-x/gr)),sy=Math.max(0,Math.floor(-y/gr))
 const w=Math.min(im.width-sx,Math.ceil((wide-x)/gr)-sx),h=Math.min(im.height-sy,Math.ceil((VIEW-y)/gr)-sy)
 if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,x+sx*gr,y+sy*gr,w*gr,h*gr)
 if(p.bas&&y+p.h<VIEW){g.fillStyle=p.bas;g.fillRect(0,y+p.h,W.width,W.height)}
}
// Le vent soulève les fanions et pousse la neige à trois profondeurs.
// Tout dépend du temps simulé pour que le gel et le pas à pas soient exacts.
function valleeRect(x,y,w,h,c){g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h))}
function valleeNeige(){
 const col=clamp((cam-1720)/1050,0,1)
 const largeur=wide+60,hauteur=VIEW+50
 const rafale=Math.sin(vTemps*.85)*14+Math.sin(vTemps*1.72)*3
 const petit=vue==='D',n=Math.ceil(wide*VIEW/(petit?2100:920))
 for(let i=1;i<=n;i++){
  const h1=(Math.imul(i,2654435761)>>>0)/4294967296
  const h2=(Math.imul(i*i,1597334677)>>>0)/4294967296
  const prof=i%5,vit=12+prof*6+h2*12,par=.37+prof*.21
  const vent=vTemps*vit*.58+rafale*par+Math.sin(vTemps*1.1+i)*6
  const x=((h1*largeur-cam*par+vent)%largeur+largeur)%largeur-30
  const y=(h2*hauteur+vTemps*vit-base*par)%hauteur-25
  const taille=prof>=3?2:1
  g.globalAlpha=petit?1:(.46+.13*prof)*clamp(.65+col*.6+.34*Math.sin(i*42+vTemps*.9),0,1)
  valleeRect(Math.round(x),Math.round(y),taille,taille,petit&&prof<3?'#d8e4eb':'#ffffff')
 }
 g.globalAlpha=1
}
// Deux bancs de brume à bords effilés et des corneilles à contre-jour.
function valleeAir(){
 const [x,y]=planeOrigin(plane('vestiges'))
 for(let i=0;i<14&&vue!=='D';i++){
  const u=Math.round(((x+i*379+vTemps*(6+i%4))%1750+1750)%1750)-460
  const v=y-110-i*31%73
  valleeHalo(u+180,v,310,25+i%3*12,'#f6fbff',.18)
 }
 g.globalAlpha=1
 const t=vTemps%48
 for(let i=0;i<6;i++){
  const u=Math.round(x-320+t*68-i*17),v=Math.round(y-(vue==='D'?176:245)+i%3*8+9*Math.sin(i+t*.8))
  if(u<0||u>wide)continue
  const battement=Math.round(2*Math.sin(t*7+i))
  valleeRect(u-1,v,4,1,'#3f546c')
  valleeRect(u-3,v+battement,2,1,'#3f546c')
  valleeRect(u+2,v+battement,2,1,'#3f546c')
  valleeRect(u-2,v+Math.round(battement/2),1,1,'#3f546c')
  valleeRect(u+2,v+Math.round(battement/2),1,1,'#3f546c')
 }
}
// Les corneilles perchées partent au bruit du premier relais de la rive.
// Chaque aile a trois poses, sans rééchantillonnage du dessin.
function valleeEnvol(ox,oy){
 const depart=vEveils.get(259)
 for(const [i,[u,v]] of [[271,-142],[291,-142],[488,-166]].entries()){
  const t=depart===undefined?0:Math.max(0,vTemps-depart-.07-i*.19)
  if(t>4)continue
  const x=ox+u+Math.round(t*153),y=oy+v-6-Math.round(t*74+34*(1-Math.exp(-4*t))+4*Math.sin(13*t))
  if(x<-22||x>wide+22)continue
  const c='#142238'
  valleeRect(x-4,y-1,8,4,c)
  valleeRect(x-2,y+2,5,2,c)
  valleeRect(x+2,y-3,4,4,c)
  valleeRect(x+6,y-2,3,1,c)
  valleeRect(x+4,y-2,1,1,'#ffb464')
  valleeRect(x-8,y+1,5,2,c)
  if(!t){
   valleeRect(x-1,y+4,1,3,c)
   valleeRect(x+2,y+4,1,3,c)
   valleeRect(x-4,y,5,1,'#52657c')
  }else{
   const a=Math.round(Math.sin(17*t+i))
   for(let j=0;j<10;j++){
    valleeRect(x-j,y-2+j*a,3,4-j*.26,c)
    valleeRect(x+j-1,y-2+j*a,2,3-j*.17,c)
   }
  }
 }
}
function valleeSignaux(ox,oy){
 for(const [u,v,grand] of plane('jeu').balises){
  const x=u+ox,y=v+oy
  if(x<-60||x>wide)continue
  const t=vTemps*6+u
  for(let i=0;i<(grand?37:21);i++){
   const k=i/(grand?37:21)
   const battement=Math.sin(i*.27-t)*2.3+Math.sin(i*.14-t*.52)*3
   const haut=y+9+Math.round(k*(battement+4))
   valleeRect(x+i,haut,1,Math.ceil((grand?7:5)*(1-k*.84)),battement<0?'#ab3937':'#d35741')
  }
  valleeHalo(x,y,23,23,'#ff833a',.38+.14*Math.sin(t*.35))
  valleeRect(x-2,y-2,5,5,'#ce402e')
  valleeRect(x-1,y-1,3,2,'#ffcf89')
 }
}
// La même passe de décor fournit le reflet. La compression augmente vers
// l'horizon. Les lignes ont leur propre parallaxe et ondulent indépendamment.
let vLagon=null
function valleeLagon(ox,oy){
 const eau=valleeEaux()[0]
 if(!eau||ox+eau.r+80<0||ox+eau.l-80>wide)return
 const l=Math.max(0,ox+eau.l-51),r=Math.min(wide,ox+eau.r+80)
 const y=oy+VDATA.lieu.eau-58
 if(y>=VIEW||y<=0)return
 if(!vLagon)vLagon=document.createElement('canvas')
 if(vLagon.width!==wide||vLagon.height!==VIEW){vLagon.width=wide;vLagon.height=VIEW}
 const m=vLagon.getContext('2d')
 m.imageSmoothingEnabled=false
 m.drawImage(W,0,0,wide,VIEW)
 g.save()
 g.beginPath();g.rect(l,y,r-l,VIEW-y);g.clip()
 if(vue==='D'){valleeEau(l,y,r,ox);g.restore();return}
 valleeRect(l,y,r-l,VIEW,'#587a9b')
 for(let j=0;j<VIEW-y;j++){
  const v=Math.max(0,y-1-Math.floor(j*1.54))
  const a=Math.sin(j*3.1+vTemps*1.8)+Math.sin(j*8.46+vTemps*2.7)
  const dx=Math.round(a*(1+j*.052))
  g.globalAlpha=Math.max(.2,.82-j*.005)
  g.drawImage(vLagon,0,v,wide,1,dx,y+j,wide,1)
  if(dx)g.drawImage(vLagon,dx>0?0:wide-1,v,1,1,dx>0?0:wide+dx,y+j,Math.abs(dx),1)
  if(j%2===0){
   const start=((Math.imul(j+7,15731)%271)-Math.round(cam*(.56+.44*Math.min(1,j/58))))%271
   g.globalAlpha=.22+.13*a*.5
   for(let x=start;x<wide;x+=271)valleeRect(x+dx,y+j,Math.round(28+13*a),1,'#e1f3fc')
  }
 }
 g.globalAlpha=1
 valleeRect(l,y,r-l,1,'#edf7ff')
 for(let j=0;j<68;j++){
  const x=ox+1019+j*53%65-33
  const k=Math.sin(j*47+vTemps*2)
  g.globalAlpha=.48+.31*k
  valleeRect(x,y+j*2,Math.round(4+3*k),1,'#f1fcff')
 }
 g.restore()
}
// Vue D : reflet en bandes de deux lignes, un seul voile par profondeur, rides pleines.
function valleeEau(l,y,r,ox){
 for(let j=0;j<VIEW-y;j+=2){
  const v=Math.max(0,y-2-Math.floor(j*1.5)),q=j>>1
  const dx=Math.round((Math.sin(q*2.3+vTemps*1.6)+Math.sin(q*5.1+vTemps*2.3))*(.6+j*.02))
  g.drawImage(vLagon,0,v,wide,1,dx,y+j,wide,2)
  if(dx)g.drawImage(vLagon,dx>0?0:wide-1,v,1,1,dx>0?0:wide+dx,y+j,Math.abs(dx),2)
 }
 for(const [a,b,k] of [[0,22,.3],[22,56,.46],[56,VIEW,.62]]){
  g.globalAlpha=k;valleeRect(l,y+a,r-l,Math.max(0,Math.min(b,VIEW-y)-a),'#3f5069')
 }
 g.globalAlpha=1
 for(let j=5;j<VIEW-y;j+=7){
  const pas=173,s=((Math.imul(j+7,15731)%pas)-Math.round(cam*(.56+.44*Math.min(1,j/58))))%pas
  const w=Math.round(8+j*.16+5*Math.sin(j+vTemps*1.7))
  for(let x=s;x<wide;x+=pas){
   valleeRect(x,y+j,w,1,'#a8bccd')
   if(j%2)valleeRect(x+w+5,y+j+1,w>>1,1,'#7088a2')
  }
 }
 valleeRect(l,y,r-l,1,'#eaf2f5')
}
// Reflet de l'héroïne dans le lagon : silhouette d'un ton, lignes sautées.
const vMirror=document.createElement('canvas');vMirror.width=160;vMirror.height=112
const vMirrorCtx=vMirror.getContext('2d')
function valleeEaux(){return vVides.filter(v=>v.type==='eau')}
function valleeReflection(ox,oy){
 const water=valleeEaux().filter(e=>px+40>e.l&&px-40<e.r)
 if(!water.length||py>VDATA.lieu.eau)return
 const m=vMirrorCtx
 m.globalCompositeOperation='source-over';m.clearRect(0,0,160,112)
 m.drawImage(tintedCell(pose,!!furyLeft),0,0)
 m.globalCompositeOperation='source-in';m.fillStyle=plane('jeu')?.miroir||'#4f58ad';m.fillRect(0,0,160,112)
 const side=dir,surface=VDATA.lieu.eau,feet=2*surface-py
 g.save()
 g.beginPath()
 for(const e of water)g.rect(ox+e.l,oy+surface+2,e.r-e.l,VIEW)
 g.clip()
 for(let j=0;j<112;j++){
  const row=94-j
  const y=oy+feet+row-1
  if((row+Math.floor(vTemps*3))%3===0)continue
  const wob=(row>6&&Math.sin(vTemps*2.1+row*.7)>.82)?1:0
  const x=ox+px+wob*(row%2?1:-1)
  g.save();g.translate(Math.round(x),Math.round(y));g.scale(side,1)
  g.drawImage(vMirror,0,j,160,1,-66,0,160,1)
  g.restore()
 }
 g.restore()
}
function valleeSplash(ox,oy){
 const e=vEclabousse
 if(!e)return
 const k=e.t/.5
 for(let i=0;i<6;i++){
  const a=(i-2.5)*.5,r=Math.round(4+k*18)
  valleeRect(ox+e.x+2*Math.round(Math.sin(a)*r/2),oy+VDATA.lieu.eau-2*Math.round(Math.cos(a)*r*(1-k)*.45),2,2,'#f1f4fe')
 }
 valleeRect(ox+e.x-2*Math.round(2+k*5),oy+VDATA.lieu.eau,2*Math.round(4+k*10),2,'#f1f4fe')
}
function valleeFlat(ox,oy){
 // Volumes simples, avant le décor : ciel, eau et blocs en aplats.
 g.fillStyle='#8875c2';g.fillRect(0,0,W.width,W.height)
 for(const v of vVides)if(v.type==='eau')valleeRect(v.l+ox,oy+VDATA.lieu.eau,v.r-v.l,VIEW,'#7a8ee5')
 for(const b of blocks)if(b.r+ox>0&&b.l+ox<wide)valleeRect(b.l+ox,b.t+oy,b.r-b.l,b.b-b.t,b.m==='pierre'?'#34445c':'#213478')
}
function valleeRender(){
 if(vue==='E')return brutRender()
 renderHud()
 const ox=Math.round(wide/2-cam),oy=Math.round(Math.round(VIEW*V_ANCRE)-base)
 if(VQ.has('volumes')||!vallee.pret())valleeFlat(ox,oy)
 else{
  for(const n of ['ciel','loin','chaine'])drawPlane(n)
  valleeLumiere()
  drawPlane('vestiges')
  valleeFoyers()
  valleeAir()
  drawPlane('coteau')
  valleeLagon(ox,oy)
  valleeReflection(ox,oy)
  drawPlane('jeu')
  valleeEnvol(ox,oy)
  valleeMachines(ox,oy)
  valleeSignaux(ox,oy)
 }
 const active=blocks.filter(b=>b.r+ox>-40&&b.l+ox<wide+40&&b.t+oy<VIEW+40&&b.b+oy>-40)
 const sols=vSols.filter(b=>b.r+ox>-40&&b.l+ox<wide+40)
 // Sur la pente, placer l’ombre sous le pied en appui et l'arrêter au bord.
 if(ground&&px>=1660&&px<2080)sols.unshift({l:px-10,r:px+10,t:py})
 // L'eau masque le corps qui s'enfonce : elle compte comme un mur pour le dessin.
 const eaux=valleeEaux().map(v=>({l:v.l,r:v.r,t:VDATA.lieu.eau,b:VDATA.lieu.eau+400}))
 drawHeroine(ox,oy,[...active,...eaux],sols,plane('jeu')?.ombre||'#4f58ad')
 valleeSplash(ox,oy)
 // Les éperons proches restent sous la ligne des pieds.
 if(!VQ.has('volumes')&&vallee.pret()){
  drawPlane('avant')
  // Au premier plan, l'ombre du contact doit rester sur le couronnement.
  for(const b of active)if(b.m==='pierre'&&px>=b.l&&px<b.r&&py<=b.t){
   const largeur=clamp(17-(b.t-py)*.12,3,17)
   const l=Math.max(b.l,Math.round(px-largeur)),r=Math.min(b.r,Math.round(px+largeur))
   g.globalAlpha=clamp(.52-(b.t-py)*.004,0,.52)
   valleeRect(ox+l,oy+b.t,r-l,2,'#304363')
   g.globalAlpha=1
  }
  valleeFeux(ox,oy)
  drawPlane('lisiere')
  valleeNeige()
 }
 if(vSortie){
  g.globalAlpha=clamp(1-Math.abs(vSortie-.32)/.32,0,1)
  g.fillStyle=plane('ciel')?.haut||'#8875c2';g.fillRect(0,0,W.width,W.height);g.globalAlpha=1
 }
 renderHints()
}
// ---- Commandes de comparaison ------------------------------------------------
function valleeKeys(e){
 if(document.body.classList.contains("titreOuvert"))return
 if(gallery.open||e.ctrlKey||e.altKey||e.metaKey)return
 const k=e.code,map={Digit1:'A',Digit2:'B',Digit3:'C',Digit4:'D',Digit5:'E',Numpad4:'D',Numpad5:'E',Numpad1:'A',Numpad2:'B',Numpad3:'C'}
 if(map[k]){e.preventDefault();if(!e.repeat)valleeVue(map[k]);return}
 if(k==='KeyG'){if(!e.repeat){vGel=!vGel;clear();valleeLabel()};return}
 if(k==='KeyN'){if(vGel)vPas++;return}
 if(k==='KeyH'){if(!e.repeat)valleeCapture(!vCapture);return}
 if(k==='KeyE'){if(!e.repeat){vEntier=!vEntier;valleeResize();valleeLabel()};return}
 if(k==='KeyT'){if(!e.repeat){vRalenti=vRalenti<1?1:.25;valleeLabel()};return}
 // Simulation figée : les commandes de mouvement ne s'accumulent pas.
 if(vGel&&k!=='KeyR'&&k!=='KeyF'&&k!=='KeyP')e.stopImmediatePropagation()
}
function valleeCapture(on){
 vCapture=on
 document.body.classList.toggle('capture',on)
}
function valleePadExtras(gp){
 // Croix haut et bas : vue suivante ou précédente. Pavé tactile : figer.
 // Create : mode capture. Aucune commande de mouvement n'est utilisée.
 const b=i=>gp.buttons[i]?.pressed||false
 const now=[b(12),b(13),b(17),b(8)],[up,down,pad,share]=now
 const order=['A','B','C','D','E'],i=order.indexOf(vue)
 if(up&&!V_PAD[0])valleeVue(order[(i+1)%5])
 if(down&&!V_PAD[1])valleeVue(order[(i+4)%5])
 if(pad&&!V_PAD[2]){vGel=!vGel;valleeLabel()}
 if(share&&!V_PAD[3])valleeCapture(!vCapture)
 V_PAD.splice(0,4,...now)
}
function valleeInit(){
 if(!VALLEE)return
 document.body.classList.add('vallee')
 const css=document.createElement('style')
 css.textContent=`body.vallee{background:#0c0e17}
#vueLabel{position:fixed;left:50%;top:14px;transform:translateX(-50%);padding:5px 11px;border-radius:4px;background:#11142bdd;color:#f3eefc;font:600 13px/1.3 ui-monospace,monospace;letter-spacing:.02em;opacity:0;transition:opacity .25s;pointer-events:none;z-index:9}
#vueLabel.on{opacity:1;transition:none}
body.capture header,body.capture footer,body.capture #touch,body.capture #vueLabel{display:none!important}`
 document.head.append(css)
 W.setAttribute('aria-label','Vallée des Dormeurs · prototype de traversée')
 window.removeEventListener('resize',resize)
 window.addEventListener('resize',()=>{valleeResize();valleeLabel()})
 window.addEventListener('keydown',valleeKeys,true)
 const label=document.createElement('div');label.id='vueLabel';document.body.append(label)
 // Rappel discret dans la barre des commandes, retiré en mode capture.
 const hint=document.createElement('div');hint.className='hint';hint.id='vueHint'
 hint.innerHTML='<div class="pair"><kbd>1 à 5</kbd><b class="pad">↑↓</b></div>Cadrage'
 document.querySelector('footer')?.append(hint)
 if(VUES[(VQ.get('vue')||'').toUpperCase()])vue=VQ.get('vue').toUpperCase()
 valleeResize()
 valleeCapture(vCapture)
 // La simulation reste celle du moteur ; le lieu, la caméra, le rendu et le pas
 // sur la neige non plate sont propres à la vallée.
 greyReset=resetRoom
 resetRoom=valleeReset
 $('reset').onclick=()=>{valleeReset();$('reset').blur()}
 bossTick=scarabTick=faucheTick=bastionTick=()=>{}
 // Conserver les rampes et le freinage du moteur, y compris la glisse
 // sans stick. La portée supplémentaire reste propre à la Vallée.
 const departDash=startGroundDash,picAerien=airDashPeak
 startGroundDash=side=>{
  const avant=impulse
  departDash(side)
  if(impulse&&impulse!==avant)impulse.extra+=(V_PORTEE-1)*(143.8+impulse.extra)
 }
 airDashPeak=()=>V_PORTEE*picAerien()
 // Les flancs lisses des piles conservent leurs collisions. Comme sur
 // les anciens appuis, pas de prise murale automatique au-dessus de l'eau.
 const mur=wallBlock
 wallBlock=(side,hand=false)=>{
  const bloc=mur(side,hand)
  return bloc?.m==='pierre'?false:bloc
 }
 vBaseMoveX=moveX
 moveX=valleeMoveX
 // Plafond : seulement un dessous de rocher au-dessus des pieds (pas la neige qui monte à côté).
 overhead=(x=px,margin=0)=>blocks.some(b=>x+HALF+margin>b.l&&x-HALF-margin<b.r&&py>b.t&&py-BODY<b.b&&b.b<=py-V_PAS)
 const baseTick=tick
 tick=dt=>valleeTick(dt,baseTick)
 const baseFrame=impactFrame
 impactFrame=dt=>{
  if(vGel){if(vPas>0){vPas--;baseFrame(1/60)}return}
  baseFrame(dt*vRalenti)
 }
 const basePad=gamepad
 gamepad=()=>{
  let gp;try{gp=Array.from(navigator.getGamepads?.()||[]).find(p=>p&&p.connected)}catch{}
  if(gp)valleePadExtras(gp)
  if(!vGel)basePad()
 }
 render=valleeRender
 valleeReset()
 for(const [k,src] of Object.entries(VDATA.images)){
  const im=new Image();im.src=src
  im.decode().then(()=>{vImages[k]=im})
 }
 valleeLabel()
 // Accès pour les essais et les captures.
 window.vallee={placer:(x,y,face=1)=>{valleePlace(x,y,face,false);for(let i=0;i<240*3;i++)tick(1/240)},vue:v=>valleeVue(v),geler:on=>{vGel=on},etat:()=>({vue,px,py,cam,base,look,wide,VIEW,facteur:vFacteur,mode,pose,ground}),pret:()=>Object.keys(vImages).length===Object.keys(VDATA.images).length}
}
