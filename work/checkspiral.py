"""Pirouette suspendue depuis V56 : R3, L, ↻ et l'attaque en vol ne déclenchent plus rien,
les attaques au sol restent, la planche Pirouette garde ses six dessins.
Pour la réactiver, passer SPIN_ON à true dans work/room.js et reprendre la version V55 de ce test
(versions/v55/checkspiral.py)."""
import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1180,'height':928})
    p.add_init_script("""window.gp={connected:true,mapping:'standard',id:'DualSense',axes:[0],buttons:[]}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[window.gp]})""")
    p.goto(os.getenv('SILLAGE_URL','http://127.0.0.1:3000')+'/?sabre')
    p.wait_for_function('last>0')
    p.evaluate("""()=>{
     const step=n=>{for(let i=0;i<n;i++)tick(1/240)}
     const check=(v,msg)=>{if(!v)throw Error(msg+' '+[mode,px,py,pose,!!spin])}
     const pad=(n,pressed)=>{gp.buttons[n]={pressed};gamepad()}
     check(SPIN_ON===false,'interrupteur')
     for(const side of [-1,1]){
      resetRoom();gp.axes[0]=0;dir=side;pad(11,true);step(4)
      check(!spin&&ground&&mode==='idle','R3 sans effet');pad(11,false)
      for(const button of [1,2]){
       function jump(turn){
        resetRoom();gp.axes[0]=side;gamepad();step(30);pad(3,true);step(46)
        if(turn)pad(button,true)
        step(40)
        check(!spin,'pas de pirouette en vol')
        pad(button,false);pad(3,false)
        return [px,py,vx,vy].join()
       }
       // L'attaque en vol ne fait rien, comme avant la V52 : trajectoire identique.
       check(jump(false)===jump(true),'trajectoire')
       resetRoom();pad(button,true);check(mode==='attack'&&!spin,'attaque au sol');pad(button,false)
      }
     }
     gp.axes[0]=0;gamepad();resetRoom()
     window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyL'}));check(!spin,'clavier L')
     action('spin');check(!spin,'action')
     check(getComputedStyle($('spinHint')).display==='none','indication masquée')
     $('sheets').click();setTab(16);check(ids.length===6&&ids[0]===SPIN_FIRST,'planche conservée');gallery.close()
    }""")
    p.evaluate("resetRoom();device(false)")
    p.set_viewport_size({'width':375,'height':740})
    assert not p.locator('[data-act=spin]').is_visible()
    print('Pirouette suspendue : R3, L, ↻ et attaque en vol sans effet, attaques au sol et planche conservées.')
