// ---- Escalade · ?vallee&jeu&chapitre&escalade ----------------------------------------
// Une montagne d'essai au relief tiré au hasard, avec des dévers. Inerte sans « escalade ».
// Le corps et la cape : escalade_corps.js. Ici : le relief, les commandes et la montagne.
// &graine=12 redonne toujours la même montagne. N en tire une autre.
const ESCALADE=CHAPITRE&&VQ.has('escalade')
// Durée d'une prise à l'autre selon l'angle du mur, en secondes. Plus c'est raide, plus c'est lent. L'énergie : energie.js.
const ESC_ALLURE=[[70,.31],[90,.41],[105,.505],[120,.64]]
const ESC_PRISE=6.2                         // écart visé entre deux prises, en pixels
// Le saut : combien de prises il avale selon l'angle, ou une de moins pour finir sur le bras proche de nous.
// En dévers il porte un peu moins, sans que l'écart se sente trop.
const ESC_PORTEE=[[95,9],[108,8],[180,7]]
const ESC_ENTREE=.24,ESC_SORTIE=.58,ESC_DESCENTE=1.15,ESC_FIN=1.5,ESC_SOUFFLE=2.4
const esc={parois:[],p:null,clip:'cycle',q:0,t:0,sens:1,repos:0,haut:false,bas:false,refus:0,voeu:0,seule:false,elan:null,eclats:[],graine:1,ecart:0,mort:0,mortT:0,
 pose:null,etoffes:null,image:'',origine:[0,0],reste:0,temps:0,roche:null}
// Une valeur lue entre deux lignes d'une table [angle, valeur].
function escTable(A,angle){
 let i=0
 while(i<A.length-2&&angle>A[i+1][0])i++
 return escMel(A[i][1],A[i+1][1],clamp((angle-A[i][0])/(A[i+1][0]-A[i][0]),0,1))
}
const escDuree=angle=>escTable(ESC_ALLURE,angle)
// L'angle du mur là où elle est.
const escAngle=(q=esc.q)=>esc.p.repere(ESC_BAS+esc.p.S*q+4,12).angle
// Un geste particulier allonge la prise où il se joue. Et aucune prise ne dure tout à fait autant que la précédente.
const escDense=(p,q)=>1/(1-(ESC_GESTES[p.gestes[Math.floor(q+1e-9)]]||0))
const escTemps=(p,q)=>escDuree(p.repere(ESC_BAS+p.S*escAvance(escPhase(p,q).q)+4,12).angle)*escDense(p,q)*(1+.08*escAlea(Math.floor(q+1e-9),5))
// Où le dévers commence, où il finit : un seul geste à chaque fois, jamais deux coup sur coup.
function escGestes(p){
 const g={},A=[];let dernier=-9,dur=false
 for(let k=0;k<=p.n+2;k++)A.push(p.repere(ESC_BAS+p.S*k+4,12).angle)
 for(let k=1;k<p.n;k++){
  const nom=!dur&&A[k+1]>102?'elan':dur&&A[k]<97?'delie':''
  if(!nom||k-dernier<3)continue
  if(nom==='delie'&&k%2)continue        // le bras proche de nous, pour qu'on le voie
  dur=nom==='elan';g[k]=nom;dernier=k
 }
 return g
}
// ---- Une paroi : une ligne brisée qui monte toujours, en pixels, du pied vers le haut ----
// Toujours un nombre impair de prises : au bout d'un saut, le rebord se saisit avec le bras proche de nous.
function escParoi(points){
 const S=[0],n=points.length
 for(let i=1;i<n;i++)S.push(S[i-1]+escLoin(points[i-1],points[i]))
 const L=S[n-1],pied=points[0][1],haut=points[n-1][1],prises=2*Math.round((L/ESC_PRISE-6)/2)+1
 const point=s=>{
  let i=0
  while(i<n-2&&s>S[i+1])i++
  const k=(s-S[i])/(S[i+1]-S[i]),[a,b]=[points[i],points[i+1]]     // au-delà des bouts, la ligne continue
  return [a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k]
 }
 const bord=y=>{
  y=clamp(y,haut,pied)
  let i=0
  while(i<n-2&&y<points[i+1][1])i++
  const [a,b]=[points[i],points[i+1]]
  return a[0]+(b[0]-a[0])*(a[1]-y)/(a[1]-b[1])
 }
 // Place et direction moyennes autour de s : le corps ne suit pas chaque aspérité, seulement les mains et les pieds.
 const repere=(s,w)=>{
  const a=point(s-w),b=point(s+w),d=escLoin(a,b),U=[(b[0]-a[0])/d,(b[1]-a[1])/d]
  let x=0,y=0
  for(let i=-2;i<=2;i++){const p=point(s+i*w/2);x+=p[0]/5;y+=p[1]/5}
  return {p:[x,y],U,N:[U[1],-U[0]],angle:Math.atan2(-U[1],U[0])*180/Math.PI}
 }
 const p={points,L,pied,haut,n:prises,S:L/(prises+5),point,bord,repere}
 p.gestes=escGestes(p)
 return p
}
// La place libre la plus à droite, pour le corps du moteur à cette hauteur : il ne doit mordre sur aucun surplomb.
function escLibre(p,y){
 let x=Infinity
 for(let v=0;v<=BODY/2;v+=2)x=Math.min(x,y/2-v>p.haut-1?p.bord(y/2-v):Infinity)
 return 2*x-HALF
}
// Le corps du moteur suit le bassin : la caméra et une chute éventuelle partent du bon endroit.
function escSuivre(q,p=esc.p){
 const r=p.repere(ESC_BAS+p.S*escAvance(escPhase(p,q).q),12),b=escEcart(r,7.6)
 return [2*b[0],2*(b[1]+13.6)]
}
function escCorps(dt=0){
 const p=esc.p
 let [x,y]=escSuivre(esc.q)
 if(esc.clip==='entree'){const k=escLisse(esc.t),[u]=p.point(0);x=escMel(2*u-HALF,x,k);y=escMel(2*p.pied,y,k)}
 if(esc.clip==='saut'){const {de,a}=esc.elan,k=escFuse(esc.t-ESC_ELAN*.7,.5*ESC_AMPLE,2.6)*escLisse(esc.t,ESC_ELAN*.7,ESC_ELAN+.1),b=escEcart(p.repere(escMel(de,a,k),12),7.6);x=2*b[0];y=2*(b[1]+13.6)}
 if(esc.clip==='derape'){const {de,a}=esc.elan,b=escEcart(p.repere(escMel(de,a,escFile(esc.t)),12),7.6);x=2*b[0];y=2*(b[1]+13.6)}
 if(esc.clip==='sortie'){const k=escLisse(Math.min(1,esc.t/.9)),[u]=p.point(p.L);x=escMel(x,2*u+15,k);y=escMel(y,2*p.haut,k)}
 // Prise au vol : le corps rejoint le mur en un instant, sans à-coup de caméra.
 esc.glisse=esc.glisse.map(v=>v*Math.exp(-dt*14))
 px=x+esc.glisse[0];py=y+esc.glisse[1];vx=vy=0
}
// La pose de grimpe, ou le bras qui pend quand elle est à bout. L'une passe à l'autre sans à-coup, même interrompue.
const escTenir=(q,souffle=0)=>esc.mort>0?escBrasMort(esc.p,q,esc.mortT,escLisse(esc.mort)):escPose(esc.p,q,souffle)
const escViser=()=>esc.clip==='derape'?escDevale(esc.p,esc.elan,esc.t):esc.clip==='saut'?escSaut(esc.p,esc.elan,esc.t):esc.clip==='cycle'?escTenir(esc.q,esc.repos?.5-.5*Math.cos(esc.repos/ESC_SOUFFLE*2*Math.PI):0):escRelier(esc.p,esc.clefs,esc.t)
function escSaisir(p,clip,q=0,t=0){
 const x=px,y=py,elan=clamp(Math.abs(vx||runSpeed||0)/330,0,.85)
 Object.assign(esc,{p,clip,q,t,repos:0,mort:0,sens:1,image:'',glisse:[0,0],clefs:clip==='entree'?escEntree(p):clip==='sortie'?escSortie(p):null})
 escCorps();esc.glisse=[x-px,y-py];escCorps()
 esc.pose=escViser();esc.etoffes=escEtoffes(esc.pose,elan)
 mode='air';age=0;ground=false;dir=1;wall=lastWall=spentWall=wallGrace=jumpRequest=entryLeft=landing=launchRise=runSpeed=0
 impulse=null;vault=null;spin=null;flipping=runningJump=false;queued='';releasedFace=null
 fx('touch',.7)
}
// Le saut part de n'importe quel moment de la montée et vise la prise la plus haute à sa portée, ou le rebord.
function escBondir(){
 if(en.vide)return
 const p=esc.p,q=escPhase(p,esc.q).q,angle=p.repere(ESC_BAS+p.S*(q+3),16).angle
 let but=Math.floor(q+1e-6)+ESC_PORTEE.find(([a])=>angle<=a)[1]
 but=but>=p.n-1?p.n:but-(but%2?0:1)
 // Trop près du bord pour sauter : elle finit d'elle-même.
 if(but-q<1.8){esc.seule=true;return}
 enDepense(escTable(EN.bond,angle),true)
 Object.assign(esc,{elan:escElan(p,escVue(),but),clip:'saut',t:0,repos:0,sens:1,parti:false,tenu:false,image:''})
 fx('touch',.3)
}
// Où elle se rattrape : entre trois et quatre fois sa taille plus bas, de préférence hors d'un dévers, ou au sol.
function escDevaler(){
 const p=esc.p,q=Math.round(esc.q),n=k=>Math.round(k*EN.taille/p.S)
 let but=q-n(3.5)
 for(let d=0;d<=n(.5);d++){const k=[but-d,but+d].find(k=>k>0&&escAngle(k)<=EN.tient);if(k){but=k;break}}
 en.seuil=EN.rechute
 esc.pose=escViser()
 but=but<3?0:but
 Object.assign(esc,{elan:escChute(p,q,but,esc.pose),clip:'derape',t:0,repos:0,sens:1,image:''})
 fx('slide',.5)
}
// Quelques éclats de roche, là où les pieds poussent et où la main se referme.
function escEclater([x,y],n){for(let i=0;i<n;i++)esc.eclats.push({x:x+Math.random()*2-1,y:y+Math.random()*2-1,vx:-8-Math.random()*22,vy:-26*Math.random(),t:0,c:i%3?'#8d98a7':'#dfe6ea'})}
function escLacher(saut){
 const p=esc.p
 esc.p=null;esc.seule=false;esc.refus=.3
 // Le corps du moteur s'écarte du surplomb d'un coup ; à l'image, elle le rejoint en douceur.
 const x=px;px=Math.min(px,escLibre(p,py)-1);esc.ecart=x-px;vx=vy=0;mode='air';age=0;pose=95
 if(saut)startJump(1,direction())
}
function escPoser(bas){
 const p=esc.p
 esc.p=null;esc.seule=false;esc.refus=bas?.35:0
 if(bas){px=escLibre(p,2*p.pied);py=2*p.pied}else{if(en.mode==='rebord')en.don=EN_REBORD;px=2*p.point(p.L)[0]+15;py=2*p.haut}
 mode='idle';ground=true;groundLevel=py;age=0;entryLeft=.16;pose=4;grace=COYOTE;vx=vy=0
 const input=Math.sign(direction())
 if(input){dir=input;mode='run';age=.16;pose=30;runSpeed=0}
 fx('land',.4)
}
// Au contact de la roche : pousser vers elle suffit, au sol comme en l'air.
function escChercher(input){
 for(const p of esc.parois){
  const haut=2*p.haut,pied=2*p.pied,[ex]=p.point(p.L)
  if(ground&&(esc.bas||ch.bas)&&Math.abs(py-haut)<1&&px-2*ex>-4&&px-2*ex<44){escSaisir(p,'sortie',p.n,1);esc.sens=-1;return true}
  if(py>pied+1||py<haut+30||mode==='attack')continue
  // Posée par mégarde sur une aspérité, elle s'y accroche.
  const perchee=ground&&py<pied-1&&px>escLibre(p,pied)-60&&px<2*p.bord(py/2)+HALF
  if(input<=0&&!perchee)continue
  if(ground&&Math.abs(py-pied)<1){
   const d=escLibre(p,py)-px
   if(d>1.6||d<-26)continue
   escSaisir(p,'entree');return true
  }
  if(!perchee&&(ground||vy<-420))continue
  // En l'air, elle prend la prise la plus proche de son bassin.
  let mieux=null,dm=perchee?60:19
  // À bout de souffle, elle ne se rattrape pas dans un dévers, seulement plus bas.
  for(let q=0;q<=p.n;q++){if(en.vide&&p.repere(ESC_BAS+p.S*q+4,12).angle>EN.tient)continue;const [x,y]=escSuivre(q,p),d=Math.hypot(x-px,y-py);if(d<dm){dm=d;mieux=q}}
  if(mieux===null)continue
  escSaisir(p,'cycle',mieux);return true
 }
 return false
}
function escMonter(dt,input){
 const p=esc.p,bas=esc.bas||ch.bas,aBout=en.vide&&!en.libre&&esc.clip==='cycle'&&!bas,force=!en.vide||esc.q>p.n-2||esc.seule,
  // À bout, elle s'arrête sur une prise paire : la main gauche est alors en haut, et la droite peut lâcher.
  paire=2*Math.ceil((esc.q-1e-6)/2),impaire=aBout&&paire<p.n&&paire-esc.q>1e-6,monte=(input>0||esc.haut||esc.seule)&&force||impaire,descend=bas&&!monte
 const d=escTemps(p,esc.q)
 // À bout, son bras droit pend. Dès qu'elle bouge, il revient à la roche.
 const pend=en.vide&&!en.libre&&esc.clip==='cycle'&&esc.repos>0
 if(pend){if(esc.mort<=0)esc.mortT=0;esc.mortT+=dt;esc.mort=Math.min(1,esc.mort+dt/.42)}else esc.mort=Math.max(0,esc.mort-dt/.2)
 // Un appui pendant un geste en cours attend un instant, puis part.
 esc.voeu=jumpRequest>0?.22:Math.max(0,esc.voeu-dt)
 if(esc.voeu>0&&esc.clip==='cycle'){esc.voeu=jumpRequest=0;if(input<0){escLacher(true);return}escBondir()}
 if(input<0&&esc.clip==='cycle'){escLacher(false);return}
 // Raph : à bout, trois secondes sans bouger et elle dévale le mur, de trois à quatre fois sa taille.
 if(en.vide&&!en.libre&&esc.clip==='cycle'&&esc.repos>EN.lache)escDevaler()
 jumpRequest=0
 if(esc.clip==='saut'){
  esc.t+=dt
  const b=esc.t-ESC_ELAN
  if(!esc.parti&&b>0){esc.parti=true;const o=esc.elan.A;escEclater(o.pres.bout,3);escEclater(o.fond.bout,2);fx('jump',.6)}
  if(!esc.tenu&&b>=ESC_PRIS){esc.tenu=true;escEclater(esc.elan.B.pres.main,4);fx('touch',.9)}
  if(esc.t>=ESC_SAUTE)Object.assign(esc,{clip:'cycle',q:esc.elan.but,t:0,elan:null})
 }else if(esc.clip==='derape'){
  const avant=esc.t;esc.t+=dt
  // Des éclats sous les mains et les pieds, plus nombreux tant qu'elle va vite.
  if(esc.t<ESC_DERAPE*.75&&Math.floor(avant*18)!==Math.floor(esc.t*18)){const o=esc.pose;escEclater(o.pres.main,1);if(!o.pres.pend||Math.random()<.4)escEclater(o.pres.bout,2)}
  if(Math.floor(avant*7)!==Math.floor(esc.t*7)&&esc.t<ESC_DERAPE*.7)fx('touch',.5)
  if(esc.t>=ESC_DERAPE){
   fx('touch',.9);en.libre=true
   Object.assign(esc,{clip:'cycle',q:esc.elan.but,t:0,repos:.01,elan:null})
   // Le sol était plus près : elle y pose les pieds.
   if(!esc.q)Object.assign(esc,{clip:'entree',t:1,sens:-1,clefs:escEntree(p)})
  }
 }else if(esc.clip!=='cycle'){
  if(descend)esc.sens=-1;else if(monte)esc.sens=1
  esc.t=clamp(esc.t+esc.sens*dt/(esc.clip==='entree'?ESC_ENTREE:ESC_SORTIE),0,1)
  if(esc.clip==='entree'){
   if(esc.t<=0){escPoser(true);return}
   if(esc.t>=1)Object.assign(esc,{clip:'cycle',q:0,t:0})
  }else{
   // Si l'on court déjà, le redressement s'écourte.
   if(esc.t>=(input>0?.9:1)){escPoser(false);return}
   if(esc.t<=0)Object.assign(esc,{clip:'cycle',q:p.n,t:0})
  }
 }else{
  const avant=esc.q,k=Math.floor(esc.q+1e-9),r=esc.q-k
  if(monte||descend){
   esc.sens=monte?1:-1;esc.repos=0
   if(monte&&esc.q>=p.n)Object.assign(esc,{clip:'sortie',t:0,clefs:escSortie(p)})
   else if(descend&&esc.q<=0)Object.assign(esc,{clip:'entree',t:1,clefs:escEntree(p)})
   else{if(monte)enDepense(enPente(p.S*Math.min(dt/d,p.n-esc.q),escAngle()),true);esc.q=clamp(esc.q+esc.sens*dt/d*(descend?ESC_DESCENTE:1),0,impaire?paire:p.n)}
  }else if(r>1e-6){
   // Touche relâchée : elle finit son geste, ou repose le pied si elle n'avait pas encore poussé.
   const but=r<.26||esc.sens<0&&r<.6?k:k+1
   esc.q+=Math.sign(but-esc.q)*Math.min(Math.abs(but-esc.q),dt/d*ESC_FIN)
  }else{esc.q=k;esc.repos+=dt}
  const a=avant-Math.floor(avant),b=esc.q-Math.floor(esc.q)
  if(esc.sens>0&&Math.floor(avant)===Math.floor(esc.q)){
   if(a<.5&&b>=.5)fx('touch',.22)            // le pied
   if(a<.9&&b>=.9)fx('touch',.5)             // la main
  }
 }
 escCorps(dt)
 // La pesanteur ne dépend pas de l'allure : soixante pas par seconde, toujours.
 esc.temps+=dt;esc.reste+=dt
 if(esc.reste>=1/60){esc.reste-=1/60;esc.pose=escViser();escPendre(esc.etoffes,esc.pose,esc.temps)}
}
// Elle n'est redessinée que d'une image à la suivante, comme une planche : dix par prise, huit par seconde à l'attente.
const escVue=()=>{const k=Math.floor(esc.q+1e-9),n=Math.round(ESC_IMAGES*escDense(esc.p,esc.q));return k+Math.floor((esc.q-k)*n+1e-6)/n}
function escHeroine(){
 const cle=esc.clip==='cycle'?esc.mort>0?'m'+Math.floor(esc.temps*24):esc.repos?'r'+Math.floor(esc.temps*8):'q'+escVue():['saut','derape'].includes(esc.clip)?'s'+Math.floor(esc.t*60):esc.clip+Math.round(esc.t*(esc.clip==='entree'?6:17))
 if(cle!==esc.image){
  esc.image=cle
  const o=esc.clip==='cycle'&&!esc.repos?escTenir(escVue()):escViser()
  // L'étoffe est accrochée à la pose dessinée, au pixel.
  const e={}
  for(const nom in ESC_ETOFFES){const a=escAttache(o,nom),b=esc.etoffes[nom][0];e[nom]=esc.etoffes[nom].map(([x,y])=>[x+a[0]-b[0],y+a[1]-b[1]])}
  esc.origine=escPeindre(o,e)
 }
 brutCadre(B().plans.jeu)
 g.drawImage(escToile,...esc.origine)
}
// ---- Le relief ----
const escHasard=graine=>()=>{graine=graine+0x6D2B79F5|0;let t=Math.imul(graine^graine>>>15,1|graine);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}
// Une face : de grands pans qui s'enchaînent, chacun brisé en facettes. Les dévers au milieu, jamais au pied ni au bord.
function escFace(h,x,y,haut,dur){
 const pts=[[x,y]];let X=x,Y=y,pan=82,reste=0,devers=h()<.5
 while(y-Y<haut-3){
  const fait=y-Y,bas=fait<38,bout=haut-fait<14
  if(reste<=0){
   // Un dévers, un répit, un dévers : la roche alterne, sans mesure régulière.
   devers=!bas&&!devers&&h()<.35+.65*dur
   reste=devers?26+h()*Math.min(60,haut*.4):20+h()*28
   pan=bas?75+h()*13:devers?107+h()*(6+11*dur):72+h()*21
  }
  const a=clamp(pan+(h()-.5)*20,70,bas?90:bout?98:125)
  const l=Math.min(3+h()*8,(haut-fait)/Math.sin(a*Math.PI/180))
  X+=l*Math.cos(a*Math.PI/180);Y-=l*Math.sin(a*Math.PI/180);reste-=l
  pts.push([X,Y])
 }
 pts[pts.length-1]=[Math.round(X),Math.round(y-haut)]
 return pts
}
// Hauteurs des faces, en pixels : ni égales, ni rangées. La première est courte, pour prendre la main.
// La dernière est le grand mur de Raph : onze fois sa taille, tout juste ce que permet une jauge pleine.
const ESC_FACES=[[70,20],[100,30],[55,25],[150,50],[45,20],[110,60],[336,16]]
const escEffort=p=>{let c=0;for(let q=0;q<p.n;q+=.5)c+=enPente(p.S/2,p.repere(ESC_BAS+p.S*q+4,12).angle);return c}
function escMontagne(graine){
 const h=escHasard(graine),blocs=[],bloc=(l,r,t,b,m='roc')=>blocs.push({l:Math.round(l),r:Math.round(r),t:Math.round(t),b:Math.round(b),m})
 const parois=[],replats=[]
 let x=0,y=0
 bloc(-1700,-1520,-500,600);bloc(-1520,0,0,600)
 ESC_FACES.forEach(([a,b],i)=>{
  const fin=i===ESC_FACES.length-1,tire=()=>escParoi(escFace(h,x,y,Math.round(a+h()*b),[0,.6,.8][i]??.4+h()*.6))
  let p=tire()
  if(fin)for(let n=0;n<60&&Math.abs(escEffort(p)-94)>4;n++)p=tire()
  parois.push(p)
  // Une rangée par pixel de haut : le corps du moteur sent le vrai relief.
  for(let v=p.pied-1;v>=p.haut;v--){const l=Math.round(p.bord(v+.5))*2;bloc(l,l+60,2*v,2*v+2,'face')}
  // Un replat en pente douce, montant ou descendant, bosselé : de basses marches que l'on passe en marchant.
  const [ex]=p.point(p.L),creux=Math.ceil(Math.max(...p.points.map(q=>q[0]))),plein=creux+30,large=Math.round(plein-ex+(fin?170:36+h()*h()*190)),marches=[[ex,p.haut]]
  let u=plein,e=0
  const pente=fin?0:(h()-.38)*.5
  while(u<ex+large-42){marches.push([Math.round(u),p.haut-Math.round(e)]);const l=5+h()*13;u+=l;e+=clamp(l*pente+(h()-.5)*2,-3,3)}
  const sol=marches[marches.length-1][1]
  marches.push([ex+large,sol]);replats.push({marches,plein:creux,haut:p.haut})
  for(let j=0;j+1<marches.length;j++)bloc(2*marches[j][0],2*marches[j+1][0],2*marches[j][1],2*Math.max(p.haut,marches[j][1])+40)
  x=ex+large;y=sol
 })
 bloc(2*x,2*x+180,2*y-300,2*y+40)
 return {blocs,parois,replats,l:-40,r:x+90,t:y-150,b:0,fin:[x,y]}
}
// La roche, peinte une fois. Des éclats penchés près du bord, un ton calme au cœur ; clairs vers le ciel, sombres sous les dévers.
function escRoche(m){
 const L=Math.round(m.r-m.l),H=Math.round(m.b-m.t),a=chToile(L,H),c=a.getContext('2d'),im=c.createImageData(L,H)
 const plein=new Uint8Array(L*H),col=(X,a,b)=>{const x=X-m.l;if(x>=0&&x<L)for(let y=Math.max(0,a-m.t);y<Math.min(H,b-m.t);y++)plein[y*L+x]=1}
 for(const p of m.parois)for(let v=p.haut;v<p.pied;v++){
  const g0=Math.round(p.bord(v+.5)),d=Math.max(...p.points.map(q=>q[0]))
  for(let X=g0;X<d;X++)plein[(v-m.t)*L+X-m.l]=1
 }
 for(const {marches,plein:k,haut} of m.replats)for(let j=0;j+1<marches.length;j++)for(let X=marches[j][0];X<marches[j+1][0];X++)col(X,marches[j][1],X<k?haut+1:0)
 for(let X=m.fin[0];X<m.r;X++)col(X,m.t,0)
 // Sous une face couchée, la roche continue jusqu'en bas.
 for(const p of m.parois)for(let X=Math.floor(p.point(0)[0])-1;X<=Math.max(...p.points.map(q=>q[0]));X++)col(X,p.pied,0)
 // Distance à l'air, en deux passes : le détail reste au contour.
 const D=new Float32Array(L*H)
 for(let y=0;y<H;y++)for(let x=0;x<L;x++){const i=y*L+x;D[i]=plein[i]?Math.min(x?D[i-1]+1:99,y?D[i-L]+1:99,x&&y?D[i-L-1]+1.4:99,y&&x<L-1?D[i-L+1]+1.4:99):0}
 for(let y=H-1;y>=0;y--)for(let x=L-1;x>=0;x--){const i=y*L+x;if(plein[i])D[i]=Math.min(D[i],x<L-1?D[i+1]+1:99,y<H-1?D[i+L]+1:99,x<L-1&&y<H-1?D[i+L+1]+1.4:99,x&&y<H-1?D[i+L-1]+1.4:99)}
 const G=esc.graine*31+7,brut=(i,j,k)=>{let t=Math.imul(i*374761393+j*668265263+k*974711+G|0,1274126177);t=Math.imul(t^t>>>13,1103515245);return ((t^t>>>16)>>>0)/4294967296}
 // Éclats : chaque point appartient au centre le plus proche, dans un repère penché. Son ton suit l'orientation de l'éclat.
 const eclat=(X,Y,l,h,k)=>{
  const u=(X+Y*.35)/l,v=(Y-X*.22)/h,i0=Math.floor(u),j0=Math.floor(v);let a=9,b=9,ton=0,du=0,dv=0
  for(let i=i0-1;i<=i0+1;i++)for(let j=j0-1;j<=j0+1;j++){
   const x=i+brut(i,j,k)-u,y=j+brut(i,j,k+1)-v,d=Math.abs(x)*.8+Math.abs(y)+.25*Math.hypot(x,y)
   if(d<a){b=a;a=d;ton=brut(i,j,k+2);du=x;dv=y}else if(d<b)b=d
  }
  return {ton,bord:b-a,du,dv}
 }
 const rvb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16))
 const TONS=['#4f596a','#586274','#626d7f','#6d788a','#7b8697','#8d98a7'].map(rvb),CLAIR=rvb('#b9c3ce'),BORD=rvb('#8a95a4'),SOUS=rvb('#39424f'),NEIGE=rvb('#f4f7f9'),NEIGE2=rvb('#cfd8e0')
 const met=(x,y,t)=>{if(x>=0&&x<L&&y>=0&&y<H)im.data.set([...t,255],(y*L+x)*4)}
 for(let y=0;y<H;y++){
  const Y=y+m.t
  for(let x=0;x<L;x++){
   const i=y*L+x
   if(!plein[i])continue
   const d=D[i],X=x+m.l,grand=eclat(X,Y,30,19,1),petit=d<26?eclat(X,Y,11,8,5):null
   let n=2+(grand.ton-.5)*2.4*clamp(1.25-d/70,.18,1)
   if(petit)n+=(petit.ton-.5)*1.7*clamp(1.2-d/26,0,1)
   if(grand.bord<.055&&d<60)n-=1                               // fente entre deux grands éclats
   else if(grand.bord<.13&&grand.dv>0&&d<44)n+=.9              // arête éclairée
   n-=clamp((d-30)/60,0,1)*1.1
   // Ce qui surplombe le vide est à l'ombre ; ce qui regarde le ciel prend la lumière.
   const vide=(dx,dy)=>{const q=(y+dy)*L+x+dx;return x+dx>=0&&y+dy>=0&&x+dx<L&&y+dy<H&&!plein[q]}
   let sous=0,ciel=0
   for(let k=1;k<=7;k++){if(vide(-Math.ceil(k*.4),k))sous=sous||8-k;if(vide(-Math.ceil(k*.5),-k))ciel=ciel||8-k}
   if(sous>ciel)n-=sous*.32;else if(ciel>sous&&d<6)n+=ciel*.16
   let t=TONS[clamp(Math.round(n),0,5)]
   if(d<=1)t=sous>ciel?SOUS:ciel>4?CLAIR:BORD
   met(x,y,t)
  }
 }
 for(const {marches:r} of m.replats)for(let j=0;j+1<r.length;j++)for(let X=r[j][0];X<r[j+1][0];X++){
  const y=r[j][1],e=2+Math.round(1.6*brut(X>>2,y,9))
  for(let v=y;v<y+e;v++)met(X-m.l,v-m.t,v<y+e-1?NEIGE:NEIGE2)
 }
 c.putImageData(im,0,0)
 return a
}
function escDecor(){
 const m=esc.montagne
 brutCadre(B().plans.jeu)
 const [ox,oy]=[-brutX,-brutY],sx=clamp(Math.floor(ox-m.l),0,esc.roche.width-1),sy=clamp(Math.floor(oy-m.t),0,esc.roche.height-1)
 const w=Math.min(brutL+2,esc.roche.width-sx),h=Math.min(brutH+2,esc.roche.height-sy)
 g.drawImage(esc.roche,sx,sy,w,h,m.l+sx,m.t+sy,w,h)
 brutRect(-900,0,m.r+900,300,'#4f596a');brutRect(-900,0,900,2,'#f4f7f9');brutRect(-900,2,900,1,'#cfd8e0')
 brutRect(-900,-250,140,250,'#4f596a');brutRect(m.r-1,m.t,400,-m.t,'#4f596a')
}
function escNouvelle(graine){
 esc.graine=graine;esc.p=null
 const m=esc.montagne=escMontagne(graine)
 esc.parois=m.parois;esc.roche=escRoche(m);ch.sols=m.blocs
 ch.lieux=[{id:'essai',nom:'Escalade',l:-1800,r:2*m.r,t:2*m.t-400,b:700}]
 enPlein();chRecommencer()
}
// Changer de montagne, et de façon de reprendre son souffle, sans clavier.
function escBoutons(){
 const style=document.createElement('style'),d=document.createElement('div')
 style.textContent=`#escChoix{position:fixed;z-index:5;top:max(10px,env(safe-area-inset-top));left:max(12px,env(safe-area-inset-left));display:flex;flex-wrap:wrap;gap:6px;font:600 14px system-ui,sans-serif}
#escChoix button{min-height:40px;padding:0 12px;border:1px solid #4f5b6b;border-radius:3px;background:#f3f6f7;color:#273142;font:inherit;touch-action:manipulation}
#escChoix button[aria-pressed=true]{background:#273142;color:#f3f6f7}
`
 d.id='escChoix'
 const bouton=(texte,agir)=>{const b=document.createElement('button');b.type='button';b.textContent=texte;b.onclick=()=>{agir();b.blur()};d.append(b);return b}
 bouton('Autre montagne',()=>escNouvelle(1+Math.floor(Math.random()*1e6)))
 const choix=Object.entries(EN_MODES).map(([m,nom])=>[m,bouton(nom,()=>choisir(m))])
 const choisir=m=>{en.mode=m;enPlein();for(const [n,b] of choix)b.setAttribute('aria-pressed',n===m)}
 choisir(en.mode)
 document.head.append(style);document.body.append(d)
 const bas=$('chAgir');if(bas){bas.textContent='↓';bas.setAttribute('aria-label','Descendre')}
}
function escaladeInit(){
 if(!ESCALADE)return
 document.title='S1LLAGE • Escalade, essai'
 for(const k of ['decors','elements','ennemis','vides','cadrages','combats','portes'])ch[k]=[]
 ch.depart=[-150,0]
 Object.assign(VDATA.lieu,{vides:[],eau:5000,filet:900})
 valleeCull=x=>{blocks.length=0;for(const b of vTous)if(b.r>x-520&&b.l<x+520&&b.b>py-420&&b.t<py+700)blocks.push(b)}
 const suite=tick
 tick=dt=>{
  esc.refus=Math.max(0,esc.refus-dt);enTic(dt);esc.ecart=esc.p?0:esc.ecart*Math.exp(-dt*9)
  for(const e of esc.eclats){e.t+=dt;e.vy+=260*dt;e.x+=e.vx*dt;e.y+=e.vy*dt}
  if(esc.eclats.length)esc.eclats=esc.eclats.filter(e=>e.t<.8)
  const input=Math.sign(direction()),libre=()=>!esc.p&&!esc.refus&&!vault&&mode!=='dash'&&mode!=='dodge'
  if(libre())escChercher(input)
  if(!esc.p){suite(dt);if(libre()&&ground&&input>0)escChercher(input);return}
  vTemps+=dt;ch.t+=dt;t+=dt
  escMonter(dt,input)
  if(esc.p||ground){valleeCull(px);chCamera(dt)}
 }
 const cadre=chCamera
 // Sur la roche, la caméra suit le corps en douceur et montre surtout ce qui vient. Le bord droit du monde recule.
 chCamera=dt=>{
  const g0=ground
  if(esc.p&&dt!==undefined){ground=false;wall=1}
  cadre(dt)
  if(esc.p&&dt!==undefined){wall=0;ground=g0}
  cam=px+esc.ecart
 }
 render=()=>{
  renderHud();g.globalAlpha=1;g.imageSmoothingEnabled=false
  chFond();escDecor()
  if(esc.eclats.length){brutCadre(B().plans.jeu);for(const e of esc.eclats)brutRect(e.x,e.y,1,1,e.c)}
  px+=esc.ecart;if(esc.p)escHeroine();else brutHeroine()
  enDessiner();px-=esc.ecart
  g.setTransform(1,0,0,1,0,0);renderHints()
 }
 const reprise=chReprendre
 resetRoom=()=>{esc.p=null;enPlein();reprise()}
 $('reset').onclick=()=>{resetRoom();$('reset').blur()}
 // Sur la roche, ↑ grimpe au lieu de sauter. Espace saute toujours.
 const HAUTS=['ArrowUp','KeyW','KeyZ'],BAS=['ArrowDown','KeyS']
 window.addEventListener('keydown',e=>{
  if(HAUTS.includes(e.code)){esc.haut=true;if(esc.p){e.preventDefault();e.stopImmediatePropagation()}}
  if(BAS.includes(e.code))esc.bas=true
  if(e.code==='KeyN'&&!e.ctrlKey&&!e.metaKey&&!e.altKey){e.stopImmediatePropagation();if(!e.repeat)escNouvelle(1+Math.floor(Math.random()*1e6))}
 },true)
 window.addEventListener('keyup',e=>{if(HAUTS.includes(e.code))esc.haut=false;if(BAS.includes(e.code))esc.bas=false},true)
 window.addEventListener('blur',()=>{esc.haut=esc.bas=false})
 const manette=valleePadExtras;let actif=false
 valleePadExtras=gp=>{
  manette(gp)
  const v=gp.axes[1]||0,h=v<-.45||gp.buttons[12]?.pressed,b=v>.45||gp.buttons[13]?.pressed
  if(h||b||actif){esc.haut=!!h;esc.bas=!!b;actif=h||b}
 }
 vEveils.clear();escNouvelle(Number(VQ.get('graine'))||1+Math.floor(Math.random()*1e6))
 enInit();escBoutons()
 window.escalade=esc
}
