"""Rassemble le prototype de la vallée pour build.py : lieu, plans et images."""
import base64
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent


def paquet():
    import vallee.lieu as lieu
    plans = ICI / 'plans' / 'plans.json'
    data = {'lieu': lieu.donnees(), 'plans': {}, 'images': {}}
    if plans.exists():
        data['plans'] = json.loads(plans.read_text())
        for nom in data['plans']:
            png = ICI / 'plans' / f'{nom}.png'
            data['images'][nom] = 'data:image/png;base64,' + base64.b64encode(png.read_bytes()).decode()
    # Vue D : mêmes appuis, plans repeints pour l'image 640 × 360.
    d = ICI / 'plans640'
    data['petit'] = json.loads((d / 'plans.json').read_text())
    for nom in data['petit']['plans']:
        data['images']['d:' + nom] = 'data:image/png;base64,' + base64.b64encode((d / f'{nom}.png').read_bytes()).decode()
    # Vue E : l'image 320 × 180.
    e = ICI / 'plans320'
    data['brut'] = json.loads((e / 'plans.json').read_text())
    for nom in data['brut']['plans']:
        data['images']['e:' + nom] = 'data:image/png;base64,' + base64.b64encode((e / f'{nom}.png').read_bytes()).decode()
    # Menu : couches fixes du Lagon, en numéros de couleur.
    m = ICI / 'menu320'
    data['menu'] = json.loads((m / 'menu.json').read_text())
    for nom in data['menu']['couches']:
        data['images']['m:' + nom] = 'data:image/png;base64,' + base64.b64encode((m / f'{nom}.png').read_bytes()).decode()
    return data
