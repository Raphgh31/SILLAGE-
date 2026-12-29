"""R2 simulé, trois départs, sorties et interruptions."""
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1180,'height':928})
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    p.goto(os.getenv('SILLAGE_URL','http://127.0.0.1:3000')+'/?reveil&avecdash')
    p.wait_for_function('last>0')
    p.evaluate("""()=>{
     window.step=n=>{for(let i=0;i<n;i++)tick(1/240)}
     window.setup=(s,r,h)=>{
      resetRoom();dir=s;gp.axes[0]=r?s:0;gp.buttons[7]={value:0};gamepad();step(48)
      if(h){keys.add('Space');jumpPress();step(50)}
     }
     window.trigger=()=>{gp.buttons[7]={value:.65};gamepad()}
     for(const s of [-1,1])for(const r of [0,1])for(const h of [0,1]){
      setup(s,r,h);const x=px;trigger()
      if(furyLeft!==10||wakePose()<WAKE_FIRST)throw Error('R2')
      step(30);render()
      if(awakening?.kind!==(h?'air':r?'run':'idle')||r&&s*(px-x)<32)throw Error('phase')
      const data=tintedCell(wakePose(),true).getContext('2d').getImageData(0,0,160,112).data
      if(!data.some(v=>v))throw Error('vide')
      step(132)
      if(awakening||wakePose()!==pose||furyLeft<9)throw Error('sortie')
      setup(s,r,h);trigger();step(18);pressAir();step(1)
      if(awakening||!impulse)throw Error('dash')
     }
     setup(1,0,0);trigger();step(24);jumpPress();step(1)
     if(ground||vy>=0||awakening)throw Error('saut')
     resetRoom();if(awakening||furyLeft)throw Error('reset')
    }""")
    print('Réveil vérifié au repos, en course et en vol, dans les deux sens.')
