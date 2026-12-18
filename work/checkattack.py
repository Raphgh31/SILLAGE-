"""V58 · Contrôle de la réactivité de l'attaque au sol, dans les deux sens."""
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.getenv('CHROMIUM') or None, args=['--no-sandbox'])
    p = br.new_page(viewport={'width': 1280, 'height': 720})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(os.getenv('SILLAGE_URL', 'http://127.0.0.1:3000'))
    p.wait_for_function('last>0')
    out = p.evaluate("""()=>{
     window.requestAnimationFrame=()=>0
     const check=(ok,what)=>{if(!ok)throw new Error(what+' '+JSON.stringify({mode,pose,px,age}))}
     const until=(f,max=2)=>{let t=0;while(!f()&&t<max){tick(1/240);t+=1/240}return t}
     const log=[]
     for(const side of [1,-1]){
      resetRoom();px=1100;dir=side;tick(1/240)
      const x0=px
      action('attack')
      const arc=until(()=>pose===12)
      check(arc<=.07,'premier arc en 65 ms')
      check(Math.abs(px-x0)<4,'pas d avancée avant le coup')
      until(()=>pose!==12&&pose!==11&&pose!==10)
      const reach=(px-x0)*side
      check(reach>15&&reach<35,'poussée pendant l arc')
      const end=arc+until(()=>mode!=='attack')
      check(end<.6,'coup seul en moins de 0,6 s')
      // Enchaînement : second appui pendant le premier arc.
      resetRoom();px=1100;dir=side;tick(1/240)
      action('attack');until(()=>pose===12);action('attack')
      const second=until(()=>pose===19)
      check(second<.2,'second arc rapide')
      check(until(()=>mode!=='attack')<.5,'fin du second coup')
      // Annulations : saut dès la fin de l'arc, course pendant le retour.
      resetRoom();px=1100;dir=side;tick(1/240)
      action('attack');until(()=>pose===15);jumpPress();tick(1/240)
      check(mode==='air','saut après l arc')
      resetRoom();px=1100;dir=side;tick(1/240)
      action('attack');until(()=>meta.return_clip.includes(pose))
      keys.add(side>0?'ArrowRight':'ArrowLeft');tick(1/240);tick(1/240)
      check(mode==='run','course pendant le retour');keys.clear()
      log.push([side,Math.round(arc*1000),Math.round(reach),Math.round(end*1000),Math.round(second*1000)])
     }
     return log
    }""")
    assert not errors, errors
    for side, arc, reach, end, second in out:
        print(f"sens {side:+d} : premier arc à {arc} ms, poussée {reach} px, coup seul {end} ms, second arc {second} ms après l'appui")
    br.close()
