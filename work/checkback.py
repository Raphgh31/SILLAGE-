"""Regression checks for the layout, controls, geometry and original sprites."""
import os
from PIL import Image
from playwright.sync_api import sync_playwright

old=Image.open('../versions/v25/atlas.png').convert('RGBA')
new=Image.open('atlas.png').convert('RGBA')
for i in range(251):
    x,y=i%7*160,i//7*112
    rect=x,y,x+160,y+112
    assert old.crop(rect).tobytes()==new.crop(rect).tobytes(), i

cells=[new.crop((i%7*160,i//7*112,i%7*160+160,i//7*112+112)) for i in range(251,319)]
assert len({cell.tobytes() for cell in cells})==68
assert all(cell.getbbox()[3]==94 for cell in cells[:15])

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=browser.new_page()
    p.add_init_script("""window.pad={connected:true,mapping:'standard',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]})""")
    p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/?avecdash')
    p.wait_for_timeout(350)
    p.evaluate("""()=>{
      function check(ok,label){if(!ok)throw Error(label+' '+[mode,age,px,py,pose])}
      function run(n){for(let i=0;i<n;i++)tick(1/240)}
      resetRoom();pad.buttons[6]={value:.6};gamepad();run(2);check(mode==='dash'&&!evading(),'L2 ground dash')
      pad.buttons[6]={value:0};gamepad();check(!document.querySelector('[data-act=dodge]'),'touch disabled')
      resetRoom();window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyI'}));check(mode==='dash'&&!evading(),'I ground dash')
      // Exercise the archived sequence in isolation.
      const normalAction=action;action=m=>m==='dodge'?startDodge():normalAction(m)
      resetRoom();px=790;action('dodge')
      const at=ms=>{while(age+1e-8<ms/1000)tick(Math.min(1/240,ms/1000-age))}
      at(75);check(ground&&evading()&&px===790,'load')
      at(158);check(ground&&pose===260,"crouch")
      at(239);check(ground&&px===790,"push")
      at(260);const launch=-py
      at(630);const high=-py
      at(650);check(Math.abs(py+120)<.01&&Math.abs(px-686)<.01,'apex')
      check(launch>11&&120-high<.29,'spacing')
      at(1040);check(Math.abs(py+launch)<.01,'descent')
      check(meta.back_ms.length===68&&meta.back_ms.reduce((a,b)=>a+b)===1270,'timings')
      check(meta.back_ms[35]>meta.back_ms[14]&&meta.back_ms[35]>meta.back_ms[55],'apex exposure')
      resetRoom();px=790;action('dodge')
      for(let ms=240;ms<=1060;ms+=10){
        at(ms)
        const u=(ms-240)/820
        check(Math.abs(py+480*u*(1-u))<.001,'arc '+ms)
        check(Math.abs(px-790+208*u)<.001,'retreat '+ms)
        if(ms===650)check(pose===286,'apex frame')
      }
      for(const side of [-1,1])for(const rate of [30,60,90,120,144,165,240]){
        resetRoom();const origin=side===1?790:582;px=origin;dir=side;action('dodge')
        for(let i=0;i<Math.ceil(1.08*rate);i++){
          let dt=1/rate
          while(dt>0){const h=Math.min(dt,1/240);tick(h);dt-=h}
        }
        check(mode==='dodge'&&ground&&Math.abs(px-origin+side*208)<.01&&dir===side,'landing '+rate)
      }
      resetRoom();pad.buttons[6]={value:.5};gamepad();run(48)
      check(evading(),'L2')
      $('sheets').click();check(tab===11&&ids[frame]===pose,'gallery');gallery.close()
      run(270);gamepad();check(mode==='idle','held trigger')
      pad.buttons[6]={value:0};gamepad()
      resetRoom();px=790;action('dodge');run(240);check(!evading(),'vulnerable')
      action('attack');run(18);check(mode==='attack'&&dir===1,'counter')
      resetRoom();px=-80;action('dodge');run(265);check(Math.abs(px+123)<.01,'ceiling')
      resetRoom();px=220;py=-56;action('dodge');run(268);check(mode==='air','edge')
      resetRoom();px=1100;dir=-1;action('dodge');run(270);check(ground,'flat')
      resetRoom();jumpPress();run(8);action('dodge');check(mode==='air','air')
      resetRoom();window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyI'}))
      check(mode==='dodge','keyboard')
    }""")
    browser.close()
print('V25 intacte, esquive, L2, réception, obstacles, riposte et lecteur vérifiés.')
