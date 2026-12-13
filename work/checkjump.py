"""Contrôles du choix de saut. Serveur local requis, voir REPRISE.md."""
import os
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
        // Approach below the sprint threshold to isolate the original stationary kick.
        else for(let j=0;j<312;j++)step(-.8,false)
        for(let i=0;i<122;i++)step(side,true)
        for(let n=0;n<(side===1?2:3);n++){
          step(0,false)
          if(!(wallGrace>0&&nearbyWall(lastWall))||(wall&&(meta.wall_rest?!meta.wall_rest.includes(pose):(pose<107||pose>112))))throw Error('Missing brace '+side+' '+n)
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
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1366,'height':768})
    p.add_init_script("""Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]})""")
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/')
    p.wait_for_function('imgs.atlas?.complete && last>0')
    p.evaluate("chooseSalto=()=>true")
    rolls=trace(p)
    p.evaluate("chooseSalto=()=>false")
    results=trace(p)
    for name,log in results.items():
        assert rolls[name][0][0] in (154,185)
        assert [r[1:] for r in rolls[name]]==[r[1:] for r in log],name
    print('Salto et saut normal identiques à chaque pas sur 9 trajectoires.')
    walls=wall_trace(p)
    for name,log in results.items():
        sprint=name in ('right','left','brake')
        assert log[0][0]==(95 if sprint else 113)
        end=next(i for i,r in enumerate(log) if r[5])
        air=[r[0] for r in log[:end] if not r[6]]
        assert all((95<=i<=106) if sprint else (113<=i<=123) for i in air)
        assert end>0
        if name in ('idle','tap','release'):
            assert sorted(set(r[0] for r in log if r[5] and r[0]>=124))==list(range(124,130))
            assert 63<=log[-1][0]<=86
            assert air==sorted(air)
        print(name,len(air),'ticks, apex',round(min(r[2] for r in log),2),len(set(air)),'poses')
    assert set(r[0] for r in results['idle'] if not r[5])==set(range(113,124))
    assert p.evaluate("""()=>{
      resetRoom();jumpPress();keys.add('Space');tick(1/240)
      while(!ground)tick(1/240)
      keys.add('ArrowRight');tick(1/240)
      return mode==='run'&&px>0&&pose===26
    }""")
    p.evaluate("resetRoom()")
    p.keyboard.down('Space')
    p.wait_for_function('pose>=113 && pose<=123')
    p.keyboard.press('p')
    p.keyboard.up('Space')
    assert p.evaluate("tab===6&&ids.length===17&&active===pose")
    p.evaluate("show(3)")
    assert 'Buste 4 · Jambes 5 et 25' in p.inner_text('#note')
    p.get_by_text('Saut en course',exact=True).click()
    assert p.evaluate("ids.length===12&&active===95")
    p.get_by_text('Source · 594',exact=True).click()
    assert p.evaluate("seek.max==='593'&&active===0")
    p.click('#close')
    if len(sys.argv)>1:
        old=Path(sys.argv[1]).resolve()
        p.route('**/reference.html',lambda route:route.fulfill(path=old))
        p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/reference.html')
        baseline=trace(p)
        reference=wall_trace(p)
        for path,ref in zip(walls,reference):
            for kick,base in zip(path,ref):
                # Compare the motion from launch up to the next face. The new
                # hand contact test can shift the starting height at a corner.
                for row,r in zip(kick[:90],base[:90]):
                    assert row[2:]==r[2:]
                    assert abs((row[1]-kick[0][1])-(r[1]-base[0][1]))<1e-6
        print('5 rebonds, vitesse et poses en vol identiques.')
        for name,log in results.items():
            first=1
            end=next(i for i,r in enumerate(log) if r[5])
            assert [r[first:] for r in log[:end+1]]==[r[first:] for r in baseline[name][:end+1]],name
        print('Trajectoires identiques à la référence.')
        def groups(log):
            # A subsequent automatic vault is a new move after landing.
            end=next(i for i,r in enumerate(log) if r[5])
            air=[r[0] for r in log[:end]]
            assert sorted(set(air))==list(range(95,107))
            return [sum(lo<=i<=hi for i in air) for lo,hi in [(95,96),(97,101),(102,106)]]
        old_times,new_times=groups(baseline['left']),groups(results['left'])
        assert new_times[0]>old_times[0] and new_times[2]>old_times[2]
        assert new_times[1]<old_times[1]*.65
        print('Course (pas à 240 Hz)',old_times,new_times)
    if len(sys.argv)>2:
        a,b=[np.array(Image.open(f)) for f in ('atlas.png',sys.argv[2])]
        for i in range(113):
            x=i%7*160;y=i//7*112
            assert np.array_equal(a[y:y+112,x:x+160],b[y:y+112,x:x+160]),i
        print('113 poses originales identiques au pixel près.')
    previous=Path('../versions/saut-v2/atlas.png')
    if previous.exists():
        def poses(path):
            atlas=np.array(Image.open(path))
            return atlas.reshape(-1,112,7,160,4).transpose(0,2,1,3,4).reshape(-1,112,160,4)
        src=poses(previous)
        assert np.array_equal(poses('atlas.png')[:130],src[[*range(116),*range(123,137)]])
        print('17 poses conservées, raccord 3 → 11 vérifié.')
    assert not errors,errors
    browser.close()
