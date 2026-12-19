// V66 · Le Bastion, créature blindée du monde du feu, dans le passage qui suit la
// terrasse du Fauche-Astre (5440 à 6280). Planches du joueur remises sur grille par
// work/bastion.py : 76 × 56 pixels au repos, affichés à ×1 (un pixel du dessin = un
// pixel de l'héroïne), nettement plus petit que le Fauche-Astre (98 px).
// Lourd et défensif : il observe, s'approche pas à pas, se met parfois en garde
// derrière sa pince-bouclier (les coups de face sont bloqués), attaque puis récupère.
// Quatre attaques annoncées : pilon (anticipation longue, impact minéral), poussée
// (éloigne l'héroïne collée à lui), charge (direction verrouillée, accélération
// progressive) et balayage (bas, se saute). Halos blancs sobres, comme les arcs de
// l'héroïne : ce sont les zones qui blessent, une seule fois par attaque. Après le
// pilon, la charge ou un bris de garde, son noyau est exposé et prend double dégât.
// En test automatique et dans les modes d'essai, il n'apparaît qu'avec ?bastion.
// V68 : un peu moins de vie (19), sans jauge de boss : une créature croisée en chemin.
const BA=meta.bastion,BA_HP=19,BA_L=5440,BA_R=6280,BA_START=5960
const BAQ=new URLSearchParams(location.search)
const baTest=BAQ.has('bastion')
const baQuiet=['mur','feline','sabre','salto','essai','boss','scarabees','fauche'].some(k=>BAQ.has(k))
const BR=(row,c)=>BA.rows.indexOf(row)*6+c
// Gestes : [image, durée en ms, rôle, pas en px]. Rôles : tell (préavis), hit (actif),
// open (noyau exposé), dash, brake, down (bris de garde), remains (débris).
const BA_MOVES={
 repos:[0,1,2,3,4,5].map(c=>[BR('repos',c),[180,170,190,180,170,200][c]]),
 // V68 : trot de crabe (rangée « trot », pattes qui s'alternent vite, work/bastion_pattes.py).
 marche:[0,1,2,3,4,5].map(c=>[BR('trot',c),50]),
 // Garde : la pince descend devant le noyau ; tenue, elle respire à peine ; levée, elle remonte.
 gardeIn:[0,1,2,3,4,5].map(c=>[BR('garde',c),[70,80,90,100,110,130][c]]),
 gardeTiens:[[BR('garde',5),320],[BR('garde',4),280]],
 gardeOut:[4,3,2,1,0].map(c=>[BR('garde',c),70]),
 blocage:[[BR('blocage',0),40],[BR('blocage',1),80],[BR('blocage',2),60],[BR('blocage',3),60],[BR('blocage',4),70],[BR('blocage',5),80]],
 // Pilon : la pince monte lentement, se tient en l'air, s'abat ; le noyau reste exposé
 // pendant que la pince remonte (rangée « ouverture »).
 // V68 : coup de bouclier au sol plus vif (préavis 0,56 s), halo plus large et plus long.
 pilon:[[BR('pilon',0),60],[BR('pilon',1),170,'tell'],[BR('pilon',2),330,'tell'],[BR('pilon',3),45,'hit',12],
  [BR('pilon',4),180,'open'],[BR('ouverture',1),260,'open'],[BR('ouverture',2),230,'open'],[BR('ouverture',3),220,'open'],
  [BR('ouverture',4),150],[BR('ouverture',5),130]],
 poussee:[[BR('poussee',0),60],[BR('poussee',1),400,'tell'],[BR('poussee',2),60,'hit',16],[BR('poussee',3),110,'hit',6],
  [BR('poussee',4),190,'open'],[BR('poussee',5),130]],
 charge:[[BR('charge',0),70],[BR('charge',1),310,'tell'],[BR('charge',2),380,'tell'],[BR('charge',3),9999,'dash'],
  [BR('charge',4),280,'brake'],[BR('charge',4),320,'open'],[BR('ouverture',4),160,'open'],[BR('charge',5),140]],
 balayage:[[BR('balayage',0),80],[BR('balayage',1),390,'tell'],[BR('balayage',2),55,'hit',10],[BR('balayage',3),120,'hit',8],
  [BR('balayage',4),210,'open'],[BR('balayage',5),150]],
 degats:[[BR('degats',0),40],[BR('degats',1),70],[BR('degats',2),60],[BR('degats',3),60],[BR('degats',4),60],[BR('degats',5),70]],
 bris:[[BR('bris',0),60],[BR('bris',1),90],[BR('bris',2),120],[BR('bris',3),1400,'down'],[BR('bris',4),190],[BR('bris',5),150]],
 mort:[[BR('mort',0),150],[BR('mort',1),190],[BR('mort',2),230],[BR('mort',3),330],[BR('mort',4),430],[BR('mort',5),2600,'remains']]
}
// Préavis (au moins 0,45 s) : pilon 0,78 ; charge 0,76 ; balayage 0,47 ; poussée 0,46.
// Halos : centre, rayon, épaisseur, angles (degrés, y vers le bas), tracé et effacement (ms).
const BA_ARCS={
 pilon:{cx:26,cy:-42,R:62,w:22,a0:-118,a1:74,sweep:60,fade:170},
 poussee:{cx:34,cy:-26,R:30,w:12,a0:-75,a1:75,sweep:60,fade:130},
 balayage:{cx:10,cy:-64,R:80,w:16,a0:130,a1:36,sweep:90,fade:160},
 charge:{cx:40,cy:-26,R:24,w:7,a0:-62,a1:62,sweep:1,fade:1}
}
// Il attaque peu : recharges longues, longues observations entre deux gestes.
const BA_COOL={pilon:3.2,poussee:2.4,charge:4.8,balayage:2.8}
const BA_WALK=92,BA_DASH=460,BA_DASH_RUN=380
const ba={state:'off'}
// Pas de jauge en haut de l'écran : une petite barre au-dessus de lui, après un coup reçu.
// Porte du passage : là où se dressait le mur de la terrasse, elle s'ouvre quand le
// Fauche-Astre tombe (ou d'emblée avec ?bastion).
const BA_DOOR={l:BA_L,r:BA_L+24,t:-760,b:0}
function baDoor(open){
 const i=blocks.indexOf(BA_DOOR)
 if(!open&&i<0)blocks.push(BA_DOOR)
 if(open&&i>=0){blocks.splice(i,1);shake(.18,2);bossSound('slam',.4)}
}
function bastionReset(){
 Object.assign(ba,{state:(navigator.webdriver||baQuiet)&&!baTest?'off':'wait',move:'repos',k:0,t:0,x:BA_START,face:-1,
  hp:BA_HP,lag:BA_HP,lagWait:0,bar:0,hurt:-1,wait:0,guardHits:0,clock:0,cool:{},last:'',fade:0,run:0,speed:0,
  struck:new Set(),arcs:[],fx:[],hitDone:false,pressure:[],turn:0,guardUntil:0,guardCool:-99,hitsTaken:[],slide:0})
 if(baTest&&typeof fa!=='undefined')fa.state='gone'
 baDoor(baTest||(typeof fa!=='undefined'&&fa.state==='gone'))
}
bastionReset()
function baStep(){const l=BA_MOVES[ba.move];return l[Math.min(ba.k,l.length-1)]}
// Pendant la ruée, les pattes pompent (rangée « ruee », 40 ms par image).
function baFrame(){return baStep()[2]==='dash'&&ba.state==='act'?BR('ruee',Math.floor(ba.clock*25)%6):baStep()[0]}
function baRole(){return baStep()[2]||''}
function baPlay(name){ba.move=name;ba.k=0;ba.t=0}
function baToward(){return Math.sign(px-ba.x)||ba.face}
function baBox(list,f){
 const b=BA[list][f]
 if(!b)return null
 return ba.face>0?{l:ba.x+b[0],r:ba.x+b[2],t:b[1],b:b[3]}:{l:ba.x-b[2],r:ba.x-b[0],t:b[1],b:b[3]}
}
function baExposed(){return baRole()==='open'||baRole()==='down'}
// La pince ne protège qu'une fois abaissée devant le noyau.
function baGuarding(){return ba.state==='blocage'||(ba.state==='garde'&&(ba.move!=='gardeIn'||ba.k>=3)&&(ba.move!=='gardeOut'||ba.k<2))}
function baStart(name){
 ba.state='act';baPlay(name);ba.last=name;ba.cool[name]=ba.clock;ba.hitDone=false
 // La charge se verrouille vers l'héroïne dès la préparation.
 ba.face=baToward()
 if(name==='charge'){ba.run=0;ba.speed=0;bossSound('growl',.5)}
 else if(name==='pilon')bossSound('rumble',.35)
 else bossSound('glint',.4)
}
function baGuard(){
 ba.state='garde';baPlay('gardeIn');ba.guardHits=0;ba.guardCool=ba.clock
 ba.guardUntil=ba.clock+1.3+rand()*.8
}
function baObserve(pause){
 ba.state='observe';baPlay('repos');ba.k=Math.floor(rand()*6)
 ba.wait=pause??1.3+rand()*.8
}
function baDecide(){
 const d=Math.abs(px-ba.x)
 const ready=n=>ba.clock-(ba.cool[n]??-99)>BA_COOL[n]
 const opts=d<92?[['poussee',d<62?3.2:1.6],['balayage',2.6],['pilon',.6]]:
  d<200?[['pilon',3],['marche',1.2],['charge',d>150?.9:0],['balayage',d<120?.8:0]]:
  [['marche',2],['charge',2.4]]
 const w=([n,v])=>n==='marche'?v:!ready(n)?0:n===ba.last?v*.3:v
 const total=opts.reduce((a,o)=>a+w(o),0)
 if(total<=0)return baObserve(.3)
 let x=rand()*total
 for(const o of opts)if((x-=w(o))<0){
  if(o[0]==='marche'){ba.state='marche';baPlay('marche');ba.walkFor=.7+rand()*.8;return}
  return baStart(o[0])
 }
 baObserve(.3)
}
function bastionTick(dt){
 if(!BA)return
 baDoor(baTest||(typeof fa!=='undefined'&&fa.state==='gone'))
 if(ba.state==='off')return
 ba.clock+=dt
 if(ba.hurt>=0&&(ba.hurt+=dt)>.18)ba.hurt=-1
 if(ba.lagWait>0)ba.lagWait-=dt
 else ba.lag+=(ba.hp-ba.lag)*(1-Math.exp(-dt*5))
 const engaged=ba.state!=='wait'&&ba.state!=='gone'&&ba.state!=='mort'
 ba.bar+=((engaged&&px>BA_L-60?1:0)-ba.bar)*(1-Math.exp(-dt*6))
 // Rencontre de passage : les cœurs de l'héroïne s'affichent autour de lui, comme pour
 // les Scarabraises ; sa propre vie ne s'affiche qu'en petit, après un coup reçu.
 if(engaged&&Math.abs(px-ba.x)<320)scarHud=Math.max(scarHud,1.5)
 if(ba.showBar>0)ba.showBar-=dt
 // Corps massif : au sol, sa carapace repousse doucement l'héroïne (on ne se tient pas
 // dans sa silhouette ; on peut toujours sauter par-dessus).
 if(engaged&&ground&&py>-4){const ov=40-Math.abs(px-ba.x);if(ov>0)moveX((Math.sign(px-ba.x)||-ba.face)*Math.min(ov,260*dt),BODY)}
 // Pression : chaque nouvelle attaque de l'héroïne près de lui (une fois par attaque).
 if(mode==='attack'&&attackCount!==ba.seenAtk){ba.seenAtk=attackCount;if(Math.abs(px-ba.x)<130)ba.pressure.push(ba.clock)}
 ba.pressure=ba.pressure.filter(t=>ba.clock-t<1.6)
 ba.hitsTaken=ba.hitsTaken.filter(t=>ba.clock-t<1.6)
 const exposedBefore=baExposed()
 const list=BA_MOVES[ba.move],before=ba.k
 ba.t+=dt*1000
 while(ba.k<list.length&&ba.t>=list[ba.k][1]){ba.t-=list[ba.k][1];ba.k++}
 const loop=ba.move==='repos'||ba.move==='marche'||ba.move==='gardeTiens'
 if(loop)ba.k%=list.length
 const done=!loop&&ba.k>=list.length
 const step=list[Math.min(ba.k,list.length-1)],role=step[2]||''
 if(step[3]&&ba.state==='act')ba.x=clamp(ba.x+ba.face*step[3]*dt*1000/step[1],BA_L+44,BA_R-44)
 const d=Math.abs(px-ba.x)
 // Il se tourne avec un temps de retard : un corps lourd ne pivote pas d'un coup.
 const turnTo=()=>{if(baToward()!==ba.face){if((ba.turn+=dt)>.28){ba.face=baToward();ba.turn=0}}else ba.turn=0}
 if(ba.state==='wait'){
  ba.face=baToward()
  if(px>BA_L+20&&d<380){bossSound('rumble',.5);baObserve(.8)}
 }else if(ba.state==='observe'){
  turnTo()
  if(px<BA_L-80){ba.state='wait';baPlay('repos');return}
  // Garde occasionnelle face à la pression (pas en continu).
  if((ba.pressure.length>=2||ba.hitsTaken.length>=2)&&d<130&&ba.clock-ba.guardCool>5)baGuard()
  else if((ba.wait-=dt)<=0)baDecide()
 }else if(ba.state==='marche'){
  turnTo()
  // Pas lourds : il avance par à-coups, au rythme des pattes.
  // Trot de crabe : rapide, avec une petite pulsation à chaque appui.
  const pace=.85+.15*Math.abs(Math.sin(ba.t/50*Math.PI))
  ba.x=clamp(ba.x+ba.face*BA_WALK*pace*dt,BA_L+44,BA_R-44)
  if((ba.walkFor-=dt)<=0||d<110||ba.x<=BA_L+44||ba.x>=BA_R-44)baObserve(.25)
 }else if(ba.state==='garde'){
  if(ba.move==='gardeIn'&&done)baPlay('gardeTiens')
  else if(ba.move==='gardeOut'&&done){
   // En sortant de garde, il repousse l'héroïne restée collée à lui.
   if(d<80&&ba.clock-(ba.cool.poussee??-99)>1)baStart('poussee');else baObserve(.35)
  }else if(ba.move==='gardeTiens'&&ba.clock>ba.guardUntil)baPlay('gardeOut')
 }else if(ba.state==='blocage'){
  if(done){ba.state='garde';baPlay('gardeTiens')}
 }else if(ba.state==='act'){
  if(role==='dash'){
   // Charge : accélération progressive, puis poussée lourde ; direction verrouillée.
   if(before!==ba.k){bossSound('rush',.7);baDust(ba.x-ba.face*24,6,-ba.face);ba.ahead=(px-ba.x)*ba.face>0}
   ba.speed=Math.min(BA_DASH,ba.speed+1600*dt)
   const v=ba.speed*dt
   ba.x=clamp(ba.x+ba.face*v,BA_L+44,BA_R-44);ba.run+=v
   if(Math.random()<dt*14)baDust(ba.x-ba.face*26,1,-ba.face)
   // Elle s'arrête après avoir dépassé l'héroïne, si elle était devant lui au départ.
   if(ba.run>BA_DASH_RUN||(ba.ahead&&(ba.x-px)*ba.face>70)||ba.x<=BA_L+44||ba.x>=BA_R-44){
    ba.k++;ba.t=0;ba.slide=ba.speed*.6;baDust(ba.x+ba.face*30,8,ba.face);bossSound('wave',.4)
   }
  }else if(role==='brake'){
   ba.slide*=Math.exp(-dt*7)
   ba.x=clamp(ba.x+ba.face*ba.slide*dt,BA_L+44,BA_R-44)
   if(ba.slide>40&&Math.random()<dt*30)baDust(ba.x+ba.face*30,1,ba.face)
  }
  if(before!==ba.k&&role==='hit'&&BA_MOVES[ba.move][before]?.[2]!=='hit'){
   if(BA_ARCS[ba.move])ba.arcs.push({...BA_ARCS[ba.move],face:ba.face,t:0})
   if(ba.move==='pilon'){
    // Impact : pattes qui se tassent, éclats d'obsidienne et étincelles du noyau.
    const tx=ba.x+ba.face*40
    feedback('sol',tx,0,ba.face,'Bastion','sol',0,ba.move,'pierre');bossSound('slam',.85)
    for(let i=0;i<8*hits.particles;i++)ba.fx.push({x:tx+(rand()-.5)*20,y:-2,vx:(rand()-.5)*170,vy:-70-rand()*140,t:0,life:.45+rand()*.3,kind:rand()<.6?'chip':'spark'})
    baDust(tx,6,0)
   }else bossSound(ba.move==='balayage'?'spin':'swish',.7)
  }
  if(done){
   const p2=ba.hp<=BA_HP/2
   baObserve(ba.last==='pilon'?1.2:p2?.9:1.3)
  }
 }else if(ba.state==='degats'){
  ba.x=clamp(ba.x-ba.face*28*dt,BA_L+44,BA_R-44)
  if(done){
   if(ba.hitsTaken.length>=2&&ba.clock-ba.guardCool>5)baGuard()
   else baObserve(.3)
  }
 }else if(ba.state==='bris'){
  if(done){ba.guardHits=0;baObserve(.3)}
 }else if(ba.state==='mort'){
  if(ba.k>=list.length-1&&ba.t>1200)ba.fade+=dt
  if(ba.k>=3&&Math.random()<dt*(ba.fade>0?6:10))ba.fx.push({x:ba.x+(rand()-.5)*60,y:-3-rand()*8,vx:(rand()-.5)*16,vy:-24-rand()*30,t:0,life:.7+rand()*.6,kind:'ember'})
  if(ba.fade>1.8)ba.state='gone'
 }
 if(!exposedBefore&&baExposed())bossSound('glint',.22)
 baEffects(dt)
 if(ba.state==='gone'||ba.state==='mort'||ba.state==='wait')return
 // Coups portés : halo blanc, ou le corps pendant la charge. Une seule fois par attaque.
 if(ba.state==='act'&&!ba.hitDone){
  const box=playerBox()
  let hit=false
  for(const a of ba.arcs)if(a.t*1000<a.sweep+a.fade*.5&&baArcHits(a,box))hit=true
  if(role==='dash'||(role==='brake'&&ba.t<110)){const b=baBox('body',baFrame());hit=hit||(!!b&&overlap(b,box))}
  if(hit){
   ba.hitDone=true
   const h=hearts;hurtPlayer(ba.x,'Bastion · '+ba.move,ba.move==='charge'?'charge':ba.move==='poussee'?'poussée':'blessure')
   // Poussée et charge : l'héroïne est projetée plus loin.
   if(hearts<h&&(ba.move==='poussee'||ba.move==='charge'))vx=Math.sign(px-ba.x||ba.face)*(ba.move==='charge'?380:340)
  }
 }
 strikeBastion()
}
function strikeBastion(){
 const s=slashBox()
 if(!s)return
 const key=attackCount*4+s.cut
 if(ba.struck.has(key))return
 const body=baBox('body',baFrame())
 const pt=contact(s,body)
 if(!pt||!ba.hp)return
 ba.struck.add(key);if(ba.struck.size>30){ba.struck.clear();ba.struck.add(key)}
 const front=Math.sign(px-ba.x)===ba.face
 const guard=baGuarding()&&front,core=!guard&&baExposed()
 const kind=guard?(ba.guardHits>=4?'bris':'bloc'):core?'noyau':'armure'
 const dead=blade(ba,s,pt,'Bastion',guard?'pince':core?'cristal':'carapace',guard?.25:core?2:1,kind)
 ba.lagWait=.45;ba.showBar=2.4
 if(dead){
  ba.state='mort';baPlay('mort');ba.fade=0;ba.arcs=[];ba.guardHits=0
  bossSound('boom',.55);return
 }
 if(guard){
  ba.guardHits++
  ba.clangAt=ba.clock
  if(ba.guardHits===4)bossSound('clang',.35)
  moveX(-dir*14,BODY)
  if(ba.guardHits>=5){ba.state='bris';baPlay('bris');ba.guardHits=0;bossSound('wave',.6)}
  else if(ba.guardHits>=2&&rand()<.35&&ba.clock-(ba.cool.poussee??-99)>1){baStart('poussee')}
  else{ba.state='blocage';baPlay('blocage')}
  return
 }
 ba.hurt=0;ba.hitsTaken.push(ba.clock)
 // Pendant ses gestes et ses ouvertures, il encaisse sans broncher ; au repos, il flanche.
 if(ba.state==='observe'||ba.state==='marche'||ba.state==='wait'||(baGuarding()&&!front)){
  if(!front)ba.face=baToward()
  ba.state='degats';baPlay('degats')
 }
}
// Point dans le halo ? Même croissant que les arcs de l'héroïne, à l'échelle du Bastion.
function baArcAt(a,wx,wy){
 const cx=ba.x+a.face*a.cx,dx=(wx-cx)*a.face,dy=wy-a.cy,r=Math.hypot(dx,dy)
 if(r>a.R||r<a.R-a.w||wy>0)return false
 let th=Math.atan2(dy,dx)*180/Math.PI
 const lo=Math.min(a.a0,a.a1),hi=Math.max(a.a0,a.a1)
 while(th<lo)th+=360
 while(th>hi&&th-360>=lo)th-=360
 if(th<lo||th>hi)return false
 const u=(th-a.a0)/(a.a1-a.a0)
 const head=clamp(a.t*1000/a.sweep,0,1),tail=clamp((a.t*1000-a.sweep)/a.fade,0,1)
 if(u>head||u<tail)return false
 return r>=a.R-a.w*Math.pow(Math.sin(Math.PI*u),.7)
}
function baArcHits(a,box){
 for(let y=box.t;y<=box.b;y+=3)for(let x=box.l;x<=box.r;x+=3)if(baArcAt(a,x,y))return true
 return false
}
function baDust(x,n,side){
 for(let i=0;i<n;i++)ba.fx.push({x:x+(rand()-.5)*14,y:-1,vx:(side||(rand()<.5?-1:1))*(20+rand()*70),vy:-12-rand()*40,t:0,life:.4+rand()*.3,kind:'dust'})
}
function baEffects(dt){
 for(const a of ba.arcs)a.t+=dt
 ba.arcs=ba.arcs.filter(a=>a.t*1000<a.sweep+a.fade)
 for(const p of ba.fx){p.t+=dt;p.vy+=(p.kind==='ember'?-18:300)*dt;p.x+=p.vx*dt;p.y=Math.min(-1,p.y+p.vy*dt);p.vx*=1-dt*3}
 ba.fx=ba.fx.filter(p=>p.t<p.life)
}
// ---- Dessin --------------------------------------------------------------------
const baWhite=[]
function baWhiteCell(f){
 if(baWhite[f])return baWhite[f]
 const c=document.createElement('canvas');c.width=BA.w;c.height=BA.h
 const x=c.getContext('2d');x.drawImage(imgs.bastion,f%6*BA.w,Math.floor(f/6)*BA.h,BA.w,BA.h,0,0,BA.w,BA.h)
 x.globalCompositeOperation='source-in';x.fillStyle='#ffffff';x.fillRect(0,0,BA.w,BA.h)
 return baWhite[f]=c
}
// Centre de la plage ambre sur chaque pose vulnérable de la planche.
const coreCenters={28:[-2,-15],34:[2,-20],40:[1,-12],46:[-1,-15],
 49:[-3,-16],50:[-5,-13],51:[-4,-13],52:[-4,-16],63:[-6,-13]}
function bastionDraw(ox,oy){
 if(!BA||ba.state==='off'||ba.state==='gone')return
 if(ba.x+ox<-120||ba.x+ox>wide+120)return
 const f=baFrame(),[ax,ay]=BA.anchor
 // Ombre au sol, comme celle de l'héroïne.
 if(ba.fade<=0){
  g.save();g.globalAlpha=.55
  rect(ox+ba.x-30,oy,60,2,'#18191ac0');rect(ox+ba.x-28,oy+2,56,1,'#18191a99');g.restore()
 }
 g.save()
 g.translate(Math.round((ox+ba.x)*scale),Math.round(oy*scale))
 g.scale(ba.face*scale,scale)
 if(ba.fade>0)g.globalAlpha=Math.max(0,1-ba.fade/1.8)
 g.drawImage(imgs.bastion,f%6*BA.w,Math.floor(f/6)*BA.h,BA.w,BA.h,-ax,-ay,BA.w,BA.h)
 if(baGuarding()&&ba.guardHits>0&&ba.clock-ba.clangAt<.105){
  const k=Math.round(Math.sin((ba.clock-ba.clangAt)*114)*(1+ba.guardHits*.35))
  g.fillStyle='#ffdc92';g.fillRect(30+k,-30,1,7);g.fillRect(32+k,-28,1,4)
 }
 if(baGuarding()&&ba.guardHits>=2){
  g.fillStyle=ba.guardHits>=4?'#fff1c0':'#ffb255'
  for(let i=0;i<ba.guardHits*2;i++)g.fillRect(25-(i>>1)+(i%3===0?2:0),-35+i,2,1)
  if(ba.guardHits>=4)g.fillRect(20,-29,5,1)
 }
 if(baExposed()&&ba.hp){
  const [cx,cy]=coreCenters[f]||[-3,-15]
  g.save();g.translate(cx-7,cy+25)
  g.globalAlpha=.76+hits.flash*.2*Math.sin(ba.clock*12)
  g.fillStyle='#ffaf42';g.fillRect(3,-26,9,3)
  g.fillStyle='#fff7bd';g.fillRect(6,-28,3,7);g.restore()
 }
  if(ba.hurt>=0&&ba.hurt<.052&&hits.flash){
   g.save();g.globalAlpha*=hits.flash*.28*(1-ba.hurt/.052)
   g.drawImage(baWhiteCell(f),-ax,-ay);g.restore()
  }
 g.restore()
 // Petite barre de vie au-dessus de la carapace, quelques secondes après un coup.
 if(ba.showBar>0&&ba.hp>0&&ba.fade<=0){
  const a=Math.min(1,ba.showBar/.4),w=30,x=Math.round(ox+ba.x-w/2),y=oy-66
  g.save();g.globalAlpha=a
  rect(x-1,y-1,w+2,4,'#1d1d1c')
  rect(x,y,Math.round(w*ba.lag/BA_HP),2,'#f1e3cc')
  rect(x,y,Math.round(w*ba.hp/BA_HP),2,'#e8952a')
  g.restore()
 }
}
function bastionFront(ox,oy){
 if(!BA||ba.state==='off')return
 // Halos blancs, au pixel près.
 for(const a of ba.arcs){
  const cx=ba.x+a.face*a.cx
  for(let y=Math.floor(a.cy-a.R);y<=Math.min(0,a.cy+a.R);y++)for(let x=Math.floor(cx-a.R);x<=cx+a.R;x++)
   if(baArcAt(a,x+.5,y+.5))dot(ox+x,oy+y,'#fff8ea',1,2)
 }
 // Charge : un front blanc devant la pince, tant qu'il fonce.
 if(ba.state==='act'&&baRole()==='dash'){
  // Arc entièrement tracé, sans effacement, tant que dure la charge.
  const a={...BA_ARCS.charge,sweep:1,fade:1000,face:ba.face,t:.001},cx=ba.x+ba.face*a.cx
  for(let y=Math.floor(a.cy-a.R);y<=0;y++)for(let x=Math.floor(cx-a.R);x<=cx+a.R;x++)
   if(baArcAt(a,x+.5,y+.5))dot(ox+x,oy+y,'#fff8ea',.9,2)
 }
 // Préavis : la gemme de la pince s'allume, plus fort à mesure que le geste approche.
 if(ba.state==='act'&&baRole()==='tell'){
  const b=BA.shield[baFrame()]
  if(b){
   const x=ox+ba.x+ba.face*(b[0]+b[2])/2,y=oy+(b[1]+b[3])/2,p=clamp(ba.t/baStep()[1],0,1)
   const r=Math.round(1+3*Math.sin(Math.min(1,p*1.3)*Math.PI/2))
   for(let i=-r;i<=r;i++){dot(x+i,y,'#e9fff6',1-Math.abs(i)/(r+1),2);dot(x,y+i,'#e9fff6',1-Math.abs(i)/(r+1),2)}
  }
 }
 for(const p of ba.fx){
  const a=1-p.t/p.life,x=ox+p.x,y=oy+p.y
  if(p.kind==='dust')dot(x,y,p.t<p.life*.4?'#eadbc4':'#bbab97',a*.85,2)
  else if(p.kind==='chip'){dot(x,y,'#3b3a40',a,2);dot(x+1,y,'#6f6a74',a*.8,2)}
  else if(p.kind==='spark'){dot(x,y,'#fff1c0',a,2);dot(x-1,y,'#f59a23',a*.8,2)}
  else dot(x,y,Math.floor(p.t*12)%2?'#f9b93e':'#e78f21',a,2)
 }
}
