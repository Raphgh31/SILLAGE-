// V63 · Le Fauche-Astre, duelliste du monde du feu, sur la terrasse qui suit le couloir
// de l'arène du Gardien (4600 à 5440). Planches du joueur remises sur grille par
// work/faucheastre.py : dessin de 768 × 512 relu pixel par pixel, 56 × 98 au repos.
// Affiché à ×1 : un pixel du dessin = un pixel de l'héroïne (98 px de haut).
// Il garde ses distances, lit la position de l'héroïne et répond par un geste
// annoncé : fauchage à mi-distance, frappe lourde au contact, ascension contre
// un saut, charge de loin, revers si on passe derrière lui. Chaque geste laisse
// une ouverture ; quatre coups placés dans ses ouvertures le mettent à genoux.
// En test automatique et dans les modes d'essai, il n'apparaît qu'avec ?fauche.
// V64 · Plus dynamique : gestes plus vifs, arcs de lame blancs comme ceux de
// l'héroïne (la zone blanche est la zone qui blesse), charges plus fréquentes et
// enchaînements (moisson, ruée, tempête, ciel, brèche, éclair).
// V65 · Saut de survie : au septième coup reçu d'affilée, il bondit en arrière pour
// sortir de l'enchaînement. Le crâne suit une vraie parabole ; chaque image du saut
// (rangée « recul » de la planche) est posée sur cette trajectoire, si bien que le
// corps ne saute pas d'une pose à l'autre. Réception amortie, glissade dans la poussière.
const FA=meta.fauche,FAS=1,FA_HP=16,FA_L=4600,FA_R=5440,FA_START=5150
// Image de la planche : rangée × 6 + colonne. PLOIE : pose à demi penchée du
// déséquilibre, reprise comme intermédiaire entre la garde et l'accroupi.
const FR=(row,c)=>FA.rows.indexOf(row)*6+c,PLOIE=FR('desequilibre',1)
const faQuery=new URLSearchParams(location.search)
const faTest=faQuery.has('fauche')
const faQuiet=['mur','feline','sabre','salto','essai','boss','scarabees'].some(k=>faQuery.has(k))
// Gestes : suite d'étapes [image, durée en ms, rôle]. Rôles : tell (préavis, lame
// qui scintille), hit (lame active), open (ouverture), dash, brake ; step : pas en px.
const FA_MOVES={
 repos:[[0,150],[1,150],[2,150],[3,150],[4,150],[5,150]].map(([c,ms])=>[FR('repos',c),ms]),
 course:[0,1,2,3,4,5].map(c=>[FR('course',c),85]),
 recul:[[0,50],[1,60],[2,70],[3,80],[4,80],[5,90]].map(([c,ms])=>[FR('recul',c),ms]),
 fauchage:[[FR('fauchage',0),50],[FR('fauchage',1),430,'tell'],[FR('fauchage',2),45,'hit',46],[FR('fauchage',3),90,'hit',18],
  [FR('fauchage',4),170,'open'],[FR('fauchage',5),120,'open']],
 ascension:[[FR('ascension',0),50],[PLOIE,60],[FR('ascension',1),360,'tell'],[FR('ascension',2),50,'hit',10],[FR('ascension',3),110,'hit'],
  [FR('ascension',4),300,'open'],[PLOIE,80,'open'],[FR('ascension',5),90]],
 charge:[[FR('charge',0),50],[PLOIE,60],[FR('charge',1),200,'tell'],[FR('charge',2),250,'tell'],[FR('charge',3),9999,'dash'],
  [FR('charge',4),150,'brake'],[FR('charge',4),240,'open'],[PLOIE,80,'open'],[FR('charge',5),90]],
 frappe:[[FR('frappe',0),70],[FR('frappe',1),170,'tell'],[FR('frappe',2),330,'tell'],[FR('frappe',3),50,'hit',22],
  [FR('frappe',4),520,'open'],[FR('frappe',4),400,'open'],[PLOIE,90,'open'],[FR('frappe',5),90]],
 revers:[[FR('revers',1),140,'tell'],[FR('revers',2),320,'tell'],[FR('revers',3),60,'hit',14],[FR('revers',4),120,'hit'],
  [FR('revers',4),160,'open'],[PLOIE,80,'open'],[FR('revers',5),90]],
 degats:[[FR('degats',1),60],[FR('degats',2),70],[FR('degats',3),70],[FR('degats',4),70],[FR('degats',5),80]],
 desequilibre:[[FR('desequilibre',0),70],[PLOIE,90],[FR('desequilibre',2),110],[FR('desequilibre',3),1500,'down'],
  [FR('desequilibre',4),160,'down'],[PLOIE,110],[FR('desequilibre',5),100]],
 mort:[[FR('mort',0),110],[FR('mort',1),130],[FR('mort',2),150],[FR('mort',3),220],[FR('mort',4),320],[FR('mort',5),9999]]
}
// Réglages : préavis toujours au-dessus de 0,45 s (revers 0,46, ascension 0,47,
// fauchage 0,48, charge 0,56, frappe 0,57), pauses plus courtes en seconde phase.
// Charge scindante : 980 px/s sur 380 px, une entaille blanche sur toute sa trajectoire.
const FA_PAUSE=[.75,.5],FA_RUN=240,FA_DASH=980,FA_DASH_RUN=380,FA_KEEP=120
// Arcs de lame, dans le repère du Fauche-Astre (x vers l'avant, y vers le haut négatif) :
// centre, rayon, épaisseur, angles de départ et d'arrivée (degrés, y vers le bas),
// durée du tracé et de l'effacement (ms). Même blanc que les arcs de l'héroïne.
const FA_ARCS={
 fauchage:{cx:24,cy:-46,R:78,w:30,a0:-125,a1:45,sweep:100,fade:150},
 // Coupe de sortie de la charge : un croissant vertical qui tranche devant lui.
 charge:{cx:18,cy:-38,R:66,w:24,a0:-70,a1:62,sweep:70,fade:150},
 revers:{cx:-2,cy:-48,R:84,w:28,a0:160,a1:385,sweep:130,fade:150},
 ascension:{cx:14,cy:-44,R:82,w:30,a0:70,a1:-135,sweep:110,fade:160},
 frappe:{cx:22,cy:-46,R:82,w:34,a0:-125,a1:78,sweep:90,fade:180}
}
const FA_ARC_INK='#fff8ea'
// Saut de survie : 7 coups reçus à moins de 1 s d'écart (un peu moins de la moitié
// de sa vie), au plus un saut toutes les 4 s. Même gravité que l'héroïne.
const FA_ESCAPE=7,FA_CHAIN_GAP=1,FA_ESCAPE_COOL=4,FA_GRAV=1560
// hop : petit saut d'espacement (29 px de haut) ; back et over : sauts de survie.
const FA_JUMP={hop:{vx:280,vy:-300},back:{vx:400,vy:-400},over:{vx:430,vy:-600}}
const RC=c=>FR('recul',c)
// Enchaînements : chaque geste garde son préavis, l'ouverture vient à la fin.
const FA_PATTERNS={
 moisson:['fauchage','fauchage','revers'],
 ruee:['charge','charge'],
 tempete:['frappe','fauchage'],
 ciel:['ascension','frappe'],
 breche:['recul','charge'],
 eclair:['charge','fauchage']
}
const fa={state:'off',move:'repos',k:0,t:0,x:FA_START,face:-1,hp:FA_HP,lag:FA_HP,lagWait:0,bar:0,hurt:-1,wait:0,
 posture:0,struck:new Set(),from:0,run:0,cool:{},habits:[],last:'',fade:0,clock:0,shocks:[],fx:[],chain:'',queue:[],arcs:[],pattern:'',y:0,chainHits:0,chainLast:-9,escaped:-99,jump:null}
foes.push({bar:()=>fa.bar,hp:()=>fa.hp,lag:()=>fa.lag,max:FA_HP,fill:'#e8952a',top:'#fbc45d',chip:'#f1e3cc'})
// Porte de la terrasse : au bout du couloir de l'arène, elle s'ouvre quand le Gardien
// tombe (ou d'emblée avec ?fauche). V68 : le Bretteur est retiré du jeu.
const FA_DOOR={l:FA_L,r:FA_L+24,t:-760,b:0}
function faDoor(open){
 const i=blocks.indexOf(FA_DOOR)
 if(!open&&i<0)blocks.push(FA_DOOR)
 if(open&&i>=0){blocks.splice(i,1);shake(.18,2);bossSound('slam',.4)}
}
function faucheReset(){
 Object.assign(fa,{state:(navigator.webdriver||faQuiet)&&!faTest?'off':'wait',move:'repos',k:0,t:0,x:FA_START,face:-1,
  hp:FA_HP,lag:FA_HP,lagWait:0,bar:0,hurt:-1,wait:0,posture:0,from:0,run:0,cool:{},habits:[],last:'',fade:0,clock:0,shocks:[],fx:[],chain:'',queue:[],arcs:[],pattern:'',cut:null,y:0,chainHits:0,chainLast:-9,escaped:-99,jump:null})
 fa.struck=new Set()
 // Avec ?fauche, on arrive directement sur la terrasse.
 faDoor(faTest||(typeof boss!=='undefined'&&boss.state==='gone')||fa.state==='gone')
}
faucheReset()
function faPhase2(){return fa.hp<=FA_HP/2}
function faStep(){return FA_MOVES[fa.move][Math.min(fa.k,FA_MOVES[fa.move].length-1)]}
function faFrame(){return fa.state==='saut'?fa.jump.frame:faStep()[0]}
function faRole(){return fa.state==='saut'?'':faStep()[2]||''}
function faPlay(name){fa.move=name;fa.k=0;fa.t=0}
function faBox(list,f){
 const b=FA[list][f]
 if(!b)return null
 return fa.face>0?{l:fa.x+b[0]*FAS,r:fa.x+b[2]*FAS,t:fa.y+b[1]*FAS,b:fa.y+b[3]*FAS}:{l:fa.x-b[2]*FAS,r:fa.x-b[0]*FAS,t:fa.y+b[1]*FAS,b:fa.y+b[3]*FAS}
}
function faToward(){return Math.sign(px-fa.x)||fa.face}
// Un coup porté par le Fauche-Astre rompt l'enchaînement de l'héroïne.
function faHurts(){const h=hearts;hurtPlayer(fa.x,'Fauche-Astre · '+fa.move,fa.move==='charge'?'charge':fa.move==='ascension'?'ascension':'blessure');if(hearts<h)fa.chainHits=0}
// ---- Saut de survie --------------------------------------------------------------
// Repère du corps : le crâne de l'image (y depuis les pieds de l'ancre).
function faHead(f){return (FA.head[f]||[0,-78])[1]}
// Hauteur des pieds au-dessus du sol pour l'image f posée à fa.y.
function faFeet(f){const b=FA.body[f];return -(fa.y+(b?b[3]:0))}
function faEscape(){
 const away=-faToward(),room=away>0?FA_R-40-fa.x:fa.x-FA_L-40
 // Dos au mur : il se retourne et bondit par-dessus l'héroïne.
 const over=room<200
 fa.face=over?away:-away
 fa.queue=[];fa.chainHits=0;fa.escaped=fa.clock
 faJump(over?'over':'back')
 bossSound('growl',.5)
}
// Saut vers l'arrière (par rapport à son regard) : petit saut d'espacement ou saut de survie.
function faJump(kind){
 const room=fa.face<0?FA_R-40-fa.x:fa.x-FA_L-40
 if(kind==='hop'&&room<50){faGuard(.25);return}
 fa.cool.recul=fa.clock
 const from=fa.move==='desequilibre'?PLOIE:RC(1)
 fa.state='saut';fa.arcs=[];fa.cut=null
 fa.jump={phase:'elan',t:0,kind,dir:-fa.face,vx:0,vy:0,head:faHead(from),frame:from,from:fa.x}
}
function faJumpTick(dt){
 const j=fa.jump
 j.t+=dt
 // Pose posée sur le repère du corps : le crâne de l'image tombe sur la trajectoire.
 const pose=f=>{j.frame=f;fa.y=Math.min(0,j.head-faHead(f))}
 if(j.phase==='elan'){
  // Bascule du poids vers l'arrière, puis le corps se ramasse et pousse.
  const hop=j.kind==='hop',lean=hop?.04:.05,push=hop?.10:.13
  const f=j.t<lean?(j.frame===PLOIE?PLOIE:RC(1)):RC(2)
  j.frame=f;fa.y=0;j.head=faHead(f)
  if(j.t>=lean&&!j.dust){j.dust=1;faDust(fa.x+j.dir*6,hop?3:5,-j.dir)}
  if(j.t>=push){
   const k=FA_JUMP[j.kind]
   j.phase='vol';j.t=0;j.vx=k.vx*j.dir;j.vy=k.vy
   // Décollage : le corps passe à la pose repliée, pieds au sol à l'instant de la poussée.
   j.head=faHead(RC(3));j.frame=RC(3);fa.y=0
   faDust(fa.x,hop?4:7,-j.dir);bossSound('swish',hop?.3:.55);if(!hop)bossSound('whoosh',.35)
  }
 }else if(j.phase==='vol'){
  j.vy+=FA_GRAV*dt;j.head+=j.vy*dt
  const nx=fa.x+j.vx*dt
  fa.x=clamp(nx,FA_L+40,FA_R-40);if(fa.x!==nx)j.vx=0
  // Montée et sommet jambes repliées ; dès que la chute s'amorce, les jambes se
  // tendent vers le sol (le crâne reste sur la trajectoire, seules les jambes bougent).
  const reach=j.vy>150
  pose(reach?RC(4):RC(3))
  if(j.vy>0&&j.head-faHead(j.frame)>=0){
   // Contact : les pieds touchent le sol.
   j.phase='reception';j.t=0;fa.y=0;j.frame=RC(4);j.slide=j.vx*.55
   const n=j.kind==='hop'?3:6
   faDust(fa.x-j.dir*4,n,j.dir);faDust(fa.x+j.dir*10,n-2,-j.dir);if(j.kind!=='hop')shake(.06,1);bossSound('wave',j.kind==='hop'?.2:.4)
  }
 }else if(j.phase==='reception'){
  // Amorti : contact, genoux qui plient, puis le corps remonte en garde. Il glisse encore un peu.
  j.slide*=Math.exp(-dt*9)
  fa.x=clamp(fa.x+j.slide*dt,FA_L+40,FA_R-40)
  if(Math.abs(j.slide)>40&&Math.random()<dt*30)faDust(fa.x+j.dir*12,1,-j.dir)
  // Ordre du dessinateur (rangée « recul ») : la réception genoux pliés tient
  // pendant l'amorti et la glissade, puis le poids revient (écharpe qui retombe à
  // mi-course) et la garde se reforme. Le crâne remonte de 4 px, sans à-coup.
  const sc=j.kind==='hop'?.75:1
  j.frame=j.t<.15*sc?RC(4):j.t<.23*sc?RC(1):RC(5);fa.y=0
  if(j.t>=.33*sc){
   const kind=j.kind
   fa.jump=null;fa.y=0
   // Petit saut d'espacement : la suite de l'enchaînement, ou la garde.
   if(kind==='hop'){if(fa.queue.length)faNext();else faGuard(faPhase2()?.25:.45);return}
   // Revenu en garde, il reprend la main une fois sur deux par une charge.
   if(rand()<(faPhase2()?.7:.5))faStart('charge')
   else faGuard(.35)
  }
 }
}
// L'héroïne vue par le Fauche-Astre : distance, côté, en l'air ou non.
// En l'air pour de vrai (saut, chute, dash), pas la lévitation de la garde.
function faAir(){return !ground&&mode!=='idle'&&py<-20}
function faSees(){return px>FA_L+20&&Math.abs(px-fa.x)<360&&py>-260}
// Habitudes de l'héroïne sur les dernières secondes : sauts, distance, collée à lui.
function faHabit(kind){fa.habits.push({kind,t:fa.clock})}
function faCount(kind){return fa.habits.filter(h=>h.kind===kind&&fa.clock-h.t<8).length}
function faStart(name){
 if(name==='recul'){fa.face=faToward();faJump('hop');return}
 fa.state='act';fa.face=faToward();faPlay(name);fa.last=name;fa.chain=''
 fa.cool[name]=fa.clock
 if(name==='charge'){fa.run=0;fa.from=fa.x;bossSound('charge',.6)}
 else if(name==='frappe')bossSound('growl',.55)
 else bossSound('glint',.55)
}
// Un enchaînement : le premier geste part, les suivants attendent dans la file.
function faPattern(name){
 fa.pattern=name;fa.queue=FA_PATTERNS[name].slice(1)
 // Seconde phase : la ruée fait trois passages, la moisson repart d'un fauchage.
 if(faPhase2()&&name==='ruee')fa.queue.push('charge')
 if(faPhase2()&&name==='moisson')fa.queue.push('fauchage')
 faStart(FA_PATTERNS[name][0])
}
// Geste suivant de la file, adapté à la position de l'héroïne à cet instant.
function faNext(){
 let n=fa.queue.shift()
 const d=Math.abs(px-fa.x),behind=Math.sign(px-fa.x)!==fa.face
 if(n==='revers'&&!(behind&&d<110))n=d<80?'frappe':'fauchage'
 if(n==='ascension'&&!faAir())n=d<80?'frappe':'fauchage'
 if(n==='fauchage'&&d>200)n='charge'
 faStart(n)
}
function faDecide(){
 const d=Math.abs(px-fa.x),p2=faPhase2(),air=faAir()
 const ready=n=>fa.clock-(fa.cool[n]??-99)>({revers:2.4,ascension:1.6,charge:1.2,frappe:1.2,fauchage:.6})[n]
 fa.queue=[];fa.pattern=''
 // Il lit d'abord la position : derrière lui, au-dessus de lui.
 if(Math.sign(px-fa.x)!==fa.face&&d<96&&ready('revers'))return faStart('revers')
 if(air&&d<110&&ready('ascension'))return rand()<.5?faPattern('ciel'):faStart('ascension')
 const jumps=faCount('jump'),far=faCount('far'),close=faCount('close')
 // Choix pondérés : gestes seuls ou enchaînements (préfixe « * »).
 const options=d<72?[['frappe',3+close],['*tempete',3],['fauchage',1],['*breche',1.5+close*.5]]:
  d<170?[['fauchage',2],['*moisson',3.5],['charge',2],['*eclair',2],['frappe',.6],['ascension',jumps*1.2]]:
  [['*ruee',3+far],['charge',2],['*eclair',1.5],['course',1]]
 const base=n=>n[0]==='*'?FA_PATTERNS[n.slice(1)][0]:n
 const weight=([n,w])=>!ready(base(n))&&n!=='course'&&base(n)!=='recul'?0:n===fa.last?w*.35:w
 const total=options.reduce((a,o)=>a+weight(o),0)
 if(total<=0){fa.state='garde';fa.wait=.25;return}
 let x=rand()*total
 for(const o of options)if((x-=weight(o))<0){
  if(o[0]==='course'){fa.state='course';faPlay('course');return}
  if(o[0][0]==='*'){fa.last=o[0];return faPattern(o[0].slice(1))}
  return faStart(o[0])
 }
}
function faGuard(pause){
 fa.state='garde';faPlay('repos');fa.k=Math.floor(rand()*6)
 fa.wait=pause??FA_PAUSE[faPhase2()?1:0]*(.8+rand()*.4)
}
function faucheTick(dt){
 if(!FA)return
 // Ouverte quand le Gardien est vaincu, ou dès que le Fauche-Astre l'est (passage déjà fait).
 faDoor(faTest||boss.state==='gone'||fa.state==='gone')
 if(fa.state==='off')return
 fa.clock+=dt
 if(fa.hurt>=0&&(fa.hurt+=dt)>.18)fa.hurt=-1
 if(fa.lagWait>0)fa.lagWait-=dt
 else fa.lag+=(fa.hp-fa.lag)*(1-Math.exp(-dt*5))
 const engaged=fa.state!=='wait'&&fa.state!=='gone'&&fa.state!=='mort'
 fa.bar+=((engaged&&px>FA_L-60?1:0)-fa.bar)*(1-Math.exp(-dt*6))
 fa.habits=fa.habits.filter(h=>fa.clock-h.t<8)
 // Habitudes : un saut près de lui, une distance gardée, un corps à corps.
 if(engaged){
  const d=Math.abs(px-fa.x)
  if(faAir()&&vy<-200&&d<200&&!fa.inAir){fa.inAir=1;faHabit('jump')}
  if(ground)fa.inAir=0
  if((fa.habitTick=(fa.habitTick||0)+dt)>1){fa.habitTick=0;if(d>230)faHabit('far');else if(d<70)faHabit('close')}
 }
 // Avance des images.
 const list=FA_MOVES[fa.move]
 const before=fa.k
 fa.t+=dt*1000
 while(fa.k<list.length&&fa.t>=list[fa.k][1]){fa.t-=list[fa.k][1];fa.k++}
 if(fa.move==='repos'||fa.move==='course')fa.k%=list.length
 const done=fa.k>=list.length
 const step=list[Math.min(fa.k,list.length-1)],role=step[2]||''
 // Pas en avant pendant l'image (lame portée).
 if(step[3]&&fa.state==='act')fa.x=clamp(fa.x+fa.face*step[3]*dt*1000/step[1],FA_L+40,FA_R-40)
 if(fa.state==='wait'){
  fa.face=faToward()
  if(faSees()){bossSound('growl',.7);faGuard(.7)}
 }else if(fa.state==='garde'){
  fa.face=faToward()
  const d=Math.abs(px-fa.x)
  if(px<FA_L-80){fa.state='wait';faPlay('repos');return}
  // Danse des distances : il recule si on le colle, avance si on s'éloigne.
  if(d<46&&fa.clock-(fa.cool.recul??-99)>2){fa.face=faToward();faJump('hop')}
  else if(d>FA_KEEP+90&&fa.wait<.6){fa.state='course';faPlay('course')}
  else if((fa.wait-=dt)<=0||(Math.sign(px-fa.x)!==fa.face&&d<96))faDecide()
  else if(faAir()&&d<110&&fa.clock-(fa.cool.ascension??-99)>2.2&&fa.wait<.5)faStart('ascension')
 }else if(fa.state==='course'){
  fa.face=faToward()
  fa.x=clamp(fa.x+fa.face*FA_RUN*dt,FA_L+40,FA_R-40)
  const d=Math.abs(px-fa.x)
  if(Math.random()<dt*6)faDust(fa.x-fa.face*14,1,-fa.face)
  if(d<FA_KEEP||fa.x<=FA_L+40||fa.x>=FA_R-40){fa.wait=Math.min(fa.wait,.15);faDecide()}
 }else if(fa.state==='act'){
  if(role==='dash'){
   // Charge : traverse jusqu'à 380 px, dépasse l'héroïne de 110 px, s'arrête au mur.
   // L'entaille suit la pointe de la lame.
   if(before!==fa.k){bossSound('rush',.95);faDust(fa.x-fa.face*20,6,-fa.face);fa.cut={x0:fa.x+fa.face*40,x1:fa.x+fa.face*60,face:fa.face,t:0,live:true}}
   const v=FA_DASH*dt
   fa.x=clamp(fa.x+fa.face*v,FA_L+40,FA_R-40);fa.run+=v
   if(Math.random()<dt*20)faDust(fa.x-fa.face*24,1,-fa.face)
   if(fa.cut)fa.cut.x1=fa.x+fa.face*62
   const past=(fa.x-px)*fa.face>110
   if(fa.run>FA_DASH_RUN||past||fa.x<=FA_L+40||fa.x>=FA_R-40){
    fa.k++;fa.t=0;faDust(fa.x+fa.face*18,7,fa.face);bossSound('swish',.9)
    if(fa.cut)fa.cut.live=false
    fa.arcs.push({...FA_ARCS.charge,face:fa.face,t:0,hit:false})
   }
  }else if(role==='brake'){
   fa.x=clamp(fa.x+fa.face*FA_DASH*.25*(1-fa.t/step[1])*dt,FA_L+40,FA_R-40)
  }
  // Frappe lourde : à l'impact, une onde de choc file au sol des deux côtés.
  if(fa.move==='frappe'&&before<4&&fa.k>=4){
   const tipX=fa.x+fa.face*38
   fa.shocks.push({x:tipX,t:0});feedback('sol',tipX,0,fa.face,'Fauche-Astre','sol',0,fa.move,'pierre');bossSound('slam',.95)
   for(let i=0;i<10;i++)fa.fx.push({x:tipX+(rand()-.5)*14,y:-2,vx:(rand()-.5)*160,vy:-60-rand()*120,t:0,life:.35+rand()*.25,kind:'spark'})
  }
  if(before!==fa.k&&role==='hit'&&FA_MOVES[fa.move][before]?.[2]!=='hit'){
   bossSound(fa.move==='revers'||fa.move==='ascension'?'spin':'swish',.85)
   if(FA_ARCS[fa.move])fa.arcs.push({...FA_ARCS[fa.move],face:fa.face,t:0,hit:false})
  }
  // Enchaînement : la suite part dès la fin de la lame, sans ouverture intermédiaire.
  if(fa.queue.length&&(role==='open'||done)){faNext();return}
  if(done){
   // Seconde phase : si l'héroïne a franchi le fauchage ou la charge, il enchaîne.
   const behind=Math.sign(px-fa.x)!==fa.face&&Math.abs(px-fa.x)<140
   if(faPhase2()&&behind&&(fa.move==='fauchage'||fa.move==='charge')&&fa.chain!=='done'){
    const next=fa.move==='fauchage'?'revers':'ascension'
    faStart(next);fa.chain='done';return
   }
   faGuard()
  }
 }else if(fa.state==='degats'){
  fa.x=clamp(fa.x-fa.face*36*dt,FA_L+40,FA_R-40)
  if(done){
   // Après un coup reçu en garde : il se dégage, ou riposte si l'on reste collé.
   const d=Math.abs(px-fa.x)
   if(Math.sign(px-fa.x)!==fa.face&&d<96)faStart('revers')
   else if(d<70&&rand()<.5&&fa.clock-(fa.cool.recul??-99)>2){fa.face=faToward();faJump('hop')}
   else faGuard(.35)
  }
 }else if(fa.state==='saut'){
  faJumpTick(dt)
 }else if(fa.state==='desequilibre'){
  if(done){fa.posture=0;faGuard(.3)}
 }else if(fa.state==='mort'){
  if(fa.k>=list.length-1&&fa.t>200)fa.fade+=dt
  if(fa.fade>0&&Math.random()<dt*14)fa.fx.push({x:fa.x+(rand()-.5)*60,y:-4-rand()*10,vx:(rand()-.5)*20,vy:-30-rand()*40,t:0,life:.7+rand()*.5,kind:'ember'})
  if(fa.fade>1.6)fa.state='gone'
 }
 faEffects(dt)
 if(fa.state==='gone'||fa.state==='mort'||fa.state==='wait')return
 // Coups portés par le Fauche-Astre : lame relevée sur le dessin, corps pendant la charge.
 const box=playerBox()
 const f=faFrame()
 if(fa.state==='act'){
  let hit=false
  if(role==='hit'){const b=faBox('blade',f);hit=!!b&&overlap(b,box)}
  if(role==='dash'||(role==='brake'&&fa.t<120)){
   const b=faBox('body',f),l=faBox('blade',f)
   hit=(b&&overlap(b,box))||(l&&overlap(l,box))
  }
  if(hit)faHurts()
 }
 strikeFauche()
}
function strikeFauche(){
 const s=slashBox()
 if(!s)return
 const key=attackCount*4+s.cut
 if(fa.struck.has(key))return
 // En plein saut de survie, il est hors d'atteinte ; le petit saut, lui, se punit.
 if(fa.state==='saut'&&fa.jump.kind!=='hop')return
 const body=faBox('body',faFrame())
 const pt=contact(s,body)
 if(!pt)return
 fa.struck.clear()
 fa.struck.add(key)
 const role=faRole()
 const breakStance=role==='open'&&fa.posture+(fa.move==='frappe'?2:1)>=4
 blade(fa,s,pt,'Fauche-Astre','lame',1,breakStance?'rupture':null);fa.hurt=0;fa.lagWait=.45
 // Coups enchaînés : moins d'une seconde d'écart entre deux coups reçus.
 fa.chainHits=fa.clock-fa.chainLast<=FA_CHAIN_GAP?fa.chainHits+1:1;fa.chainLast=fa.clock
 if(!fa.hp){fa.arcs=[];fa.shocks=[];fa.cut=null;fa.state='mort';faPlay('mort');fa.fade=0;bossSound('boom',.6);bossSound('flash',.4);return}
 // Instinct de survie : au septième coup d'affilée, il bondit hors de portée.
 if(fa.chainHits>=FA_ESCAPE&&fa.clock-fa.escaped>FA_ESCAPE_COOL){faEscape();return}
 if(fa.state==='saut')return
 if(fa.state==='desequilibre')return
 // Ouverture : la jauge d'équilibre se remplit, plus vite sur la lame plantée.
 if(role==='open'){
  fa.posture+=fa.move==='frappe'?2:1
  if(fa.posture>=4){fa.state='desequilibre';faPlay('desequilibre');fa.posture=0;bossSound('wave',.5);return}
  return
 }
 // Préavis et lame active : il ne bronche pas (le coup porte, sans l'interrompre).
 if(fa.state==='act')return
 if(fa.state==='garde'||fa.state==='course'||fa.state==='wait'){
  fa.face=faToward();fa.state='degats';faPlay('degats')
 }
}
function faDust(x,n,side){
 for(let i=0;i<n;i++)fa.fx.push({x:x+(rand()-.5)*10,y:-1,vx:side*(20+rand()*80),vy:-15-rand()*45,t:0,life:.4+rand()*.3,kind:'dust'})
}
// Point du monde dans l'arc blanc ? u : position le long de l'arc (0 départ, 1 arrivée).
function faArcAt(a,wx,wy){
 const cx=fa.x+a.face*a.cx,dx=(wx-cx)*a.face,dy=wy-a.cy,r=Math.hypot(dx,dy)
 if(r>a.R||r<a.R-a.w||wy>0)return false
 let th=Math.atan2(dy,dx)*180/Math.PI
 const lo=Math.min(a.a0,a.a1),hi=Math.max(a.a0,a.a1)
 while(th<lo)th+=360
 while(th>hi&&th-360>=lo)th-=360
 if(th<lo||th>hi)return false
 const u=(th-a.a0)/(a.a1-a.a0)
 const head=clamp(a.t*1000/a.sweep,0,1),tail=clamp((a.t*1000-a.sweep)/a.fade,0,1)
 if(u>head||u<tail)return false
 // Croissant : épais au milieu, effilé aux deux pointes.
 return r>=a.R-a.w*Math.pow(Math.sin(Math.PI*u),.7)
}
function faEffects(dt){
 const box=playerBox()
 for(const a of fa.arcs){
  a.t+=dt
  // La zone blanche blesse tant qu'elle se trace et au début de son effacement.
  if(!a.hit&&a.t*1000<a.sweep+a.fade*.5&&fa.state==='act'){
   for(let y=box.t;y<=box.b&&!a.hit;y+=4)for(let x=box.l;x<=box.r;x+=4)if(faArcAt(a,x,y)){a.hit=true;faHurts();break}
  }
 }
 fa.arcs=fa.arcs.filter(a=>a.t*1000<a.sweep+a.fade)
 // Entaille : elle reste un instant après la charge, puis s'efface depuis son départ.
 if(fa.cut&&!fa.cut.live&&(fa.cut.t+=dt)>.32)fa.cut=null
 for(const w of fa.shocks){
  w.t+=dt
  for(const side of [-1,1]){
   const x=w.x+side*(10+w.t*320)
   if(w.t<.5&&ground&&py>-2&&Math.abs(px-x)<11)hurtPlayer(w.x,'onde')
  }
 }
 fa.shocks=fa.shocks.filter(w=>w.t<.6)
 for(const p of fa.fx){p.t+=dt;p.vy+=(p.kind==='ember'?-20:280)*dt;p.x+=p.vx*dt;p.y=Math.min(-1,p.y+p.vy*dt);p.vx*=1-dt*3}
 fa.fx=fa.fx.filter(p=>p.t<p.life)
}
// ---- Dessin --------------------------------------------------------------------
const faWhite=[]
function faWhiteCell(f){
 if(faWhite[f])return faWhite[f]
 const c=document.createElement('canvas');c.width=FA.w;c.height=FA.h
 const x=c.getContext('2d');x.drawImage(imgs.fauche,f%6*FA.w,Math.floor(f/6)*FA.h,FA.w,FA.h,0,0,FA.w,FA.h)
 x.globalCompositeOperation='source-in';x.fillStyle='#ffffff';x.fillRect(0,0,FA.w,FA.h)
 return faWhite[f]=c
}
function faucheDraw(ox,oy){
 if(!FA||fa.state==='off'||fa.state==='gone')return
 if(fa.x+ox<-140||fa.x+ox>wide+140)return
 const f=faFrame(),[ax,ay]=FA.anchor
 // Ombre au sol, comme celle de l'héroïne : plus étroite et plus pâle avec la hauteur.
 if(fa.fade<=0){
  const h=Math.max(0,faFeet(f)),spread=clamp(26-h*.15,6,26)
  g.save();g.globalAlpha=clamp(.6-h*.004,0,.6)
  rect(ox+fa.x-spread,oy,spread*2,2,'#18191ac0')
  rect(ox+fa.x-spread+2,oy+2,Math.max(1,spread*2-4),1,'#18191a99');g.restore()
 }
 g.save()
 g.translate(Math.round((ox+fa.x)*scale),Math.round((oy+fa.y)*scale))
 // Un pixel du dessin = un pixel de l'héroïne (2 points du canvas).
 g.scale(fa.face*FAS*scale,FAS*scale)
 if(fa.state==='degats'||fa.state==='desequilibre')g.translate(reaction(fa)*fa.face,0)
 if(fa.fade>0)g.globalAlpha=Math.max(0,1-fa.fade/1.6)
 g.drawImage(imgs.fauche,f%6*FA.w,Math.floor(f/6)*FA.h,FA.w,FA.h,-ax,-ay,FA.w,FA.h)
  if(fa.hurt>=0&&fa.hurt<.052&&hits.flash){
   g.save();g.globalAlpha*=hits.flash*.48*(1-fa.hurt/.052)
   g.drawImage(faWhiteCell(f),-ax,-ay);g.restore()
  }
 g.restore()
}
function faucheFront(ox,oy){
 if(!FA||fa.state==='off')return
 // Arcs de lame : aplat blanc au pixel près, comme ceux de l'héroïne.
 for(const a of fa.arcs){
  const cx=fa.x+a.face*a.cx
  for(let y=Math.floor(a.cy-a.R);y<=Math.min(0,a.cy+a.R);y++)for(let x=Math.floor(cx-a.R);x<=cx+a.R;x++)
   if(faArcAt(a,x+.5,y+.5))dot(ox+x,oy+y,FA_ARC_INK,1,2)
 }
 // Entaille de la charge : trait blanc effilé à hauteur de lame, épais près de la pointe.
 if(fa.cut){
  const c=fa.cut,len=Math.abs(c.x1-c.x0),gone=clamp(c.t/.32,0,1)
  for(let k=0;k<=len;k++){
   const u=k/Math.max(1,len)                   // 0 départ, 1 pointe
   if(u<gone)continue
   const x=c.x0+c.face*k,hw=Math.round(.5+2.5*Math.pow(u,1.6)*(1-gone*.6))
   for(let y=-hw;y<=hw;y++)dot(ox+x,oy-36+y,FA_ARC_INK,1,2)
  }
 }
 // Charge : traînées blanches derrière la lame.
 if(fa.state==='act'&&faRole()==='dash'){
  for(let i=0;i<4;i++){
   const y=-62+i*11+((i*7+Math.floor(fa.clock*30))%5),len=26+((i*13+Math.floor(fa.clock*40))%22)
   for(let k=0;k<len;k++)dot(ox+fa.x-fa.face*(30+k),oy+y,FA_ARC_INK,1-k/len,2)
  }
 }
 // Préavis : la pointe de la lame scintille, plus fort à mesure que le geste approche.
 if(fa.state==='act'&&faRole()==='tell'){
  const b=FA.blade[faFrame()]
  if(b){
   const corners=[[b[0],b[1]],[b[2],b[1]],[b[0],b[3]],[b[2],b[3]]]
   const [tx,ty]=corners.reduce((a,c)=>Math.hypot(c[0],c[1]+50)>Math.hypot(a[0],a[1]+50)?c:a)
   const x=ox+fa.x+fa.face*tx,y=oy+ty,p=clamp(fa.t/faStep()[1],0,1)
   const r=Math.round(2+4*Math.sin(Math.min(1,p*1.2)*Math.PI/2))
   for(let i=-r;i<=r;i++){dot(x+i,y,'#ffffff',1-Math.abs(i)/(r+1),2);dot(x,y+i,'#ffffff',1-Math.abs(i)/(r+1),2)}
   dot(x-1,y-1,'#fbc45d',1,2);dot(x+1,y-1,'#fbc45d',1,2);dot(x-1,y+1,'#fbc45d',1,2);dot(x+1,y+1,'#fbc45d',1,2)
  }
 }
 for(const w of fa.shocks){
  const q=w.t/.6
  for(const side of [-1,1]){
   const x=w.x+side*(10+w.t*320),h=Math.round(14*(1-q))
   for(let k=0;k<7;k++)for(let y=0;y<h-k;y++)dot(ox+x-side*k,oy-1-y,y<h*.45?'#fbc45d':y<h*.8?'#e8952a':'#a3602a',(1-q)*.95,2)
  }
 }
 for(const p of fa.fx){
  const a=1-p.t/p.life,x=ox+p.x,y=oy+p.y
  if(p.kind==='dust')dot(x,y,p.t<p.life*.4?'#eadbc4':'#bbab97',a*.85,2)
  else if(p.kind==='spark'){dot(x,y,'#fff1c0',a,2);dot(x-1,y,'#f59a23',a*.8,2)}
  else dot(x,y,Math.floor(p.t*12)%2?'#f9b93e':'#e78f21',a,2)
 }
}
