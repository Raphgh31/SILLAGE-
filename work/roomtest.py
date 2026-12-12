import os
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import base64
from pathlib import Path
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 p=br.new_page(viewport={'width':1366,'height':768})
 errors=[]
 p.on('pageerror',lambda e: (print('ERROR',e),errors.append(str(e))))
 p.add_init_script('''window.pad=null;Object.defineProperty(navigator,'getGamepads',{value:()=>[window.pad]})''')
 p.goto(os.environ.get('SILLAGE_URL','http://127.0.0.1:3000'));p.wait_for_timeout(450)
 p.screenshot(path='room.png')
 print(p.evaluate('''()=>{
 const snaps={},logs=[]
 const run=(s,label)=>{for(let i=0;i<Math.round(s*240);i++){tick(1/240)}
 logs.push([label,Math.round(px),Math.round(py),Math.round(vy),mode,wall,pose]);if(label){render();snaps[label]=W.toDataURL()}}
 keys.add('ArrowRight');run(.065);keys.add('Space');jumpPress();run(.36,'jump');run(.39,'step1');jumpPress();run(.76,'step2');run(1.07,'lowgate');keys.add('KeyK');action('slide');run(.35,'under');run(1.4,'finishslide')
 resetRoom();px=800;cam=px;action('slide');run(.54,'crouch');keys.add('ArrowRight');run(.55,'exit')
 resetRoom();keys.add('ArrowLeft');run(1.3,'floorL');keys.add('Space');jumpPress();run(.53,'wall1');keys.delete('ArrowLeft');jumpPress();run(.55,'wall2');jumpPress();run(.55,'wall3');jumpPress();run(.9,'ledge')
 resetRoom();px=1559;cam=px;keys.add('ArrowRight');jumpPress();keys.add('Space');run(.51,'right1');keys.delete('ArrowRight');jumpPress();run(.5,'right2');jumpPress();run(.95,'right3')
 window.snaps=snaps;resetRoom();return logs
}'''),flush=True)
 for name,v in p.evaluate('snaps').items():
  Image.open(BytesIO(base64.b64decode(v.split(',')[1]))).resize((512,288)).save('test_'+name+'.png')
 p.keyboard.press('r')
 p.keyboard.down('Space');p.wait_for_timeout(300);print(p.evaluate('[mode,py,pose]'));p.keyboard.up('Space')
 p.wait_for_timeout(800)
 p.click('#sheets');p.get_by_text('Appui mural',exact=True).click();p.screenshot(path='galleryroom.png');p.click('#close')
 p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(150);p.screenshot(path='pocket.png')
 assert not errors
 br.close()
