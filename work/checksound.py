"""Render game cues in Chromium, optionally export the same mix as a WAV."""
import os, base64, wave
import numpy as np
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=browser.new_page()
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto(os.environ.get('SILLAGE_URL','http://localhost:3000')+'/?avecdash')
    p.wait_for_function('last>0',timeout=7000)
    p.keyboard.press('ArrowRight')
    p.wait_for_function("ctx?.state==='running'",timeout=3500)
    p.click('#sound')
    p.wait_for_function("muted && mix.out.gain.value<.001")
    p.click('#sound')
    p.wait_for_function("!muted && mix.out.gain.value>.649")
    p.locator('#volume').fill('40')
    p.wait_for_function("mix.out.gain.value<.401")
    p.reload()
    p.wait_for_function("last>0")
    assert p.evaluate("volume.value==='40'")
    p.evaluate("volume.value=65;volume.dispatchEvent(new Event('input'))")
    result=p.evaluate("""async()=>{
      const ac=new OfflineAudioContext(1,24000*12,24000),demo=createMix(ac)
      const events=[],real=fx
      let time=.12
      fx=(kind,gain=1)=>{events.push([kind,Math.round(time*1000)]);demo.play(kind,gain,time)}
      function run(n){for(let i=0;i<n;i++){tick(1/240);time+=1/240}}
      resetRoom();keys.add('ArrowRight');run(335);keys.clear();run(106)
      time=2;resetRoom();jumpPress();keys.add('Space');run(240)
      time=3.45;resetRoom();pressAir();run(120)
      time=4.4;resetRoom();jumpPress();keys.add('Space');run(74);pressAir();run(190)
      time=5.86;resetRoom();keys.add('KeyK');action('slide');run(140)
      time=6.9;resetRoom();action('attack');run(246)
      time=8.35;resetRoom();px=1430;activateFury();run(110);keys.add('ArrowRight');run(550);keys.clear();run(110)
      fx=real;resetRoom()
      const a=(await ac.startRendering()).getChannelData(0)
      let bytes=''
      for(const v of a){
        if(!Number.isFinite(v)||Math.abs(v)>.9)throw Error('audio overload')
        const s=Math.round(v*32767)
        bytes+=String.fromCharCode(s&255,(s>>8)&255)
      }
      return [events,btoa(bytes)]
    }""")
    events,data=result
    print(events)
    assert not errors,errors
    kinds=[e[0] for e in events]
    assert set(['step','jump','land','brake','wind','slide','slash','touch','plant','wall','fury'])<=set(kinds)
    assert kinds.count('fury')==1 and kinds.count('plant')==1
    raw=base64.b64decode(data)
    y=np.frombuffer(raw,'<i2').astype(float)/32768
    assert np.max(abs(y[-4800:]))==0
    assert .01<np.max(abs(y))<.5
    for start in [0,2,3.45,4.4,5.86,6.9,8.35]:
        assert np.max(abs(y[int(start*24000):int((start+.9)*24000)]))>.005
    if os.environ.get('EXPORT_AUDIO'):
        with wave.open(os.environ['EXPORT_AUDIO'],'wb') as wav:
            wav.setparams((1,2,24000,0,'NONE','not compressed'))
            wav.writeframes(raw)
    print('Crête du parcours %.1f dBFS'% (20*np.log10(abs(y).max())))
    browser.close()
