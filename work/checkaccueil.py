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
    pret = 'window.vallee && vallee.pret() && document.querySelector("#titreJeu canvas")?.width>=960'
    p.wait_for_function(pret)
    p.evaluate('document.fonts.ready')
    titre = p.locator('#titreJeu')
    touche = p.keyboard.press
    def bouton(nom):
        return p.get_by_role('button',name=nom,exact=True)
    assert titre.is_visible()
    assert bouton('Jouer').is_visible()
    # Le décor vit (oiseaux, brume, cape), mais la pierre ne tremble pas.
    vie = p.evaluate("""()=>{
        const toile=document.createElement('canvas'), peindre=aubeMenu(toile,{k:3}), c=toile.getContext('2d')
        const zones={brume:[165,112,60,16],cape:[104,121,18,12],oiseaux:[140,20,150,40],roche:[4,164,70,14],immeuble:[298,96,20,40]}
        const lire=()=>Object.fromEntries(Object.entries(zones).map(([n,[x,y,l,h]])=>[n,c.getImageData(x*3,y*3,l*3,h*3).data]))
        const change=(a,b,seuil)=>{let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])>seuil)n++;return n/(a.length/4)}
        const part={}
        peindre(20);let avant=lire()
        for(let t=20.5;t<32;t+=.5){
            peindre(t);const la=lire()
            for(const n in zones)part[n]=Math.max(part[n]??0,change(avant[n],la[n],n==='brume'?0:24))
        }
        return part
    }""")
    print('part de l’image qui change', {k:round(v,3) for k,v in vie.items()})
    assert vie['brume']>.1, 'La brume reste immobile'
    assert vie['cape']>.05, 'La cape reste immobile'
    assert vie['oiseaux']>.004, 'Aucun oiseau ne traverse'
    assert vie['roche']<.03 and vie['immeuble']<.04, 'Le décor tremble'
    # Les losanges ne bougent pas d'un mot à l'autre, ne serrent aucun mot et restent loin du bord.
    p.wait_for_timeout(300)
    places = set()
    for nom in ['Jouer','Réglages','Crédits']:
        assert bouton(nom).is_visible(), nom
        a, m, b = p.evaluate("""()=>{const r=e=>{const q=e.getBoundingClientRect();return [q.left,q.right]}
            const [g,d]=document.querySelectorAll('#titreJeu .losange svg')
            const mot=document.createRange();mot.selectNodeContents(document.querySelector('#titreJeu .choix:not(.part)'))
            return [r(g),r(mot),r(d)]}""")
        places.add((round(a[0]),round(b[1])))
        u = p.evaluate("parseFloat(document.querySelector('#titreJeu').style.getPropertyValue('--u'))")
        assert m[0]-a[1]>3.5*u and b[0]-m[1]>3.5*u, ('losange trop serré', nom, a, m, b)
        touche('ArrowRight')
        p.wait_for_timeout(500)
    assert len(places)==1, places
    # Positions en pixels du jeu, dans le cadre d'origine de 320 × 180.
    ox, u = p.evaluate("(q=>[parseFloat(q.getPropertyValue('--ox')),parseFloat(q.getPropertyValue('--u'))])(document.querySelector('#titreJeu').style)")
    assert (a[0]-ox)/u>9 and (b[1]-ox)/u<98, ('losange trop près du bord ou du vide', a, b)
    # Sur une machine lente, le menu se peint exprès à 3 points par pixel : le cadre reste le même.
    # Format : l'image remplit l'écran en pixels entiers, et le dessin d'origine n'y change pas selon l'écran.
    for (l, h), attendu in {(1920, 1080): (6, 320, 180), (1366, 768): (4, 342, 192), (1280, 800): (4, 320, 200)}.items():
        p.set_viewport_size({'width': l, 'height': h})
        p.wait_for_function('([k,l,h])=>{const c=document.querySelector("#titreJeu canvas");return [k,3].some(n=>c.width===n*l&&c.height===n*h)}', arg=list(attendu))
        r = p.evaluate('(q=>[q.left,q.top,q.right,q.bottom])(document.querySelector("#titreJeu canvas").getBoundingClientRect())')
        assert r[0]<=0 and r[1]<=0 and r[2]>=l and r[3]>=h, ('bandes autour du menu', l, h, r)
    ecart = p.evaluate("""()=>{
        const lire=(l,h,mx,my)=>{const t=document.createElement('canvas');aubeMenu(t,{k:2,l,h,mx,my})(47.3);return t.getContext('2d').getImageData(mx*2,my*2,640,360).data}
        const a=lire(320,180,0,0),b=lire(480,270,80,53);let n=0
        for(let i=0;i<a.length;i++)n=Math.max(n,Math.abs(a[i]-b[i]));return n}""")
    assert ecart<=3, ('le décor change avec le format', ecart)
    assert bouton('Jouer').is_visible()
    for k in ['g','t','h','r','1','i']:
        touche(k)
    assert p.evaluate("!vGel&&!vCapture&&vRalenti===1&&vue==='E'&&px===110")
    touche('ArrowRight')
    touche('Enter')
    touche('Enter')
    touche('ArrowLeft')
    assert bouton('Volume 60').is_visible()
    touche('Escape')
    touche('ArrowRight')
    touche('ArrowUp')
    touche('ArrowRight')
    touche('Enter')
    assert bouton('Animation Non').is_visible()
    assert p.evaluate("vue==='A'&&volume.value==='60'")
    touche('Escape')
    p.reload()
    p.wait_for_function(pret)
    assert p.evaluate("vue==='A'&&volume.value==='60'")
    image = p.evaluate('document.querySelector("#titreJeu canvas").toDataURL()')
    p.wait_for_timeout(180)
    assert image == p.evaluate('document.querySelector("#titreJeu canvas").toDataURL()')
    p.set_viewport_size({'width':390,'height':844})
    bouton('Choix suivant').tap()
    bouton('Choix suivant').tap()
    bouton('Crédits').tap()
    assert p.get_by_text('Développement avec Codex').is_visible()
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
    bouton('Choix précédent').tap()
    bouton('Accueil').tap()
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
    pad(15)
    pad(-1)
    bouton('Confirmer').tap()
    assert bouton('Jouer').is_visible()
    assert p.evaluate('px===110')
    touche('Space')
    titre.wait_for(state='hidden')
    assert p.evaluate('ground&&px===110')
    assert not erreurs, erreurs
    navigateur.close()
    print('Accueil animé, losanges, réglages mémorisés, pause et reprise validés.')
