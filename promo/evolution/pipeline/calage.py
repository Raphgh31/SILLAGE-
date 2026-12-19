"""Calcule les raccords à partir des relevés d'une première capture :
- px_shift des prises B (le quadrillage du fond ne saute pas aux coupes) ;
- l'élan PRE et le recalage px_at de la prise E pour que la fin boucle sur le début
  (même foulée, même position du fond).
usage : python3 calage.py dossier_captures  → affiche les valeurs à reporter dans edl.py / capture.py"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl
root = sys.argv[1]
M = {s['name']: {m['g']: m for m in json.load(open(f"{root}/{s['name']}/meta.json"))} for s in edl.SHOTS if os.path.exists(f"{root}/{s['name']}/meta.json")}
seq = [s['name'] for s in edl.SHOTS if s['name'][0] in 'AB']
shift = {seq[0]: 0.0}
for a, b in zip(seq, seq[1:]):
    g = min(M[b]); p1 = M[a][g - 1]['px'] + shift[a]; p2 = M[a][g - 2]['px'] + shift[a]
    shift[b] = round(((p1 + (p1 - p2) - M[b][g]['px']) + 32) % 64 - 32, 3)
print('px_shift', {k: v for k, v in shift.items() if v})
A0, Ee = M['A_v1'][0], M['E_v67'][max(M['E_v67'])]
step = 1 / 60; period = 0.48
want_age = (Ee['age'] + step) % period
delta = round(((want_age - A0['age']) % period) / step)
print('âge fin E', round(Ee['age'], 4), '→ début A visé', round(want_age, 4), '; A0 actuel', round(A0['age'], 4), '; ajouter', delta, 'images à PRE')
a0 = A0['px'] + delta * 316 / 60
first = M['E_v67'][min(M['E_v67'])]
d = (((a0 - 316 / 60) - Ee['px']) + 32) % 64 - 32
print('px_at E =', (min(M['E_v67']), round(first['px'] - 316 / 60 + d, 3)))
