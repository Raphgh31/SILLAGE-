"""Film à vitesse réelle avec la caméra et les sons du jeu. Servir output sur 3000."""
import os,base64,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1120,'height':696})
    p.goto(os.getenv('SILLAGE_URL','http://127.0.0.1:3000')+'/?sabre')
    p.wait_for_function('last>0')
    p.evaluate("""()=>{
     resetRoom()
     window.ac52=new OfflineAudioContext(1,24000*8,24000)
     const demo=createMix(ac52)
     let time=0
     fx=(kind,gain=1)=>demo.play(kind,gain,time)
     window.film=()=>{
      let result=[]
      const c=document.querySelector('canvas')
      for(let j=0;j<20;j++){
       const i=Math.round(time*60)
       if(i===32||i===103||i===303)action('spin')
       if(i===85||i===346)keys.add('ArrowRight')
       if(i===137||i===414)keys.delete('ArrowRight')
       if(i===153)keys.add('ArrowLeft')
       if(i===164||i===360){keys.add('Space');jumpPress()}
       if(i===177||i===374)action('attack')
       if(i===207||i===408)keys.delete('Space')
       if(i===221)keys.delete('ArrowLeft')
       if(i===269)activateFury()
       for(let n=0;n<4;n++){tick(1/240);time+=1/240}
       render();result.push(c.toDataURL('image/png').split(',')[1])
      }
      return result
     }
     window.requestAnimationFrame=()=>0
    }""")
    # Une dernière requête déjà en file peut encore s'exécuter.
    p.wait_for_timeout(80)
    p.evaluate('resetRoom()')
    v=Path(tmp)/'video.mp4'
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-f','image2pipe','-framerate','60','-i','-','-pix_fmt','yuv420p','-preset','fast','-crf','15',str(v)],stdin=subprocess.PIPE)
    for _ in range(24):
        for frame in p.evaluate('film()'):
            proc.stdin.write(base64.b64decode(frame))
    proc.stdin.close()
    assert proc.wait()==0
    audio=p.evaluate("""async()=>{
      const a=(await ac52.startRendering()).getChannelData(0)
      let bytes=''
      for(const v of a){
        const s=Math.round(v*32767)
        bytes+=String.fromCharCode(s&255,(s>>8)&255)
      }
      return btoa(bytes)
    }""")
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(v),'-f','s16le','-ar','24000','-ac','1','-i','-','-c:v','copy','-c:a','aac','-movflags','+faststart',str(Path(__file__).resolve().parents[1]/'output'/'sabre-v54.mp4')],input=base64.b64decode(audio),check=True)
