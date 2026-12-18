import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 p=br.new_page(viewport={'width':1366,'height':768})
 p.add_init_script("window.pad=null;Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]})")
 errors=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/')
 p.wait_for_function('last>0')
 print(p.evaluate("""()=>{
 const step=(x=0,buttons=[],n=1)=>{
  window.pad={connected:true,mapping:'standard',id:'DualSense',axes:[x],buttons:Array.from({length:16},(_,i)=>({pressed:buttons.includes(i)}))}
  for(let i=0;i<n;i++){gamepad();tick(1/240)}
 }
 const reset=()=>{resetRoom();step()}
 const check=(v,msg)=>{if(!v)throw Error(msg+' '+[px,py,mode,pose,wall,age])}
 const log=[]
 for(const side of [-1,1]){
  reset();step(side,[],50)
  const at=px,frames=new Set()
  for(let k=1;k<=51;k++){
   step(-side);frames.add(pose)
   check(dir===-side&&Math.abs(px-at+k*side*RUN/240)<1e-6,'instant steering')
  }
  check([...frames].join()===meta.clips.virage.join(),'turn poses')
  step(-side);check(pose===30,'run exit')
  reset();step(side,[],35);step(0,[],8);step(-side)
  check(pose===215,'neutral crossing')
  step(-side,[3]);check(!ground&&runningJump&&vx*side<0,'jump from turn')
  reset();step(side,[],35);step(0,[],18);step(-side)
  check(pose===26,'restart after stop')
  reset();step(side,[],35);step(-side,[],5);step(side)
  check(dir===side&&pose<38,'fast correction')
  reset();step(side,[],35);step(-side,[],5);step(-side,[0])
  check(mode==='slide','slide from pivot')
 }
 for(const speed of [.25,1]){
  reset()
  const climbs=[]
  for(let i=0;i<650&&px<470;i++){
   step(speed)
   if(vault){
    if(climbs.at(-1)?.edge!==vault.edge)climbs.push({edge:vault.edge,frames:new Set(),ticks:0})
    const c=climbs.at(-1)
    c.ticks++;c.frames.add(pose)
    check(!ground&&!wall&&!flipping,'vault state')
   }
  }
  check(climbs.length===2&&py===-112&&ground,'both stairs')
  for(const c of climbs)check(c.ticks===111&&[...c.frames].join()===meta.clips.voltige.join(),'full vault')
 }
 reset();px=160;step(1,[],2)
 check(vault&&Math.abs(px-160)<3,'near start')
 step(0,[],115)
 check(!vault&&mode==='idle'&&py===-56,'stop on top')
 reset();px=125;step(1,[],4);step(1,[3])
 check(vault&&!flipping,'jump near step')
 step(1,[],100);step(1,[3],16)
 check(!vault&&vy<0,'landing buffer after vault')
 reset();px=755;step(1,[],120)
 check(!vault&&py===0&&px===895,'overhang')
 reset();px=806
 blocks.push({l:660,r:760,t:-56,b:0})
 step(-1,[],32)
 check(vault&&dir===-1,'left vault')
 step(-1,[],100)
 check(!vault&&ground&&py===-56,'left landing')
 blocks.pop()
 reset();px=122
 blocks.push({l:176,r:245,t:-150,b:-104})
 step(1,[],45)
 check(!vault&&px===163,'low headroom')
 blocks.pop()
 reset()

 const random=Math.random
 let picks=0
 for(let i=0;i<100;i++){
  Math.random=()=>(i+.5)/100
  reset();step(0,[3])
  if(flipping)picks++
  check(!flipping,'salto threshold')
 }
 Math.random=random
 check(picks===0,'probability')
 chooseSalto=()=>false
 let prior=0
 check(stickCurve(.15)===0&&stickCurve(.151)>.779&&stickCurve(1)===1,'stick limits')
 for(const x of [.151,.2,.4,.6,.8,.95,1]){
  reset();px=630;step(x,[],48)
  const speed=(px-630)*5
  check(speed>prior&&Math.abs(speed-316*stickCurve(x))<.01,'speed')
  check(Math.abs(age-47/240*stickCurve(x))<.001,'stride')
  prior=speed
  px=590
  const frames=[]
  for(let i=0;i<196;i++){step(x,[3]);frames.push(pose)}
  check(frames[0]===95&&frames.includes(98)&&frames.includes(104),'jump')
  log.push([x,Math.round(speed),frames.filter(i=>i>=97&&i<=101).length])
 }
 // V58 : attaque de 570 ms. Second appui pendant l'ouverture (24) ou le retour en garde (100).
 for(const second of [-1,24,100]){
  reset();px=590
  const frames=[]
  for(let i=0;i<270;i++){
   step(0,second<0?[2]:i===0||i===second?[2]:[])
   frames.push(pose)
  }
  check(frames.includes(12)&&frames.includes(19)===(second>=0),'combo')
  check(frames.includes(142)===(second<0),'recovery')
  check(mode==='idle','end')
 }
 for(const side of [-1,1]){
  reset();py=-112;px=side>0?530:388
  step(side,[0])
  for(let i=0;i<30&&ground;i++)step(side,[0])
  check(!ground&&Math.abs(px-(side>0?538:380))<8,'slide edge')
 }
 for(const delay of [10,20]){
  reset();py=-112;px=543
  step(1,[],delay);step(1,[3])
  check((vy<0)===(delay===10),'coyote')
 }
 for(const roll of [false,true]){
  let draws=0
  chooseSalto=()=>{draws++;return roll}
  reset();step(0,[4],32);step()
  const prior=vy
  step(0,[4])
  check(vy>prior&&draws===1&&flipping===roll,'no double jump or redraw')
  for(const delay of [12,22]){
   reset();step(0,[3],197-delay);step();step(0,[3],delay+4)
   check((vy<0)===(delay===12),'landing buffer')
  }
 }
 for(const side of [-1,1]){
  reset();step(side,[],5);step(side,[3])
  check(flipping&&rollDir===side&&pose===meta.salto_run[0],'running entry')
  step(-side,[3],36)
  check(rollDir===side&&vx*side<0,'steer during roll')
 }
 reset();px=-367;step(-1,[3],110);step();step(0,[3])
 check(spentWall===-1&&!flipping&&pose===95,'wall kick')
 reset();px=-367;for(let i=0;i<120;i++){step(-1,[3]);if(wall)break}check(wall===-1&&pose===130,'direct contact')
 step(0,[],150);check(meta.wall_rest.slice(7).includes(pose)&&wall===-1,'rest')
 reset();px=-367;py=-115;grace=0;ground=false;mode='air';step(-1);step(1,[3],104)
 check(vault?.top===-290&&vault.side===1,'kick to ledge')
 reset();px=-367;for(let i=0;i<120;i++){step(-1,[3]);if(wall)break}step(0,[],150)
 const cycle=meta.wall_rest.slice(7)
 for(let i=0;i<24;i++)check(wallFrame(.336+.1*i+.05)===cycle[i%12],'cape loop')
 render();window.freezeWall=W.toDataURL()
 step(0,[3]);check(vx===345&&pose===95,'kick')
 reset();px=895;py=-110;ground=false;mode='air';step(1)
 check(!wall&&vy<20,'edge cling')
 for(const b of blocks.filter(b=>b.b<0&&b.b>-700)){
  for(const side of [-1,1])for(const axis of [0,side]){
   reset();px=(side>0?b.l:b.r)-side*HALF
   py=b.t+43;ground=false;mode='air';dir=side;vy=170
   const x=px,y=py
   if(axis&&!(b.l===-208&&side===-1)){
    step(axis)
    check(vault?.suspended&&vault.index===0&&dir===side,'direct climb '+b.l)
    const poses=new Set()
    while(vault&&poses.size<25){
     poses.add(pose);step()
     check(!vault||vault.ms<465,'bounded climb')
    }
    check([...poses].join()===meta.clips.suspension.join(),'whole mantle')
    check(ground&&py===b.t&&supported(b),'ledge landing')
    continue
   }
   for(let j=0;j<336;j++){
    step(axis)
    check(wall===side&&px===x&&py===y&&vy===0&&vx===0,'fixed wall '+b.l)
   }
   step(axis)
   check(!wall&&py>y&&wallGrace>0&&dir===-side&&meta.clips.vertical.includes(pose),'drop '+b.l)
   step(axis,[],16)
   check(!wall&&!wallGrace&&vy>100,'free fall '+b.l)
   step(axis,[3]);check(vy>0,'late kick')
   for(let j=0;!ground&&py<b.b+16&&j<150;j++){
    step(axis);check(!wall&&!wallGrace,'no regrab')
   }
   reset();px=x;py=b.b+16;ground=false;mode='air';dir=side;step(axis)
   check(!wall&&!wallGrace,'under bottom edge')
  }
 }
 for(const side of [-1,1]){
  // Catch the first low step from either side without a run-up.
  reset();px=(side>0?180:332)-side*HALF;py=-13;ground=false;mode='air';dir=side
  step(side)
  check(vault&&!vault.suspended&&pose===meta.clips.voltige[8],'low catch')
  step(0,[],90)
  check(ground&&py===-56,'low catch finish')
  // High solid pillar and thin floating platform both require a pull-up.
  reset();px=(side>0?1576:1690)-side*HALF;py=-313;ground=false;mode='air';dir=side
  step(side)
  check(vault?.suspended&&pose===meta.clips.suspension[0],'high pillar')
  step(side,[],101);step(side,[3],14)
  check(!ground&&vy<0&&!vault,'jump after mantle')
  const lip=(height=43)=>{
   reset();px=(side>0?666:776)-side*HALF;py=-392+height;grace=0;ground=false;mode='air';dir=side
   step(0,[],30)
   check(wall===side,'lip setup')
  }
  lip();step(.14*side);check(wall&&!vault,'dead zone')
  step(.32*side);check(vault?.suspended&&vault.index===0&&!wall,'delayed climb')
  lip();step(-side);check(!vault&&!wall,'release')
  lip();step(side,[3]);check(spentWall===side&&!vault,'kick priority')
  lip(54);step(side);check(wall&&!vault,'too low')
  lip();step(0,[],307);step(side);check(!vault&&!wall,'expired grip')
  reset();px=720;py=-392
  step(-side,[],49);step(side,[],65)
  check(vault&&vault.top===-392,'walk off and return')
  const grab=()=>{
   reset();px=side<0?-367:1559;py=-130;ground=false;mode='air';dir=side;step(side)
   check(wall===side,'setup')
  }
  grab();step(0,[],340);step(side,[3]);check(vy<0&&vx*side<0,'kick grace')
  grab();step(-side,[],5);check(!wall&&vy>0&&vx*side<0,'let go')
  grab();step(side,[],450);check(ground&&!wall,'land')
  step(side,[3],120);check(wall===side,'fresh grip')
 }
 for(const [held,duration] of [[1,.48],[144,.76],[480,1.2]]){
  reset();px=-260
  let steps=0
  do{step(0,steps<held?[0]:[]);steps++}while(mode==='slide'&&steps<500)
  check(Math.abs(steps/240-duration)<.005,'slide duration '+steps)
  log.push(['slide',steps/240])
 }
 window.pad=null;gamepad();resetRoom()
 return log
 }"""))
 p.keyboard.down('Space')
 p.wait_for_function('flipping')
 p.keyboard.press('p')
 assert p.evaluate("tab===7&&active===pose&&durations.reduce((a,b)=>a+b)===550")
 p.keyboard.up('Space')
 for name,n in [('Un coup',24),('Deux coups',26),('Appui mural',19),('Saut vertical',17),("Salto avant",31),("Voltige",24),("Virage glissé",12),("Suspension",24),("Source · 594",63)]:
  p.get_by_text(name,exact=True).click()
  assert p.evaluate("ids.length")==n
 assert not errors,errors
 print('analog, jump, wall, slide, grace, combo, gallery OK')
 br.close()
