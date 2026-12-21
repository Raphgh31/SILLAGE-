
// ---- Vallée des Dormeurs · prototype ?vallee (V2) -----------------------------
// Trois tableaux d'après les images de Raph : l'Arche, le Lagon, le Pont. Trois
// cadrages comparables à tout moment. Tout ce fichier est inerte sans ?vallee.
// Pour le retirer : supprimer vallee.js, sa ligne dans assemble.py et le bloc
// « vallée » de build.py. Géométrie : work/vallee/lieu.py · décor : work/vallee/peindre.py.
const VQ=new URLSearchParams(location.search)
const VALLEE=VQ.has('vallee')
const VDATA=@vallee@
// Monde visible en pixels de l'héroïne. La grille interne garde 2 points par pixel.
const VUES={A:[640,360],B:[720,405],C:[960,540]}
// Ancrage : centre horizontal et rail de hauteur à 70 % de l'écran. Le suivi
// horizontal reprend les marges de la salle grise, ramenées à la vue B.
const V_ANCRE=.7,V_LOOK=66/720
// Montée et descente automatiques au sol : le dessus des neiges n'est pas plat.
const V_PAS=8
let vue='B',vEntier=VQ.has('entier'),vGel=false,vPas=0,vRalenti=1,vCapture=VQ.has('capture')
let vSortie=0,vEclabousse=null,vOiseaux=[],vTemps=0,vFacteur=1,vImages={},vTous=[],vSols=[],vVides=[]
let vSur=null
const V_PAD=[]
function valleeGeometry(){
 vTous=VDATA.lieu.blocs.map(b=>({l:b.l,r:b.r,t:b.t,b:b.b,m:b.m})).sort((a,b)=>a.l-b.l)
 // Sols fusionnés pour l'ombre portée : les colonnes voisines de même hauteur se rejoignent.
 vSols=[]
 for(const b of vTous){
  const s=vSols[vSols.length-1]
  if(s&&Math.abs(s.t-b.t)<=V_PAS&&b.l<=s.r)s.r=Math.max(s.r,b.r);else vSols.push({l:b.l,r:b.r,t:b.t})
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
 cam=px;look=0;base=valleeRail(px)
 if(garder){furyLeft=fury;recharge=rest}
 vSur={x,y,dir:face}
}
let greyReset=null
function valleeReset(){
 valleePlace(VDATA.lieu.depart[0],VDATA.lieu.depart[1],1,false);vSortie=0
 vOiseaux=(VDATA.plans.ciel?.oiseaux||[]).map(o=>({...o,t:0,vol:false,x:o.u,y:o.v}))
}
// Rail de la caméra : hauteur placée à 70 % de l'écran, fonction de x seulement.
function valleeRail(x){
 const R=VDATA.lieu.rail
 if(x<=R[0][0])return R[0][1]
 for(let i=1;i<R.length;i++){
  if(x<=R[i][0]){
   const [a,ya]=R[i-1],[b,yb]=R[i],t=(x-a)/(b-a)
   return ya+(yb-ya)*t*t*(3-2*t)
  }
 }
 return R[R.length-1][1]
}
// Cadrage : la vue logique fixe le monde visible, le canvas garde 2 points par
// pixel, l'écran agrandit au plus proche voisin, avec bandes si besoin.
function valleeResize(){
 const [vw,vh]=VUES[vue]
 W.width=vw*2;W.height=vh*2
 scale=2;wide=vw;VIEW=vh;g.imageSmoothingEnabled=false
 const ratio=devicePixelRatio||1,dw=innerWidth*ratio,dh=innerHeight*ratio
 let k=Math.min(dw/vw,dh/vh)
 const n=Math.floor(k+1e-6)
 if(n>=1&&(vEntier||n/k>=.92))k=n
 vFacteur=k
 const cw=vw*k,ch=vh*k
 Object.assign(W.style,{position:'fixed',width:cw/ratio+'px',height:ch/ratio+'px',
  left:Math.round((dw-cw)/2)/ratio+'px',top:Math.round((dh-ch)/2)/ratio+'px'})
}
function valleeVue(v){
 if(!VUES[v])return
 const r=VUES[v][0]/wide
 vue=v
 // Même place relative de l'héroïne en largeur ; la hauteur suit le rail, identique.
 cam=px+(cam-px)*r;look*=r
 valleeResize()
 cam=clamp(cam,VDATA.lieu.camera[0]+wide/2,VDATA.lieu.camera[1]-wide/2)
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
// Caméra posée. En largeur : une fenêtre au centre où l'héroïne bouge sans entraîner le cadre ; le
// regard vers l'avant ne vient qu'après une course soutenue dans un sens, et vient et part lentement :
// ni saut, ni demi-tour, ni coup d'arme ne font balancer le cadre. En hauteur : des paliers par
// tableau (lieu.RAIL), rejoints en douceur ; un saut ne fait jamais bouger le cadre.
let vCourse=0,vSens=1
function valleeCamera(dt){
 const sens=Math.sign(direction())
 if(ground&&mode==='run'&&sens){
  vCourse=sens===vSens?vCourse+dt:0
  vSens=sens
 }else if(ground)vCourse=0
 const cible=vCourse>.45?vSens*wide*V_LOOK:look
 look+=(cible-look)*(1-Math.exp(-dt*1.3))
 const z=wide*.06,d=px+look-cam
 const but=d>z?px+look-z:d<-z?px+look+z:cam
 cam+=(but-cam)*(1-Math.exp(-dt*5))
 cam=clamp(cam,px-wide*.3,px+wide*.3)
 cam=clamp(cam,VDATA.lieu.camera[0]+wide/2,VDATA.lieu.camera[1]-wide/2)
 base+=(valleeRail(px)-base)*(1-Math.exp(-dt*1.6))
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
 const c=cam,l=look,h=base
 baseTick(dt)
 cam=c;look=l;base=h
 valleeCamera(dt)
 vTemps+=dt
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
 valleeBirds(dt)
}
// ---- Rendu -----------------------------------------------------------------
function plane(name){return VDATA.plans[name]}
function planeOrigin(p){
 // Les plans au grain 2 se posent sur la grille de 2 px : leurs pixels ne se coupent jamais.
 const gr=p.grain||1
 return [gr*Math.round((wide/2-cam*p.fx)/gr),gr*Math.round((Math.round(VIEW*V_ANCRE)-base*p.fy)/gr)]
}
// Défilement par rangées (le lac) : chaque rangée glisse à la vitesse de sa profondeur.
function planeRowFx(p,v){
 const L=p.ligne
 if(!L)return p.fx
 return L.fx0+(L.fx1-L.fx0)*Math.sqrt(clamp((v-L.haut)/L.prof,0,1))
}
function planeRowX(p,v){return Math.round(wide/2-cam*planeRowFx(p,v))}
function drawRows(p,im,cy){
 const y=cy+p.v,r0=Math.max(0,Math.floor(-y),Math.floor(p.ligne.haut-p.v)),r1=Math.min(im.height,Math.ceil(VIEW-y))
 for(let r=r0;r<r1;r++){
  const x=planeRowX(p,p.v+r)+p.u
  const sx=Math.max(0,Math.floor(-x)),w=Math.min(im.width-sx,Math.ceil(wide-x)-sx)
  if(w>0)g.drawImage(im,sx,r,w,1,(x+sx)*2,(y+r)*2,w*2,2)
 }
 if(p.bas&&y+p.h<VIEW){g.fillStyle=p.bas;g.fillRect(0,(y+p.h)*2,W.width,W.height)}
}
function drawPlane(name){
 const p=plane(name),im=vImages[name]
 if(!p||!im)return
 const gr=p.grain||1
 const [cx,cy]=planeOrigin(p)
 if(p.ligne)return drawRows(p,im,cy)
 const x=cx+p.u,y=cy+p.v
 if(p.haut){g.fillStyle=p.haut;g.fillRect(0,0,W.width,Math.max(0,y*2))}
 // Morceau visible, en pixels de l'image (un pixel = gr pixels de l'héroïne).
 const sx=Math.max(0,Math.floor(-x/gr)),sy=Math.max(0,Math.floor(-y/gr))
 const w=Math.min(im.width-sx,Math.ceil((wide-x)/gr)-sx),h=Math.min(im.height-sy,Math.ceil((VIEW-y)/gr)-sy)
 if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,(x+sx*gr)*2,(y+sy*gr)*2,w*gr*2,h*gr*2)
 if(p.bas&&y+p.h<VIEW){g.fillStyle=p.bas;g.fillRect(0,(y+p.h)*2,W.width,W.height)}
}
function valleeFondu(n){
 const m=plane(n)
 if(!m||!vImages[n])return
 const [a,b]=m.fondu,t=clamp((cam-a)/(b-a),0,1),k=t*t*(3-2*t)
 if(k>0){g.globalAlpha=k;drawPlane(n);g.globalAlpha=1}
}
function valleeBlizzard(){
 const m=plane('blizzard')
 if(!m)return 0
 const [a,b]=m.fondu,t=clamp((cam-a)/(b-a),0,1)
 return t*t*(3-2*t)
}
// Neige qui tombe au col, poussée par le vent : flocons d'un pixel, trois profondeurs (vitesse et
// parallaxe), sans état (position calculée du temps) ; rien ailleurs, comme dans les images.
function valleeNeige(){
 const k=valleeBlizzard()
 if(k<=0)return
 const n=Math.round(140*k)
 for(let i=0;i<n;i++){
  const h1=((i*2654435761)>>>0)/4294967296,h2=((i*1597334677+7)>>>0)/4294967296
  const prof=i%3,vit=[18,30,46][prof],par=[.6,.9,1.15][prof]
  const W2=wide+40,H2=VIEW+40
  const x=((h1*W2-cam*par+vTemps*vit*1.4+Math.sin(vTemps*.9+i)*6)%W2+W2)%W2-20
  const y=((h2*H2+vTemps*vit)%H2+H2)%H2-20
  valleeRect(Math.round(x),Math.round(y),prof==2?2:1,prof==2?2:1,prof==0?'#c9d3df':'#f7f9fc')
 }
}
function valleeRect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x*2,y*2,w*2,h*2)}
// Reflets brisés sous le soleil levant : des tirets qui se séparent puis se recollent.
// Les tirets ne se posent que sur l'eau libre du lac (ni sur la glace, ni sur la main).
let vEauLibre=null
function valleeEauLibre(){
 const im=vImages.lac
 if(vEauLibre||!im)return vEauLibre
 const cv=document.createElement('canvas');cv.width=im.width;cv.height=im.height
 const cx=cv.getContext('2d');cx.drawImage(im,0,0)
 const d=cx.getImageData(0,0,im.width,im.height).data
 vEauLibre={w:im.width,h:im.height,m:new Uint8Array(im.width*im.height)}
 for(let i=0;i<vEauLibre.m.length;i++){
  const r=d[i*4],gg=d[i*4+1],b=d[i*4+2]
  vEauLibre.m[i]=b>200&&r<160&&gg<190?1:0
 }
 return vEauLibre
}
function valleeGlints(){
 const lo=plane('loin'),lac=plane('lac')
 if(!lo?.soleil||!lac?.reflets)return
 const libre=valleeEauLibre()
 const [cx]=planeOrigin(lo),[,ly]=planeOrigin(lac)
 const x0=cx+lo.soleil[0]
 for(const [u0,u1,dy,w,off,ph] of lac.reflets){
  // Seulement là où le lac est en eau libre (pas sur la glace) : bornes en u du plan du lac.
  const y=ly+lac.eau+dy,x=x0+off,lx=planeRowX(lac,lac.eau+dy),xa=lx+u0,xb=lx+u1
  if(y<0||y>=VIEW||x<xa||x>xb)continue
  if(libre){
   const iu=Math.floor(x-lx-lac.u),iv=Math.floor(y-ly-lac.v)
   if(iu<0||iv<0||iu>=libre.w||iv>=libre.h||!libre.m[iv*libre.w+iu])continue
  }
  const u=(vTemps*.8+ph)%1
  const gap=u<.18?2*Math.round(.5+Math.sin(u/.18*Math.PI)):0
  const half=2*Math.floor(w/4)
  const c=dy<10?'#fff0b4':'#fee399'
  if(gap){valleeRect(x-half-gap,y,half,2,c);valleeRect(x+gap,y,w-half,2,c)}
  else valleeRect(x-half,y,w,2,c)
 }
}
// Poudreuse arrachée aux crêtes par les rafales : rare, deux ou trois crêtes.
function valleePowder(name){
 const p=plane(name)
 if(!p)return
 const [cx,cy]=planeOrigin(p)
 for(const [u,v,seed] of p.cretes||[]){
  const period=6.5+seed%3,start=(seed*1.37)%period
  const t=(vTemps-start)%period
  if(t<0||t>1.6)continue
  for(let i=0;i<9;i++){
   const k=t-i*.07
   if(k<0||k>1.1)continue
   const x=cx+u+2*Math.round((k*(34+i*5)+i%3)/2),y=cy+v-2*Math.round((4*Math.sin(k*2.2)-k*k*9)/2)-2*(i%2)
   valleeRect(x,y,2,2,k<.75?'#fefefe':'#cdcef9')
  }
 }
}
// Oiseaux crème des images : ils partent vers l'est quand on approche, et reviennent
// à leur place au redémarrage. Le dernier, l'oisillon, bat plus vite.
function valleeBirds(dt){
 for(const o of vOiseaux){
  if(!o.vol&&px>o.depart)o.vol=true
  if(!o.vol)continue
  o.t+=dt
  const k=o.t-(o.retard||0)
  if(k<0)continue
  o.x+=(o.vite||70)*dt
  o.y+=(k<1.4?-26:-4+Math.sin(k*1.3+o.u)*5)*dt
 }
}
function valleeDrawBirds(){
 for(const o of vOiseaux){
  const p=plane(o.plan)
  if(!p)continue
  const [cx,cy]=planeOrigin(p)
  const x=cx+2*Math.round(o.x/2),y=cy+2*Math.round(o.y/2)
  if(x<-8||x>wide+8||y<-8||y>VIEW+8)continue
  const C='#fee399',D='#e9b660'
  const up=!o.vol||Math.floor(vTemps*(o.oisillon?13:8)+o.u)%2
  if(!o.vol){
   // posé : corps, tête, bec
   valleeRect(x-2,y-2,6,2,C);valleeRect(x+2,y-4,2,2,C);valleeRect(x+4,y-4,2,2,D);valleeRect(x-4,y-4,2,2,C)
   continue
  }
  valleeRect(x,y,4,2,C);valleeRect(x+4,y-2,2,2,D)
  if(up){valleeRect(x-4,y-4,4,2,C);valleeRect(x-2,y-2,2,2,C)}
  else{valleeRect(x-4,y+2,4,2,C);valleeRect(x-2,y,2,2,C)}
 }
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
 for(const e of water)g.rect((ox+e.l)*2,(oy+surface+2)*2,(e.r-e.l)*2,VIEW*2)
 g.clip()
 for(let j=0;j<112;j++){
  const row=94-j
  const y=oy+feet+row-1
  if((row+Math.floor(vTemps*3))%3===0)continue
  const wob=(row>6&&Math.sin(vTemps*2.1+row*.7)>.82)?1:0
  const x=ox+px+wob*(row%2?1:-1)
  g.save();g.translate(Math.round(x*2),Math.round(y*2));g.scale(side,1)
  g.drawImage(vMirror,0,j,160,1,-66*2,0,320,2)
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
 for(const b of blocks)if(b.r+ox>0&&b.l+ox<wide)valleeRect(b.l+ox,b.t+oy,b.r-b.l,b.b-b.t,b.m==='fut'?'#574f94':b.m==='main'?'#b08db3':b.m==='glace'?'#f1f4fe':'#213478')
}
function valleeRender(){
 renderHud()
 const ox=Math.round(wide/2-cam),oy=Math.round(Math.round(VIEW*V_ANCRE)-base)
 if(VQ.has('volumes')||!vImages.jeu)valleeFlat(ox,oy)
 else{
  drawPlane('ciel')
  // Le matin gagne en allant vers le Pont (violet étoilé, puis rose) ; au col, le blizzard.
  for(const n of ['matin','blizzard'])valleeFondu(n)
  for(const n of ['loin','chaine','lac'])drawPlane(n)
  valleeGlints()
  drawPlane('mainlac')
  // Au col, le brouillard mange le lointain, puis les géants et les aiguilles en sortent.
  const kb=valleeBlizzard()
  if(kb>0){
   g.globalAlpha=kb*.94;g.fillStyle='#dde7ef';g.fillRect(0,0,W.width,W.height)
   g.globalAlpha=kb;drawPlane('brume');drawPlane('aiguilles');g.globalAlpha=1
  }
  valleePowder('chaine')
  valleeDrawBirds()
  drawPlane('coteau')
  drawPlane('jeu')
  valleePowder('jeu')
 }
 valleeReflection(ox,oy)
 const active=blocks.filter(b=>b.r+ox>-40&&b.l+ox<wide+40&&b.t+oy<VIEW+40&&b.b+oy>-40)
 const sols=vSols.filter(b=>b.r+ox>-40&&b.l+ox<wide+40)
 // L'eau masque le corps qui s'enfonce : elle compte comme un mur pour le dessin.
 const eaux=valleeEaux().map(v=>({l:v.l,r:v.r,t:VDATA.lieu.eau,b:VDATA.lieu.eau+400}))
 drawHeroine(ox,oy,[...active,...eaux],sols,plane('jeu')?.ombre||'#4f58ad')
 valleeSplash(ox,oy)
 // Premier plan : les falaises tordues des images passent devant l'héroïne (sans collision).
 if(!VQ.has('volumes'))drawPlane('avant')
 valleeNeige()
 if(vSortie){
  g.globalAlpha=clamp(1-Math.abs(vSortie-.32)/.32,0,1)
  g.fillStyle=plane('ciel')?.haut||'#8875c2';g.fillRect(0,0,W.width,W.height);g.globalAlpha=1
 }
 renderHints()
}
// ---- Commandes de comparaison ------------------------------------------------
function valleeKeys(e){
 if(gallery.open||e.ctrlKey||e.altKey||e.metaKey)return
 const k=e.code,map={Digit1:'A',Digit2:'B',Digit3:'C',Numpad1:'A',Numpad2:'B',Numpad3:'C'}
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
 const order=['A','B','C'],i=order.indexOf(vue)
 if(up&&!V_PAD[0])valleeVue(order[(i+1)%3])
 if(down&&!V_PAD[1])valleeVue(order[(i+2)%3])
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
 hint.innerHTML='<div class="pair"><kbd>1 2 3</kbd><b class="pad">↑↓</b></div>Cadrage'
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
