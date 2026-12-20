"""Contrôle du cycle V71 sur les pixels et sur les entrées réelles du moteur."""
import os
from playwright.sync_api import sync_playwright
from sprint import Image, np, runner, build

atlas=Image.open('atlas.png').convert('RGBA')
dash=np.array(build())
for i in range(12):
    original=runner(atlas,i)
    for index in (i,i+12):
        y,x=112*(index//8),160*(index%8)
        cell=dash[y:y+112,x:x+160]
        assert np.array_equal(cell[69:],dash[69:112,:160])
        assert np.array_equal(cell[:49,78:],np.roll(original[:49],2,axis=1)[:,78:])
        assert set(map(tuple,cell.reshape(-1,4))) <= set(map(tuple,original.reshape(-1,4)))

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=browser.new_page()
    p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/?dash')
    p.wait_for_function('window.study')
    p.evaluate("""()=>{
      study.seek(0)
      function check(ok,msg){if(!ok)throw Error(msg)}
      for(const side of [-1,1])for(const fury of [false,true])for(const rate of [60,144,240]){
        resetRoom();px=-70;axis=side
        if(fury)activateFury()
        for(let i=0;i<21;i++)tick(1/240)
        const start=px,phase=age,first=pose
        pressAir()
        check(pose-GROUND_FIRST===first-26,'phase initiale')
        let t=0,peak=0
        while(t<48-1e-8){
          const step=240/rate, boundary=(Math.floor(t/step+1e-8)+1)*step
          const d=Math.min(boundary-t,48-t,1),x=px
          tick(d/240);t+=d
          const index=Math.floor(((phase+Math.abs(px-start)/RUN)%.48)/.04)
          peak=Math.max(peak,Math.abs(px-x)*240/d)
          if(t<48-1e-8)check(mode==='dash'&&pose===GROUND_FIRST+index,'cadence')
          else check(mode==='run'&&pose===26+index,'reprise')
        }
        check(Math.abs(side*(px-start)-(fury?163.8:143.8))<.001,'portée')
        check(peak>755&&peak<960,'vitesse')
      }
      resetRoom();keys.add('Space');jumpPress()
      for(let i=0;i<42;i++)tick(1/240)
      const x=px
      pressAir()
      for(let i=1;i<=41;i++){
        tick(1/240)
        if(i<41)check(pose===AIR_FIRST+Math.floor(Math.abs(px-x)/(316*.04)),'cadence en vol')
      }
      check(!impulse&&Math.abs(px-x-730*34.5/240)<.001,'portée en vol')
      const run=n=>{for(let i=0;i<n;i++)tick(1/240)}
      for(const side of [-1,1])for(const fury of [false,true]){
        resetRoom();px=-60;dir=side
        if(fury)activateFury()
        const origin=px
        pressAir();run(48)
        check(skid&&brakeDust&&pose===SKID_FIRST+3,'contact')
        const startSlide=px
        let speed=Infinity
        for(let i=0;i<24;i++){
          const old=px
          run(1)
          const dx=side*(px-old)
          check(dx>=0&&dx<=speed+1e-6,'glisse décroissante')
          speed=dx
        }
        check(side*(px-startSlide)>8&&side*(px-startSlide)<10,'micro-dérapage')
        check(Math.abs((px-origin)*side-(fury?163.8:143.8))<.001,'portée après freinage')
        const stop=px
        run(23);check(skid&&pose===SKID_FIRST+8&&px===stop&&brakeDust,'appui prolongé')
        run(12);check(!brakeDust&&skid&&px===stop,'dissipation')
        run(16);check(skid&&pose===SKID_FIRST+15&&px===stop,'redressement')
        run(1);check(!skid&&mode==='idle'&&pose===63,'lévitation')
      }
      for(const delay of [54,92])for(const next of ['run','air','attack','dash']){
        resetRoom();px=-80;pressAir();run(delay)
        check(!!skid,'sortie depuis le repos')
        if(next==='run')axis=1
        if(next==='air')jumpPress()
        if(next==='attack')action('attack')
        if(next==='dash')pressAir()
        run(1)
        check(!skid&&mode===next,'interruption '+next)
      }
      resetRoom();px=-80;axis=1;run(35);pressAir();run(48)
      check(mode==='run'&&!skid&&!brakeDust,'pleine course')
      resetRoom();px=24;pressAir();run(80)
      check(px===163&&!skid,'mur pendant la glisse')
    }""")
    browser.close()
print('V73 · Sorties au repos et en course, interruptions, continuité, vitesse et portée au sol et en vol.')
