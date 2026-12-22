"""Contrôle des documents : entrée courte, liens valides. Sans navigateur."""
import re
from pathlib import Path

racine = Path(__file__).resolve().parent.parent
# CLAUDE.md et ETAT.md sont lus au début de chaque conversation : ils doivent rester courts.
for nom, limite in (('CLAUDE.md', 100), ('ETAT.md', 90)):
    n = len((racine/nom).read_text(encoding='utf-8').splitlines())
    assert n <= limite, f'{nom} : {n} lignes, {limite} au plus. Résumer ou déplacer dans docs/.'
assert '@ETAT.md' in (racine/'CLAUDE.md').read_text(encoding='utf-8'), "CLAUDE.md ne charge plus ETAT.md"

# Les archives sont figées : leurs liens ne sont pas contrôlés.
fichiers = [racine/n for n in ('CLAUDE.md', 'ETAT.md', 'AGENTS.md', 'README.md', 'bureau/README.md')]
fichiers += [*(racine/'docs').glob('*.md'), *(racine/'work/vallee').glob('*.md')]
morts = []
for f in fichiers:
    texte = f.read_text(encoding='utf-8')
    for lien in re.findall(r'\]\(([^)\s]+)\)', texte):
        if not re.match(r'https?:|#|mailto:', lien) and not (f.parent/lien.split('#')[0]).exists():
            morts.append((str(f.relative_to(racine)), lien))
for chemin in re.findall(r'`((?:docs|work|bureau)/[\w./-]+)`', (racine/'CLAUDE.md').read_text(encoding='utf-8')):
    if not (racine/chemin).exists():
        morts.append(('CLAUDE.md', chemin))
assert not morts, morts
print(len(fichiers), 'documents, liens valides, entrée courte')
