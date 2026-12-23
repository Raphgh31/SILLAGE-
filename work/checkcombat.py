"""Essai de combat ?vallee&jeu&combat : préavis, blessure, trois coups, reprise, et rien dans la Vallée."""
import os
from playwright.sync_api import sync_playwright

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000')
with sync_playwright() as pw:
    n = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM', '/opt/pw-browsers/chromium'), args=['--no-sandbox'])
    p = n.new_page(viewport={'width': 1280, 'height': 720})
    erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))
    p.goto(url+'/?vallee&jeu')
    p.wait_for_function('window.vallee&&vallee.pret()')
    assert p.evaluate('[COMBAT,ecMachines.length,VDATA.lieu.vides.length>0,render===valleeRender]') == [False, 0, True, True]
    p.goto(url+'/?vallee&jeu&combat')
    p.wait_for_function('window.vallee&&vallee.pret()')
    # La boucle d'affichage est arrêtée : le temps n'avance que par tick.
    p.evaluate('loop=()=>{}')
    p.wait_for_timeout(100)
    r = p.evaluate('''()=>{
      resetRoom();valleePlace(600,0,1);ecMachines=ecMachines.slice(0,1);const m=ecMachines[0];m.x=790;m.dir=-1
      let debut=null,charge=null,coup=null,t=0
      for(let i=0;i<240*4&&coup===null;i++){tick(1/240);t+=1/240
        if(m.etat==='preavis')debut??=t;if(m.etat==='charge')charge??=t;if(hearts<HEARTS)coup=t}
      return {preavis:charge-debut,esquive:coup-debut,coeurs:hearts}}''')
    print('préavis', r)
    assert .95 < r['preavis'] < 1.05 and r['coeurs'] == 4, r
    r = p.evaluate('''()=>{
      resetRoom();valleePlace(700,0,1);ecMachines=ecMachines.slice(0,1);const m=ecMachines[0];m.x=755;m.dir=1;m.hp=3
      let coups=0,vie=3
      for(let i=0;i<240*6&&m.etat!=='mort';i++){
        if(i%150===0){dir=Math.sign(m.x-px)||1;action('attack')}
        tick(1/240);if(m.hp<vie){coups+=vie-m.hp;vie=m.hp}}
      return {coups,etat:m.etat}}''')
    print('au sabre', r)
    assert r == {'coups': 3, 'etat': 'mort'}, r
    r = p.evaluate('''()=>{
      resetRoom();hearts=1;hurtPlayer(px+20,'machine','charge');const vide=hearts
      for(let i=0;i<240*1.3;i++)tick(1/240)
      return [vide,hearts,ecMachines.length,downTime<=0]}''')
    assert r == [0, 5, 4, True], r
    # Aucune machine ne quitte son rebord en une minute, avec l'héroïne sous le nez.
    assert p.evaluate('''()=>{
      resetRoom();valleePlace(1420,-116,1)
      for(let i=0;i<240*60;i++){hearts=5;tick(1/240);if(ecMachines.some(m=>m.x<m.l-.01||m.x>m.r+.01))return false}
      return true}''')
    assert not erreurs, erreurs
    n.close()
print('Essai de combat conforme')
