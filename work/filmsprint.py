"""Comparer les deux versions du moteur avec les mêmes commandes à 60 i/s."""
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import base64,io,subprocess,os

url=os.getenv('SILLAGE_URL','http://127.0.0.1:3000')+'/'
font=ImageFont.truetype('polices/DejaVuSans-Bold.ttf',18)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    pages=[]
    for path in ('v71.html','index.html'):
        p=browser.new_page(viewport={'width':960,'height':640})
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto(url+path)
        p.wait_for_function('Object.values(imgs).every(im=>im.complete)&&imgs.impulse')
        pages.append(p)
    video=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x464','-r','60','-i','-','-threads','3','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',Path('../output/dash-v72.mp4')],stdin=subprocess.PIPE)
    for name in ['Repos','Course','Reprise','Vers la gauche','Fury']:
        for p in pages:
            p.evaluate("""name=>{
              resetRoom()
              cam=px=name==='Course'?-285:name==='Reprise'?-140:-60
              if(name==='Fury')activateFury()
              axis=name==='Course'?1:0
            }""",name)
        frames=[]
        for i in range(84):
            frame=Image.new('RGB',(1440,464),'#172232')
            draw=ImageDraw.Draw(frame)
            for k,p in enumerate(pages):
                data=p.evaluate("""([name,i])=>{
                   if(name==='Reprise'&&i===39)axis=1
                   if(i===24){if(name==='Vers la gauche')dir=-1;pressAir()}
                   if(i===57)axis=0
                   impactFrame(1/60);render()
                   return W.toDataURL()
                }""",[name,i])
                im=Image.open(io.BytesIO(base64.b64decode(data.split(',')[1])))
                top=170
                frame.paste(im.crop((120,top,840,top+416)),(k*720,48))
                draw.text((k*720+20,12),('V71    /    ' if k==0 else 'V72    /    ')+name,font=font,fill='#ffb5ab' if k else '#fff3df')
            frames.append(frame.tobytes())
        for _ in range(2):
            for f in frames:video.stdin.write(f)
    video.stdin.close()
    assert video.wait()==0
    browser.close()
