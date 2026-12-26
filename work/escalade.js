// ---- Escalade · ?vallee&jeu&chapitre&escalade ----------------------------------------
// Une petite montagne d'essai : quatre parois, de plus en plus raides. Inerte sans « escalade ».
// Images : vallee/escalade.py. Elles sont peintes par rapport aux prises du mur : tant qu'une main ou un pied
// tient, l'image ne bouge pas, et rien ne peut glisser.
//
// Une paroi : { x, y } son pied en unités, `pente` son rang dans ESC_ALLURE, `n` son nombre de prises (pair).
const ESCALADE=CHAPITRE&&VQ.has('escalade')
// Durée d'une prise à l'autre, en secondes. Plus c'est raide, plus c'est lent. L'énergie viendra plus tard.
const ESC_ALLURE=[.32,.40,.48,.58]          // 50°, 63°, 74°, 90°
const ESC_ENTREE=.30,ESC_SORTIE=.74,ESC_DESCENTE=1.15,ESC_FIN=1.5,ESC_SOUFFLE=2.4
const ESC_CORPS=13                          // des pieds les plus bas à l'ancre, en pixels le long du mur
const esc={parois:[],p:null,clip:'cycle',q:0,t:0,sens:1,repos:0,haut:false,bas:false,refus:0,vu:-1}
const escD=()=>VDATA.escalade
function escParoi(x,y,pente,n){
 const [dx,dy]=escD().pas[pente],S=Math.hypot(dx,dy)
 // Deux pas sous la première prise, trois au-dessus de la dernière.
 return {x,y,pente,n,dx,dy,S,hx:x+2*dx*(n+5),hy:y-2*dy*(n+5)}
}
// Le bord de la paroi à une hauteur donnée, en unités.
const escBord=(p,y)=>p.x+(p.y-y)*p.dx/p.dy
function escAvance(q){
 const a=escD().avance,k=Math.floor(q),t=(q-k)*(a.length-1),i=Math.min(a.length-2,Math.floor(t))
 return k+a[i]+(a[i+1]-a[i])*(t-i)
}
// Le corps du moteur suit l'image : la caméra et une chute éventuelle partent du bon endroit.
function escCorps(){
 const p=esc.p,doux=v=>v*v*(3-2*v),pied=(2*p.S-ESC_CORPS)/p.S
 let h=pied+escAvance(esc.q),x,y
 if(esc.clip==='entree')h*=doux(esc.t)
 y=p.y-2*p.dy*h
 x=escBord(p,y)-HALF
 if(esc.clip==='sortie'){const k=doux(Math.min(1,esc.t/.9));x+=(p.hx+15-x)*k;y+=(p.hy-y)*k}
 px=x;py=y;vx=vy=0
}
function escSaisir(p,clip,q=0,t=0){
 Object.assign(esc,{p,clip,q,t,repos:0,vu:-1,sens:1})
 mode='air';age=0;ground=false;dir=1;wall=lastWall=spentWall=wallGrace=jumpRequest=entryLeft=landing=launchRise=runSpeed=0
 impulse=null;vault=null;spin=null;flipping=runningJump=false;queued='';releasedFace=null
 fx('touch',.7)
}
function escLacher(saut){
 const p=esc.p
 esc.p=null;esc.refus=.3
 px=escBord(p,py)-HALF-1;vx=vy=0;mode='air';age=0;pose=95
 if(saut)startJump(1,direction())
}
function escPoser(bas){
 const p=esc.p
 esc.p=null;esc.refus=bas?.35:0
 if(bas){px=p.x-HALF;py=p.y}else{px=p.hx+15;py=p.hy}
 mode='idle';ground=true;groundLevel=py;age=0;entryLeft=.16;pose=4;grace=COYOTE;vx=vy=0
 const input=Math.sign(direction())
 if(input){dir=input;mode='run';age=.16;pose=30;runSpeed=0}
 fx('land',.4)
}
// Au contact d'une paroi : pousser vers elle suffit, au sol comme en l'air.
function escChercher(input){
 for(const p of esc.parois){
  if(ground&&esc.bas&&Math.abs(py-p.hy)<1&&px-p.hx>-4&&px-p.hx<44){escSaisir(p,'sortie',p.n,1);esc.sens=-1;return true}
  if(input<=0||py>p.y+1||py<p.hy+40||mode==='attack')continue
  const d=escBord(p,py)-HALF-px
  if(d>(ground?1.6:5)||d<-26)continue
  if(ground&&Math.abs(py-p.y)<1){escSaisir(p,'entree');return true}
  if(ground||vy<-420)continue
  // En l'air, elle prend la prise la plus proche.
  escSaisir(p,'cycle',clamp(Math.round((p.y-py)/2/p.dy-(2*p.S-ESC_CORPS)/p.S),0,p.n));return true
 }
 return false
}
function escMonter(dt,input){
 const p=esc.p,d=ESC_ALLURE[p.pente],monte=input>0||esc.haut,descend=esc.bas&&!monte
 if(jumpRequest>0&&esc.clip==='cycle'){escCorps();escLacher(true);return}
 if(input<0&&esc.clip==='cycle'){escCorps();escLacher(false);return}
 jumpRequest=0
 if(esc.clip!=='cycle'){
  if(descend)esc.sens=-1;else if(monte)esc.sens=1
  esc.t+=esc.sens*dt/(esc.clip==='entree'?ESC_ENTREE:ESC_SORTIE)
  if(esc.clip==='entree'){
   if(esc.t<=0){escPoser(true);return}
   if(esc.t>=1)Object.assign(esc,{clip:'cycle',q:0,t:0})
  }else{
   // Si l'on court déjà, le redressement s'écourte.
   if(esc.t>=(input>0?.9:1)){escPoser(false);return}
   if(esc.t<=0)Object.assign(esc,{clip:'cycle',q:p.n,t:0})
  }
  escCorps();return
 }
 const avant=esc.q,k=Math.floor(esc.q+1e-9),r=esc.q-k
 if(monte||descend){
  esc.sens=monte?1:-1;esc.repos=0
  if(monte&&esc.q>=p.n){Object.assign(esc,{clip:'sortie',t:0});escCorps();return}
  if(descend&&esc.q<=0){Object.assign(esc,{clip:'entree',t:1});escCorps();return}
  esc.q+=esc.sens*dt/d*(descend?ESC_DESCENTE:1)
 }else if(r>1e-6){
  // Touche relâchée : elle finit son geste, ou repose le pied si elle n'avait pas encore poussé.
  const but=r<.26||esc.sens<0&&r<.6?k:k+1
  esc.q+=Math.sign(but-esc.q)*Math.min(Math.abs(but-esc.q),dt/d*ESC_FIN)
 }else{esc.q=k;esc.repos+=dt}
 esc.q=clamp(esc.q,0,p.n)
 const a=avant-Math.floor(avant),b=esc.q-Math.floor(esc.q)
 if(esc.sens>0&&Math.floor(avant)===Math.floor(esc.q)){
  if(a<.5&&b>=.5)fx('touch',.22)            // le pied
  if(a<.9&&b>=.9)fx('touch',.5)             // la main
 }
 escCorps()
}
// L'image à montrer et sa prise d'ancrage, en pixels du monde.
function escImage(){
 const {clips:c,demi,ancre}=escD(),p=esc.p
 let i,cyc=Math.floor(esc.q/2+1e-9)
 if(esc.clip==='cycle'){
  const k=Math.floor(esc.q+1e-9),r=esc.q-k
  i=r<1e-6&&esc.repos>0?c.attente[0]+k%2*c.attente[1]/2+Math.floor(esc.repos/ESC_SOUFFLE*c.attente[1]/2)%(c.attente[1]/2)
   :c.cycle[0]+k%2*demi+Math.min(demi-1,Math.floor(r*demi+1e-6))
 }else i=c[esc.clip][0]+Math.round(clamp(esc.t,0,1)*(c[esc.clip][1]-1))
 return {i,x:p.x/2+p.dx*(2+2*cyc)-ancre[0],y:p.y/2-p.dy*(2+2*cyc)-ancre[1]}
}
function escHeroine(){
 const {l,h}=escD(),e=escImage()
 brutCadre(B().plans.jeu)
 g.drawImage(vImages['x:escalade'],e.i*l,esc.p.pente*h,l,h,e.x,e.y,l,h)
}
// ---- La montagne d'essai ----
function escScene(){
 const boites=[],P=[]
 let x=0,y=0
 const blocs=(l,r,t,b)=>boites.push({l,r,t,b,m:'roc'})
 blocs(-700,-520,-500,600);blocs(-520,x,0,600)
 for(const [pente,n,palier] of [[0,8,230],[1,8,230],[2,8,230],[3,10,420]]){
  const p=escParoi(x,y,pente,n);P.push(p)
  for(let v=p.y-2;v>=p.hy;v-=2)blocs(Math.round(escBord(p,v+1)),p.hx+(v>p.hy?0:.01),v,v+2)
  if(p.hx>p.x)blocs(p.x,p.hx,p.y,600)
  blocs(p.hx,p.hx+palier,p.hy,600)
  x=p.hx+palier;y=p.hy
 }
 blocs(x,x+180,y-300,600)
 esc.parois=P
 return boites
}
function escMur(P){
 // Le mur en gris, sa tranche claire, et une entaille à chaque prise : les mains se posent quelque part.
 const roc='#737d8c',ombre='#656f7e',clair='#eef1f4',pli='#5a6371'
 brutCadre(B().plans.jeu)
 for(const b of blocks)if(b.b-b.t>2)brutRect(b.l/2,b.t/2,(b.r-b.l)/2,(b.b-b.t)/2,roc)
 for(const p of P){
  const H=(p.y-p.hy)/2
  for(let j=1;j<=H;j++){
   const x=Math.round(p.x/2+(j-.5)*p.dx/p.dy)
   brutRect(x,p.y/2-j,p.hx/2-x,1,roc);brutRect(x,p.y/2-j,1,1,clair)
   if(j%14<1)brutRect(x+5+j*7%9,p.y/2-j,14+j*5%23,1,ombre)
  }
  for(let k=1;k<p.n+5;k++){
   const X=Math.round(p.x/2+p.dx*k),Y=p.y/2-p.dy*k
   brutRect(X+1,Y+1,3,1,pli);brutRect(X+1,Y,2,1,ombre)
  }
 }
 for(const b of blocks)if(b.b-b.t>2&&!P.some(p=>p.x===b.l&&p.y===b.t&&p.hx===b.r))brutRect(b.l/2,b.t/2,(b.r-b.l)/2,1,clair)
}
function escaladeInit(){
 if(!ESCALADE)return
 document.title='S1LLAGE • Escalade, essai'
 const sols=escScene()
 for(const k of ['decors','elements','ennemis','vides','cadrages','combats','portes'])ch[k]=[]
 ch.lieux=[{id:'essai',nom:'Escalade',l:-800,r:4000,t:-2000,b:700}]
 ch.sols=sols;ch.depart=[-150,0]
 Object.assign(VDATA.lieu,{vides:[],eau:5000,filet:900})
 // Plus d'air autour d'une paroi : le moteur doit voir tout le mur.
 valleeCull=x=>{blocks.length=0;for(const b of vTous)if(b.r>x-520&&b.l<x+520&&b.b>py-420&&b.t<py+700)blocks.push(b)}
 const suite=tick
 tick=dt=>{
  esc.refus=Math.max(0,esc.refus-dt)
  const input=Math.sign(direction())
  if(!esc.p&&!esc.refus&&!vault&&mode!=='dash'&&mode!=='dodge')escChercher(input)
  if(!esc.p){suite(dt);if(esc.p||vault||!ground||input<=0)return;escChercher(input);return}
  vTemps+=dt;ch.t+=dt;t+=dt
  escMonter(dt,input)
  if(esc.p||ground){valleeCull(px);chCamera(dt)}
 }
 const cadre=chCamera
 // Sur la paroi, la caméra suit le corps en douceur et montre surtout ce qui vient.
 chCamera=dt=>{
  if(!esc.p||dt===undefined)return cadre(dt)
  const g0=ground;ground=false;wall=1;cadre(dt);wall=0;ground=g0
 }
 render=()=>{
  renderHud();g.globalAlpha=1;g.imageSmoothingEnabled=false
  chFond();escMur(esc.parois)
  if(esc.p)escHeroine();else brutHeroine()
  g.setTransform(1,0,0,1,0,0);renderHints()
 }
 const reprise=chReprendre
 resetRoom=()=>{esc.p=null;reprise()}
 $('reset').onclick=()=>{resetRoom();$('reset').blur()}
 // Sur la paroi, ↑ grimpe au lieu de sauter. Espace saute toujours.
 const HAUTS=['ArrowUp','KeyW','KeyZ'],BAS=['ArrowDown','KeyS']
 window.addEventListener('keydown',e=>{
  if(HAUTS.includes(e.code)){esc.haut=true;if(esc.p){e.preventDefault();e.stopImmediatePropagation()}}
  if(BAS.includes(e.code))esc.bas=true
 },true)
 window.addEventListener('keyup',e=>{if(HAUTS.includes(e.code))esc.haut=false;if(BAS.includes(e.code))esc.bas=false},true)
 window.addEventListener('blur',()=>{esc.haut=esc.bas=false})
 const manette=valleePadExtras;let actif=false
 valleePadExtras=gp=>{
  manette(gp)
  const v=gp.axes[1]||0,h=v<-.45||gp.buttons[12]?.pressed,b=v>.45||gp.buttons[13]?.pressed
  if(h||b||actif){esc.haut=!!h;esc.bas=!!b;actif=h||b}
 }
 vEveils.clear();chRecommencer()
 window.escalade=esc
}
