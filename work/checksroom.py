from hover import *
from zipfile import ZipFile
import os
from playwright.sync_api import sync_playwright
for i in range(24):
 f=np.roll(idle(i),round(lift(i*2*pi/24)),axis=0)
 assert np.array_equal(f[47:56,73:87],src[8,47:56,73:87])
print('24 steady wrist frames')
a,b=[np.array(Image.open(i).convert('RGBA')) for i in ['atlas.png','sunset/atlas.png']]
for i in [*range(63),*range(87,95)]:
 x=i%7*160;y=i//7*112
 assert np.array_equal(a[y:y+112,x:x+160],b[y:y+112,x:x+160]),i
print('71 unchanged frames')
for z in ('Planches','Images'):
 if not Path('../output/'+z+'.zip').exists() and z=='Images':continue
 with ZipFile('../output/'+z+'.zip') as ar:
  assert not ar.testzip()
  print(z,len(ar.namelist()))
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 p=br.new_page(viewport={'width':1366,'height':768},has_touch=True)
 errors=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 p.add_init_script('''window.pad=null;Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]})''')
 p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000'));p.wait_for_timeout(300)
 print(p.evaluate('''()=>{
 const logs=[]
 function padtest(axis,btn,frames,expected){
  window.pad={connected:true,mapping:'standard',id:'DualSense',axes:[axis],buttons:Array.from({length:16},(_,i)=>({pressed:i===btn}))}
  for(let f=0;f<frames;f++){gamepad();for(let j=0;j<4;j++)tick(1/240)}
  logs.push([mode,px.toFixed(1),py.toFixed(1),wall,btn])
  if(mode!==expected)throw Error(JSON.stringify(logs))
 }
 const reset=()=>padtest(0,9,1,'idle')
 padtest(-.8,-1,35,'run');padtest(-.8,-1,60,'idle');padtest(0,3,33,'air');if(wall!==-1)throw Error('wall1')
 padtest(0,-1,1,'air');padtest(0,3,36,'air');if(wall!==1)throw Error('wall2')
 reset();padtest(0,2,12,'attack');reset();padtest(0,1,7,'attack');reset()
 padtest(0,0,1,'slide');padtest(0,-1,27,'slide');padtest(0,-1,2,'idle');reset()
 px=680;padtest(0,0,71,'slide');padtest(0,0,2,'idle')
 reset();window.pad=null;gamepad()
 return logs
 }'''))
 p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(120)
 p.evaluate('chooseSalto=()=>true')
 p.locator('[data-act=jump]').tap();p.wait_for_function('mode==="air" && py<-15',timeout=1500)
 p.wait_for_function('flipping',timeout=1200)
 p.tap('#reset');p.wait_for_function('mode==="idle" && px===0 && py===0',timeout=1500)
 assert not errors,errors
 print('touch, reset OK')
 br.close()
