"""Chute, relance et interruptions, manette simulée."""
import os
from feline import frame

# Pointe de botte, genou, talon et paume sur la même ligne pendant la pose basse.
for i in range(6,16):
    cell=frame(i)
    assert all(cell[93,x] for x in (39,52,71,85)) and not cell[94:].any(), i
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1180,'height':928})
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    p.goto(os.getenv('SILLAGE_URL','http://127.0.0.1:3000')+'/?feline&avecdash')
    p.wait_for_function('last>0')
    p.evaluate("""()=>{
     window.step=n=>{for(let i=0;i<n;i++)tick(1/240)}
     window.drop=(s,run,hot)=>{
      resetRoom();dir=s;gp.axes[0]=run?s:0;gamepad()
      if(hot)activateFury()
      for(let i=0;i<300&&!ground;i++)step(1)
      if(!ground||!feline||pose!==CAT_FIRST+(run?42:5))throw Error([pose,mode,py,dir])
     }
     for(const s of [-1,1])for(const run of [false,true])for(const hot of [false,true]){
      drop(s,run,hot);const x=px;step(20)
      if(!feline||run&&s*(px-x)<25)throw Error('retard')
      step(140)
      if(feline||mode!==(run?'run':'idle'))throw Error('raccord')
      drop(s,run,hot);step(16);jumpPress();step(1)
      if(feline||ground||vy>=0)throw Error('saut')
      drop(s,run,hot);step(16);pressAir();step(1)
      if(feline||mode!=='dash')throw Error('dash')
     }
     resetRoom();gp.axes[0]=0;gamepad();py=-130;step(100)
     if(!ground||feline)throw Error('petite chute')
    }""")
    print('Réceptions dans les deux sens, Fury, sprint, saut, dash et petite chute vérifiés.')
