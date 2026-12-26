// ---- Le Bastion « Tôle de la ligne » · ?vallee&jeu&chapitre&peint ----------------------------
// Il garde la rive de l'Arche dans le monde peint. Absent des blocs gris. « &lieu=rive » commence devant lui.
// Poses : chapitre/peindre_bastion.py, d'après les trois planches de Raph. Gestes et durées : ceux de bastion.js (V68),
// agrandis de 14 %, car il fait maintenant la hauteur de l'héroïne. Les câbles, eux, ne sont pas dessinés d'avance :
// ce sont des chaînes de points qui pèsent, frottent dans la neige, se tendent, fouettent et prennent le vent.
const LIGNE=PEINT
// Barème de Raph (25 décembre 2026, à l'essai) : elle a 7 points de vie et retire 1 par coup ; il en a 13, retire 2 avec sa charge et 1 sinon.
const LI={vie:13,aplomb:4,coeurs:7,degats:{charge:2},marche:108,ronde:40,ruee:460,course:470,elan:170,rappel:[5,8],loin:.66,pas:1.14,zone:null,sol:0,depart:0}
const LI_REPOS={pilon:2.8,poussee:2.1,charge:4.8,balayage:2.4}
// Zones qui blessent : centre, rayon, épaisseur, angles, tracé et effacement (ms). Celles de bastion.js, à l'échelle.
const LI_ARCS={
 pilon:{cx:30,cy:-48,R:71,w:25,a0:-118,a1:74,trace:60,fin:170},
 poussee:{cx:39,cy:-30,R:34,w:14,a0:-75,a1:75,trace:60,fin:130},
 balayage:{cx:11,cy:-73,R:91,w:18,a0:130,a1:36,trace:90,fin:160},
 revers:{cx:26,cy:-46,R:64,w:20,a0:62,a1:-104,trace:80,fin:170}
}
const li={etat:'non'}
let liCables=[],liGrains=[],liArcs=[],liData=null
const liHasard=(a,b)=>a+Math.random()*(b-a)
// ---- Câbles ----------------------------------------------------------------------------------
// Tout compte ici en pixels de l'image. Pas fixe de 1/240 s : le même câble bouge pareil sur toutes les machines.
const LI_H=1/240,LI_G=300
class LiCable{
 constructor(o){Object.assign(this,{seg:2,raide:.5,vent:14,frein:.992,bout:'brins',...o});this.p=null}
 poser(x,y,sens,sol){
  // Au départ, il pend puis s'étale derrière la machine.
  this.p=Array.from({length:this.n},(_,i)=>{const d=i*this.seg,h=Math.min(d,Math.max(0,sol-y)),X=x-sens*(d-h+h*.15),Y=y+h;return {x:X,y:Y,u:X,v:Y,rx:Math.round(X),ry:Math.round(Y)}})
 }
 pas(x,y,sens,sol,t){
  const p=this.p,h2=LI_H*LI_H,q=.5+.3*Math.sin(t*.9)+.2*Math.sin(t*2.3+1.3)
  for(let i=1;i<p.length;i++){
   const a=p[i];let dx=(a.x-a.u)*this.frein,dy=(a.y-a.v)*this.frein
   // Couché, il est à l'abri du vent et la neige le retient ; un câble presque immobile s'arrête pour de bon.
   const couche=a.y>=sol-.6
   if(couche){dx*=.93;if(Math.abs(dx)<.0035)dx=0}
   const k=clamp((sol-a.y)/12,0,1)
   a.u=a.x;a.v=a.y;a.x+=dx-(couche?0:this.vent*q*k*(1+.5*Math.sin(t*5.1+i*.7))*h2);a.y+=dy+LI_G*h2
  }
  // Une attache rigide : les premiers points gardent leur direction, comme une gaine sertie.
  if(this.gaine)for(let i=1;i<=this.gaine.length;i++){const [gx,gy]=this.gaine[i-1],k=.35/i;p[i].x+=(x+sens*gx-p[i].x)*k;p[i].y+=(y+gy-p[i].y)*k}
  for(let r=0;r<10;r++){
   p[0].x=x;p[0].y=y
   for(let i=1;i<p.length;i++){
    const a=p[i-1],b=p[i],dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||.001,e=(d-this.seg)/d,wa=i===1?0:.5,wb=1-wa
    a.x+=dx*e*wa;a.y+=dy*e*wa;b.x-=dx*e*wb;b.y-=dy*e*wb
    // Il refuse les plis serrés.
    if(i>1){const c=p[i-2],ex=b.x-c.x,ey=b.y-c.y,f=Math.hypot(ex,ey)||.001,m=this.seg*1.72;if(f<m){const s=(m-f)/f*.5*this.raide;if(i>2){c.x-=ex*s;c.y-=ey*s}b.x+=ex*s;b.y+=ey*s}}
    if(b.y>sol)b.y=sol
   }
  }
  // Adhérence : posé sur la neige, un point ne repart que si l'on tire assez fort.
  for(let i=2;i<p.length;i++){const a=p[i];if(a.y>sol-.35&&Math.abs(a.x-a.u)<.03){a.x=a.u;if(sol-a.y<.2)a.y=a.v=sol}}
  p[0].x=p[0].u=x;p[0].y=p[0].v=y
  for(let i=1;i<p.length;i++){ // aucun point ne file plus vite qu'un vrai câble
   const a=p[i],dx=a.x-a.u,dy=a.y-a.v,d=Math.hypot(dx,dy);if(d>2.4){a.u=a.x-dx*2.4/d;a.v=a.y-dy*2.4/d}
  }
 }
 // Un pixel ne change que si le point l'a franchement quitté : rien ne grésille au repos.
 fixer(){for(const a of this.p){if(Math.abs(a.x-a.rx)>.66)a.rx=Math.round(a.x);if(Math.abs(a.y-a.ry)>.66)a.ry=Math.round(a.y)}}
 get fin(){return this.p[this.p.length-1]}
 dessiner(sol){
  const p=this.p,vu=new Set()
  const point=(x,y,c)=>{y=Math.min(y,sol);const k=x*4096+y;if(vu.has(k))return;vu.add(k);brutRect(x,y-1,1,1,c)}
  const z=p[p.length-1],w=p[p.length-3],s=Math.sign(z.x-w.x)||1,couche=Math.abs(z.x-w.x)>=Math.abs(z.y-w.y),b=Math.sign(z.y-w.y)||1
  // Le bout d'abord : une fiche de laiton, ou des brins de cuivre à nu.
  if(this.bout==='fiche'){
   for(const [u,v] of couche?[[0,0],[1,0],[0,-1],[1,-1]]:[[0,0],[1,0],[0,b],[1,b]])point(z.rx+u*s,z.ry+v,v<0?'#a9c0b5':'#8fa9a0')
   if(couche)point(z.rx+2*s,z.ry,'#b9793f');else point(z.rx,z.ry+2*b,'#b9793f')
  }else if(this.bout==='brins'){
   for(const [u,v] of couche?[[1,0],[2,-1]]:[[0,b],[s,2*b]])point(z.rx+u*(couche?s:1),z.ry+v,'#b9793f')
  }
  for(let i=1;i<p.length;i++){
   let x=p[i-1].rx,y=p[i-1].ry;const X=p[i].rx,Y=p[i].ry,dx=Math.abs(X-x),dy=Math.abs(Y-y),sx=X>x?1:-1,sy=Y>y?1:-1;let e=dx-dy
   for(let n=0;n<40;n++){point(x,y,this.c);if(x===X&&y===Y)break;const f=2*e;if(f>-dy){e-=dy;x+=sx}if(f<dx){e+=dx;y+=sy}}
  }
 }
}
// ---- La machine ------------------------------------------------------------------------------
const liSuite=()=>liData.gestes[li.geste]
const liPose=()=>liSuite()[Math.min(li.k,liSuite().length-1)]
const liRole=()=>li.etat==='tour'?'':liPose()[2]
const liImage=()=>liPose()[0]
const liInfo=()=>liData.images[liImage()]
const liVers=()=>Math.sign(px-li.x)||li.face
function liJouer(nom,k=0){li.geste=nom;li.k=k;li.t=0}
function liBoite(q){const [a,b,c,d]=q.map(v=>v*2),y=LI.sol;return li.face>0?{l:li.x+a,r:li.x+c,t:y+b,b:y+d}:{l:li.x-c,r:li.x-a,t:y+b,b:y+d}}
const liExpose=()=>li.etat==='bris'?liRole()==='down':li.etat==='agit'&&liRole()==='open'
const liGarde=()=>li.etat==='blocage'||li.etat==='agit'&&(li.geste==='ruee'||['revers','charge'].includes(li.geste)&&liRole()==='tell')||li.etat==='garde'&&(li.geste==='gardeTiens'||li.geste==='gardeIn'&&li.k>=3||li.geste==='gardeOut'&&li.k<4)
const liBorner=x=>clamp(x,LI.zone.l+50,LI.zone.r-50)
function liRecommencer(){
 Object.assign(li,{etat:'ronde',x:LI.depart,face:-1,vie:LI.vie,reste:LI.vie,retard:0,touche:-1,attente:1.2,pression:[],coups:[],vus:new Set(),
  horloge:0,recharge:{},dernier:'',gardeA:-99,aplomb:0,gardeFin:0,blocs:0,phase:0,marche:0,v:0,parcouru:0,glisse:0,tourne:0,apres:null,suite:null,alerte:0,mal:null,vuVie:0,course:0,rappel:0,loin:0,frappe:false,eclat:3,allume:0})
 liJouer('repos');liArcs=[];liGrains=[]
 const a=liInfo();for(const c of liCables)c.poser(li.x/2+li.face*a[c.ou][0],LI.sol/2+a[c.ou][1],li.face,LI.sol/2)
 for(let i=0;i<360;i++)liTirer(LI_H)
}
function liNeige(x,n,sens,force=1){for(let i=0;i<n;i++)liGrains.push({x:x+liHasard(-7,7),y:LI.sol-1,vx:(sens||(Math.random()<.5?-1:1))*liHasard(15,85)*force,vy:-liHasard(15,75)*force,t:0,vie:liHasard(.3,.65),c:Math.random()<.6?'#f3f7f5':'#cbd8d8',g:260})}
function liEtincelles(x,y,n,force=1){for(let i=0;i<n;i++)liGrains.push({x,y,vx:liHasard(-90,90)*force,vy:-liHasard(20,130)*force,t:0,vie:liHasard(.12,.4),c:Math.random()<.5?'#ffe6ae':'#e0a14c',g:420,vif:1})}
function liEclats(n){for(let i=0;i<n;i++)liGrains.push({x:li.x+liHasard(-30,20),y:LI.sol-liHasard(10,45),vx:liHasard(-130,130),vy:-liHasard(40,190),t:0,vie:liHasard(.4,.9),c:['#4a7068','#355550','#9a4a42','#8fa9a0'][i%4],g:560})}
// Se tourner prend du temps : il passe de profil à profil, et ses câbles suivent.
function liTourner(apres){li.etat='tour';liJouer('tour');li.moitie=0;li.apres=apres}
function liAttaquer(nom){
 if(liVers()!==li.face)return liTourner(()=>liAttaquer(nom))
 li.etat='agit';liJouer(nom);li.dernier=nom;li.recharge[nom]=li.horloge;li.frappe=false
 if(nom==='charge'){li.rappel=liHasard(...LI.rappel);li.parcouru=0;li.v=0;li.course=Math.max(LI.course,Math.abs(px-li.x)+LI.elan);bossSound('growl',.5)}
 else bossSound(nom==='pilon'?'rumble':'glint',.36)
}
function liObserver(pause){li.etat='observe';liJouer('repos');li.attente=pause??liHasard(.4,.8)}
function liEnGarde(){li.etat='garde';liJouer('gardeIn');li.blocs=0;li.gardeA=li.horloge;li.gardeFin=li.horloge+liHasard(.9,1.5)}
// Raph : prendre trop ses distances le fait charger, à un peu moins des trois quarts de la zone de combat.
const liTropLoin=()=>Math.abs(px-li.x)>(LI.zone.r-LI.zone.l)*LI.loin&&li.horloge-(li.recharge.charge??-99)>1.6
const liChargeDue=()=>li.suite||liTropLoin()||li.horloge-(li.recharge.charge??-99)>li.rappel
function liDecider(){
 const d=Math.abs(px-li.x)
 // La charge ouvre le combat et revient toujours, même face à une joueuse qui reste collée : il recule d'abord pour prendre son élan.
 if(liChargeDue()){
  li.suite=null
  if(d<LI.elan&&liVers()===li.face&&liBorner(li.x-li.face*50)===li.x-li.face*50){li.etat='recul';li.recul=.45;liJouer('marche',li.k);return}
  return liAttaquer('charge')
 }
 const pret=n=>li.horloge-(li.recharge[n]??-99)>(n==='charge'&&d>=225?3:LI_REPOS[n]),
  choix=d<105?[['poussee',d<70?3.2:1.6],['balayage',2.6],['pilon',.6]]:d<225?[['pilon',3],['marche',1.2],['charge',d>140?2:0],['balayage',d<136?.8:0]]:[['marche',2],['charge',2.4]]
 const poids=([n,v])=>n==='marche'?v:!pret(n)?0:n===li.dernier?v*.3:v,total=choix.reduce((a,c)=>a+poids(c),0)
 let x=Math.random()*total
 if(total>0)for(const c of choix)if((x-=poids(c))<0){
  if(c[0]!=='marche')return liAttaquer(c[0])
  li.etat='marche';li.marche=liHasard(.5,1.1);liJouer('marche',li.k);return
 }
 liObserver(.3)
}
// Reculer sans quitter l'héroïne des yeux : la même marche, déroulée à l'envers.
function liReculer(v,dt){
 const x=li.x;li.x=liBorner(li.x-li.face*v*dt);const f=Math.abs(li.x-x)
 li.phase=(li.phase-f/2/16.67+1)%1;li.geste='marche';li.t=0;li.k=Math.floor(li.phase*16)
 if(Math.random()<dt*9)liNeige(li.x+li.face*20,1,li.face,.5)
 return f>.01
}
// Avancer d'un pas : l'image vient de la distance parcourue, le pied posé ne glisse pas.
function liMarcher(v,dt){
 const x=li.x;li.x=liBorner(li.x+li.face*v*dt)
 const avant=li.phase;li.phase=(li.phase+Math.abs(li.x-x)/2/16.67)%1
 li.geste='marche';li.t=0;li.k=Math.floor(li.phase*16)
 for(const f of [.4,.65,.9])if(avant<f!==li.phase<f&&li.phase>=f&&li.phase-f<.2)liNeige(li.x+li.face*(f===.4?-14:f===.9?14:-40),2,-li.face,.45)
 return li.x!==x
}
function liTic(dt){
 li.horloge+=dt
 if(li.touche>=0&&(li.touche+=dt)>.18)li.touche=-1
 if(li.vuVie>0)li.vuVie-=dt
 if(li.retard>0)li.retard-=dt;else li.reste+=(li.vie-li.reste)*(1-Math.exp(-dt*5))
 const d=Math.abs(px-li.x),pres_=py>LI.sol-150&&py<LI.sol+20&&px>LI.zone.l-60&&px<LI.zone.r+60,vivant=li.etat!=='mort'
 // Un corps massif : au sol, il repousse doucement l'héroïne. On peut toujours sauter par-dessus.
 if(vivant&&ground&&Math.abs(py-LI.sol)<4){const r=46-d;if(r>0)moveX((Math.sign(px-li.x)||-li.face)*Math.min(r,260*dt),BODY)}
 if(mode==='attack'&&attackCount!==li.vuCoup){li.vuCoup=attackCount;if(d<140)li.pression.push(li.horloge)}
 li.pression=li.pression.filter(t=>li.horloge-t<1.6);li.coups=li.coups.filter(t=>li.horloge-t<1.6)
 // Il renonce quand elle quitte la rive.
 if(vivant&&li.etat==='observe'){li.loin=pres_?0:li.loin+dt;if(li.loin>1.6){li.etat='ronde';li.attente=.6;li.loin=0}}
 // Fil du geste.
 const enPas=li.geste==='marche',avant=li.k,s=liSuite();let fini=false
 if(!enPas&&li.etat!=='tour'){
  li.t+=dt*1000
  while(li.k<s.length&&li.t>=s[li.k][1]){li.t-=s[li.k][1];li.k++}
  if(li.k>=s.length){if(['repos','gardeTiens','ruee'].includes(li.geste))li.k=0;else{li.k=s.length-1;fini=true}}
 }
 const role=liRole(),passe=avant!==li.k?s[avant]?.[2]:role
 if(li.etat==='tour'){
  li.t+=dt*1000
  const n=Math.min(5,Math.floor(li.t/38)),q=n<3?n:5-n
  if(n>=3&&!li.moitie){li.moitie=1;li.face*=-1;liNeige(li.x,3,0,.5)}
  li.k=q
  if(li.t>=228){const f=li.apres;li.apres=null;liObserver(.2);f?.()}
 }else if(li.etat==='ronde'){
  if(li.attente>0){if(li.geste!=='repos')liJouer('repos');li.attente-=dt}
  else if(!liMarcher(LI.ronde,dt)||(li.x-LI.ronder[li.face>0?1:0])*li.face>=0){liTourner(()=>{li.etat='ronde';li.attente=0});}
  else if(Math.random()<dt*.12)li.attente=liHasard(.8,1.8)
  if(li.etat==='ronde'&&pres_&&d<(li.alerte?800:340)){bossSound('growl',.45);li.entree=li.alerte?li.entree:Math.sign(px-li.x);li.alerte=li.horloge;const f=()=>liObserver(.8);liVers()!==li.face?liTourner(f):f()}
 }else if(li.etat==='observe'){
  if(liVers()!==li.face){if((li.tourne+=dt)>.24){li.tourne=0;const r=li.attente;liTourner(()=>liObserver(Math.max(.15,r-.4)))}}
  else{
   li.tourne=0
   if(pres_&&liTropLoin())liAttaquer('charge')
   // Une charge due passe avant la garde : sinon, frapper sans cesse suffisait à l'empêcher.
   else if(pres_&&liChargeDue()&&li.attente<.35)liDecider()
   else if((li.pression.length>=2||li.coups.length>=2)&&d<148&&li.horloge-li.gardeA>3)liEnGarde()
   else if((li.attente-=dt)<=0)pres_?liDecider():li.attente=.2
  }
 }else if(li.etat==='marche'){
  const bouge=liMarcher(LI.marche,dt)
  if(liTropLoin())liAttaquer('charge')
  else if((li.marche-=dt)<=0||d<125||!bouge||liVers()!==li.face)liObserver(.12)
 }else if(li.etat==='recul'){
  if(!liReculer(200,dt)||(li.recul-=dt)<=0)liAttaquer('charge')
 }else if(li.etat==='garde'){
  if(li.geste==='gardeIn'&&fini)liJouer('gardeTiens')
  else if(li.geste==='gardeTiens'&&li.horloge>li.gardeFin)liJouer('gardeOut')
  else if(li.geste==='gardeOut'&&fini)d<91&&li.horloge-(li.recharge.poussee??-99)>1?liAttaquer('poussee'):liObserver(.2)
 }else if(li.etat==='blocage'){if(fini){li.etat='garde';liJouer('gardeTiens')}}
 else if(li.etat==='degats'){li.x=liBorner(li.x-li.face*28*dt);if(fini)liObserver(.15)}
 else if(li.etat==='bris'){if(fini)liObserver(.3)}
 else if(li.etat==='agit')liAgir(dt,role,passe,fini)
 else if(li.etat==='mort'){
  if(avant!==li.k&&li.k===Math.floor(s.length*.62)){liEclats(12);liNeige(li.x,14,0);bossSound('slam',.6)}
  if(!fini&&Math.random()<dt*9)liEtincelles(li.x+liHasard(-26,10),LI.sol-liHasard(6,30),3)
  // Sa carcasse reste : vaincu, il le demeure jusqu'à une nouvelle partie.
  return
 }
 // Coups portés, une seule fois par attaque.
 if(li.etat==='agit'&&!li.frappe){
  const b=playerBox();let bon=liArcs.some(a=>a.t*1000<a.trace+a.fin*.5&&liArcTouche(a,b))
  if(li.geste==='ruee'||li.geste==='frein'&&liRole()==='brake'&&li.glisse>150)bon=bon||overlap(liBoite(liInfo().corps),b)
  // De tout près, c'est le bouclier lui-même qui la cueille, pas l'arc devant lui.
  if(li.geste==='revers'&&liRole()==='hit')bon=bon||overlap(liBoite(liInfo().bouclier),b)||overlap(liBoite(liInfo().corps),b)&&(px-li.x)*li.face>0
  if(bon){
   li.frappe=true;const h=hearts,g_=li.dernier;hurtPlayer(li.x,'Bastion · '+g_,g_==='charge'?'charge':g_==='poussee'||g_==='revers'?'poussée':'blessure')
   if(hearts<h){hearts=Math.max(0,h-(LI.degats[g_]||1));if(!hearts)downTime=1.1;liBlesser(h-hearts)}
   if(hearts<h&&(g_==='poussee'||g_==='charge'))vx=Math.sign(px-li.x||li.face)*(g_==='charge'?380:340)
   // Le revers la soulève : elle retombe à distance.
   if(hearts<h&&g_==='revers'){vx=(Math.sign(px-li.x)||li.face)*210;vy=-560;ground=false}
  }
 }
 liRecevoir()
}
function liAgir(dt,role,passe,fini){
 // Le corps suit son coup : un court élan pendant l'impact.
 if(role==='hit')li.x=liBorner(li.x+li.face*{pilon:12/45,poussee:22/170,balayage:18/175,revers:16/200}[li.geste]*dt*1000)
 if(li.geste==='charge'){
  if(Math.random()<dt*10)liNeige(li.x-li.face*40,1,-li.face,.8)
  if(fini){liJouer('ruee');li.devant=(px-li.x)*li.face>0;bossSound('rush',.7);liNeige(li.x-li.face*30,9,-li.face,1.3);return}
 }else if(li.geste==='ruee'){
  li.v=Math.min(LI.ruee,li.v+1600*dt);const x=li.x;li.x=liBorner(x+li.face*li.v*dt);const f=Math.abs(li.x-x)
  li.parcouru+=f;li.phase=(li.phase+f/2/26.7)%1;li.k=Math.floor(li.phase*8);li.t=0
  if(Math.random()<dt*34)liNeige(li.x-li.face*34,1,-li.face,1.2)
  if(li.parcouru>li.course||li.devant&&(li.x-px)*li.face>LI.elan||f<.01){liJouer('frein');li.glisse=li.v*.6;liNeige(li.x+li.face*36,10,li.face,1.2);bossSound('wave',.4)}
  return
 }else if(li.geste==='frein'&&role==='brake'){
  li.glisse*=Math.exp(-dt*7);li.x=liBorner(li.x+li.face*li.glisse*dt)
  if(li.glisse>40&&Math.random()<dt*40)liNeige(li.x+li.face*36,1,li.face)
 }
 if(role==='hit'&&passe!=='hit'){
  liArcs.push({...LI_ARCS[li.geste],face:li.face,t:0})
  if(li.geste==='pilon'){
   const x=li.x+li.face*50
   feedback('sol',x,LI.sol,li.face,'Bastion','sol',0,'pilon','pierre');bossSound('slam',.85);liNeige(x,16,0,1.5);liEtincelles(x,LI.sol-4,7,1.1)
  }else{bossSound(li.geste==='balayage'?'spin':'swish',.7);liNeige(li.x+li.face*30,5,li.face)}
 }
 if(role==='open'&&passe!=='open')bossSound('glint',.22)
 // Revers évité : emporté par son élan, il s'ouvre. C'est la récompense d'avoir lâché l'attaque à temps.
 // Une poussée qui porte lui ouvre du champ : il enchaîne par sa charge, toujours annoncée.
 if(li.geste==='revers'&&role==='open'&&!li.frappe){li.etat='bris';liJouer('bris');li.coups=[];bossSound('wave',.6);return}
 if(fini&&['poussee','revers'].includes(li.geste)&&li.frappe&&li.horloge-(li.recharge.charge??-99)>LI_REPOS.charge){liObserver(.5);li.suite='charge';return}
 if(fini)liObserver(li.vie<=LI.vie/2?.3:.5)
}
function liRecevoir(){
 const s=slashBox();if(!s)return
 const cle=attackCount*4+s.cut;if(li.vus.has(cle))return
 const pt=contact(s,liBoite(liInfo().corps));if(!pt)return
 li.vus.add(cle);if(li.vus.size>30)li.vus=new Set([cle])
 const garde=liGarde()&&Math.sign(px-li.x)===li.face,coeur=!garde&&liExpose(),perdu=garde?0:1
 li.vie-=perdu;li.retard=.45;li.vuVie=3;li.touche=0
 feedback(!li.vie?'mort':garde?'bloc':coeur?'noyau':'armure',...pt,garde?-dir:dir,'sabre','Bastion',perdu,li.etat,garde?'pince':coeur?'cristal':'carapace',cle)
 liEtincelles(...pt,garde?6:coeur?8:4)
 // Le choc court jusque dans les câbles.
 for(const c of liCables)for(let i=1;i<c.p.length;i++)if(c.p[i].y<LI.sol/2-1){c.p[i].u-=dir*liHasard(.1,.35);c.p[i].v+=liHasard(0,.2)}
 if(!li.vie){li.etat='mort';liJouer('mort');liArcs=[];bossSound('boom',.5);return}
 if(garde){
  li.blocs++;moveX(-dir*14,BODY)
  // Règle de Raph : garde levée, deux coups, puis il la repousse d'un coup de bouclier vers le haut.
  if(li.etat==='agit')bossSound('clang',.2)
  else if(li.blocs>=2){li.blocs=0;liAttaquer('revers')}
  else{li.etat='blocage';liJouer('blocage');bossSound('clang',.3)}
  return
 }
 li.coups.push(li.horloge)
 // On ne l'enchaîne pas : deux coups reçus, et il lève sa garde. Ouvert par un revers évité, il en laisse passer trois.
 if(li.etat==='bris'){if(li.coups.length>=3){const q=liSuite();while(li.k<q.length-1&&q[li.k][2]==='down'){li.k++;li.t=0}}}
 else if(li.coups.length>=2&&li.etat==='tour')li.apres=liEnGarde
 else if(li.coups.length>=2&&li.etat!=='recul'&&(li.etat!=='agit'||liRole()==='open')){li.coups=[];const f=li.horloge-(li.recharge.charge??-99)>li.rappel+2?liDecider:liEnGarde;liVers()===li.face?f():liTourner(f)}
 else if(li.horloge>li.aplomb&&['observe','marche','ronde','garde','blocage'].includes(li.etat)){li.etat='degats';liJouer('degats');li.aplomb=li.horloge+LI.aplomb}
}
function liDansArc(a,x,y){
 const dx=(x-li.x)*a.face-a.cx,dy=y-LI.sol-a.cy,r=Math.hypot(dx,dy)
 if(r>a.R||r<a.R-a.w||y>LI.sol)return false
 let w=Math.atan2(dy,dx)*180/Math.PI;const lo=Math.min(a.a0,a.a1),hi=Math.max(a.a0,a.a1)
 while(w<lo)w+=360
 while(w>hi&&w-360>=lo)w-=360
 if(w<lo||w>hi)return false
 const u=(w-a.a0)/(a.a1-a.a0),tete=clamp(a.t*1000/a.trace,0,1),queue=clamp((a.t*1000-a.trace)/a.fin,0,1)
 return u<=tete&&u>=queue&&r>=a.R-a.w*Math.sin(Math.PI*u)**.7
}
function liArcTouche(a,b){for(let y=b.t;y<=b.b;y+=3)for(let x=b.l;x<=b.r;x+=3)if(liDansArc(a,x,y))return true;return false}
function liTirer(dt){
 // Les attaches glissent d'une image à l'autre au lieu de sauter : le câble ne prend que le vrai mouvement.
 const a=liInfo()
 for(const c of liCables){
  const X=li.x/2+li.face*a[c.ou][0],Y=LI.sol/2+a[c.ou][1],k=1-Math.exp(-dt*70)
  if(!c.a||Math.abs(c.a[0]-X)>60)c.a=[X,Y]
  c.a[0]+=(X-c.a[0])*k;c.a[1]+=(Y-c.a[1])*k
  c.pas(...c.a,li.face,LI.sol/2,li.horloge)
 }
}
function liVivre(dt){
 if(li.mal)li.mal.t+=dt
 liTic(dt);liTirer(dt)
 for(const a of liArcs)a.t+=dt
 liArcs=liArcs.filter(a=>a.t*1000<a.trace+a.fin)
 for(const p of liGrains){p.t+=dt;p.vy+=p.g*dt;p.x+=p.vx*dt;p.y=Math.min(LI.sol-1,p.y+p.vy*dt);p.vx*=1-dt*3}
 liGrains=liGrains.filter(p=>p.t<p.vie)
 // Le courant passe encore : de loin en loin, un bout dénudé crache. Plus souvent quand il prépare un coup.
 if(li.etat!=='mort'&&(li.eclat-=dt*(liRole()==='tell'?6:1))<0){
  li.eclat=liHasard(2.2,5);const c=liCables[Math.floor(Math.random()*liCables.length)],z=c.fin;li.arc={c,t:.12};liEtincelles(z.x*2,z.y*2-2,5,.7)
 }
 if(li.arc&&(li.arc.t-=dt)<0)li.arc=null
}
// ---- Dessin ----------------------------------------------------------------------------------
let liBlanche=null
function liDessiner(lueur){
 const im=vImages['p:bastion'],{l,h,n,ancre:[ax,ay]}=liData,k=liImage(),a=liInfo(),Y=Math.round(LI.sol/2)
 if(!brutVu(li.x/2,130))return
 const [bx,by]=[brutX,brutY],X=Math.round(li.x/2)
 g.globalAlpha=.3;brutRect(X-19,Y,39,1,'#4e646d');g.globalAlpha=1
 for(const c of liCables){c.fixer();if(c.ou==='arriere'||c.ou==='rouge')c.dessiner(Y)}
 brutPoser(bx+X,by+Y);g.scale(li.face,1)
 const dessin=q=>g.drawImage(q,k%n*l,Math.floor(k/n)*h,l,h,-ax,-ay,l,h)
 dessin(im)
 if(li.touche>=0&&li.touche<.055&&hits.flash){
  if(!liBlanche){liBlanche=chToile(im.width,im.height);const m=liBlanche.getContext('2d');m.drawImage(im,0,0);m.globalCompositeOperation='source-in';m.fillStyle='#fff';m.fillRect(0,0,im.width,im.height)}
  g.globalAlpha=.28*hits.flash;dessin(liBlanche);g.globalAlpha=1
 }
 brutPoser(bx,by)
 for(const c of liCables)if(c.ou==='brins'||c.ou==='fil')c.dessiner(Y)
 // Lampe : elle couve, monte pendant un préavis, s'éteint avec lui.
 const tell=liRole()==='tell',but=a.lampe[2]?tell?1:.35:0;li.allume+=(but-li.allume)*.12
 if(li.allume>.02){const x=X+li.face*a.lampe[0],y=Y+a.lampe[1];lueur(x,y,9+7*li.allume,'#e8963f',.5*li.allume,'screen');lueur(x,y,4+3*li.allume,'#ffe2a6',.8*li.allume,'screen')
  if(li.allume>.7){const r=Math.round(1+3*li.allume);for(let i=-r;i<=r;i++){g.globalAlpha=.9*(1-Math.abs(i)/(r+1));brutRect(x+i,y,1,1,'#fff3cf');brutRect(x,y+i,1,1,'#fff3cf')}g.globalAlpha=1}}
 if(liExpose()){const v=.75+.25*Math.sin(li.horloge*12);lueur(X+li.face*a.trappe[0],Y+a.trappe[1],15,'#ffb55c',.75*v,'screen')}
 if(li.arc){const z=li.arc.c.fin;lueur(z.x,z.y-1,9,'#ffe6ae',.8,'screen');brutRect(z.rx,Math.min(z.ry,Y)-1,1,1,'#ffffff')}
}
// Un coup reçu doit se comprendre sans regarder les cœurs : le temps s'arrête, le décor s'assombrit, elle vire au rouge,
// l'image tremble, les bords rougissent et les cœurs perdus tombent. Tout est plus fort pour la charge.
function liBlesser(n){
 li.mal={t:0,n,dir:Math.sign(px-li.x)||1};hits.stop=Math.max(hits.stop,(n>1?.2:.13)*hits.freeze)
 for(let i=0;i<9+7*n;i++)liGrains.push({x:px,y:py-34+liHasard(-14,14),vx:li.mal.dir*liHasard(20,190+60*n),vy:-liHasard(-20,170),t:0,vie:liHasard(.3,.65),c:['#c22f3c','#8c1f2e','#e8604f'][i%3],g:520})
 bossSound('slam',n>1?.75:.5)
}
const repereLi=()=>brutPoser(0,0),liEcran=(x,y)=>{const o=brutOrigine(B().plans.jeu);return [o[0]+x/2,o[1]+y/2]}
const liMal=duree=>li.mal?clamp(1-li.mal.t/duree,0,1):0
let liCopie=null
function liRougir(dessiner){
 const f=liMal(.07)*hits.flash;if(!f)return dessiner()
 repereLi();g.globalAlpha=.42*f;brutRect(0,0,brutL,brutH,'#141d22');g.globalAlpha=1
 // Sa silhouette, prise au pixel : ce qui change quand on la dessine.
 const K=brutK,[cx,cy]=liEcran(px,py-32),R=30,x=Math.max(0,Math.round((cx-R)*K)),y=Math.max(0,Math.round((cy-R)*K)),c=Math.min(W.width-x,Math.round(2*R*K)),l=Math.min(W.height-y,Math.round((R+16)*K))
 if(c<1||l<1)return dessiner()
 // Lu sur une petite copie : relire l'image du jeu elle-même ferait perdre la carte graphique au navigateur.
 liCopie??=chToile(1,1).getContext('2d',{willReadFrequently:true});const t=liCopie.canvas;t.width=c;t.height=l
 const lire=()=>{liCopie.drawImage(W,x,y,c,l,0,0,c,l);return liCopie.getImageData(0,0,c,l)}
 const a=lire().data,rendu=dessiner(),b=lire(),d=b.data
 for(let i=0;i<d.length;i+=4)if(Math.abs(d[i]-a[i])+Math.abs(d[i+1]-a[i+1])+Math.abs(d[i+2]-a[i+2])>12){d[i]=d[i]*.15+184;d[i+1]=d[i+1]*.15+26;d[i+2]=d[i+2]*.15+40}
 liCopie.putImageData(b,0,0);g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.drawImage(t,x,y);g.restore();return rendu
}
function liDevant(){
 for(const a of liArcs){
  const cx=(li.x+a.face*a.cx)/2,R=a.R/2,cy=(LI.sol+a.cy)/2;g.globalAlpha=1
  for(let y=Math.floor(cy-R);y<Math.min(LI.sol/2,cy+R+1);y++)for(let x=Math.floor(cx-R);x<=cx+R+1;x++)if(liDansArc(a,2*x+1,2*y+1))brutRect(x,y,1,1,'#fffdf4')
 }
 if(li.geste==='ruee'){const a={...LI_ARCS.poussee,cx:46,R:30,w:8,trace:1,fin:1e5,face:li.face,t:.001};for(let y=-36;y<0;y++)for(let x=-50;x<50;x++){const u=Math.round(li.x/2)+x,v=LI.sol/2+y;if(liDansArc(a,2*u+1,2*v+1))brutRect(u,v,1,1,'#fffdf4')}}
 for(const p of liGrains){g.globalAlpha=clamp(2.2*(1-p.t/p.vie),0,1);brutRect(p.x/2,p.y/2,1,1,p.c)}
 g.globalAlpha=1
 // Impact : un éclat court, au point touché.
 for(const e of hits.events){
  const a=(hits.time-e.at)/.11;if(a>=1||e.type==='sol')continue
  const r=Math.round(2+6*a),c=e.target==='héroïne'?'#d8584c':e.blocked?'#ffe6ae':'#ffffff'
  for(const [u,v] of [[1,0],[-1,0],[0,1],[0,-1],[.7,.7],[-.7,.7],[.7,-.7],[-.7,-.7]])for(let q=0;q<2;q++)brutRect(e.x/2+u*(r+q),e.y/2+v*(r+q),1,1,c)
 }
 // Sa vie : un simple trait, sans cadre, qui paraît quand on le touche puis s'efface. La part perdue s'attarde un instant.
 if(li.vuVie>0&&li.vie>0){
  const L=LI.vie*2,x=Math.round(li.x/2)-LI.vie,y=Math.round(LI.sol/2)-47,a=clamp(li.vuVie/.5,0,1)
  g.globalAlpha=.28*a;brutRect(x,y,L,1,'#1c2a2d')
  g.globalAlpha=a;brutRect(x,y,Math.round(li.reste*2),1,'#e8a24a');brutRect(x,y,li.vie*2,1,'#b5483f')
  g.globalAlpha=1
 }
}
function liCoeurs(){
 const pres_=li.etat!=='ronde'&&li.etat!=='mort'||hearts<LI.coeurs;li.vue=(li.vue||0)+((pres_?1:0)-(li.vue||0))*.08
 if(li.vue<.02)return
 g.globalAlpha=li.vue
 const t=li.mal?li.mal.t:9,sec=t<.3?Math.round(2*Math.sin(t*60)*(1-t/.3)):0
 const coeur=(i,c,dy=0)=>HEART.forEach((r,j)=>[...r].forEach((a,k)=>{if(a==='#')brutRect(10+i*12+k+sec,10+j+dy,1,1,c)}))
 for(let i=0;i<LI.coeurs;i++)coeur(i,i<hearts?'#b5483f':'#8ba0a6')
 // Les cœurs perdus blanchissent, puis tombent.
 if(t<.6)for(let i=hearts;i<Math.min(LI.coeurs,hearts+li.mal.n);i++){
  if(t<.1)coeur(i,'#ffffff');else{g.globalAlpha=li.vue*(1-(t-.1)/.5);coeur(i,'#d8403f',Math.round(90*(t-.1)**2+4*(t-.1)))}
  g.globalAlpha=li.vue
 }
 // Les bords rougissent, par paliers d'un pixel.
 const v=liMal(.45)*hits.flash
 if(v)for(let i=0;i<9;i++){g.globalAlpha=v*(li.mal.n>1?.6:.42)*(1-i/9);const c='#a3222e';brutRect(i,i,brutL-2*i,1,c);brutRect(i,brutH-1-i,brutL-2*i,1,c);brutRect(i,i+1,1,brutH-2-2*i,c);brutRect(brutL-1-i,i+1,1,brutH-2-2*i,c)}
 g.globalAlpha=1
 if(downTime>0){g.globalAlpha=clamp(1.15-downTime/1.1,0,1);brutRect(0,0,brutL,brutH,'#1b272c');g.globalAlpha=1}
}
// Crochets appelés par chapitre_arche.js et chapitre_peint.js. Dans les blocs gris, ils rendent la main aussitôt.
function liMachine(lueur){if(LIGNE)liDessiner(lueur)}
function liApres(){if(LIGNE)liDevant()}
function liVoile(){
 if(!LIGNE)return
 const f=liMal(.28)*hits.camera
 if(f){const K=brutK,a=(li.mal.n>1?4:2)*f,x=Math.round(a*Math.cos(li.mal.t*95))*li.mal.dir*K,y=Math.round(a*.6*Math.sin(li.mal.t*120))*K;if(x||y){g.setTransform(1,0,0,1,0,0);g.drawImage(W,x,y);repereLi()}}
 liCoeurs()
}
function bastionLigne(){
 if(!LIGNE)return
 liData=VDATA.peint.bastion
 const z=ch.combats.find(c=>c.lieu==='arche'),e=ch.ennemis.find(e=>e.lieu==='arche')
 LI.zone=z;LI.sol=e.y;LI.ronder=[e.l,e.r];LI.depart=(e.l+e.r)/2
 liCables=[
  new LiCable({ou:'arriere',n:20,c:'#1c2a2d',bout:'fiche'}),
  new LiCable({ou:'rouge',n:16,c:'#8a413d',bout:'brins'}),
  // Le fil cassé du premier isolateur : serti, il part vers l'arrière et retombe.
  new LiCable({ou:'fil',n:12,seg:1.9,c:'#1c2a2d',bout:'brins',vent:30,raide:.55,frein:.984,gaine:[[-1.9,-.9],[-3.8,-1.3],[-5.7,-1.1],[-7.5,-.3]]}),
  new LiCable({ou:'brins',n:4,seg:1.5,c:'#74393a',bout:'',vent:20})
 ]
 // Une partie neuve commence au bord de la rive, face à lui.
 if(VQ.get('lieu')==='rive'){ch.depart=[z.l+70,e.y]}
 // Le moteur remet cinq cœurs chaque fois qu'il replace l'héroïne, même après une simple chute : elle garde les siens.
 const heroine=brutHeroine;brutHeroine=()=>liRougir(heroine)
 const placer=valleePlace
 valleePlace=(...a)=>{const h=hearts;placer(...a);hearts=h}
 const village=ch.combats.length&&ch.lieux.find(l=>l.id==='arche').origine[0]-2360
 const suite=tick
 tick=dt=>{
  if(downTime>0){
   downTime-=dt;vTemps+=dt;liVivre(dt)
   // Vaincue, elle reprend du côté par où elle était entrée.
   if(downTime<=0){const g_=li.entree!==1;hearts=LI.coeurs;valleePlace(g_?z.l+70:z.r-60,e.y,g_?1:-1,false);chCamera();invuln=1;liRecommencer()}
   return
  }
  suite(dt);if(Math.abs(px-li.x)<1600)liVivre(dt)
  // En attendant le médecin : rentrée au Village, elle retrouve ses forces. S'il est encore debout, lui aussi.
  if(px<village&&hearts<LI.coeurs){hearts=LI.coeurs;if(li.etat!=='mort')liRecommencer()}
 }
 const reprendre=resetRoom
 resetRoom=()=>{reprendre();hearts=LI.coeurs;downTime=0;liRecommencer()}
 hearts=LI.coeurs;liRecommencer()
 if(VQ.get('lieu')==='rive')chReprendre()
 window.ligne={li,LI,jouer:liJouer,attaquer:liAttaquer,garder:liEnGarde,cables:()=>liCables}
}
