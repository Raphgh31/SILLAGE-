"""Parcours clavier, tactile et manette simulée du titre et de la pause."""
import os
from playwright.sync_api import sync_playwright

url = os.environ.get('SILLAGE_URL', 'http://127.0.0.1:3000') + '/?vallee'
with sync_playwright() as pw:
    navigateur = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'))
    p = navigateur.new_page(viewport={'width':1280,'height':720},has_touch=True)
    erreurs = []
    p.on('pageerror', lambda e: erreurs.append(str(e)))
    p.goto(url)
    pret = 'window.vallee && vallee.pret() && document.querySelector("#titreJeu canvas")?.width===960'
    p.wait_for_function(pret)
    titre = p.locator('#titreJeu')
    touche = p.keyboard.press
    assert titre.is_visible()
    # La brume change une surface étendue, les flocons seulement quelques pixels.
    assert p.evaluate("""()=>{
        const toile=document.createElement('canvas'), peindre=paysageTitre(toile,1)
        const zone=()=>toile.getContext('2d').getImageData(165,380,150,45).data
        peindre(0)
        const debut=zone()
        peindre(12)
        const fin=zone()
        let mouvement=0
        for(let i=0;i<fin.length;i+=4)
            if(Math.abs(debut[i]-fin[i])>2)mouvement++
        return mouvement>150*45*.1
    }"""), "La brume au pied des galeries reste immobile"
    # Elle cache presque le sol et le pied des tours, laisse le haut intact et reste sans pixels.
    haut, bas, saut, feu = p.evaluate("""()=>{
        const toile=document.createElement('canvas'), peindre=paysageTitre(toile,1), c=toile.getContext('2d')
        peindre(4)
        const ecart=(x,y,l,h)=>{const d=c.getImageData(x,y,l,h).data;let s=0,q=0,n=l*h
            for(let i=0;i<d.length;i+=4){s+=d[i+1];q+=d[i+1]**2}
            return Math.sqrt(q/n-(s/n)**2)}
        const d=c.getImageData(150,500,60,1).data;let saut=0
        for(let i=4;i<d.length;i+=4)saut=Math.max(saut,Math.abs(d[i+1]-d[i-3]))
        return [ecart(100,100,60,90),ecart(140,455,60,35),saut,c.getImageData(29*3+1,136*3,1,1).data[0]]
    }""")
    print("brume", round(haut,1), round(bas,1), saut, feu)
    assert haut > 8, ("la brume mange le haut des tours", haut)
    assert bas < 8, ("le pied des tours reste trop visible", bas)
    assert saut < 14, ("la brume montre des pixels", saut)
    assert feu > 220, ("les lanternes ne percent plus la brume", feu)
    for i in [1,2,0]:
        assert titre.get_attribute('data-scene') == str(i)
        touche('ArrowRight')
    for k in ['g','t','h','r','1','i']:
        touche(k)
    assert p.evaluate("!vGel&&!vCapture&&vRalenti===1&&vue==='E'&&px===110")
    touche('ArrowDown')
    touche('Enter')
    touche('ArrowLeft')
    touche('ArrowDown')
    touche('ArrowRight')
    touche('ArrowDown')
    touche('ArrowRight')
    assert p.evaluate("vue==='A'&&volume.value==='60'")
    touche('Escape')
    p.reload()
    p.wait_for_function(pret)
    assert p.evaluate("vue==='A'&&volume.value==='60'")
    assert titre.get_attribute('data-scene') == '1'
    image = p.evaluate('document.querySelector("#titreJeu canvas").toDataURL()')
    p.wait_for_timeout(180)
    assert image == p.evaluate('document.querySelector("#titreJeu canvas").toDataURL()')
    p.set_viewport_size({'width':390,'height':844})
    def bouton(nom):
        return p.get_by_role('button',name=nom,exact=True)
    bouton('Crédits').tap()
    bouton('Retour').tap()
    bouton('Jouer').tap()
    titre.wait_for(state='hidden')
    p.keyboard.down('ArrowRight')
    p.wait_for_function('px>165')
    touche('Escape')
    p.keyboard.up('ArrowRight')
    avant = p.evaluate('vallee.etat()')
    p.wait_for_timeout(200)
    assert p.evaluate('vallee.etat()') == avant
    bouton('Retour au titre').tap()
    bouton('Annuler').tap()
    assert p.evaluate('vallee.etat()') == avant
    p.evaluate("""()=>{
     window.touchePad=-1
     Object.defineProperty(navigator,'getGamepads',{value:()=>[{
      connected:true,axes:[0,0],mapping:'standard',id:'Test',
      buttons:Array.from({length:18},(_,i)=>({pressed:i===touchePad,value:i===touchePad?1:0}))
     }]})
    }""")
    def pad(i):
        p.evaluate('i=>window.touchePad=i',i)
        p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
    pad(0)
    titre.wait_for(state='hidden')
    pad(-1)
    assert p.evaluate("mode!=='slide'&&px>165")
    pad(9)
    pad(-1)
    assert bouton('Reprendre').is_visible()
    pad(12)
    pad(-1)
    pad(0)
    pad(-1)
    bouton('Confirmer').tap()
    assert bouton('Jouer').is_visible()
    assert p.evaluate('px===110')
    touche('Space')
    titre.wait_for(state='hidden')
    assert p.evaluate('ground&&px===110')
    assert not erreurs, erreurs
    navigateur.close()
    print('Accueil, trois paysages, réglages mémorisés, pause et reprise validés.')
