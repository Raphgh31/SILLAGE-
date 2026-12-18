// V67. Durées en ms, déplacement en pixels, moteurs faible / fort,
// fréquence du corps sonore, nombre de fragments, teinte du tranchant.
const profiles={
 vide:[0,0,0,0,0,0,'#fff'],
 léger:[13,.5,.16,.03,360,4,'#ffb151'],
 sabre:[26,1,.28,.13,260,6,'#ffe4ae'],
 revers:[34,1.4,.4,.21,210,8,'#fff2ce'],
 armure:[22,1,.32,.18,128,5,'#ffa358'],
 parade:[16,.8,.42,.07,880,6,'#cce8ff'],
 bloc:[18,1,.46,.12,620,7,'#ffd182'],
 noyau:[44,2,.34,.46,176,9,'#fff697'],
 bris:[59,2.6,.6,.54,110,14,'#ffc450'],
 blessure:[41,2,.32,.48,145,7,'#ff8793'],
 rupture:[50,2,.48,.41,226,10,'#ffe7a4'],
 poussée:[36,1.8,.46,.25,195,5,'#ffb875'],
 ascension:[40,1.7,.34,.37,310,6,'#ffd7bc'],
 charge:[47,2.4,.23,.58,106,8,'#ffac80'],
 sol:[30,1.8,.12,.4,86,9,'#ebc8a9'],
 projectile:[12,.7,.21,.08,185,4,'#ffc083'],
 mort:[55,2,.48,.48,134,11,'#ffcc7c'],
 final:[79,3,.54,.67,93,15,'#fff1c0']
}
const iq=new URLSearchParams(location.search),lab=iq.has('impacts')
function option(k){return iq.has(k)?clamp(Number(iq.get(k))||0,0,1):1}
const hits={stop:0,time:0,events:[],last:null,serial:0,pulse:-1,sound:-1,
 freeze:1,particles:option('particules'),camera:option('secousse'),flash:option('flash'),
 vibration:option('vibration'),speed:1,step:false,infinite:false,debug:iq.get('impacts')==='debug',inputs:[]}
function resetHits(){
 hits.stop=0;hits.locked=false;hits.last=null;hits.events.length=hits.inputs.length=0
 quake=[0,0]
}
function impactFrame(dt){
 hits.locked=false
 if(lab)dt=hits.step?1/60:dt*hits.speed
 hits.step=false
 while(dt>1e-9){
  // Consommer le temps suspendu, sans le restituer à la simulation.
  if(hits.stop>0){
   const d=Math.min(dt,hits.stop)
   hits.stop-=d;dt-=d
   if(!hits.stop)for(const m of hits.inputs.splice(0))action(m)
   continue
  }
  const d=Math.min(dt,1/240)
  hits.time+=d
  while(hits.events.length&&hits.time-hits.events[0].at>.36)hits.events.shift()
  tick(d);dt-=d
  if(lab&&hits.infinite){hearts=HEARTS;downTime=0}
 }
 hits.locked=hits.stop>0
}
function feedback(type,x,y,side,source,target,damage,state,material,id){
 const [ms,power,weak,strong,hz,count,color]=profiles[type]
 const e={type,x,y,side,source,target,damage,state,material,id:id??'e'+(++hits.serial),
  origin:source==='sabre'?[px,py]:[x-side*12,y],moving:!!direction(),fury:!!furyLeft,
  weak:type==='noyau',broken:type==='bris',fatal:type==='mort'||type==='final'||(target==='héroïne'&&!hearts),
  at:hits.time,ms,power,count,color}
 hits.last=e
 if(hits.events.length>=12)hits.events.shift()
 hits.events.push(e)
 hits.stop=Math.max(hits.stop,ms*.001*hits.freeze)
 if(hits.time-hits.sound>.025||ms>=40){
  hits.sound=hits.time
  bossSound('contact',.62,{hz:hz*(1+.025*Math.sin(hits.serial+attackCount)),type,material})
 }
 if(padMode&&hits.vibration&&hits.time-hits.pulse>.088){
  try{
   const a=Array.from(navigator.getGamepads()).find(p=>p?.vibrationActuator?.playEffect)?.vibrationActuator
   if(a){
    hits.pulse=hits.time
    Promise.resolve(a.playEffect('dual-rumble',{duration:Math.min(110,ms+28),
     weakMagnitude:weak*hits.vibration,strongMagnitude:strong*hits.vibration})).catch(()=>{})
   }
  }catch{}
 }
}
// Premier bord du corps rencontré par la lame. Tester le segment jusqu'au contact.
function contact(s,b){
 if(!b||!overlap(s,b))return null
 const x=clamp(px,Math.max(s.l,b.l),Math.min(s.r,b.r))
 const y=(Math.max(s.t,b.t)+Math.min(s.b,b.b))/2
 if(blocks.some(o=>o.t<y&&o.b>y&&o.l<Math.max(x,px)&&o.r>Math.min(x,px)))return null
 return [x,y]
}
// Translation sur la grille native, uniquement sur les poses de réaction.
function reaction(obj){
 if(obj.hurt<0||obj.hurt>.14||!obj.kick)return 0
 return Math.round(obj.kick*Math.sin(obj.hurt*32)*(1-obj.hurt/.14))
}
// Rapprocher le point graphique du premier pixel opaque sans élargir les
// boîtes de dégâts. Chaque planche est lue une seule fois.
const contactSheets=new WeakMap()
function onSurface(obj,s,point){
 if(obj===boss)return point
 const [sheet,data,f,k,b]=obj===ba?[imgs.bastion,BA,baFrame(),1,baBox('body',baFrame())]:
  obj===fa?[imgs.fauche,FA,faFrame(),FAS,faBox('body',faFrame())]:
  obj===duel?[imgs.duel,DUEL,duel.frame,DS,mirrorBox(DUEL.bodies[duel.frame]||DUEL.bodies[0])]:
  [imgs.scar,SCAR,scarFrame(obj),SCS,scarBox(obj)]
 if(!sheet?.naturalWidth||!b)return point
 let rgba=contactSheets.get(sheet)
 if(!rgba){
  const c=document.createElement('canvas')
  c.width=sheet.naturalWidth;c.height=sheet.naturalHeight
  const ctx=c.getContext('2d');ctx.drawImage(sheet,0,0)
  rgba=ctx.getImageData(0,0,c.width,c.height).data
  contactSheets.set(sheet,rgba)
 }
 const {w,h,cols=6,anchor:[ax,ay]}=data,face=obj.face||obj.dir
 let best=Infinity,at=point
 for(let y=Math.ceil(Math.max(s.t,b.t));y<=Math.min(s.b,b.b);y++){
  const row=Math.floor(ay+(y-(obj.y||0))/k)
  if(row<0||row>=h)continue
  const offset=(Math.floor(f/cols)*h+row)*sheet.naturalWidth+f%cols*w
  for(let x=Math.ceil(Math.max(s.l,b.l));x<=Math.min(s.r,b.r);x++){
   const cost=(x-point[0])**2+(y-point[1])**2
   if(cost>=best)continue
   const col=Math.floor(ax+face*(x-obj.x)/k)
   if(col>=0&&col<w&&rgba[4*(offset+col)+3]>150){best=cost;at=[x,y]}
  }
 }
 return at
}
function blade(obj,s,point,name,material,amount,kind){
 point=onSurface(obj,s,point)
 obj.kick=dir*(s.cut===2?5:3)
 const damage=Math.min(obj.hp,amount)
 obj.hp-=damage
 const type=!obj.hp?(obj===boss?'final':'mort'):kind||(s.cut===2?'revers':'sabre')
 feedback(type,...point,kind==='bloc'||kind==='parade'?-dir:dir,'sabre',name,damage,obj.state,material,attackCount*4+s.cut)
 hits.last.weak=kind==='noyau'
 hits.last.blocked=kind==='bloc'||kind==='bris'||kind==='parade'
 return !obj.hp
}
function kick(vertical){
 let v=0
 for(const e of hits.events){
  const u=(hits.time-e.at)/.135
  if(u>=1)continue
  const k=e.power*(1-u)**2*Math.cos(u*10)*(vertical?(e.type==='sol'?1:-.42):e.side)
  if(Math.abs(k)>Math.abs(v))v=k
 }
 return Math.round(clamp(v+quake[+vertical],-3,3)*hits.camera)
}
function drawHits(ox,oy){
 g.save()
 for(const e of hits.events){
  const age=hits.time-e.at,x=ox+e.x,y=oy+e.y,d=e.side
  if(e.broken||e.weak||e.fatal){
   const r=Math.round(5+age*115)
   g.globalAlpha=Math.max(0,1-age/.145)*.85
   for(let j=0;j<9;j++){
    const a=j*.14-.56
    for(const sign of [-1,1])rect(x+sign*Math.round(r*Math.cos(a)),y+Math.round(r*Math.sin(a)),1,2,e.color)
   }
   g.globalAlpha=1
  }
  const length=Math.round((7+e.power*4)*(1-age/.09))
  if(length>0){
   // Deux filets décalés comme les rubans de l'héroïne.
   for(let j=0;j<length;j++){
    const dy=Math.floor(j*.5)
    rect(x+d*j,y-dy,1,2,e.color)
    if(j<length*.65)rect(x-d*j,y+dy,1,1,'#fff3dc')
   }
   if(hits.flash&&age<.045){
    g.globalAlpha=hits.flash
    rect(x-3,y-1,7,2,'#fffbea');rect(x-1,y-4,2,8,'#fffbea')
    g.globalAlpha=1
   }
   if(e.weak)rect(x-3,y+5,7,1,e.color)
  }
  for(let i=0;i<e.count*hits.particles;i++){
   const life=.15+(i%5)*.043
   if(age>life)continue
   const speed=55+(i*47)%137,dx=d*(i%4===3?-.46:1)*age*speed
   const dy=age*(age*295-(e.type==='ascension'?120:26)-(i*71)%132)
   g.globalAlpha=1-(age/life)**2
   rect(x+dx,y+dy,age<.09?3:2,i%3?1:2,i%3?e.color:'#674046')
  }
  g.globalAlpha=1
 }
 if(lab){if(hits.debug)diagnose(ox,oy);hits.readout()}
 g.restore()
}

function diagnose(ox,oy){
 function box(b,c){
  if(!b)return
  g.strokeStyle=c;g.lineWidth=2
  g.strokeRect((ox+b.l)*scale,(oy+b.t)*scale,(b.r-b.l)*scale,(b.b-b.t)*scale)
 }
 const ally='#6efcde',danger='#ff4146',guard='#ffe05d'
 box(playerBox(),invuln?'#9999ff':ally);box(slashBox(),'white')
 for(const [obj,test] of [[ba,baArcAt],[fa,faArcAt]]){
  if(obj.state!=='act')continue
  for(const a of obj.arcs){
   if(a.hit||obj===ba&&ba.hitDone||a.t*1000>=a.sweep+a.fade*.5)continue
   const cx=obj.x+a.face*a.cx
   for(let y=a.cy-a.R;y<=a.cy+a.R;y+=3)
    for(let x=cx-a.R;x<=cx+a.R;x+=3)if(test(a,x,y))rect(ox+x,oy+y,2,2,danger)
  }
 }
 if(ba.hp&&ba.state!=='off'){
  box(baBox('body',baFrame()),baGuarding()?guard:baRole()==='dash'?danger:ally)
 }
 if(fa.hp&&fa.state!=='off'){
  box(faBox('body',faFrame()),faRole()==='dash'?danger:ally)
  if(faRole()==='hit')box(faBox('blade',faFrame()),danger)
 }
 for(const s of scarabs)if(s.hp)box(scarBox(s),s.state==='charge'?danger:ally)
 if(duel.hp){
  box(mirrorBox(DUEL.bodies[duel.frame]||DUEL.bodies[0]),['guard','tell'].includes(duel.state)?guard:ally)
  const m=MOVES[duel.move]
  if(duel.state==='act'&&m?.hit&&duel.frame>=m.hit[0]&&duel.frame<=m.hit[1])
   for(const b of DUEL.blades[duel.frame])box(mirrorBox(b),danger)
 }
 if(boss.hp&&bossVisible()){
  g.globalAlpha=.35
  for(const [x,y] of hurtMask())rect(ox+BX+(x-BOSS.anchor[0])*BP,oy+BY+(y-BOSS.anchor[1]+bossBob())*BP,BP,BP,ally)
  g.globalAlpha=1
 }
 for(const m of meteors){
  g.strokeStyle=danger;g.beginPath();g.moveTo((ox+m.x)*scale,(oy+m.y)*scale)
  g.lineTo((ox+m.lx)*scale,(oy+m.ly)*scale);g.stroke()
 }
 for(const e of hits.events)rect(ox+e.x-1,oy+e.y-1,3,3,'#e527ff')
}
function impactLab(){
 const panel=document.createElement('section')
 panel.id='atelier'
 panel.innerHTML=`<style>
 #atelier{position:fixed;z-index:90;top:56px;left:8px;max-width:min(94vw,560px);background:#19191ff0;color:#ffefcf;padding:8px;border:1px solid #736753;border-radius:6px;font:13px/1.7 system-ui;pointer-events:auto}
 #atelier :is(select,button){display:inline-block;width:auto;height:auto;background:#37373d;color:white;padding:4px 6px;font:inherit;border:0;border-radius:3px;cursor:pointer}
 #atelier label{white-space:nowrap;margin-right:6px}#atelier output{display:block;font:12px/1.5 monospace}
 </style><details open><summary style="cursor:pointer">SILLAGE · Impacts</summary>
 <select aria-label="Adversaire"><option>Bastion</option><option>Fauche-Astre</option><option>Scarabraise</option><option>Bretteur</option><option>Gardien</option></select>
 <select aria-label="Situation"></select>
 <button>Rejouer</button>
 <select aria-label="Vitesse"><option value="1">×1</option><option value=".5">×½</option><option value=".25">×¼</option><option value="0">Pause</option></select>
 <button>+1 image</button><br></details>`
 document.body.append(panel)
 const details=panel.querySelector('details'),[foe,scene,speed]=panel.querySelectorAll('select')
 const [retry,step]=panel.querySelectorAll('button')
 const output=document.createElement('output')
 for(const [key,name] of Object.entries({debug:'Collisions',infinite:'Vie infinie',freeze:'Hitstop',camera:'Caméra',particles:'Éclats',flash:'Flash',vibration:'Vibrations'})){
  const label=document.createElement('label'),input=document.createElement('input')
  input.type='checkbox';input.checked=!!hits[key]
  input.onchange=()=>{hits[key]=+input.checked;input.blur()}
  label.append(input,name);details.append(label)
 }
 details.append(output)
 function start(){
  resetRoom();seed=0x51a6e
  const n=foe.selectedIndex,choice=scene.value
  ba.state=fa.state='off';duel.state='gone';scarabs=[]
  if(n===0){
   fa.state='gone';faDoor(true);baDoor(true)
   baObserve(3)
   if(['Blocage','Bris'].includes(choice)){
    ba.state='garde';baPlay('gardeTiens');ba.guardUntil=5;ba.guardHits=choice==='Bris'?4:0
   }
   if(choice==='Noyau'){ba.state='bris';baPlay('bris');ba.k=3}
  }
  if(n===1){
   faDoor(true);faGuard(3);fa.cool.recul=0
   if(choice==='Survie'){fa.chainHits=6;fa.chainLast=0}
   if(choice==='Déséquilibre'){
    faStart('frappe');fa.k=FA_MOVES.frappe.findIndex(step=>step[2]==='open');fa.posture=3
   }
  }
  if(n===2)scarabs=[{...SCAR_SPOTS[0],dir:-1,state:'repos',anim:'repos',k:0,t:0,wait:2,hp:SCAR_HP,hurt:-1,struck:new Set(),speed:0,run:0,fade:0,from:1300}]
  if(n===3){duel.state='act';startMove('stagger')}
  const obj=[ba,fa,scarabs[0],duel,boss][n]
  px=cam=(obj.x||BX)-55;py=base=n===4?-170:0;dir=1
  if(choice==='Fatal')obj.hp=1
  if(choice==='Pilon')baStart('pilon')
  else if(choice==='Fauchage')faStart('fauchage')
  else if(choice!=='Libre'){action('attack');if(choice==='Double')action('attack')}
  panel.querySelector(':focus')?.blur()
 }
 foe.onchange=()=>{
  const names=['Simple','Double','Fatal','Libre']
  if(!foe.selectedIndex)names.push('Blocage','Bris','Noyau','Pilon')
  if(foe.selectedIndex===1)names.push('Fauchage','Survie','Déséquilibre')
  scene.replaceChildren(...names.map(s=>new Option(s,s)))
  start()
 }
 scene.onchange=retry.onclick=start
 speed.onchange=()=>{hits.speed=+speed.value;speed.blur()}
 step.onclick=()=>{speed.value='0';hits.speed=0;hits.step=true;step.blur()}
 panel.onkeydown=e=>e.stopPropagation()
 hits.readout=()=>{
  const e=hits.last,s=slashBox()
  const info=(e?'#'+e.id+' '+e.source+' → '+e.target+' · '+e.type+' · −'+e.damage+' PV · '+e.ms+' ms':'En attente de contact')+
   ' | gel '+Math.ceil(hits.stop*1000)+' ms · inv. '+invuln.toFixed(2)+' s'+(s?' · arc '+s.cut+' / 105 ms':'')
  if(output.textContent!==info)output.textContent=info
 }
 foe.onchange()
}
if(lab)impactLab()
document.addEventListener('visibilitychange',()=>{
 if(document.hidden)hits.inputs.length=0
})
