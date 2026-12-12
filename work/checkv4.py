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
 for(const second of [-1,24,150]){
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
 // Test buffering on the actual descent after a double jump.
 const second=()=>{reset();step(0,[3],88);step();step(0,[3])}
 second()
 let fall=0
 while(!ground&&fall<300){step(0,[3]);fall++}
 for(const delay of [12,22]){
  second();step(0,[3],fall-delay-1);step();step(0,[3],delay+4)
  check((vy<0)===(delay===12),'buffer')
 }
 let high=0,low=0
 for(const hold of [true,false]){
  for(const time of [14,99,178]){
   reset();step(0,[4],time);step()
   check(canFlip&&!flipping,'hold cannot retrigger')
   const origin=py,frames=new Set()
   let peak=py
   step(0,[4]);check(flipping&&pose===154&&vy< -540,'instant L1')
   for(let j=0;j<320&&!ground;j++){
    if(flipping)frames.add(pose)
    step(0,hold?[4]:[])
    peak=Math.min(peak,py)
   }
   check(ground&&!flipping&&!canFlip,'land after flip')
   check([...frames].join()===meta.clips.salto.join(),'ordered poses')
   if(hold)high=origin-peak;else low=origin-peak
  }
 }
 check(high>low+6&&high<100,'variable height')
 log.push(['salto',high,low])
 for(const side of [-1,1]){
  reset();step(side,[],5);step(side,[3],32);step(side);step(side,[3])
  check(flipping&&rollDir===side&&vx===side*316,'carry speed')
  check(rollFromRun&&pose===meta.salto_run[0],'running entry')
  step(-side,[],36)
  const prior=vy
  step(-side,[3])
  check(vy>prior&&flipping&&rollDir===side&&vx*side<0,'steer without triple jump')
 }
 second();step();step(0,[3],150)
 check(!flipping&&vy>0,'no third jump during descent')
 reset();px=248;py=-458;step(0,[3],98);step();step(0,[3],84)
 check(py>=-684&&vy>=0&&flipping,'ceiling')
 reset();px=-367;step(-1,[3],110);step();step(0,[3])
 check(spentWall===-1&&!flipping&&canFlip,'wall takes priority')
 step();step(0,[3])
 check(flipping&&vx>0,'flip after kick')
 reset();px=-367;for(let i=0;i<120;i++){step(-1,[3]);if(wall)break}check(wall===-1&&pose===130,'direct contact')
 step(0,[],150);check(meta.wall_rest.slice(7).includes(pose)&&wall===-1,'rest')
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
 p.keyboard.press('Space')
 p.wait_for_function('canFlip')
 p.keyboard.down('Space')
 p.wait_for_function('flipping')
 p.keyboard.press('p')
 assert p.evaluate("tab===7&&active===pose&&durations.reduce((a,b)=>a+b)===550")
 p.keyboard.up('Space')
 for name,n in [('Un coup',24),('Deux coups',26),('Appui mural',19),('Saut vertical',17),("Salto avant",31),("Source · 594",63)]:
  p.get_by_text(name,exact=True).click()
  assert p.evaluate("ids.length")==n
 assert not errors,errors
 print('analog, jump, wall, slide, grace, combo, gallery OK')
 br.close()
