"""Depuis work, servir ../output sur le port 3000. Captures Chromium à 240 Hz."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64, subprocess, io
from PIL import Image,ImageDraw,ImageFont
out=Path('../output')
url='http://127.0.0.1:3000/'
pw=sync_playwright().start()
br=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
p=br.new_page(viewport={'width':960,'height':640})
errors=[]
p.on('pageerror',lambda e: errors.append(str(e)))
p.goto(url+'?dash')
p.wait_for_function('window.study')
def capture(script):
    return Image.open(io.BytesIO(base64.b64decode(p.evaluate(script).split(',')[1]))).convert('RGB')
def film(name,frames,repeat=2):
    print(name,len(frames),flush=True)
    w,h=frames[0].size
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','60','-i','-','-threads','3','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out/f'dash69-{name}.mp4'],stdin=subprocess.PIPE)
    for _ in range(repeat):
        for f in frames:proc.stdin.write(f.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
def take(s='Repos',v='F',effects=True,interval=4):
    p.evaluate("""([s,v,e])=>{if(!$('variants').querySelector('[value="'+v+'"]'))$('variants').add(new Option(v,v))
    $('variants').value=v;$('scene').value=s;$('effectsDash').checked=e;study.reset();study.seek(0)}""",[s,v,effects])
    return [capture(f"study.seek({i});$('lanes').toDataURL()") for i in range(0,272,interval)]
font=ImageFont.truetype('polices/DejaVuSans-Bold.ttf',20)
def plate(name,styles,air=False,mono=False):
    page=Image.new('RGB',(1740,218*len(styles)),'#202d3c')
    d=ImageDraw.Draw(page)
    for j,(v,title) in enumerate(styles):
        d.text((24,218*j+10),title,font=font,fill='#ffb5ab')
        for n,i in enumerate([0,8,17,25,36,45,51,56,63,70]):
            im=capture(f"""(()=>{{dashStyle='{v}';const el=document.createElement('canvas');el.width=86;el.height=85
            const c=el.getContext('2d');c.fillStyle='#a5aaad';c.fillRect(0,0,86,85)
            if({int(mono)})c.filter='brightness(0)'
            c.drawImage(tintedCell({'AIR' if air else 'GROUND'}_FIRST+{i},false,null),-11,-11);return el.toDataURL()}})()""")
            page.paste(im.resize((172,170),Image.Resampling.NEAREST),(10+n*172,218*j+42))
    page.save(out/f'dash69-{name}.png')
abc=[('A','A   /   Foulée explosive'),('B','B   /   Bond félin'),('C','C   /   Fente')]
old=[('V68','V68   /   Sol')]
new=[('F','V69   /   Sol')]
plate('v68',old)
plate('sol',new)
plate('air',[('F','V69   /   Air')],True)
plate('abc',abc)
plate('silhouettes',old+abc+new,mono=True)
pair=take(v='V68,F',interval=1)
film('comparaison',pair[::4],4)
film('ralenti',pair)
film('abc',take(v='A,B,C'),4)
clean=take(effects=False,interval=1)
film('sans',clean[::4]+take('Saut',effects=False),2)
film('cheveux',[f.crop((0,40,720,284)).resize((1440,488),Image.Resampling.NEAREST) for f in clean],1)
film('avec',take()+take('Fury'))
film('course',take('Marche')+take('Course'))
film('freinage',take()+take('Demi-tour')+take('Retour'))
film('air',take('Saut')+take('Chute'))
combat=[]
for scene,setup in [('fauche',"px=4800;fa.x=4990;fa.face=-1;faStart('charge')"),('bastion',"px=5650;ba.x=5840;ba.face=-1;baStart('charge')")]:
    p.add_init_script('window.requestAnimationFrame=()=>0')
    p.goto(url+'?'+scene)
    p.wait_for_function('imgs.impulse?.complete',polling=100)
    p.evaluate('resetRoom();'+setup+';cam=px+90;dir=1')
    for i in range(180):
        if i in (8,92):p.evaluate('pressAir()')
        if i in (28,60,117,146):p.evaluate("action('attack')")
        if i==94:p.evaluate('dir=-1')
        combat.append(capture("impactFrame(1/60);render();W.toDataURL()"))
    print(scene,p.evaluate('[px,hearts,mode]'))
film('combat',combat,1)
assert not errors,errors
br.close()
