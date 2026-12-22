"""Prépare la page du lien de jeu fixe : l'adresse du site ouvre le jeu, sans rien y ajouter.

    python reconstruire.py && python lien.py     # écrit site/index.html

Avec ?salle à la fin de l'adresse, la même page ouvre la salle grise.

Ne publie rien. La publication, seulement à la demande de Raph, est décrite dans
work/vallee/RELAIS.md. Le jeu est identique : seule la lecture de l'adresse change.
"""
from pathlib import Path

root = Path(__file__).resolve().parent
LECTURE = 'new URLSearchParams(location.search)'
TITRE = '<title>Sillage • Terrain d’essai</title>'


def page(jeu):
    assert jeu.count(TITRE) == 1, 'titre introuvable'
    assert LECTURE in jeu and jeu.count(LECTURE) == jeu.count('location.search'), 'lecture de l’adresse inattendue'
    jeu = jeu.replace(LECTURE, 'new URLSearchParams(ADRESSE)')
    return jeu.replace(TITRE, "<title>Sillage</title>\n"
                       "<script>const ADRESSE=new URLSearchParams(location.search).has('salle')"
                       "?location.search:'?vallee&'+location.search.slice(1)</script>")


if __name__ == '__main__':
    sortie = root/'site'/'index.html'
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(page((root/'output'/'index.html').read_text(encoding='utf-8')), encoding='utf-8')
    print(sortie)
