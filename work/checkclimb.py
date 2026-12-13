"""Full sprint, classic approach, handoff and anti-repeat tests."""
from PIL import Image
from playwright.sync_api import sync_playwright
import os,json
meta=json.load(open('data.json'))
old=Image.open('../versions/v34/atlas.png').convert('RGBA')
new=Image.open('atlas.png').convert('RGBA')
def cell(atlas,i):
    x,y=i%7*160,i//7*112
    return atlas.crop((x,y,x+160,y+112))
for i in range(319):
    assert cell(old,i).tobytes()==cell(new,i).tobytes(),i
for j,rise in enumerate(meta['wall_run']['rise']):
    f=cell(new,319+j)
    if j in (10,20):continue
    level=28 if j<10 else 58 if j<20 else 92
    assert f.getpixel((82,94+rise-level-2))[3],j
    assert f.getbbox()[2]<=83
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=br.new_page()
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000')+'/?mur')
    p.wait_for_timeout(350)
    p.evaluate("""()=>{
     const check=(v,s)=>{if(!v)throw Error(s+' '+[mode,px,py,pose,wall,age])}
     function step(axis,n=1,jump=false){
       gp.axes[0]=axis;gp.buttons[3]={pressed:jump};gamepad()
       for(let j=0;j<n;j++)tick(1/240)
     }
     function approachWall(side,dist=129){
       resetRoom();px=(side>0?1559:-367)-side*dist
       step(side,Math.ceil(dist/316*240)+1)
     }
     check(px===1430,'spawn')
     for(const s of [-1,1]){
       approachWall(s);check(mode==='climb','entry')
       step(s,42);check(py<0&&py>=-72&&mode==='climb','rise')
       $('sheets').click();check(tab===12&&ids[frame]===pose,'reader');gallery.close()
       step(s,66);check(wall===s&&py===-72,'grip')
       step(s,550);check(ground&&py===0&&mode==='idle','cannot repeat')
       approachWall(s);step(s,34);step(s,1,true);step(s,128)
       check(wall===-s,'held approach at opposite face')
       step(0,2);step(s,5);check(!wall&&vy>0,'deliberate release')
       approachWall(s,70);step(s,150);check(ground&&mode==='idle','short')
       approachWall(s);step(s,35);step(0);check(wall===s,'neutral')
       step(-s,16);check(!wall&&vy>0,'release')
       approachWall(s);step(s,38);step(0,1,true)
       check(spentWall===s&&vx*s<0&&vy<0,'kick')
       approachWall(s);step(s,20);step(-s,10);step(s,50)
       check(!wall&&mode!=='climb','no regrab')
     }
     resetRoom();step(.8,200);check(ground&&px===1559,'slow')
     resetRoom();block(1500,-142,76,30);step(1,180)
     check(ground&&px===1559,'headroom');blocks.pop()
     resetRoom()
     // A dedicated clear ledge in the open run-up.
     px=630;block(760,-116,90,116);step(1,200)
     check(vault?.suspended,'ledge');step(1,120);check(ground&&py===-116,'finish')
     blocks.pop();resetRoom();check(ground&&py===0&&px===1430,'reset')
    }""")
    br.close()
print('Course murale, contacts, rebond, plafond, rebord et anti-répétition vérifiés.')
