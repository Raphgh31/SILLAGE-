"""Air stride input, collision, cooldown and live Fury comparison."""
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1060,'height':810})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    url=os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/'
    p.goto(url+'?furies&avecdash')
    p.wait_for_selector('#looks canvas',timeout=4000)
    assert p.locator('#looks a').count()==4
    for v in range(1,4):
        p.goto(url+'?avecdash&fury='+str(v))
        p.wait_for_function('last>0')
        p.evaluate("""variant=>{
          const check=(v,s)=>{if(!v)throw Error(s+' '+[mode,px,py,pose,wall,vy])}
          check(costume===1&&flare===flares[variant-1],'selection')
          for(const k of [0x6e5385,0xb396ce,0x6d5081,0x85649a,0x9971ac,0xa67dbd,0x906aa3])
            check(palettes[0].get(k)===palettes[1].get(k),'cloth')
          const run=(n,dt=1/240)=>{for(let j=0;j<n;j++)tick(dt)}
          const l2=v=>{gp.buttons[6]={value:v};gamepad()}
          const obstacles=blocks.splice(1)
          for(const s of [-1,1])for(const hz of [30,60,90,120,144,240]){
            resetRoom();gp.axes[0]=s;l2(0);keys.add('Space');jumpPress()
            run(60);const origin=px,up=vy
            l2(.52);run(1);check(!!impulse&&spentAir&&dir===s,'trigger')
            run(15);check(vy>up&&vy<0,'gravity')
            const first=impulse;l2(0);l2(.7);check(first===impulse,'no repeat')
            run(13);check(vx*s>700,'burst')
            for(let f=0;f<Math.round(hz*.21);f++){
              let left=1/hz
              while(left>1e-8){const d=Math.min(left,1/240);tick(d);left-=d}
            }
            check(!impulse&&spentAir&&s*(px-origin)>140,'carry')
            l2(0);l2(.7);check(!impulse,'lock')
            run(180);check(ground&&!spentAir,'land')
          }
          for(const s of [-1,1])for(const hz of [30,60,90,120,144,240]){
            resetRoom();dir=s;gp.axes[0]=0;l2(0);l2(.7)
            check(mode==='dash'&&impulse.ground,'L2 at rest')
            const first=impulse
            run(28);render()
            check(wake.floor&&echoes.length>0&&pose>=GROUND_FIRST,'ground effects')
            l2(0);l2(.7);check(first===impulse,'no restart')
            for(let f=0;f<hz;f++){
              let left=1/hz
              while(left>1e-8){const d=Math.min(left,1/240);tick(d);left-=d}
            }
            check(Math.abs(s*px-143.8)<.001&&ground&&mode==='idle'&&pose>=63,'stop')
            check(!impulse&&!wake&&!brakeDust&&!echoes.length,'clean')
          }
          resetRoom();activateFury();pressAir();run(76)
          check(Math.abs(px-163.8)<.001,'Fury range')
          resetRoom();gp.axes[0]=1;l2(0);run(20);l2(.7);run(64)
          check(mode==='run'&&runSpeed>0&&!impulse,'run again')
          resetRoom();gp.axes[0]=0;l2(0);pressAir();run(28)
          $('sheets').click();check(tab===15&&ids.length===12&&active===pose,'ground reader');gallery.close()
          jumpPress();run(1);check(!ground&&!impulse&&vy<0,'jump cancel')
          blocks.push(...obstacles)
          resetRoom();px=90;pressAir();run(100)
          check(ground&&px===163&&mode==='idle','stop against step')
          resetRoom();px=300;py=-56;pressAir();run(15)
          check(!ground&&spentAir&&impulse&&!impulse.ground,'edge')
          run(55);check(wall===1&&spentAir,'grip after edge');run(450);check(ground&&!spentAir,'land after edge')
          resetRoom();gp.axes[0]=0;l2(0);jumpPress();run(86)
          const fall=vy;check(fall>0,'fall');pressAir();run(16)
          check(vy>0&&vy<fall,'soften')
          render();$('sheets').click();check(tab===14&&ids.length===12&&active===pose,'reader');gallery.close()
          resetRoom();px=1460;gp.axes[0]=1;l2(0);jumpPress();run(44);l2(.9);run(32)
          check(px<=1559&&!impulse,'wall')
          resetRoom();check(!spentAir&&!impulse&&!wake,'reset')
          activateFury();jumpPress();run(40);pressAir();run(24)
          check(Math.abs(vx)>800,'Fury')
          furyLeft=.001;run(1);render();check(recharge===30&&impulse,'expiry')
        }""",v)
    assert not errors,errors
    br.close()
print('Nacre, trois Fury, dash sol et air L2, gravité, sol, mur, lecteur et expiration vérifiés.')
