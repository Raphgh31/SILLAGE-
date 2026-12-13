"""Full sprint, classic approach, handoff and anti-repeat tests."""
from PIL import Image
from playwright.sync_api import sync_playwright
import os,json
meta=json.load(open('data.json'))
assert Image.open('../versions/v37/atlas.png').convert('RGBA').tobytes()==Image.open('atlas.png').convert('RGBA').tobytes()
old=Image.open('../versions/v34/atlas.png').convert('RGBA')
new=Image.open('atlas.png').convert('RGBA')
def cell(atlas,i):
    x,y=i%7*160,i//7*112
    return atlas.crop((x,y,x+160,y+112))
for i in range(319):
    assert cell(old,i).tobytes()==cell(new,i).tobytes(),i
for j in range(12):
    f=cell(new,319+j)
    g=cell(old,26+j).transpose(Image.Transpose.ROTATE_90)
    assert f.crop(f.getbbox()).tobytes()==g.crop(g.getbbox()).tobytes()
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
       resetRoom();activateFury();px=(side>0?1559:-367)-side*dist
       step(side,Math.ceil(dist/395*240)+1)
     }
     check(px===1430,'spawn')
     const base=tintedCell(30,true);check(base===tintedCell(30,true),'cached Fury cell')
     const colors=base.getContext('2d').getImageData(0,0,160,112).data
     check(colors.some((v,i)=>i%4===0&&v===22&&colors[i+1]===120&&colors[i+2]===139),'petrol cape')
     const normalCell=tintedCell(30,false)
     const everyday=normalCell.getContext('2d').getImageData(0,0,160,112).data
     check(everyday.some((v,i)=>i%4===0&&v===22&&everyday[i+1]===120&&everyday[i+2]===139),'everyday cape')
     check(colors.every((v,i)=>i%4!==3||v===everyday[i]),'same silhouette')
     for(let j=0;j<112;j++){
       const [x,y]=meta.approach[j],contact=[]
       const data=tintedCell(331+j,true).getContext('2d').getImageData(0,0,160,112).data
       for(let i=3;i<data.length;i+=4)if(data[i]){
        const dx=(i>>2)%160-66+x
        check(dx<0,'wall penetration')
        if(dx===-1)contact.push(Math.floor(i/640)-57+y)
       }
       const palm=contact.filter(v=>v<-80),boot=contact.filter(v=>v>=-80)
       check(palm.join()===(j>=60&&j<=92?'-95,-94,-93,-92,-91,-90,-89,-88':''),'flat palm '+j)
       check(boot.join()===(j>=65?'-74,-73,-72,-71,-70':''),'fixed boot '+j)
       const sole=(56-y)*640
       check(data.slice(sole,sole+640).some((v,i)=>i%4===3&&v)===(j<=18),'takeoff '+j)
     }
     resetRoom();step(1,140);check(ground&&px===1559,'normal wall')
     resetRoom();gp.buttons[7]={pressed:true};step(0,2399)
     check(furyLeft>0&&pace()===395,'duration')
     step(0);activateFury();check(!furyLeft&&recharge===30&&pace()===316,'cooldown')
     step(0,7199);activateFury();check(!furyLeft&&recharge>0,'full recharge');step(0);step(0);check(!furyLeft&&!recharge,'held trigger')
     gp.buttons[7]={pressed:false};step(0);gp.buttons[7]={value:.6};step(0)
     check(furyLeft>9,'analog trigger');gp.buttons[7]={pressed:false}
     function jumpRange(boost){
      resetRoom();px=544;if(boost)activateFury()
      step(1,10);const start=px
      step(1,1,true);for(let n=0;n<230&&!ground;n++)step(1,1,true)
      check(ground,'jump landing');step(0);return px-start
     }
     const normal=jumpRange(false),fast=jumpRange(true)
     check(Math.abs(fast/normal-1.25)<.01,'range '+[normal,fast])
     resetRoom();px=0;activateFury();step(1,346);check(py===-112&&ground,'steps')
     for(const s of [-1,1]){
       function takeoff(){
        resetRoom();activateFury();px=(s>0?1559:-367)-s*129
        for(let i=0;i<65&&!corner;i++)step(s)
        check(corner&&ground===false&&py===0,'hop start')
       }
       takeoff()
       for(let i=0;i<112;i++){
        const x=px,y=py
        step(s);render()
        check((px-x)*s>=0&&Math.abs(px-x)<2&&Math.abs(py-y)<3,'continuous arc')
       }
       const height=i=>meta.approach[i][1]
       check(height(11)>height(0)+6&&height(49)<height(18)-38,'load and leap')
       check(height(74)>height(49)+10&&height(111)<height(74)-19,'impact and push')
       check(!corner&&py===-48&&mode==='climb'&&nearbyWall(s),'wall contact')
       takeoff();step(s,77)
       $('sheets').click();check(tab===12&&ids[frame]===pose&&ids[112]===327,'hop reader');gallery.close()
       step(0);check(wall===s,'rest on first foot')
       takeoff();step(s,78);furyLeft=.001;step(s);check(wall===s,'expiry on first foot')
       takeoff();step(s,12);step(s,1,true);step(s,47)
       check(spentWall===s&&vx*s<0,'buffered kick on contact')
       takeoff();step(s,25);step(-s,4)
       check(!corner&&!wall&&mode==='air','cancel')
       takeoff();step(s,27);furyLeft=.001;step(0,180)
       check(!corner&&ground&&py===0,'expiry during hop')
       approachWall(s);check(mode==='climb','entry')
       step(s,70);check(py<0&&py>=-110&&!corner&&mode==='climb','rise')
       $('sheets').click();check(tab===12&&ids[frame]===pose,'reader');gallery.close()
       step(s,42);furyLeft=.01;step(s,4);check(wall===s&&!furyLeft,'expiry grip')
       step(s,550);check(ground&&py===0&&mode==='idle','cannot repeat')
       approachWall(s)
       if(s===1){
        step(s,239);check(vault?.suspended,'ledge')
        step(0,180);check(ground&&py===-356,'finish')
       }else{
        step(s,466);check(wall===s&&py===-684,'ceiling')
        step(s,650);check(ground&&mode==='idle','no repeat with Fury')
       }
       approachWall(s);step(s,34);step(s,1,true);step(s,128)
       check(wall===-s,'held approach at opposite face')
       step(0,2);step(s,5);check(!wall&&vy>0,'deliberate release')
       approachWall(s,86);check(corner,'minimum runway')
       approachWall(s,85);check(!corner&&ground,'below minimum')
       approachWall(s,70);step(s,150);check(ground&&mode==='idle','short')
       approachWall(s);step(s,35);step(0);check(wall===s,'neutral')
       step(-s,16);check(!wall&&vy>0,'release')
       approachWall(s);step(s,38);step(0,1,true)
       check(spentWall===s&&vx*s<0&&vy<0,'kick')
       approachWall(s);step(s,38);step(-s,10);step(s,50)
       check(!wall&&mode!=='climb','no regrab')
     }
     resetRoom();activateFury();step(.8,200);check(ground&&px===1559,'slow')
     resetRoom();activateFury();block(1500,-142,76,30);step(1,180)
     check(ground&&px===1559,'headroom');blocks.pop()
     resetRoom()
     // A dedicated clear ledge in the open run-up.
     activateFury();px=630;block(760,-116,90,116);step(1,184)
     check(vault?.suspended,'ledge');step(0,160);check(ground&&py===-116,'finish')
     blocks.pop();resetRoom();check(ground&&py===0&&px===1430,'reset')
    }""")
    p.keyboard.press('u')
    assert p.evaluate('furyLeft>9')
    p.keyboard.press('r')
    p.click('#fury')
    assert p.evaluate('furyLeft>9')
    br.close()
print('Course murale, contacts, rebond, plafond, rebord et anti-répétition vérifiés.')
