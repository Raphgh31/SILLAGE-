// ---- Premier chapitre en blocs gris · ?vallee&jeu&chapitre -------------------------
// Inerte sans « chapitre ». Le niveau est une donnée : work/chapitre/lieux/*.json, un
// fichier par lieu. Ce fichier-ci ne connaît que les règles : blocs, portes, caméra,
// commandes d'usage. Le dessin est dans chapitre_dessin.js.
const CHAPITRE=VALLEE&&VQ.has('chapitre')
// CH_ACCROC : vivacité du cadre. CH_PIEDS : hauteur des pieds à l'écran, en unités. CH_MOU : écart de sol toléré sans bouger.
// CH_ELAN : accélération maximale. Entre deux murs : CH_HAUT, avance prise vers le haut ; CH_REBOND, retard permis ; CH_VIF, vivacité ajoutée.
const CH_PIEDS=214,CH_MOU=20,CH_ACCROC=8,CH_ELAN=3000,CH_REBOND=20,CH_HAUT=60,CH_VIF=4
const CH_OUEST=-1480,CH_EST=14780 // bords du monde
const ch={lieux:[],sols:[],portes:[],decors:[],elements:[],ennemis:[],vides:[],cadrages:[],combats:[],
 ouvertes:new Set(),vus:new Set(),station:false,reprise:null,voyage:null,noms:false,plan:false,t:0,
 ref:0,haut:0,vit:0,montre:0,bas:false}
const chId=(l,n)=>l.id+'/'+n
function chCharger(){
 for(const l of VDATA.chapitre.lieux){
  const [ox,oy]=l.origine,X=v=>v+ox,Y=v=>v+oy
  const boite=e=>({l:X(e.x[0]),r:X(e.x[1]),t:Y(e.y[0]),b:Y(e.y[1])})
  const lieu={...l,l:X(l.cadre[0]),r:X(l.cadre[1]),t:Y(l.cadre[2]),b:Y(l.cadre[3])}
  ch.lieux.push(lieu)
  for(const s of l.sols){
   const o={nom:s.nom,lieu:l.id,pour:s.pour,m:s.matiere||'roc'}
   if(!s.pente){ch.sols.push({...boite(s),...o});continue}
   // Une pente est une suite de marches de 8, que l'on monte en marchant.
   const [a,b]=s.pente,n=Math.abs(b-a)/8,pas=(s.x[1]-s.x[0])/(n+1)
   for(let i=0;i<=n;i++){
    const t=Y(a+Math.sign(b-a)*8*i)
    ch.sols.push({l:Math.round(X(s.x[0]+i*pas)),r:Math.round(X(s.x[0]+(i+1)*pas)),t,b:t+s.epais,...o,pente:true})
   }
  }
  for(const p of l.portes||[])ch.portes.push({...boite(p),id:p.id,nom:p.nom,lieu:l.id,pour:p.pour,future:p.future,ouvre:p.ouvre,m:'roc',porte:true})
  for(const d of l.decors)ch.decors.push({...d,...boite(d),lieu:l.id,bouts:d.bouts?.map(Y)})
  for(const e of l.elements)ch.elements.push({...e,x:X(e.x),y:Y(e.y),lieu:l.id,id:chId(l,e.nom)})
  for(const e of l.ennemis)ch.ennemis.push({...e,l:X(e.x[0]),r:X(e.x[1]),y:Y(e.y),lieu:l.id})
  for(const v of l.vides||[])ch.vides.push({...boite(v),nom:v.nom,type:v.genre,limite:Y(v.y[0]),fond:Y(v.y[1]),lieu:l.id,surface:l.eau===undefined?null:Y(l.eau)})
  for(const c of l.cadrages)ch.cadrages.push({...boite(c),nom:c.nom,dy:c.dy,lieu:l.id})
  for(const c of l.combats||[])ch.combats.push({...boite(c),nom:c.nom,rang:c.rang,lieu:l.id})
 }
}
function chBlocs(){
 VDATA.lieu.blocs=[...ch.sols,...ch.portes.filter(p=>!ch.ouvertes.has(p.id))]
 valleeGeometry()
}
const chLieu=(x=px,y=py)=>ch.lieux.find(l=>x>=l.l&&x<l.r&&y>l.t-60&&y<=l.b)||ch.lieux.reduce((a,l)=>{
 const d=Math.hypot(Math.max(l.l-x,0,x-l.r),Math.max(l.t-y,0,y-l.b));return d<a.d?{d,l}:a},{d:1e9}).l
// ---- Format de l'image ----
// Choix de Raph : le jeu vise 384 × 216, le menu 320 × 180. Chaque pixel du jeu vaut un nombre entier de
// points de l'écran ; l'image s'étend ensuite un peu plus ou un peu moins pour le remplir, sans jamais
// montrer moins que `min`.
// « ample » (l'artefact) : fenêtre presque carrée ou très large, on montre plus de monde plutôt que des bandes vides.
const CH_FORMAT={l:384,h:216,min:[320,190],max:VQ.has('ample')?[520,480]:[480,270]}
const CH_MENU={l:320,h:180,min:[320,180],max:[480,270]}
function chTailler(dw,dh,format=CH_FORMAT){
 let zoom=0
 for(let k=1;dw/k>=format.min[0]&&dh/k>=format.min[1];k++)
  if(!zoom||Math.abs(Math.log(dh/k/format.h))<Math.abs(Math.log(dh/zoom/format.h)))zoom=k
 // Écran trop petit pour un facteur entier : l'image de référence, réduite.
 if(!zoom)return {zoom:0,l:format.l,h:format.h}
 return {zoom,l:Math.min(Math.ceil(dw/zoom),format.max[0]),h:Math.min(Math.ceil(dh/zoom),format.max[1])}
}
// Part de l'image ajoutée à gauche et au-dessus du cadre de 320 × 180.
const chMarge=(l,h)=>[(l-320)/2,Math.round((h-180)*.594)]
function chFormat(){
 const r=devicePixelRatio||1,f=chTailler(Math.round(innerWidth*r),Math.round(innerHeight*r))
 vZoom=f.zoom;brutL=f.l;brutH=f.h;VUES.E=[f.l,f.h]
 // Les pieds restent à la même hauteur relative ; tout ce que montrait le cadre de 320 × 180 reste visible.
 ;[brutDX,brutDY]=chMarge(f.l,f.h)
}
// ---- Caméra ----
// Horizontalement, elle suit l'héroïne sans retard. Verticalement, elle ne suit que ce qui
// porte : un sol ou une prise. En l'air, elle ne bouge que si l'héroïne va sortir du cadre.
// Au bord d'une descente, elle s'abaisse pour montrer où l'on tombera.
function chRegard(){
 // Bas maintenu, sans rien à actionner : regarder en dessous avant de se laisser tomber.
 if(ch.bas&&mode==='idle'&&!chProche())return 130
 const c=ch.cadrages.find(c=>px>=c.l&&px<=c.r&&py>=c.t&&py<=c.b)
 if(c)return c.dy
 let creux=Infinity,bord=0
 for(let d=16;d<=(bord?bord+176:112);d+=16){
  const x=px+dir*d
  if(blocks.some(b=>x>=b.l&&x<b.r&&b.t<py-8&&b.b>py-60))break
  let sol=Infinity
  for(const b of blocks)if(x>=b.l&&x<b.r&&b.t>=py-8)sol=Math.min(sol,b.t)
  if(sol-py>60){bord=bord||d;creux=Math.min(creux,sol-py)}
  else if(bord)return 0
 }
 return creux>250?0:clamp(creux-125,0,120)
}
function chCamera(dt){
 cam=clamp(px,CH_OUEST+brutL,CH_EST-brutL);look=0
 const pose_=ground&&mode!=='vault'
 if(pose_)ch.rebond=false
 else if(wall)ch.rebond=true
 if(pose_||wall||vault||mode==='climb'){
  // Dès qu'elle attrape un rebord, le cadre part vers la hauteur où elle va se poser.
  const voulu=vault?vault.top:py+(pose_?chRegard():wall?-CH_HAUT:0)
  ch.ref=clamp(ch.ref,voulu-CH_MOU,voulu+CH_MOU)
 }else{
  // En l'air : garder la tête sous le haut du cadre et les pieds au-dessus du bas.
  // De mur en mur, elle ne redescendra pas au même endroit : le cadre monte avec elle.
  ch.ref=clamp(ch.ref,py-(262-CH_PIEDS),py+(ch.rebond?CH_REBOND:CH_PIEDS-82))
 }
 // Le moteur garde sa propre hauteur dans « base » : la nôtre vit à part.
 if(dt===undefined){ch.ref=py+(ground?chRegard():0);base=ch.haut=ch.ref+202-CH_PIEDS;ch.vit=0;return}
 // Ressort amorti : départ et arrivée en douceur, sans dépassement. Plus vif dans une longue chute.
 const but=ch.ref+202-CH_PIEDS,e=ch.haut-but,w=CH_ACCROC+(ch.rebond?CH_VIF:0)+(v=>16*v*clamp(-e/90,0,1))(ground||wall||vault?0:clamp((vy-300)/300,0,1)),k=ch.vit+w*e,f=Math.exp(-w*dt)
 // L'élan se prend et se perd progressivement, même quand elle saisit un rebord bien plus haut.
 ch.vit+=clamp((ch.vit-w*k*dt)*f-ch.vit,-CH_ELAN*dt,CH_ELAN*dt)
 const y=ch.haut+ch.vit*dt
 const avant=ch.haut
 base=ch.haut=clamp(y,py-140,py+122)
 if(y!==ch.haut)ch.vit=(ch.haut-avant)/dt // retenue au bord du cadre : elle garde l'allure de l'héroïne
}
// ---- Commande « agir » : ↓ ou S, croix bas ----
function chProche(){
 if(!ground)return null
 return ch.elements.find(e=>Math.abs(px-e.x)<44&&Math.abs(py-e.y)<6&&(
  e.type==='levier'?!ch.ouvertes.has(e.agit):e.type==='station'||e.type==='quai'&&ch.station))||null
}
function chAgir(){
 const e=chProche()
 if(!e||ch.voyage)return
 if(e.type==='levier'){ch.ouvertes.add(e.agit);chBlocs();valleeCull(px);fx('plant');valleeCloche(146.83);ch.montre=ch.t;return}
 const st=ch.elements.find(q=>q.type==='station'),quai=ch.elements.find(q=>q.type==='quai')
 if(e.type==='station'&&!ch.station){
  ch.station=true;ch.reprise=e;ch.eveil=ch.t
  ;[146.83,220,293.66].forEach((n,i)=>setTimeout(()=>valleeCloche(n),i*260));return
 }
 ch.voyage={t:0,vers:e.type==='station'?quai:st}
}
function chReprendre(){
 const r=ch.reprise||{x:ch.depart[0],y:ch.depart[1]}
 valleePlace(r.x,r.y,1,false);ch.voyage=null;chCamera()
}
// Tout remettre à zéro, pour une partie neuve ou un contrôle.
function chRecommencer(){
 ch.ouvertes.clear();ch.vus.clear();ch.station=false;ch.reprise=null;ch.voyage=null
 chBlocs();chReprendre()
}
function chTick(dt,suite){
 ch.t+=dt
 if(ch.voyage){
  const v=ch.voyage,avant=v.t;v.t+=dt
  if(avant<.45&&v.t>=.45){valleePlace(v.vers.x,v.vers.y,1,false);chCamera();ch.reprise=v.vers}
  if(v.t>=.9)ch.voyage=null
  vTemps+=dt;return
 }
 suite(dt)
 for(const e of ch.elements){
  if(Math.abs(px-e.x)>30||py>e.y+4||py<e.y-60||ch.vus.has(e.id))continue
  if(e.type==='butin'){ch.vus.add(e.id);fx('touch',.8)}
  if(e.type==='repere'&&ground){ch.vus.add(e.id);valleeCloche(293.66)}
 }
 if(ground)for(const e of ch.elements)if(e.type==='repere'&&Math.abs(px-e.x)<30&&Math.abs(py-e.y)<6)ch.reprise=e
}
function chapitreInit(){
 if(!CHAPITRE)return
 document.title='S1LLAGE • Premier chapitre, blocs gris'
 chCharger()
 const l0=ch.lieux[0]
 ch.depart=[l0.origine[0]+l0.depart[0],l0.origine[1]+l0.depart[1]]
 // Commencer ailleurs : &lieu=puits
 const la=ch.lieux.find(l=>l.id===VQ.get('lieu'))
 if(la){const e=la.aller[0];ch.depart=[la.origine[0]+e[0],la.origine[1]+e[1]]}
 const eau=ch.vides.find(v=>v.type==='eau')
 Object.assign(VDATA.lieu,{vides:ch.vides,sortie:Infinity,filet:900,eau:eau.surface})
 const tailler=valleeResize
 valleeResize=()=>{chFormat();tailler()}
 vue='E';vEntier=true;valleeResize()
 valleeRelais=()=>{}
 // Le monde s'empile : on ne donne au moteur que les blocs proches, en hauteur aussi.
 valleeCull=x=>{
  blocks.length=0
  for(const b of vTous)if(b.r>x-620&&b.l<x+620&&b.b>py-560&&b.t<py+1000)blocks.push(b)
 }
 valleeVide=()=>ch.vides.find(v=>px>v.l-HALF&&px<v.r+HALF&&py>v.limite&&py<v.fond)
 let pas
 valleeCamera=()=>chCamera(pas)
 const suite=tick
 tick=dt=>{pas=dt;chTick(dt,suite);pas=undefined}
 // Une reprise après une chute replace le cadre d'un coup, comme l'héroïne.
 const placer=valleePlace
 valleePlace=(...a)=>{const p=pas;pas=undefined;py=a[1];placer(...a);pas=p}
 render=chRender
 resetRoom=chReprendre
 $('reset').onclick=()=>{chReprendre();$('reset').blur()}
 valleeVue=()=>{}
 window.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey||e.repeat||gallery.open)return
  const k=e.code
  if(k==='ArrowDown'||k==='KeyS'){e.preventDefault();ch.bas=true;chAgir()}
  if(k==='KeyN'&&!vGel)ch.noms=!ch.noms
  if(k==='KeyV')ch.plan=!ch.plan
 })
 window.addEventListener('keyup',e=>{if(e.code==='ArrowDown'||e.code==='KeyS')ch.bas=false})
 window.addEventListener('blur',()=>{ch.bas=false})
 let bas=false
 valleePadExtras=gp=>{const b=gp.buttons[13]?.pressed||false;if(b&&!bas)chAgir();if(b!==bas)ch.bas=b;bas=b}
 $('vueHint')?.remove()
 for(const [t,b,n] of [['↓','↓','Agir, regarder en bas'],['N','','Noms'],['V','','Repères'],['R','','Reprendre']]){
  const h=document.createElement('div');h.className='hint'
  h.innerHTML=`<div class="pair"><kbd>${t}</kbd>${b?`<b class="pad">${b}</b>`:''}</div>${n}`
  document.querySelector('footer')?.append(h)
 }
 const doigt=document.createElement('button')
 doigt.textContent='Agir';doigt.setAttribute('aria-label','Agir');doigt.id='chAgir'
 doigt.onpointerdown=e=>{e.preventDefault();ch.bas=true;chAgir()}
 doigt.onpointerup=doigt.onpointercancel=()=>{ch.bas=false}
 document.querySelector('#touch .row:last-child')?.prepend(doigt)
 if(VQ.has('noms'))ch.noms=true
 if(VQ.has('plan'))ch.plan=true
 W.setAttribute('aria-label','Premier chapitre en blocs gris')
 chPreparer()
 chRecommencer()
}
