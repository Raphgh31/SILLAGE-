"""Prépare la page à jouer du premier monde peint, pour un artefact claude.ai : le jeu seul, bord à bord, et léger.

    python reconstruire.py && python artefact.py     # écrit artefact/index.html
    python artefact.py escalade                       # écrit artefact/escalade.html : les quatre parois d'essai
    python artefact.py ligne                          # écrit artefact/bastion.html : le combat contre le Bastion, sur la rive

Le jeu est identique. On retire de la page ce que ce monde n'utilise pas (planches à télécharger, anciennes
images, ennemis de la salle grise) et l'habillage : ni en-tête, ni commandes. Sur un écran tactile, les boutons
restent, sans eux on ne pourrait pas jouer. Avec #pont à la fin de l'adresse, on commence au début du pont.
"""
from pathlib import Path
import re
import sys

from lien import LECTURE, TITRE

root = Path(__file__).resolve().parent
IMAGE = r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+'
VIDE = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=='
INUTILES = ('boss', 'meteors', 'scar', 'fauche', 'bastion')       # la salle grise les charge ; ici, une image vide suffit
DESCRIPTION = ('Jeu de plateforme 2D en pixel art, à jouer au clavier ou à la manette : un village enneigé, un long pont dans la brume, '
               'puis des ruines géantes. On court, on saute, on glisse, on s’accroche. Première partie d’un monde en construction.')

COMBAT = ('Jeu de plateforme 2D en pixel art, au clavier ou à la manette : un combat contre une seule machine, le Bastion, '
          'sur la rive enneigée d’une arche en ruine. Il a treize points de vie, l’héroïne sept. Essai d’un barème de combat.')

GRIMPE = ('Essai d’escalade en pixel art, au clavier ou à la manette : quatre parois, de plus en plus raides. '
          'Pousser vers le mur pour grimper, bas pour redescendre, espace pour sauter.')


def page(jeu, quoi=''):
    assert jeu.count(TITRE) == 1 and jeu.count(LECTURE) == jeu.count('location.search'), 'page inattendue'
    jeu = jeu.replace(LECTURE, 'new URLSearchParams(ADRESSE)')
    depart = {'ligne': "'&peint&ligne&lieu=rive'", 'escalade': "'&escalade'"}.get(quoi, "'&peint'+(location.hash==='#pont'?'&lieu=arche':'')")
    titre, description = {'ligne': ('S1LLAGE, le Bastion', COMBAT), 'escalade': ('S1LLAGE, l’escalade', GRIMPE)}.get(quoi, ('S1LLAGE', DESCRIPTION))
    if quoi == 'escalade':                                              # sans le monde peint
        jeu = re.sub(rf'"p:\w+": ?"{IMAGE}"(, ?)?', '', jeu)
    jeu = jeu.replace(TITRE, f'<title>{titre}</title>\n<meta name="claude:search" content="{description}">\n'
                      f"<script>const ADRESSE='?vallee&jeu&chapitre&ample'+{depart}</script>")
    # Les images du monde peint portent « p: », l'escalade « x: » ; les autres sont celles de la Vallée et du menu.
    jeu, n = re.subn(rf'"(?!p:)(?:[ade]:\w+|ciel|loin|chaine|vestiges|coteau|jeu|avant|lisiere)": ?"{IMAGE}"(, ?)?', '', jeu)
    assert n > 20, n
    jeu = re.sub(rf'(, ?)(}})(?=[,}}])', r'\2', jeu)
    for nom in INUTILES:
        jeu, n = re.subn(rf'"{nom}": ?"{IMAGE}"', f'"{nom}": "{VIDE}"', jeu)
        assert n == 1, (nom, n)
    jeu = re.sub(rf'<a class="dl" href="{IMAGE}"[^>]*>[^<]*</a>', '', jeu)
    habit = ('<style>html,body{margin:0;height:100%;overflow:hidden;background:#dfe6e4}header,footer,#vueLabel{display:none!important}</style>\n'
             "<script>{const prendre=()=>window.focus();addEventListener('load',prendre);addEventListener('pointerover',prendre);addEventListener('pointerdown',prendre)}</script>\n</body>")
    assert jeu.count('</body>') >= 1
    i = jeu.rindex('</body>')
    return jeu[:i]+habit+jeu[i+7:]


if __name__ == '__main__':
    quoi = next((m for m in ('ligne', 'escalade') if m in sys.argv), '')
    sortie = root/'artefact'/{'ligne': 'bastion.html', 'escalade': 'escalade.html'}.get(quoi, 'index.html')
    sortie.parent.mkdir(exist_ok=True)
    sortie.write_text(page((root/'output'/'index.html').read_text(encoding='utf-8'), quoi), encoding='utf-8')
    print(sortie, f'{sortie.stat().st_size/1e6:.1f} Mo')
