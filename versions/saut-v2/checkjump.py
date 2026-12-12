"""Contrôles du choix de saut. Serveur local requis, voir REPRISE.md."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
import numpy as np
from PIL import Image

def trace(page):
    return page.evaluate("""() => {
      const results={}
      for(const [name,pre,axis,cut,change] of [
        ['idle',0,0,240,0],['tap',0,0,3,0],['both',0,1,240,1],
        ['left',-1,-1,240,1],['right',1,1,240,1],['slow',0,0,48,1],
        ['reverse',1,-1,240,1],['release',1,0,240,0],['brake',1,1,38,0]
      ]){
        resetRoom()
        const pad=(x,held)=>{
          window.pad={connected:true,mapping:'standard',id:'DualSense',axes:[x],
            buttons:Array.from({length:16},(_,i)=>({pressed:held&&i===(name==='tap'?4:3)}))}
          gamepad();tick(1/240)
        }
        for(let i=0;i<15;i++)pad(pre,false)
        const log=[]
        for(let i=0;i<260;i++){
          pad(i<25?axis:change,i<cut)
          log.push([pose,px,py,vx,vy,ground,wall,dir,mode,cam,base,age])
        }
        results[name]=log
      }
      window.pad=null; gamepad(); resetRoom()
      return results
    }""")

def wall_trace(page):
    return page.evaluate("""() => {
      const paths=[]
      for(const side of [-1,1]){
        resetRoom()
        const log=[]
        const step=(axis,pressed)=>{
          window.pad={connected:true,mapping:'standard',id:'DualSense',axes:[axis],
            buttons:Array.from({length:16},(_,i)=>({pressed:pressed&&i===3}))}
          gamepad();tick(1/240)
        }
        step(0,false)
        if(side===1)px=1559
        else for(let j=0;j<312;j++)step(-1,false)
        for(let i=0;i<122;i++)step(side,true)
        for(let n=0;n<(side===1?2:3);n++){
          step(0,false)
          if(!wall||pose<107||pose>112)throw Error('Missing brace '+side+' '+n)
          const kick=[]
          for(let j=0;j<120;j++){
            step(0,true)
            kick.push([px,py,vx,vy,wall,dir,pose])
          }
          if(kick[0][6]!==95)throw Error('Wrong kick '+side+' '+n)
          log.push(kick)
        }
        paths.push(log)
      }
      window.pad=null; gamepad(); resetRoom()
      return paths
    }""")

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1366,'height':768})
    p.add_init_script("""Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]})""")
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto('http://127.0.0.1:3000/')
    p.wait_for_function('imgs.atlas?.complete && last>0')
    results=trace(p)
    walls=wall_trace(p)
    for name,log in results.items():
        sprint=name in ('right','left','brake')
        assert log[0][0]==(95 if sprint else 113)
        end=next(i for i,r in enumerate(log) if r[5])
        air=[r[0] for r in log[:end] if not r[6]]
        assert all((95<=i<=106) if sprint else (113<=i<=130) for i in air)
        assert end>0
        if name in ('idle','tap','release'):
            assert sorted(set(r[0] for r in log if r[5] and r[0]>=131))==list(range(131,137))
            assert 63<=log[-1][0]<=86
            assert air==sorted(air)
        print(name,len(air),'ticks, apex',round(min(r[2] for r in log),2),len(set(air)),'poses')
    assert set(r[0] for r in results['idle'] if not r[5])==set(range(113,131))
    assert p.evaluate("""()=>{
      resetRoom();jumpPress();keys.add('Space');tick(1/240)
      while(!ground)tick(1/240)
      keys.add('ArrowRight');tick(1/240)
      return mode==='run'&&px>0&&pose===26
    }""")
    p.evaluate("resetRoom()")
    p.keyboard.down('Space')
    p.wait_for_function('pose>=113 && pose<=130')
    p.keyboard.press('p')
    p.keyboard.up('Space')
    assert p.evaluate("tab===6&&ids.length===24&&active===pose")
    p.evaluate("show(8)")
    assert 'Buste 3 · Jambes 6 et 25' in p.inner_text('#note')
    p.get_by_text('Saut en course',exact=True).click()
    assert p.evaluate("ids.length===12&&active===95")
    p.get_by_text('Source · 594',exact=True).click()
    assert p.evaluate("seek.max==='593'&&active===0")
    p.click('#close')
    if len(sys.argv)>1:
        old=Path(sys.argv[1]).resolve()
        p.route('**/reference.html',lambda route:route.fulfill(path=old))
        p.goto('http://127.0.0.1:3000/reference.html')
        baseline=trace(p)
        assert walls==wall_trace(p)
        print('5 rebonds muraux identiques à la référence sur 600 pas de simulation.')
        for name,log in results.items():
            first=0 if name in ('left','right','brake') else 1
            assert [r[first:] for r in log]==[r[first:] for r in baseline[name]],name
        print('Trajectoires et poses en course identiques à la référence.')
    if len(sys.argv)>2:
        a,b=[np.array(Image.open(f)) for f in ('atlas.png',sys.argv[2])]
        for i in range(113):
            x=i%7*160;y=i//7*112
            assert np.array_equal(a[y:y+112,x:x+160],b[y:y+112,x:x+160]),i
        print('113 poses originales identiques au pixel près.')
    assert not errors,errors
    browser.close()
