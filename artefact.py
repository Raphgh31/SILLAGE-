"""Prépare la page à jouer du premier monde peint, pour un artefact claude.ai : le jeu seul, bord à bord, et léger.

    python reconstruire.py && python artefact.py     # écrit artefact/index.html

Le jeu est identique. On retire de la page ce que ce monde n'utilise pas (planches à télécharger, anciennes
images, ennemis de la salle grise) et l'habillage : ni en-tête, ni commandes. Sur un écran tactile, les boutons
restent, sans eux on ne pourrait pas jouer. Avec #pont à la fin de l'adresse, on commence au début du pont.
"""
from pathlib import Path
import re

from lien import LECTURE, TITRE

root = Path(__file__).resolve().parent
IMAGE = r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+'
VIDE = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=='
INUTILES = ('boss', 'meteors', 'scar', 'fauche', 'bastion')       # la salle grise les charge ; ici, une image vide suffit
DESCRIPTION = ('Jeu de plateforme 2D en pixel art, à jouer au clavier ou à la manette : un village enneigé, un long pont dans la brume, '
               'puis des ruines géantes. On court, on saute, on glisse, on s’accroche. Première partie d’un monde en construction.')


def page(jeu):
    assert jeu.count(TITRE) == 1 and jeu.count(LECTURE) == jeu.count('location.search'), 'page inattendue'
    jeu = jeu.replace(LECTURE, 'new URLSearchParams(ADRESSE)')
    jeu = jeu.replace(TITRE, f'<title>S1LLAGE</title>\n<meta name="claude:search" content="{DESCRIPTION}">\n'
                      "<script>const ADRESSE='?vallee&jeu&chapitre&peint&ample'+(location.hash==='#pont'?'&lieu=arche':'')</script>")
    # Les images du monde peint portent « p: » ; les autres sont celles de la Vallée et du menu.
    jeu, n = re.subn(rf'"(?!p:)(?:[ade]:\w+|ciel|loin|chaine|vestiges|coteau|jeu|avant|lisiere)": ?"{IMAGE}"(, ?)?', '', jeu)
    assert n > 20, n
    jeu = re.sub(rf'(, ?)(}})(?=[,}}])', r'\2', jeu)
    for nom in INUTILES:
        jeu, n = re.subn(rf'"{nom}": ?"{IMAGE}"', f'"{nom}": "{VIDE}"', jeu)
        assert n == 1, (nom, n)
    jeu = re.sub(rf'<a class="dl" href="{IMAGE}"[^>]*>[^<]*</a>', '', jeu)
    habit = ('<style>html,body{margin:0;height:100%;overflow:hidden;background:#dfe6e4}header,footer,#vueLabel{display:none!important}</style>\n'
             "<script>{const prendre=()=>window.focus();addEventListener('load',prendre);addEventListener('pointerover',prendre);addEventListener('pointerdown',prendre)}</script>\n</body>")
    # Pour comparer en jouant : la touche B change les bras de l'héroïne. À retirer quand Raph aura choisi.
    habit = habit.replace('\n</body>', '''
<div id="bras" style="position:fixed;left:16px;top:14px;font:15px system-ui;color:#1d2a3f;background:#eef2f1;padding:6px 10px;opacity:0;transition:opacity .3s;pointer-events:none"></div>
<script>{const noms={manches:'Manches',nus:'Bras nus',gants:'Gants unis'},liste=Object.keys(noms),e=document.getElementById('bras');let n=0,t
addEventListener('keydown',k=>{if(k.code!=='KeyB'||k.repeat)return;n=(n+1)%3;brutChoisirBras(liste[n]);e.textContent=noms[liste[n]];e.style.opacity=1;clearTimeout(t);t=setTimeout(()=>e.style.opacity=0,1500)})}</script>
</body>''')
    assert jeu.count('</body>') >= 1
    i = jeu.rindex('</body>')
    return jeu[:i]+habit+jeu[i+7:]


if __name__ == '__main__':
    sortie = root/'artefact'/'index.html'
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text(page((root/'output'/'index.html').read_text(encoding='utf-8')), encoding='utf-8')
    print(sortie, f'{sortie.stat().st_size/1e6:.1f} Mo')
