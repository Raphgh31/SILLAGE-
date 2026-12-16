"""Pirouette V54, R3 et attaque en vol. Vérification des deux sens et de la physique."""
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
     const check=(v,msg)=>{if(!v)throw Error(msg+' '+[mode,px,py,pose,spin?.index])}
     const pad=(n,pressed)=>{gp.buttons[n]={pressed};gamepad()}
     for(const side of [-1,1]){
      resetRoom();gp.axes[0]=0;dir=side;pad(11,true)
      check(spin&&pose===SPIN_FIRST&&!ground&&dir===side,'R3')
      const poses=new Set()
      let top=0
      const x0=px
      for(let j=0;j<140;j++){step(1);top=Math.min(top,py);if(spin)poses.add(pose)}
      // Bond haut (≈ 75 px), le coup part au sommet et la plongée avance.
      check(!spin&&poses.size===6&&top< -70&&top> -82&&(px-x0)*side>25,'petit bond')
      step(80);gamepad();check(!spin&&ground,'R3 maintenu')
      pad(11,false)
      for(const button of [1,2]){
       function jump(turn){
        resetRoom();gp.axes[0]=side;gamepad();step(30);pad(3,true);step(46)
        if(turn)pad(button,true)
        let top=py
        for(let j=0;j<40;j++){step(1);top=Math.min(top,py)}
        if(turn)check(spin&&spin.side===side,'air')
        pad(button,false);pad(3,false)
        for(let j=0;j<120;j++){step(1);top=Math.min(top,py)}
        return top
       }
       // Le coup plane un peu au sommet, sans relancer le saut (pas de double saut).
       const plain=jump(false),turned=jump(true)
       check(turned>=plain-12,'pas de relance '+[plain,turned])
       pressAir();step(1);check(!spin&&impulse,'annulation dash')
       resetRoom();pad(button,true);check(mode==='attack'&&!spin,'sol');pad(button,false)
      }
     }
     gp.axes[0]=0;gamepad();resetRoom();activateFury();action('spin');step(28);render()
     $('sheets').click();check(tab===16&&ids.length===6&&active===pose&&durations.reduce((a,b)=>a+b)===spinMS.reduce((a,b)=>a+b),'lecteur')
     gallery.close();resetRoom();check(!spin,'reset')
     window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyL'}));check(!!spin,'clavier')
     resetRoom();block(920,-120,100,70);px=950;action('spin');check(!spin&&ground,'plafond')
    }""")
    p.evaluate("resetRoom();device(false)")
    p.set_viewport_size({'width':375,'height':740})
    p.locator('[data-act=spin]').click(timeout=3000)
    assert p.evaluate("!!spin")
    print('Pirouette, attaque en vol, sol, clavier, pointeur, manette simulée et lecteur vérifiés.')
