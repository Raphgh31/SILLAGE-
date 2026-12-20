
// ---- Vallée des Dormeurs · prototype ?vallee ---------------------------------
// Première sous-zone jouable, avec trois cadrages comparables à tout moment.
// Tout ce fichier est inerte sans ?vallee. Pour le retirer : supprimer vallee.js,
// sa ligne dans assemble.py et le bloc « vallée » de build.py.
// Géométrie : work/vallee/lieu.py · décor : work/vallee/peindre.py.
const VQ=new URLSearchParams(location.search)
const VALLEE=VQ.has('vallee')
const VDATA=@vallee@
// Monde visible en pixels de l'héroïne. La grille interne garde 2 points par pixel.
const VUES={A:[640,360],B:[720,405],C:[960,540]}
// Ancrage commun : centre horizontal, sol à 70 % de la hauteur. Les marges du
// suivi sont celles de la salle grise, ramenées à la vue B (720 × 405).
const V_ANCRE=.7,V_LOOK=66/720,V_HAUT=50/405,V_BAS=164/405
let vue='B',vEntier=VQ.has('entier'),vGel=false,vPas=0,vRalenti=1,vCapture=VQ.has('capture')
let vSortie=0,vEclabousse=null,vOiseaux=null,vTemps=0,vFacteur=1,vImages={},vSols=[],vEaux=[]
const V_PAD=[]
function valleeGeometry(){
 blocks.length=0
 for(const b of VDATA.lieu.blocs)blocks.push({l:b.l,r:b.r,t:b.t,b:b.b,m:b.m})
 // Sols fusionnés pour l'ombre portée (le tablier est fait de colonnes de 2 px).
 vSols=[]
 for(const b of [...blocks].sort((a,b)=>a.l-b.l||a.t-b.t)){
  const s=vSols.find(s=>s.t===b.t&&b.l<=s.r&&b.r>=s.l)
  if(s){s.l=Math.min(s.l,b.l);s.r=Math.max(s.r,b.r)}else vSols.push({l:b.l,r:b.r,t:b.t,b:b.b})
 }
 vEaux=VDATA.lieu.eaux.map(e=>({...e,t:VDATA.lieu.eau,b:VDATA.lieu.blocs[0].b}))
}
function valleePlace(x,y,face,garder=true){
 const fury=furyLeft,rest=recharge
 // Les touches tenues restent tenues : on repart sans relâcher la direction.
 const held=[...keys],touch=[...pointers],stick=axis
 greyReset()
 if(garder){for(const key of held)keys.add(key);for(const [i,a] of touch)pointers.set(i,a);axis=stick}
 valleeGeometry()
 scarabs=[]
 px=x;py=base=groundLevel=y;dir=face;cam=px;look=0
 if(garder){furyLeft=fury;recharge=rest}
 vOiseaux=null
}
let greyReset=null
function valleeReset(){valleePlace(VDATA.lieu.depart,0,1,false);vSortie=0}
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
 // Garder la même place relative de l'héroïne : aucun rattrapage après le changement.
 cam=px+(cam-px)*r;look*=r;base=py+(base-py)*r
 valleeResize()
 cam=clamp(cam,VDATA.lieu.decor[0]+wide/2,VDATA.lieu.decor[1]-wide/2)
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
function valleeCamera(dt){
 const rawInput=direction()
 const aim=vault?vault.side*stride:mode==='run'?rawInput:mode==='slide'||mode==='attack'?dir:!ground&&!wall?rawInput*.55:0
 look+=(aim*wide*V_LOOK-look)*(1-Math.exp(-dt*5.2))
 cam+=(px+look-cam)*(1-Math.exp(-dt*10.5))
 cam=clamp(cam,px-wide*.22,px+wide*.22)
 // Contrainte de bord : le décor peint ne s'arrête jamais à l'écran.
 cam=clamp(cam,VDATA.lieu.decor[0]+wide/2,VDATA.lieu.decor[1]-wide/2)
 base+=(groundLevel-base)*(1-Math.exp(-dt*7))
 base=clamp(base,py-VIEW*V_HAUT,py+VIEW*V_BAS)
}
function valleeTick(dt,baseTick){
 const c=cam,b=base,l=look
 baseTick(dt)
 cam=c;base=b;look=l
 valleeCamera(dt)
 vTemps+=dt
 invuln=Math.max(0,invuln-dt)
 if(vEclabousse&&(vEclabousse.t+=dt)>.5)vEclabousse=null
 // Chute dans l'eau : reprise immédiate sur la rive quittée.
 // Dès que les hanches touchent l'eau : pas de prise murale à moitié immergée.
 if(py>VDATA.lieu.eau+28){
  const near=e=>Math.abs((e.l+e.r)/2-px)
  const e=vEaux.find(e=>px>e.l-HALF&&px<e.r+HALF)||vEaux.reduce((a,e)=>near(e)<near(a)?e:a)
  const [x,y]=dir>0?e.gauche:e.droite
  vEclabousse={x:clamp(px,e.l+4,e.r-4),t:0}
  valleePlace(x,y,dir)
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
 return [Math.round(wide/2-cam*p.fx),Math.round(Math.round(VIEW*V_ANCRE)-base*p.fy)]
}
function drawPlane(name){
 const p=plane(name),im=vImages[name]
 if(!p||!im)return
 const [cx,cy]=planeOrigin(p)
 const x=cx+p.u,y=cy+p.v
 if(name==='ciel'){
  g.fillStyle=p.haut;g.fillRect(0,0,W.width,Math.max(0,y*2))
  g.fillStyle=p.bas;g.fillRect(0,(y+p.h)*2,W.width,W.height)
 }
 const sx=Math.max(0,-x),sy=Math.max(0,-y)
 const w=Math.min(p.w-sx,wide-x-sx),h=Math.min(p.h-sy,VIEW-y-sy)
 if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,(x+sx)*2,(y+sy)*2,w*2,h*2)
 if(p.dessous&&y+p.h<VIEW){g.fillStyle=p.dessous;g.fillRect(0,(y+p.h)*2,W.width,W.height)}
}
function valleeRect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x*2,y*2,w*2,h*2)}
// Reflets brisés sous le soleil : quelques tirets qui se séparent puis se recollent.
function valleeGlints(){
 const s=plane('ciel').soleil,[cx]=planeOrigin(plane('ciel')),[,ly]=planeOrigin(plane('lac'))
 const x0=cx+s[0],top=ly+plane('lac').eau
 for(const [dy,w,off,ph] of VDATA.plans.lac.reflets){
  const y=top+dy
  if(y<0||y>=VIEW)continue
  const u=(vTemps*.8+ph)%1
  const gap=u<.18?Math.round(1+Math.sin(u/.18*Math.PI)*2):0
  const half=Math.floor(w/2)
  const c=dy<8?'#fff4d4':'#fbdcc0'
  if(gap){valleeRect(x0+off-half-gap,y,half,1,c);valleeRect(x0+off+gap,y,w-half,1,c)}
  else valleeRect(x0+off-half,y,w,1,c)
 }
}
// Poudreuse arrachée aux crêtes par les rafales : rare, deux ou trois crêtes.
function valleePowder(name){
 const p=plane(name),[cx,cy]=planeOrigin(p)
 for(const [u,v,seed] of p.cretes||[]){
  const period=6.5+seed%3,start=(seed*1.37)%period
  const t=(vTemps-start)%period
  if(t<0||t>1.6)continue
  for(let i=0;i<9;i++){
   const k=t-i*.07
   if(k<0||k>1.1)continue
   const x=cx+u+Math.round(k*(34+i*5)+i%3),y=cy+v-Math.round(4*Math.sin(k*2.2)-k*k*9)-(i%2)
   valleeRect(x,y,i%3===0&&k<.5?2:1,1,k<.75?'#f6f3ff':'#d9d3f0')
  }
 }
}
// Volée en migration : elle quitte les doigts quand on atteint l'arche.
function valleeBirds(dt){
 const lac=plane('lac')
 if(!lac)return
 if(!vOiseaux){
  vOiseaux={vol:false,t:0,list:lac.oiseaux.map(([u,v],i)=>({u,v,i,vu:0,vv:0}))}
 }
 if(!vOiseaux.vol&&px>2380&&py<-150)vOiseaux.vol=true
 if(!vOiseaux.vol)return
 vOiseaux.t+=dt
 for(const b of vOiseaux.list){
  const d=b.i*.11+(b.i===lac.oiseaux.length-1?.5:0)
  if(vOiseaux.t<d)continue
  const k=vOiseaux.t-d,late=b.i===lac.oiseaux.length-1
  b.vu+=((late?150:138)-b.vu)*(1-Math.exp(-dt*2))
  b.vv+=((k<1.2?-46:-10+Math.sin(k*1.3+b.i)*6)-b.vv)*(1-Math.exp(-dt*3))
  b.u+=b.vu*dt;b.v+=b.vv*dt
 }
}
function valleeDrawBirds(){
 if(!vOiseaux)return
 const [cx,cy]=planeOrigin(plane('lac'))
 for(const b of vOiseaux.list){
  const x=cx+Math.round(b.u),y=cy+Math.round(b.v)
  if(x<-4||x>wide+4||y<-4||y>VIEW)continue
  const c='#4a3f7e'
  if(!vOiseaux.vol){valleeRect(x,y,2,1,c);continue}
  const late=b.i===vOiseaux.list.length-1
  const up=Math.floor(vTemps*(late?14:9)+b.i*1.7)%2
  valleeRect(x,y,1,1,c)
  if(up){valleeRect(x-2,y-1,2,1,c);valleeRect(x+1,y-1,2,1,c)}
  else{valleeRect(x-2,y,2,1,c);valleeRect(x+1,y,2,1,c);valleeRect(x-3,y+1,1,1,c);valleeRect(x+3,y+1,1,1,c)}
 }
}
// Reflet de l'héroïne dans l'eau du plan de jeu : silhouette d'un ton, lignes sautées.
const vMirror=document.createElement('canvas');vMirror.width=160;vMirror.height=112
const vMirrorCtx=vMirror.getContext('2d')
function valleeReflection(ox,oy){
 const water=vEaux.filter(e=>px+40>e.l&&px-40<e.r)
 if(!water.length||py>VDATA.lieu.eau)return
 const m=vMirrorCtx
 m.globalCompositeOperation='source-over';m.clearRect(0,0,160,112)
 m.drawImage(tintedCell(pose,!!furyLeft),0,0)
 m.globalCompositeOperation='source-in';m.fillStyle=plane('jeu')?.miroir||'#1d2766';m.fillRect(0,0,160,112)
 const side=dir,surface=VDATA.lieu.eau,feet=2*surface-py
 g.save()
 g.beginPath()
 for(const e of water)g.rect((ox+e.l)*2,(oy+surface+1)*2,(e.r-e.l)*2,VIEW*2)
 g.clip()
 for(let j=0;j<112;j++){
  // Rangée j du dessin, retournée autour de la surface.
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
  valleeRect(ox+e.x+Math.round(Math.sin(a)*r),oy+VDATA.lieu.eau-Math.round(Math.cos(a)*r*(1-k)*.9),1,1,'#f4f1fb')
 }
 valleeRect(ox+e.x-Math.round(4+k*10),oy+VDATA.lieu.eau,Math.round(8+k*20),1,'#f4f1fb')
}
function valleeFlat(ox,oy){
 // Volumes simples, avant le décor : ciel, eau et blocs en aplats.
 g.fillStyle='#f6b1bd';g.fillRect(0,0,W.width,W.height)
 valleeRect(0,oy+VDATA.lieu.eau,wide,VIEW,'#3b4b94')
 for(const b of blocks)if(b.r+ox>0&&b.l+ox<wide)valleeRect(b.l+ox,b.t+oy,b.r-b.l,b.b-b.t,b.m==='arche'||b.m==='fut'||b.m==='dalle'||b.m==='culee'||b.m==='marche'?'#5a5294':'#283381')
}
function valleeRender(){
 renderHud()
 const ox=Math.round(wide/2-cam),oy=Math.round(Math.round(VIEW*V_ANCRE)-base)
 if(VQ.has('volumes')||!vImages.jeu)valleeFlat(ox,oy)
 else{
  for(const n of ['ciel','loin','chaine','lac'])drawPlane(n)
  valleeGlints()
  valleePowder('lac')
  valleeDrawBirds()
  drawPlane('digue')
  drawPlane('jeu')
  valleePowder('jeu')
 }
 valleeReflection(ox,oy)
 const active=blocks.filter(b=>b.r+ox>-40&&b.l+ox<wide+40&&b.t+oy<VIEW+40&&b.b+oy>-40)
 const sols=vSols.filter(b=>b.r+ox>-40&&b.l+ox<wide+40)
 // L'eau masque le corps qui s'enfonce : elle compte comme un mur pour le dessin.
 drawHeroine(ox,oy,[...active,...vEaux.filter(e=>e.r+ox>-40&&e.l+ox<wide+40)],sols,plane('jeu')?.ombre||'#1b2160')
 valleeSplash(ox,oy)
 if(vImages.devant&&!VQ.has('volumes'))drawPlane('devant')
 if(vSortie){
  g.globalAlpha=clamp(1-Math.abs(vSortie-.32)/.32,0,1)
  g.fillStyle=plane('ciel')?.haut||'#f6b1bd';g.fillRect(0,0,W.width,W.height);g.globalAlpha=1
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
 // La simulation reste celle du moteur ; seuls le lieu, la caméra et le rendu changent.
 greyReset=resetRoom
 resetRoom=valleeReset
 $('reset').onclick=()=>{valleeReset();$('reset').blur()}
 bossTick=scarabTick=faucheTick=bastionTick=()=>{}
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
 window.vallee={placer:(x,y,face=1)=>{valleePlace(x,y,face,false);for(let i=0;i<240*3;i++)tick(1/240)},vue:v=>valleeVue(v),geler:on=>{vGel=on},etat:()=>({vue,px,py,cam,base,look,wide,VIEW,facteur:vFacteur,mode,pose}),pret:()=>Object.keys(vImages).length===Object.keys(VDATA.images).length}
}
