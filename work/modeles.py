"""Five marked reference drawings, transcribed on the wall sprite's grid."""
from coupe import figure, Image, np
from hover import pal as base
from follow import hold

# Deep lining, edge, shadow, mid, light, piping, plum.
pal=np.vstack((base,np.array([(*rgb,255) for rgb in (
 (76,48,88),(96,66,114),(117,82,135),(147,105,163),
 (166,125,189),(192,151,210),(132,93,150)
)],dtype='uint8')))
inks=dict(zip('dxsmvhp',range(13,20)))
# Local origin (65,45). Empty cells expose the underlying character.
a1="""
...ssssss
..ssppppps
..sssmsspps
.ssmssmsspps
.ssmpsmmsspss
.ssmpspmmssss
.ssmpsspmpsss
..smpxspmmpsss
..smpxsspmvpss
..smpxsspmvpsss
..smpxssspmvpss
..smpxssspmvpss
...mpxssspmvpss
...mpxsssspmvps
....mxpssspmvpss
....mxpsssspmvps
....mspmssspmvpss
....mspmmsssppss
....mspmmmsssss
....mspmmmmsss
....mspmmmmss
....mspmmmmm
....mspmmmm
....mpmmmm
....mpmmm
....mmmm
....mmm
....mm
....m
"""
a2="""
...ssssss
..ssppppps
..sssmmmmp
.ssssmmmmpp
.ssssmmmmmp
.ssssmmmmmm
.sssssmmmmmm
.sssssmmmmmmm
.sssssmmmmmmm
.sssssmmmmmmmm
.sssssmmmmmmmm
.ssssmmmmmmmmmm
.ssssmmmmmmmmmm
.ssssmmmmmmmmmm
.sssmmmmmmmmmmmm
.sssmmmmmmmmmmmm
.ssmmmmmmmmmmmmm
.smmmmmmmmmmmmmmm
.smmmmmmmmmmmmmmm
.mmmmmmmmmmxxxxxx
.mmmmmmmmxxdddddd
mmmmmmmxxdddddddd
.xmmxxxddddddd
..xdddddddddd
...ddddddddd
.....dddddd
........dd
"""
a3="""
...ssssss
..ssppppps
..sssssppps
.smmssssspps
.svmmsssssps
.svvmssssspss
.svvvmsssssps
..vvvmssssspss
..vvvvmsssssps
..vvvvmmsssspss
..vvvvvmsssssps
..vvvvvmmssssps
..vvvvvvmssssps
..vvvvvvmmsssps
..vvvvvvvmmssps
..vvvvvvvvmmmps
...vvvvvvvvvmpp
....hhvvvvvvvvmm
.....xshhhvvvvvmm
.....xssssshhhhhv
......xsssssssssx
......xsssssssss
......xsssssssss
.......ssssssss
.......sssssss
........sssss
.........sss
"""
b1="""
...sssssss
..sspppppps
..ssssspppps
.sssssssppps
.ssssssssppp
.sssssssssppp
.sssmsssssppp
...smpssssspps
...smpssssssps
...smppsssssps
...smpppssssps
....mpppmssssps
....mpspmpsssps
....mpspmppssps
.....msspmppsss
.....msspmpppss
.....msspmvppsss
.....msspmvvppss
.....msspmvvvpps
......sspmvvvvp
......sspmvvvvp
......sspmvvvp
......sspmvvp
......spmvvv
......spmvv
......pmvv
......mvv
......vv
......v
"""
b2="""
...sssssss
..xppppppp
..xssssssss
.sxvssssssss
.sxvmsssssss
.spxvmsssssss
.spxvmsssssss
...xvvmsssssss
...pxvvmssssss
...pxvvmssssss
...pxvvvmssssss
...pmxvvmssssss
...pmxvvvmsssss
...pmxvvvmsssss
...pmxvvvvmssss
...pmxvvvvvmssss
...pmxvvvvvmsssss
...pmxvvvvvmssssx
...pmxvvvvvmssssx
...px.vvvvvmssssx
...x..vvvvvmssxxx
......vvvvvmxx
......vvvvvx
......vvvvx
......vvxx
......xx
"""

# Variations keep the same neckline while combining marked fabrics.
fan="""
...ssssss
..spppppps
..sssssppps
.smmssssspps
.smvmssssspp
.smvmpssssppp
.smvmmssssppp
..mvmmpssssppp
..mvmmmpsssppp
..mvvmmppssspps
..mvvmmpmpsssps
...vvmmpmmpssps
...vvmmpmmpssps
...vvvmpmvmmpps
...vvvmpmvvmpps
....vvmppmvvmpps
....vvmppmvvmpps
....vvvmppmvvmpss
.....vvmpppmvvms
.....mvmpppmvvm
.....mvmppmvvv
.....mvmmmvvv
.....mvmmvvv
.....mvmvvv
.....mvvvv
.....mvvv
.....vvv
.....vv
"""
fold="""
...ssssss
..ssppppps
..sssmmmmp
.sssmmmmmp
.sssmmmmmm
.sssmmmmmmm
.sssmmmmmmmm
..ssmmmmmmmmm
..ssmmmmmmmmm
..ssmmvmmmmmmm
..psmmvmmmmmmm
..psmmvvmmmmmmm
..psmmvvmmmmmmm
..pmmmvvvmmmmmm
..pmmmvvvvmmmmm
..pmmvvvvvvmmmmm
..mmvvvvvvvvmmmm
..mmvvvvvvvvvmmm
..mvvvvvvvvvvvmm
..vvvvvvvvvvvvmmm
..vvvvvvvvvvvhhmm
..vvvvvvvvhhhhxxx
..hhhhhhhhxxxxxxx
...xxxxxxxxxxxxx
....xxddddddddd
......dddddddd
........ddddd
"""
twins="""
...ssssss
..ssppppps
..ssmssspps
.ssmvmsspps
.ssmvmsssspp
.ssmvmmsssppp
.ssmvvmmssspp
..smvvmmsssspp
..spmvvmsssspp
..mpmvvmpssspp
..mpmvvmmpssspp
...pmvvmmpssspp
...pmvvvmmpsspp
...pmvvvmmpsspp
...smvvvvmmpspp
...smvvvvmmpppp
...spmvvvvmmpmpp
...spmvvvvvmpmpp
...spmvvvvvmmmmm
...spmvvvvvvhmmm
...spxvvvvvvhhhm
...sx.vvvvvvsssx
...x..vvvvvmsss
......vvvvvsss
......vvvvmss
......vvvvm
......vvvm
......vvm
......vm
"""

def grid(text):
    rows=text.strip().splitlines()
    result=np.zeros((len(rows),17),dtype='uint8')
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c!='.':result[y,x]=inks[c]
    return result

panels=[grid(s) for s in (a1,a2,a3,b1,b2,fan,fold,twins)]
cuts=[('Éventail','1 · haut gauche'),('Doublure','1 · haut droite'),
      ('Liseré','1 · bas droite'),('Pli long','2 · haut gauche'),
      ('Deux pans','2 · haut, 3ᵉ'),
      ('Éventail clair','55 + 58'),('Revers arrondi','56 + 57'),('Pans décalés','57 + 59')]

def study(n,j):
    k=min(7,j)
    if n==0:return hold(k,j-k)
    a,hip,dy=figure(k)
    a[a==10]=8
    # Keep the warm reflected light on the collar. Clear the old waist edge.
    a[52+dy,(hip-7):(hip-5)]=8
    a[42+dy:45+dy][a[42+dy:45+dy]==5]=inks['v']
    a[45+dy:52+dy][a[45+dy:52+dy]==5]=inks['s']
    block=panels[n-1]
    end=len(block)-1
    lift=(-3,-2,-1,0,1,1,0,0)[k]
    drift=(-2,-2,-1,0,1,1,0,0)[k]
    sway=(0,0,0,0,0,0,0,0,1,3,5,7,8,7,5,3,2,1,0)[j]
    start=45+dy
    bottom=45+end+lift
    for y in range(start,bottom+1):
        u=(y-start)/(bottom-start)
        r=round(u*end)
        shift=round((hip-73)*(1-u)+drift*u*u)
        if bottom-y<sway:shift-=1
        for col in np.flatnonzero(block[r]):
            x=65+col+shift
            if x>=82 or a[y,x] in (6,7):continue
            if y<start+4 and a[y,x] in (2,3,8):continue
            a[y,x]=block[r,col]
    assert np.any(a[60:]>=13)
    return a

def export():
    import base64, json, io
    from pathlib import Path
    from playwright.sync_api import sync_playwright
    out=Path('../etudes/modeles')
    out.mkdir(parents=True,exist_ok=True)
    names=['Référence V14']+[c[0] for c in cuts]
    strip=Image.new('RGBA',(19*64,len(names)*72))
    ids=json.loads(Path('data.json').read_text())['wall_rest']
    atlas=Image.open('atlas.png').convert('RGBA')
    for j,i in enumerate(ids):
        x,y=i%7*160,i//7*112
        orig=study(0,j)
        assert np.array_equal(pal[orig],np.array(atlas.crop((x,y,x+160,y+112))))
        for n in range(len(names)):
            a=study(n,j)
            yy,xx=np.where(a!=orig)
            assert np.all((xx>=26)&(xx<83)&(yy>=21)&(yy<93))
            assert np.array_equal(a[:,82][[42,43,44,45,46,47,48,66,67,68,69,70,71,72,73]],
                                  orig[:,82][[42,43,44,45,46,47,48,66,67,68,69,70,71,72,73]])
            assert np.array_equal(a[np.isin(orig,[6,7])],orig[np.isin(orig,[6,7])])
            strip.paste(Image.fromarray(pal[a]).crop((26,21,90,93)),(j*64,n*72))
    game=Path('../output/index.html').read_text()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        page=browser.new_page()
        page.set_content(game)
        page.wait_for_function('last>0')
        clip=page.evaluate("""()=>{
          resetRoom();px=-216;keys.add('ArrowLeft')
          const samples=[]
          let hits=0,depart=0
          for(let i=0;i<720;i++){
            if(i===41){keys.add('Space');jumpPress()}
            if(wall){hits++;keys.clear()}
            if(hits===250&&!depart){jumpPress();depart=i}
            tick(1/240)
            if(!(i%4))samples.push([Math.round(px+384),Math.round(py),pose,dir,meta.wall_rest.indexOf(pose)])
            if(depart&&i-depart>=96)break
          }
          if(!depart||!samples.some(s=>s[4]>=7)||!samples.some(s=>s[2]===95))throw Error('Missing wall kick')
          return samples
        }""")
        browser.close()
    buf=io.BytesIO()
    strip.save(buf,'PNG')
    uri='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
    ui=Path('modeles.html').read_text().replace('@cloth@',uri).replace('@names@',json.dumps(names)).replace('@clip@',json.dumps(clip))
    ui=ui.replace('@locations@',json.dumps(['V14']+[c[1] for c in cuts]))
    marker='if(gallery.open){\n if(playing)'
    assert marker in game
    game=game.replace(marker,'if(document.getElementById("studio").open){}else '+marker)
    (out/'index.html').write_text(game.replace('</body>',ui+'</body>'))

if __name__=='__main__':export()
