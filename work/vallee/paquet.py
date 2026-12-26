"""Rassemble le prototype de la vallée pour build.py : lieu, plans et images."""
import base64
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent


def paquet():
    import vallee.heroine_petite as heroine_petite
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
    data['brut']['repos'] = heroine_petite.tailles()
    for nom in data['brut']['plans']:
        data['images']['e:' + nom] = 'data:image/png;base64,' + base64.b64encode((e / f'{nom}.png').read_bytes()).decode()
    # Premier chapitre en blocs gris : un fichier par lieu, dans l'ordre du chemin.
    data['chapitre'] = {'lieux': [json.loads(f.read_text(encoding='utf-8')) for f in sorted((ICI.parent / 'chapitre' / 'lieux').glob('*.json'))]}
    # Le Village peint (?peint), en attendant l'accord de Raph.
    v = ICI.parent / 'chapitre' / 'peint'
    data['peint'] = json.loads((v / 'peint.json').read_text())
    for nom in [*data['peint']['plans'], *data['peint']['brumes']]:
        data['images']['p:' + nom] = 'data:image/webp;base64,' + base64.b64encode((v / f'{nom}.webp').read_bytes()).decode()
    data['peint']['arche'] = json.loads((v / 'arche.json').read_text())
    for nom in [*data['peint']['arche']['plans'], *data['peint']['arche']['brumes']]:
        data['images']['p:' + nom] = 'data:image/webp;base64,' + base64.b64encode((v / f'{nom}.webp').read_bytes()).decode()
    # Le Bastion de la rive (?ligne).
    data['peint']['bastion'] = json.loads((v / 'bastion.json').read_text())
    data['images']['p:bastion'] = 'data:image/webp;base64,' + base64.b64encode((v / 'bastion.webp').read_bytes()).decode()
    # L'escalade (?escalade) : une planche par pente.
    data['escalade'] = json.loads((ICI / 'escalade.json').read_text())
    data['images']['x:escalade'] = 'data:image/png;base64,' + base64.b64encode((ICI / 'escalade.png').read_bytes()).decode()
    # Menu : les plans de l'aube, animés par aube.js, et la police Fil.
    a = ICI / 'aube'
    data['aube'] = json.loads((a / 'aube.json').read_text())
    data['aube']['police'] = 'data:font/ttf;base64,' + base64.b64encode((a / 'fil.ttf').read_bytes()).decode()
    for nom in data['aube']['calques']:
        data['images']['a:' + nom] = 'data:image/webp;base64,' + base64.b64encode((a / f'{nom}.webp').read_bytes()).decode()
    return data
