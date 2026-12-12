"""Generate playable V13 colour studies without moving any pixels."""
import io, base64, json
from pathlib import Path
from follow import hold, Image, np
from hover import pal

out=Path('../etudes/ombres')
out.mkdir(parents=True,exist_ok=True)
names=['Référence V13','Revers fin','Ombre douce','Bord violet','Pli sous la mèche','Plein jour']
ids=json.loads(Path('data.json').read_text())['wall_rest']
atlas=Image.open('atlas.png').convert('RGBA')
strip=Image.new('RGBA',(19*64,len(names)*72))

def recolour(a,n,dy):
    b=a.copy()
    if not n:return b
    for v in range(49,71):
        y=v+dy
        xs=np.flatnonzero(a[y]==4)
        if not len(xs):continue
        # Width in pixels measured from the inner edge of the original shadow.
        width=[5,4,4,3,3,3,3,3,3,3,3,3,3,3,2,2,2,1,1,1,0,0][v-49]
        if n==1:b[y,xs[width:]]=5
        if n==2:
            b[y,xs]=5
            b[y,xs[:width+1]]=12
            b[y,xs[:max(0,53-v)]]=4
        if n==3:
            b[y,xs]=5
            b[y,xs[:max(1,53-v)]]=4
        if n==4:
            b[y,xs]=5
            b[y,xs[:max(0,53-v)]]=4
            if 55<=v<=64:
                b[y,xs[-(2 if 57<=v<=61 else 1):]]=12
        if n==5:
            b[y,xs]=5
            b[y,xs[:max(0,52-v)]]=4
    changed=b!=a
    assert np.all(a[changed]==4) and np.all(np.isin(b[changed],[5,12]))
    return b

for j,i in enumerate(ids):
    x,y=i%7*160,i//7*112
    a=hold(min(j,7),max(0,j-7))
    assert np.array_equal(pal[a],np.array(atlas.crop((x,y,x+160,y+112))))
    for n in range(len(names)):
        b=recolour(a,n,[0,1,2,2,1,0,0,0][min(j,7)])
        if j==7:
            print(names[n],[(b[54:65]==c).sum().item() for c in (4,12,5)])
        strip.paste(Image.fromarray(pal[b]).crop((26,21,90,93)),(j*64,n*72))
buf=io.BytesIO()
strip.save(buf,'PNG')
uri='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
ui=Path('ombres.html').read_text().replace('@cloth@',uri).replace('@names@',json.dumps(names))
game=Path('../output/index.html').read_text()
marker='if(gallery.open){\n if(playing)'
assert marker in game
game=game.replace(marker,'if(document.getElementById("studio").open){}else '+marker)
(out/'index.html').write_text(game.replace('</body>',ui+'</body>'))
