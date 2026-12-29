// Fixed world coordinates in sprite pixels. py is the bottom of the collision box.
const HALF=17, BODY=76, LOW=33, RUN=316, GRAVITY=1560
const blocks=[]
function block(left,top,width,height){blocks.push({l:left,r:left+width,t:top,b:top+height})}
// Short practice shaft to the left, steps, sprint, low ceiling, then a taller shaft.
block(-4100,0,10500,1200)
block(-4100,-1500,3716,1500)
// V57 : la salle s'ouvre sur l'arène du Gardien (2280 à 3400).
// V68 : le Bretteur est retiré ; de 3400 à 4600, un couloir mène à la terrasse.
// V63 : le mur devient une porte (fauche.js), qui ouvre sur la terrasse du
// Fauche-Astre (4600 à 5440), fermée par le nouveau mur du fond.
// V66 : ce mur devient à son tour une porte (bastion.js), sur le passage du Bastion
// (5440 à 6280), fermé par le mur du fond.
block(6280,-1500,300,1500)
block(-4100,-1700,10500,940)
const dropTest=new URLSearchParams(location.search).has('feline')
const spinTest=new URLSearchParams(location.search).has('sabre')
if(!dropTest&&!spinTest){
block(-208,-290,68,182)
block(-136,-396,172,34)
// Optional practice start for repeating an elevated catch.
if(new URLSearchParams(location.search).has('essai')){
 block(112,-175,170,40)
}else{
 block(180,-56,152,56)
 block(380,-112,158,112)
}
block(912,-124,88,74)
block(1340,-272,76,166)
block(1576,-356,114,356)
block(1752,-226,104,226)
block(1950,-116,116,116)
block(1134,-380,108,40)
block(902,-470,112,40)
block(666,-392,110,40)
block(454,-365,108,40)
block(184,-458,124,36)
// Corniches de l'arène : la haute de gauche fait face au torse du boss,
// celle du centre passe sous sa cape, celles de droite servent à l'esquive.
// Les basses laissent passer le personnage debout dessous (82 px au moins).
for(const [l,t,w] of [[2490,-112,110],[2640,-170,110],[2790,-112,110],[2940,-170,110],[3090,-112,110]]){
 block(l,t,w,34);blocks[blocks.length-1].arena=true
}
}
let py=0,vy=0,vx=0,base=0,ground=true,wall=0,wallGrace=0,lastWall=0,spentWall=0
let launchLock=0,jumpRequest=0,grace=0,airTime=0,wallTime=0,slideHeight=false
let entryLeft=0,landing=0,groundLevel=0
// A released face cannot catch the same fall again.
let releasedFace=null
const WALL_HOLD=1.4
const FOOT=6, BUFFER=.075, COYOTE=.0625, WALL_GRACE=.050
let followUp=false, stride=0, takeoff=0
function stickCurve(stick){
 const u=clamp((Math.abs(stick)-.15)/.85,0,1)
 return u?Math.sign(stick)*(.78+.22*u*(.8+.2*u)):0
}
function supported(b){
 return px+FOOT>b.l&&px-FOOT<b.r
}
// V58 · Attaque réactive. Les dessins d'origine sont conservés ; seul leur
// minutage change. L'ouverture du film (course et pirouette, poses 0 à 9,
// 400 ms) est retirée : l'attaque part de la garde (10) et de l'appel (11),
// le premier arc (12) sort après 65 ms au lieu de 480. La poussée a lieu
// pendant l'arc, plus avant (27 px au lieu de 110). Un second appui, à tout
// moment du premier coup, enchaîne le second arc (19) 35 ms après la garde.
// [pose, durée en ms, vitesse en px/s]
const CUT1=[[10,30,0],[11,35,80],[12,60,280],[13,45,120],[14,40,40]]
const GUARD=[[15,40,30],[16,40,20],[17,40,10],[18,40,0]]
const CUT2=[[18,35,60],[19,60,380],[20,45,200],[21,40,80],[22,40,40],[23,40,30],[24,40,20],[25,40,10]]
const RETURN=meta.return_clip.map((p,i)=>[p,40,i<2?20:0])
const ARC_END={cut1:210,cut2:180}
let atk={seq:'cut1',t:0}
function startAttack(){attackCount++;atk={seq:'cut1',t:0}}
function attackSeq(){return atk.seq==='cut1'?CUT1:atk.seq==='guard'?GUARD:atk.seq==='cut2'?CUT2:RETURN}
// Saut, dash et nouvel appui en file dès que l'arc en cours est achevé.
function attackOpen(){return mode!=='attack'||!(atk.seq in ARC_END)||atk.t>=ARC_END[atk.seq]}
function attackStep(dt,old,input=0){
 if(followUp&&(atk.seq==='guard'||atk.seq==='ret'||(atk.seq==='cut1'&&atk.t>=ARC_END.cut1))){
  atk={seq:'cut2',t:0}
 }
 const seq=attackSeq()
 let t=atk.t+dt*1000,k=0,start=0
 while(k<seq.length-1&&t>=start+seq[k][1])start+=seq[k++][1]
 if(t>=start+seq[k][1]){
  // Fin de séquence : garde puis retour, ou fin du second coup.
  if(atk.seq==='cut1'){atk={seq:followUp?'cut2':'guard',t:t-start-seq[k][1]};return attackStep(0,old,input)}
  if(atk.seq==='guard'){atk={seq:'ret',t:t-start-seq[k][1]};return attackStep(0,old,input)}
  mode='idle';return
 }
 const before=atk.t
 atk.t=t
 moveX(dir*dt*seq[k][2],BODY)
 pose=seq[k][0]
 const arc=atk.seq==='cut1'?65:atk.seq==='cut2'?35:-1
 if(before<=arc&&t>arc||(before===0&&arc===0))fx('slash')
 // Pousser le stick pendant le retour en garde relance la course.
 if(input&&(atk.seq==='ret'||(atk.seq==='cut2'&&t>=ARC_END.cut2+40)))mode='idle'
}
// Latch the animation before startJump assigns horizontal air velocity.
let runningJump=false,runSpeed=0,compactLanding=false,launchRise=0
const vertical=meta.clips.vertical
// Normalize the sheet's exposure times once. Velocity maps the apex to 0.5
// even after releasing Jump early, without advancing a separate frame clock.
function poseSelector(ids,durations){
 const total=durations.reduce((a,b)=>a+b,0)
 let elapsed=0
 const ends=durations.map(ms=>(elapsed+=ms)/total)
 return progress=>{
  for(let i=0;i<ends.length-1;i++)if(progress<ends[i])return ids[i]
  return ids[ends.length-1]
 }
}
let runningPose
function setStride(fraction){
 takeoff=fraction
 // Keep full-speed artwork and move exposure from extension to flexion.
 const weight=(1-fraction)*2
 const deltas=[34,42,-20,-22,-22,-22,-20,4,10,6,0,-12]
 const times=meta.run_jump_ms.map((ms,i)=>ms+weight*deltas[i])
 runningPose=poseSelector(meta.clips.saut,times)
}
setStride(1)
const compactPose=poseSelector(vertical,meta.vertical.flight_ms)
const landingTime=meta.vertical.landing_ms.reduce((a,b)=>a+b,0)/1000
function landingPose(left){
 let elapsed=(landingTime-left)*1000
 for(const [i,duration] of meta.vertical.landing_ms.entries()){
  if(elapsed<duration)return vertical[meta.vertical.flight+i]
  elapsed-=duration
 }
 return vertical[vertical.length-1]
}
function verticalPose(){
 // During a short hop gravity changes mid-ascent. Sync the tuck to the
 // actual apex, then extend the legs in time for the platform below.
 let phase=vy/645
 if(vy>=0){
  let drop=Infinity
  for(const b of blocks){
   if(supported(b)&&b.t>=py)drop=Math.min(drop,b.t-py)
  }
  const impact=Math.sqrt(vy*vy+2*GRAVITY*drop)
  phase=vy/Math.min(645,Math.max(1,impact))
 }
 const next=compactPose((1+phase)/2)
 // Drifting past a ledge must not reverse the extension of the knees.
 if(vy>0&&pose>=vertical[0]&&pose<=vertical[meta.vertical.flight-1]){
  return Math.max(next,pose)
 }
 return next
}
function heldJump(){
 return past[2]||keys.has('Space')||keys.has('ArrowUp')||keys.has('KeyW')||keys.has('KeyZ')||Array.from(pointers.values()).includes('jump')
}
// Choose the artwork once per ordinary takeoff. Wall kicks never draw.
const rollPose=poseSelector(meta.clips.salto,meta.salto_ms)
const runningRoll=poseSelector(meta.salto_run,meta.salto_ms)
let rollFromRun=false
const rollDuration=meta.salto_ms.reduce((a,b)=>a+b,0)/1000
let flipping=false, rollTime=0, rollDir=1
function chooseSalto(){return false}
function flipFrame(dt){
 // A short hop or a raised platform can shorten the available flight.
 // Finish opening the legs before touchdown without rewinding the turn.
 // The legs open sooner on a short press. At full height
 // retain the authored rhythm until the end of the turn.
 const falling=clamp((vy-75)/200,0,1)
 const early=clamp((.40-airTime+Math.max(0,vy)/GRAVITY)/.105,0,1)
 rollTime+=dt*(1+.24*falling*early)
 if(vy>=0){
  let drop=Infinity
  for(const b of blocks)if(supported(b)&&b.t>=py)drop=Math.min(drop,b.t-py)
  const left=(Math.sqrt(vy*vy+2*GRAVITY*drop)-vy)/GRAVITY
  rollTime=Math.max(rollTime,rollDuration-1.42*left)
 }
 if(rollTime+1e-9<rollDuration)return (rollFromRun?runningRoll:rollPose)((rollTime+1e-9)/rollDuration)
 flipping=false
 return runningJump?runningPose((vy+645)/1290):verticalPose()
}
// Ground-only visual override. Preserve intent across a short neutral crossing.
const turnPose=poseSelector(meta.clips.virage,meta.turn_ms)
const turnDuration=meta.turn_ms.reduce((a,b)=>a+b,0)/1000
let turnTime=Infinity,runTime=0,turnWindow=0
const roomStart=dropTest||spinTest?700:new URLSearchParams(location.search).has('boss')?2370:new URLSearchParams(location.search).has('fauche')?4700:new URLSearchParams(location.search).has('bastion')?5540:new URLSearchParams(location.search).has('mur')?1430:new URLSearchParams(location.search).has('salto')?790:new URLSearchParams(location.search).has('scarabees')?1090:0
px=cam=roomStart
let feline=null
function dropStart(){
 feline=null
 if(!dropTest)return
 ground=false;mode='air';py=base=groundLevel=-425;vy=0;pose=106
}
dropStart()
function resetRoom(){
 resetHits()
 spin=null
 skid=null;impulse=wake=brakeDust=null;spentAir=false;echoes=[]
 corner=null
 furyLeft=recharge=approach=climbKick=0
 turnTime=Infinity;runTime=turnWindow=0
 vault=null
 flipping=false;rollTime=0
 releasedFace=null
 clear();px=cam=roomStart;py=vx=vy=look=base=age=0;mode='idle';dir=1;pose=63
 ground=true;slideHeight=false;risingAt=Infinity;slideReleased=false
 wall=wallGrace=lastWall=spentWall=launchLock=jumpRequest=grace=airTime=wallTime=entryLeft=landing=groundLevel=0
 followUp=false;stride=0;runningJump=compactLanding=false;runSpeed=launchRise=0
 dropStart()
 bossReset()
 scarabReset()
 faucheReset()
 bastionReset()
 $('reset').blur()
}
$('reset').onclick=resetRoom
function jumpPress(){if(!gallery.open)jumpRequest=BUFFER}
function onFloor(){
 return blocks.some(b=>Math.abs(py-b.t)<.001&&supported(b))
}
function overhead(x=px,margin=0){
 return blocks.some(b=>x+HALF+margin>b.l&&x-HALF-margin<b.r&&py>b.t&&py-BODY<b.b)
}
// The hand must reach above the top edge to slide. Release as soon
// as the lower support clears the bottom, for both sliding and kicking.
// Only the existing kick buffer can outlive that contact.
const WALL_PALM=42, WALL_FOOT=16
function wallBlock(side,hand=false){
 if(!side)return false
 const face=px+side*HALF
 return blocks.find(b=>Math.abs(face-(side>0?b.l:b.r))<.2 &&
   (hand?py-WALL_PALM>=b.t:py>b.t+10) && py-WALL_FOOT<b.b)
}
function nearbyWall(side,hand=false){return !!wallBlock(side,hand)}
function moveX(dx,h){
 if(!dx)return 0
 let to=px+dx,hit=0
 for(const b of blocks){
  if(py<=b.t||py-h>=b.b)continue
  if(dx>0&&px+FOOT<=b.l+.001&&to+HALF>=b.l){to=Math.max(px,b.l-HALF);hit=1}
  if(dx<0&&px-FOOT>=b.r-.001&&to-HALF<=b.r){to=Math.min(px,b.r+HALF);hit=-1}
 }
 px=to;return hit
}
function moveY(dy,h){
 let to=py+dy
 ground=false
 for(const b of blocks){
  if(px+HALF<=b.l||px-HALF>=b.r)continue
  if(dy>=0&&supported(b)&&py<=b.t+.001&&to>=b.t){to=b.t;vy=0;ground=true}
  if(dy<0&&py-h>=b.b-.001&&to-h<=b.b){to=b.b+h;vy=0}
 }
 py=to
}
function startJump(side,input){
 spin=null
 impulse=null
 // Do not mistake the held run-in direction for a deliberate release
 // at the opposite wall. Any change of direction restores normal input.
 climbKick=mode==='climb'&&input===side?side:0
 flipping=!side&&chooseSalto();rollTime=0
 releasedFace=null
 const wasRunning=ground?mode==='run':!!runSpeed
 runningJump=!!side||(wasRunning&&input!==0&&Math.sign(runSpeed)===input)
 if(runningJump&&!side)setStride(stride)
 launchRise=mode==='idle'&&pose>=63&&pose<=86?floatHeight(age):0
 compactLanding=false;runSpeed=0
 jumpRequest=grace=wallGrace=airTime=wallTime=entryLeft=landing=0
 wall=0;ground=false;mode='air';age=0;queued='';slideHeight=false
 if(side){
  spentWall=side;dir=-side;vx=dir*345;vy=-654;launchLock=.415
 }else{
  spentWall=0;vx=input*stride*pace();vy=-645;launchLock=0
  if(input)dir=input
 }
 rollFromRun=runningJump;rollDir=dir
 fx('jump',side?1.09:1)
}
// A single aerial stride between landings. Preserve the existing collision
// sweep and gravity. The windup inherits velocity even on direction changes.
let impulse=null,spentAir=false,wake=null
const AIR_FIRST=331+meta.approach.length
const GROUND_FIRST=AIR_FIRST+12
let dashStyle="F",dashEffects=true,dashMono=false,dashCount=2
let echoes=[],brakeDust=null
// Les poses suivent les collisions existantes. Aucune commande en attente.
const CAT_FIRST=GROUND_FIRST+12
// Six expositions partagées avec le lecteur de planches. Un seul son
// pour le tour entier, à la première apparition du blanc.
const SPIN_FIRST=CAT_FIRST+56,spinMS=[80,40,64,42,48,90]
let spin=null
// Armé prolongé au plus jusqu'à 300 ms. Pendant le coup, la gravité s'allège
// (le personnage plane au sommet) et la plongée file vers l'avant.
// V56 : pirouette suspendue (dessins, planche et réglages conservés). true pour la réactiver.
const SPIN_ON=false
const SPIN_HOLD=300,SPIN_FLOAT=[1,.45,.45,.7,.7,.85],SPIN_GLIDE=[0,90,220,180,140,0]
function startSpin(){
 if(!SPIN_ON)return
 if(spin||wall||vault||corner||impulse||flipping)return
 const hop=ground
 if(hop){
  if((mode!=='idle'&&mode!=='run')||overhead())return
  const raw=direction()
  stride=Math.abs(raw)
  startJump(0,Math.sign(raw))
  // Bond plus haut (≈ 70 px) : l'armé se prolonge pendant la montée.
  vy=-470
 }else if(mode!=='air'||pose>=CAT_FIRST&&pose<SPIN_FIRST)return
 spin={time:0,index:0,hop,side:dir}
 pose=SPIN_FIRST
}
function stepSpin(dt){
 if(!spin)return
 if(mode!=='air'||ground||impulse||wall||vault||pose>=CAT_FIRST&&pose<SPIN_FIRST){
  spin=null;return
 }
 spin.time+=dt*1000
 // L'armé dure tant que le personnage monte : le coup part près du sommet.
 if(spin.index===0&&vy<-200&&(spin.held=(spin.held||0)+dt*1000)<SPIN_HOLD){
  spin.time=Math.min(spin.time,spinMS[0]-1e-3);pose=SPIN_FIRST;return
 }
 while(spin.time+1e-7>=spinMS[spin.index]){
  spin.time-=spinMS[spin.index++]
  if(spin.index===1)fx('slash')
  if(spin.index===spinMS.length){spin=null;return}
 }
 pose=SPIN_FIRST+spin.index
}
function catPose(dt){
 if(!ground){
  feline=null
  if(mode!=='air'||wall||impulse||vy<560)return
  let gap=Infinity
  for(const b of blocks)if(supported(b)&&b.t>=py)gap=Math.min(gap,b.t-py)
  if(gap<=65&&vy*vy+2*GRAVITY*gap>=720*720)
   pose=CAT_FIRST+4-Math.min(4,Math.floor(gap/13))
  return
 }
 const c=feline
 if(!c)return
 if((mode!=='idle'&&mode!=='run')||c.side!==dir||turnTime<turnDuration){
  feline=null;return
 }
 const moving=mode==='run'
 if(moving!==c.run){
  // Conserver la phase de compression si le stick change à l'impact.
  if(c.frame>6){
   if(moving)c.frame=7
   else {feline=null;return}
  }
  c.run=moving
 }
 if(c.fresh)c.fresh=false
 else c.frame+=60*dt*(c.hot?1.25:1)
 if(c.frame+1e-7>=(moving?13:37)){
  feline=null
  if(moving){age=.2;pose=31}
  else {age=0;pose=63}
  return
 }
 entryLeft=0
 pose=CAT_FIRST+(moving?42:5)+Math.floor(c.frame+1e-7)
}
function dashBurst(b,floor){
 wake={x:px-b.side*(floor?4+b.travel:16),y:py-(floor?0:25),side:b.side,time:0,floor}
 fx('wind',furyLeft?.91:.78)
}
function startGroundDash(side){
 if(!['idle','run'].includes(mode)||overhead()||nearbyWall(side))return
 const cycle=mode==='run'?age:0
 const incoming=mode==='run'?Math.max(0,runSpeed*side)/240:0
 const outgoing=Math.abs(direction())*pace()/240
 skid=null
 impulse={side,cycle,incoming,outgoing,fromIdle:mode==='idle',time:0,ground:true,extra:furyLeft?20:0,travel:0,
          hover:mode==='idle'&&pose>=63&&pose<=86?floatHeight(age):0}
 dir=side;mode='dash';pose=dashPose(impulse)
 age=entryLeft=landing=runSpeed=jumpRequest=0
 turnTime=Infinity;queued='';compactLanding=false
}
// La course parcourt 316 × 0,04 pixels par dessin. La foulée continue
// depuis l'âge de course et suit le déplacement réel, même sous Fury.
function dashPose(b){
 return (b.ground?GROUND_FIRST:AIR_FIRST)+Math.floor(b.cycle/.04)%12
}
const DASH_TICKS=48, AIR_TICKS=41
// Surface utile de la courbe aérienne à stick neutre, 34,5 pas en V69, 31 ici.
function airDashPeak(){return (furyLeft?856:730)*34.5/31}
function dashTravel(f,{extra,incoming,outgoing}){
 // Intégrale d'une rampe de 6 pas, plateau puis freinage sur 10 pas.
 const area=f<6?f*f/12:f<38?f-3:40-(DASH_TICKS-f)**2/20
 // Raccorder les vitesses de course sans déplacer la cible du dash.
 const u=Math.min(6,f),v=Math.max(0,f-38)
 const peak=(143.8+extra-3*incoming-5*outgoing)/40
 return peak*area+incoming*(u-u*u/12)+outgoing*v*v/20
}
// V72. Après les six poses de pirouette, la rangée laisse deux cases libres.
const SKID_FIRST=SPIN_FIRST+8
let skid=null
// V73 : prolonger uniquement les six dessins en appui. La glisse physique
// reste identique et toutes les commandes restent disponibles dès le contact.
const SKID_HOLD=24
function skidPose(f){
 const drawing=f-clamp((f-48)/2,0,SKID_HOLD)
 return SKID_FIRST+clamp(Math.floor((drawing-36+1e-8)/4),0,15)
}
// Le stick a pu revenir au neutre depuis le départ. Repartir de la position réelle au pas 36.
// Les 12 pas de compression se raccordent à 24 pas de glisse à freinage constant.
function skidTravel(f,b){
 const start=dashTravel(36,b),peak=start/33
 const glide=(143.8+b.extra-start-3*peak)/21
 if(f<48){
  const u=(f-36)/12
  return start+12*glide*u+3*(peak-glide)*(1-(1-u)**4)
 }
 return 143.8+b.extra-12*glide*Math.max(0,(72-f)/24)**2
}
function stepSkid(dt){
 const b=skid
 b.time+=dt
 const f=b.time*240
 const travel=skidTravel(f,b)
 const dx=b.side*(travel-b.travel)
 const hit=moveX(dx,BODY)
 b.travel=travel
 age=0
 if(!onFloor()){
  skid=null;ground=false;mode='air';vy=airTime=launchRise=0
  vx=dx/dt;runningJump=spentAir=true;setStride(1)
  pose=runningPose(.5)
 }else if(hit||f>=100+SKID_HOLD-1e-8){
  skid=null;pose=63
 }else pose=skidPose(f)
}
function stepGroundDash(dt,input){
 const b=impulse
 b.time+=dt
 const f=Math.min(DASH_TICKS,b.time*240+1e-8)
 if(!b.pushed){b.pushed=true;dashBurst(b,true)}
 if(f>=36&&b.fromIdle&&b.skidding===undefined)b.skidding=!input
 const travel=b.skidding?skidTravel(f,b):dashTravel(f,b)
 const dx=b.side*(travel-b.travel)
 const x0=px
 const hit=moveX(dx,BODY)
 b.cycle=(b.cycle+Math.abs(px-x0)/RUN)%.48
 b.travel=travel
 pose=dashPose(b)
 if(!onFloor()){
  ground=false;mode='air';vy=airTime=launchRise=0
  vx=dx/dt;runningJump=spentAir=true;setStride(1)
  b.ground=false;b.from=vx;b.peak=airDashPeak()
  pose=dashPose(b)
  return
 }
 if(b.skidding&&!hit)pose=skidPose(f)
 if((hit||f>=(b.skidding?48:42))&&!b.braked){
  b.braked=true
  if(hit||input!==dir)fx('brake',b.skidding?.46:.64)
  if(hit||input!==dir)brakeDust={x:px+b.side*(hit?9:16),y:py,side:b.side,time:0,
    duration:b.skidding&&!hit?.24:.16,radius:b.skidding&&!hit?4.6:4}
 }
 if(jumpRequest>0&&!overhead()){
  mode='run';runSpeed=dir*pace()
  startJump(0,input);airStep(dt,input);return
 }
 jumpRequest=Math.max(0,jumpRequest-dt)
 if(hit||f>=DASH_TICKS){
  impulse=null
  if(input&&(!hit||input!==dir)){mode='run';dir=input;age=b.cycle;pose=26+Math.floor(age/.04);runSpeed=input*stride*pace()}
  else {
   mode='idle';age=entryLeft=0;pose=63
   if(b.skidding&&!hit){skid=b;pose=skidPose(f)}
  }
 }
}
// Dash retiré du jeu à la demande de Raph (26 décembre 2026), en attendant sa décision. Tout son code reste en place :
// « ?avecdash » le rend, et l'atelier « ?dash » aussi.
const DASH=['avecdash','dash'].some(m=>new URLSearchParams(location.search).has(m))
if(!DASH)document.documentElement.classList.add('sansdash')
function pressAir(){
 if(!DASH)return
 if(ground){startGroundDash(Math.sign(direction())||dir);return}
 if(mode!=='air'||wall||wallGrace>0||spentAir||launchLock>.33)return
 const side=Math.sign(direction())||dir
 if(nearbyWall(side))return
 impulse={side,cycle:0,ground:false,time:0,from:vx,peak:airDashPeak()}
 pose=dashPose(impulse)
 spentAir=true
 dir=side;runningJump=true;flipping=false;climbKick=launchLock=grace=0
 setStride(1)
}
function driveAir(dt,input){
 const b=impulse
 b.time+=dt
 const f=b.time*240
 const ease=x=>{x=clamp(x,0,1);return x*x*(3-2*x)}
 if(f>=8&&!b.pushed){
  b.pushed=true
  // Brake a fall without resetting vertical speed to a second jump.
  if(vy>0)vy*=.38
  dashBurst(b,false)
 }
 const accel=ease(f/8),release=ease((f-29)/12)
 vx=(b.from+(b.side*b.peak-b.from)*accel)*(1-release)+input*stride*pace()*release
 if(f>=31&&input===-b.side)impulse=null
}

function airStep(dt,input){
 if(input!==climbKick||(climbKick&&!launchLock&&!nearbyWall(-climbKick)))climbKick=0
 if(climbKick)input=0
 airTime+=dt;launchLock=Math.max(0,launchLock-dt)
 if(impulse)driveAir(dt,input)
 else if(!launchLock){
  const desired=input*stride*pace()
  if(input)dir=input
  if(input||!spentWall)vx+=clamp(desired-vx,-2700*dt,2700*dt)
 }
 if(spin){
  const glide=SPIN_GLIDE[spin.index]
  if(glide&&vx*spin.side<glide)vx=spin.side*glide
 }
 const airX=px
 const hit=moveX(vx*dt,BODY)
 if(impulse)impulse.cycle=(impulse.cycle+Math.abs(px-airX)/RUN)%.48
 if(hit){vx=0;impulse=null}
 // A short jump can be cut early. A wall kick always clears the practice shaft.
 const gravity=(spin?SPIN_FLOAT[spin.index]:1)*(!spin?.hop&&!spentWall&&!heldJump()&&vy<0&&airTime>.105?GRAVITY*2.35:GRAVITY)
 vy=Math.min(785,vy+gravity*dt)
 const ahead=wallBlock(dir)
 const face=ahead||wallBlock(-dir)
 const contact=ahead?dir:face?-dir:0
 const previous=wall
 wall=0
 if(face&&face!==releasedFace&&contact!==spentWall&&(launchLock||input!==-contact)){
  if(previous===contact&&wallTime>=WALL_HOLD-1e-9){
   // Gravity takes over immediately. Do not refresh the kick grace.
   releasedFace=face
  }else{
   lastWall=contact;wallGrace=WALL_GRACE
   if(input===contact&&vy>=-45&&!jumpRequest&&tryLedge(face,contact))return
   if(vy>=-45&&nearbyWall(contact,true)){
    flipping=false
    if(!previous)fx('touch')
    wall=dir=contact
    wallTime=(previous===contact?wallTime:0)+dt
    vx=vy=0
   }
  }
 }else if(previous&&input===-previous){
  releasedFace=wallBlock(previous)
 }
 // From a stationary grip, drop in the compact descent pose and
 // keep looking away from the face while still alongside it.
 if(previous&&!wall){
  runningJump=false;spentWall=0;launchLock=0;launchRise=0
 }
 if(releasedFace&&face===releasedFace)dir=-contact
 const landingSpeed=Math.max(0,vy)
 moveY(vy*dt,BODY)
 if(ground){
  flipping=false;climbKick=0
  releasedFace=null
  wall=lastWall=spentWall=wallGrace=launchLock=airTime=0
  compactLanding=!runningJump&&!input
  runSpeed=0;launchRise=0
  landing=.065;mode=input?'run':'idle';age=0;pose=compactLanding?landingPose(landingTime):31;vx=0;fx('land',.42+.65*clamp(landingSpeed/720,0,1))
  if(landingSpeed>=720){
   feline={origin:px,side:dir,frame:0,run:!!input,hot:!!furyLeft,fresh:true}
  }
  if(!input)entryLeft=compactLanding?landingTime:.16
 }else if(wall)pose=wallFrame(wallTime)
 else if(impulse){
  const f=impulse.time*240
  if(f>=AIR_TICKS-1e-8){impulse=null;pose=runningPose((vy+645)/1290)}
  else pose=dashPose(impulse)
 }
 else if(flipping)pose=flipFrame(dt)
 else if(!runningJump)pose=verticalPose()
 else if(!spentWall)pose=runningPose((vy+645)/1290)
 else {
  // Wall kicks keep the original timing, including the first 45 ms.
  const phase=clamp((vy+645)/1290,0,.999)
  pose=95+Math.floor(phase*12)
  if(airTime<.045&&vy<0)pose=95
 }
}
function wallFrame(time){
 const rest=meta.wall_rest,{entry,entry_ms,loop_ms}=meta.wall_motion
 const ms=time*1000
 if(ms<entry*entry_ms)return rest[Math.floor(ms/entry_ms)]
 const phase=Math.floor((ms-entry*entry_ms)/loop_ms)
 return rest[entry+phase%(rest.length-entry)]
}
// Low ledges only. Reserve a clear landing and the space swept by the body.
let vault=null
const STEP_HEIGHT=56
const vaultMS=meta.vault.ms.reduce((a,b)=>a+b,0)
const vaultReach=meta.vault.ms.slice(0,5).reduce((a,b)=>a+b,0)
function tryVault(input){
 if(!ground||!input||mode!=='run'||dir!==input)return
 for(const b of blocks){
  const edge=input>0?b.l:b.r
  const gap=(edge-px)*input
  if(gap<HALF-.01||gap>52||py-b.t!==STEP_HEIGHT||b.r-b.l<70)continue
  const left=edge-(input>0?70:69),right=edge+(input>0?69:70)
  if(blocks.some(q=>q!==b&&q.r>left&&q.l<right&&q.b>b.t-82&&q.t<py))continue
  beginVault(b,input,gap,0)
  return
 }
}
// A low step can also be caught after a short hop. Measure the drop
// at the approach, since floating platforms may be only 34 pixels thick.
const mantleMS=meta.mantle.ms.reduce((a,b)=>a+b,0)
const gripMS=meta.vault.ms.slice(0,8).reduce((a,b)=>a+b,0)
function tryLedge(b,side){
 const height=py-b.t
 if(height<WALL_PALM-8||height>WALL_PALM+9||b.r-b.l<68)return false
 const edge=side>0?b.l:b.r
 const suspended=!blocks.some(q=>q!==b&&supported(q)&&q.t>=py&&q.t-b.t<=STEP_HEIGHT)
 const left=edge-(side>0?36:68),right=edge+(side>0?68:36)
 if(blocks.some(q=>q!==b&&q.r>left&&q.l<right&&q.b>b.t-82&&q.t<b.t+Math.max(height,suspended?57:36)))return false
 beginVault(b,side,HALF,suspended?0:gripMS)
 vault.suspended=suspended
 stepVault(0,side)
 return true
}
function beginVault(b,side,gap,ms){
 vault={edge:side>0?b.l:b.r,top:b.t,side,ms,index:0,gap}
 mode='vault';ground=false;flipping=false;releasedFace=null;dir=side
 grace=jumpRequest=entryLeft=landing=wall=wallGrace=launchLock=runSpeed=0
 lastWall=spentWall=wallTime=launchRise=airTime=0
 vx=vy=age=0;queued='';compactLanding=false
}
function stepVault(dt,input){
 const v=vault, {track,ms}=v.suspended?meta.mantle:meta.vault
 v.ms+=dt*1000*pace()/RUN
 let j=0,local=v.ms
 while(j<ms.length-1&&local>=ms[j])local-=ms[j++]
 if(!v.touched&&j>=(v.suspended?0:5)){fx('touch',.84);v.touched=true}
 v.index=j
 const [x,y]=track[j], [u,w]=track[j+1]||[v.suspended?34:52,0]
 const t=Math.min(1,local/ms[j])
 // Shorten the approach if the player starts near the corner.
 const approach=Math.max(0,1-v.ms/vaultReach)
 const dx=!v.suspended&&j<5?-26+(26-v.gap)*approach:x+(u-x)*t
 px=v.edge+v.side*dx;py=v.top+y+(w-y)*t
 pose=(v.suspended?meta.clips.suspension:meta.clips.voltige)[j]
 if(v.ms<(v.suspended?mantleMS:vaultMS))return
 vault=null;ground=true;grace=COYOTE;groundLevel=py
 if(input){
  dir=input;mode='run';age=.16;pose=30;runSpeed=input*stride*pace()
 }else{
  mode='idle';entryLeft=.16;age=0;pose=4
 }
 fx('land',.64)
}
// Backward layout. Commit to the facing at launch. Never step through
// an obstacle or onto a higher ledge, even when the feet clear it.
const dodgePose=poseSelector(meta.clips.esquive,meta.back_ms)
const dodgeDuration=meta.back_ms.reduce((a,b)=>a+b)/1000
// The torso clears the attack while loading, before the feet leave the floor.
const poseStart=n=>meta.back_ms.slice(0,n).reduce((a,b)=>a+b,0)/1000
const [pushTime,touchTime]=meta.back_contacts.map(poseStart)
const dodgeRise=meta.back_rise
let retreat=0,dodgeFloor=0,dodgeHover=0
function evading(){return mode==='dodge'&&age>=.06&&age<.42}
function startDodge(){
 if(!ground||vault||!(mode==='idle'||mode==='run'||(mode==='attack'&&attackOpen())))return
 let distance=208
 for(const b of blocks){
  if(b.t>=py||b.b<=py-BODY-dodgeRise)continue
  const gap=dir===1?px-b.r:b.l-px
  if(gap<0&&px+HALF>b.l&&px-HALF<b.r&&b.b<=py-BODY)return
  if(gap>=0)distance=Math.min(distance,gap-HALF)
 }
 if(distance<12)return
 dodgeHover=mode==='idle'&&pose>=63&&pose<=86?floatHeight(age):0
 dodgeFloor=py;retreat=-dir*distance
 mode='dodge';age=0;pose=dodgePose(0)
 runSpeed=vx=vy=turnWindow=runTime=jumpRequest=entryLeft=landing=grace=launchRise=0
 turnTime=Infinity;queued='';followUp=flipping=compactLanding=runningJump=false
}
function stepDodge(dt,input){
 const previous=age
 age+=dt
 const phase=t=>clamp((t-pushTime)/(touchTime-pushTime),0,1)
 const u=phase(previous),v=phase(age)
 pose=dodgePose(age/dodgeDuration)
 if(previous<touchTime){
  moveX(retreat*(v-u),BODY)
  // Ballistic height with a zero vertical derivative at half flight.
  moveY(dodgeFloor-4*dodgeRise*v*(1-v)-py,BODY)
  if(age>=touchTime){
   if(!ground){
    mode='air';age=airTime=0;vy=4*dodgeRise/(touchTime-pushTime)
    vx=retreat/(touchTime-pushTime);queued='';return
   }
   fx('step')
  }
 }
 if(age>=touchTime&&queued&&ttl>0){
  const next=queued;queued='';mode='idle';action(next);return
 }
 if(age>=touchTime&&(jumpRequest>0||(input&&age>=touchTime+.05)||age>=dodgeDuration)){
  mode='idle';age=0;entryLeft=.08;queued=''
 }
}

// Only continuous fast ground travel counts. A kick, fall, pivot or vault
// cannot refill the approach distance while the player is on a wall.
const FURY_TIME=10, FURY_REST=30, FURY_SPEED=1.25
let furyLeft=0,recharge=0,approach=0,climbKick=0,climbTop=0
function pace(){return RUN*(furyLeft>0?FURY_SPEED:1)}
function activateFury(){
 if(gallery.open||furyLeft||recharge)return
 furyLeft=FURY_TIME
 fx('fury')
}
$('fury').onclick=()=>{activateFury();$('fury').blur()}
const HOP_TIME=meta.approach.length/240, HOP_GAP=80, HOP_RISE=48
let corner=null
function enterClimb(travel){
 if(!furyLeft||!onFloor())return
 // Only commit on continuous ground with a clear path to the foot of the wall.
 const face=blocks.find(b=>{
  const gap=((dir>0?b.l:b.r)-px)*dir-HALF
  return gap>HOP_GAP-2&&gap<=HOP_GAP&&py-b.t>=114&&b.b>=py
 })
 if(!face)return
 const edge=dir>0?face.l:face.r, end=edge-dir*HALF
 if(travel+Math.abs(end-px)<86-1e-6)return
 if(!blocks.some(b=>b.t===py&&supported(b)&&end>=b.l&&end<=b.r))return
 const left=Math.min(px,end)-HALF,right=Math.max(px,end)+HALF
 if(blocks.some(b=>b!==face&&b.r>left&&b.l<right&&b.t<py&&b.b>py-BODY-HOP_RISE))return
 climbTop=face.t+WALL_PALM
 for(const b of blocks){
  if(b===face||b.t>=py||b.r<=edge-(dir>0?56:0)||b.l>=edge+(dir<0?56:0))continue
  climbTop=Math.max(climbTop,b.b+BODY)
 }
 if(py-climbTop<72)return false
 corner={x:px,y:py,end,u:0};pose=331
 climbKick=0
 mode='climb';ground=false;flipping=runningJump=compactLanding=false
 vx=vy=age=airTime=wallTime=grace=launchLock=entryLeft=landing=runSpeed=0
 wall=lastWall=spentWall=wallGrace=jumpRequest=launchRise=0
 releasedFace=null;queued=''
 return true
}
function stepCorner(dt,input){
 const c=corner
 // Keep the 75 ms loading phase grounded. In flight the hip follows
 // a ballistic arc, then sinks under load before the sprint accelerates.
 if(c.planted&&(jumpRequest||!furyLeft||input!==dir)){
  corner=null
  stepClimb(dt,input)
  return
 }
 if(!furyLeft||input!==dir){
  corner=null;mode='air';runningJump=false;age=0
  vx=0;vy=c.velocity||0
  airStep(dt,input)
  return
 }
 c.u=Math.min(1,c.u+dt/HOP_TIME)
 const t=c.u*meta.approach.length
 const w=Math.min(1,t/60)
 px=c.x+(c.end-c.x)*(w+.18*w*(1-w))
 const before=py
 if(t>=18&&!c.lifted){fx('jump',.85);c.lifted=true}
 if(t<=18)py=c.y
 else if(t<60){
  const u=(t-18)/42
  py=c.y-38*u-78*u*(1-u)
 }else if(t<74){
  const u=(t-60)/14
  py=c.y-30-8*(1-u)**2
 }else{
  const u=(t-74)/38
  py=c.y-30-18*u**3.48
 }
 c.velocity=(py-before)/dt
 pose=331+Math.min(meta.approach.length-1,Math.floor(t+1e-8))
 if(t>=60-1e-8){
  px=c.end
  if(!c.planted){fx('plant');c.planted=true}
  if(jumpRequest>0){corner=null;startJump(dir,input);pose=95;return}
 }
 if(c.u<1-1e-8)return
 py=c.y-HOP_RISE;corner=null
 age=.345;pose=meta.clips.ascension[8]
}
function stepClimb(dt,input){
 if(corner){stepCorner(dt,input);return}
 const side=dir
 if(jumpRequest>0){
  startJump(side,input)
  pose=95
  return
 }
 jumpRequest=0
 if(input===-side){
  releasedFace=wallBlock(side);lastWall=side;wallGrace=WALL_GRACE
  mode='air';age=0;airStep(dt,input)
  return
 }
 if(furyLeft&&input===side){
  const previous=pose
  age=(age+dt*FURY_SPEED)%.48
  pose=meta.clips.ascension[Math.floor(age/.04)]
  if(previous!==pose&&(pose===320||pose===326))fx('wall')
  moveY(Math.max(climbTop-py,-pace()*dt),BODY)
  if(py>climbTop+.001)return
 }
 mode='air';age=0
 const face=wallBlock(side,true)
 if(!face||onFloor()){
  ground=onFloor()
  if(ground){mode='idle';pose=63}
  return
 }
 if(input===side&&tryLedge(face,side))return
 wall=lastWall=side;wallGrace=WALL_GRACE
 wallTime=0;pose=wallFrame(0)
}
function tick(dt){
 if(wake&&(wake.time+=dt)>.28)wake=null
 if(brakeDust&&(brakeDust.time+=dt)>brakeDust.duration)brakeDust=null
 for(const e of echoes)e.time+=dt
 while(echoes.length&&echoes[0].time>.13)echoes.shift()
 if(furyLeft){
  furyLeft-=dt
  if(furyLeft<1e-8){furyLeft=0;recharge=FURY_REST}
 }else if(recharge){
  recharge-=dt
  if(recharge<1e-8)recharge=0
 }
 const startX=px,oldDir=dir
 t+=dt;ttl-=dt;wallGrace=Math.max(0,wallGrace-dt)
 const rawInput=direction(),input=Math.sign(rawInput),before=mode
 stride=Math.abs(rawInput)
 if(ground)grace=COYOTE;else grace=Math.max(0,grace-dt)
 // Les commandes interrompent la glissade dès la fin des 48 pas du dash.
 if(skid&&(mode!=='idle'||!ground||input||jumpRequest>0))skid=null
 if(skid){
  stepSkid(dt)
 }else if(mode==='dash'){
  stepGroundDash(dt,input)
 }else if(mode==='climb'){
  stepClimb(dt,input)
 }else if(mode==='dodge'){
  jumpRequest=Math.max(0,jumpRequest-dt)
  stepDodge(dt,input)
 }else{
 tryVault(input)
 if(vault){
  // A press on the last landing frames may start the next jump.
  jumpRequest=Math.max(0,jumpRequest-dt)
  stepVault(dt,input)
 }else{
  if(jumpRequest>0){
   if((ground||grace>0)&&!overhead()&&attackOpen())startJump(0,input)
   else if(!ground&&wallGrace>0&&lastWall!==spentWall)startJump(lastWall,input)
   jumpRequest=Math.max(0,jumpRequest-dt)
  }
  if(!ground){
   airStep(dt,input)
  }else{
   runSpeed=0
   let old=age;age+=dt;landing=Math.max(0,landing-dt)
   if(mode==='slide'){
    if(!Number.isFinite(risingAt)&&(!holdingSlide()||age>=releaseMax)){
     risingAt=holdingSlide()?releaseMax:clamp(old,releaseMin,releaseMax);exitTarget=input===dir?pace()*stride:0
    }
    const end=risingAt+slide.exit_ms/1000
    const first=slide.enter_ms/1000
    slideHeight=age>=first-.04&&(age<risingAt+.04||overhead())
    const dx=slideTravel(age,exitTarget)-slideTravel(old,exitTarget)
    const hit=moveX(dir*dx,slideHeight?LOW:BODY)
    if(hit&&age>=first&&age<risingAt)risingAt=age
    if(age+1e-9>=end){
     if(overhead()){mode='low';age=0}
     else mode='idle'
    }else if(age<first+.04)pose=50+Math.floor(age/.04)
    else if(age<risingAt||overhead())pose=meta.maintien[Math.max(0,Math.floor((age-first-.04)/.06))%8]
    else pose=55+Math.min(3,Math.floor((age-risingAt)/.04))
   }else if(mode==='attack'){
    attackStep(dt,old,input)
   }else if(mode==='low'){
    if(input)dir=input
    moveX(rawInput*172*dt,LOW);pose=54
    if(!overhead())mode='idle'
   }
   if(mode==='idle'&&before!=='idle'&&before!=='run'){
    age=old=0;slideHeight=false
    if(queued&&ttl>0)action(queued)
    queued=''
   }
   if(mode==='run'||mode==='idle'){
    const reverse=input===-dir&&turnWindow>0
    if(input){if(input!==dir)turnTime=Infinity;dir=input}
    if(input&&!moveX(dir*stride*pace()*dt,BODY)){
     if(mode!=='run'){age=0;old=0}
     else age=old+dt*stride*pace()/RUN
     mode='run';runSpeed=dir*stride*pace();entryLeft=0;compactLanding=false
     age%=.48;pose=26+Math.floor(age/.04)
     if(reverse){
      turnTime=runTime=turnWindow=0
      fx('brake')
     }
     if(turnTime<turnDuration){
      pose=turnPose(turnTime/turnDuration)
      turnTime+=dt
      // Join the matching extension in the ordinary run loop.
      age=.16
     }else if((pose===27||pose===33)&&Math.floor(old/.04)!==pose-26)fx('step',.5*stride+.5)
     if(before==='run'&&oldDir===input&&stride>=.97)
      enterClimb(approach+Math.abs(px-startX))
    }else{
     if(before!=='idle'){entryLeft=before==='attack'&&!followUp?0:.16;age=0;compactLanding=false}
     mode='idle'
     if(entryLeft>0){entryLeft=Math.max(0,entryLeft-dt);age=0}
     if(entryLeft>0)pose=compactLanding?landingPose(entryLeft):meta.hover.entry[4-Math.ceil(entryLeft/.04)]
     else{
      age%=hoverPeriod
      pose=meta.clips.repos[Math.floor(age*1000/meta.idle_ms)%meta.clips.repos.length]
     }
    }
   }
   if(ground&&!onFloor()){
    runningJump=!!runSpeed;if(runningJump)setStride(stride);launchRise=0;compactLanding=false
    ground=false;mode='air';vx=input*stride*pace();vy=0;age=airTime=entryLeft=0;queued='';slideHeight=false
   }
  }
 }
 }
 if(ground&&mode==='run'&&stride>=.97&&
    (before==='idle'||(before==='run'&&oldDir===input)))approach+=Math.abs(px-startX)
 else approach=0
 if(ground&&mode==='run'){
  runTime+=dt
  if(runTime>=.075)turnWindow=.055
 }else{
  runTime=0;turnTime=Infinity
  turnWindow=ground&&mode==='idle'&&!input&&before!=='attack'?Math.max(0,turnWindow-dt):0
 }
 // The camera leaves headroom for a jump and moves up only near the next floor.
 const aim=vault?vault.side*stride:mode==='run'?rawInput:mode==='slide'||mode==='attack'?dir:!ground&&!wall?rawInput*.55:0
 look+=(aim*Math.min(66,wide*.113)-look)*(1-Math.exp(-dt*5.2))
 const focus=arenaFocus(px+look)
 cam+=(focus-cam)*(1-Math.exp(-dt*10.5))
 cam=clamp(cam,px-wide*.22,px+wide*.22)
 // V63 : la vue s'arrête à la porte tant qu'elle est fermée, puis au mur de la terrasse.
 cam=clamp(cam,Math.min(0,-384+wide*.34),Math.max(1900,(blocks.includes(FA_DOOR)?4600:blocks.includes(BA_DOOR)?5440:6280)-wide*.34))
 if(mode!=='dash'&&(ground||wall||mode!=='air'))impulse=null
 if(impulse){
  const frame=impulse.time*240
  // Échantillons du trajet réel. Ne pas empiler de doubles contre un mur.
  if(frame<40&&frame>=(impulse.nextEcho||5)){
   echoes.push({x:px,y:py,side:dir,pose,time:0,hot:!!furyLeft,frame})
   impulse.nextEcho=(impulse.nextEcho||5)+6
  }
 }
 catPose(dt)
 stepSpin(dt)
 if(ground){spentAir=false;groundLevel=py}
 else groundLevel=clamp(groundLevel,py-32,py+102)
 base+=(arenaBase(groundLevel)-base)*(1-Math.exp(-dt*7))
 base=clamp(base,py-50-24*arenaWeight(),py+164+90*arenaWeight())
 bossTick(dt)
 scarabTick(dt)
 faucheTick(dt)
 bastionTick(dt)
}
