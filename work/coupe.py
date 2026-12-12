"""Direct wall contact and single-cut follow-through, in indexed sprite pixels."""
from air import src,np,Image,ImageDraw

from math import sin,pi
from hover import pal

def figure(k):
    # Wall at x=83. Both contacts stay fixed through the compression.
    f=Image.fromarray(np.zeros_like(src[0],dtype='uint8'));d=ImageDraw.Draw(f)
    def p(c,*v):d.polygon(v,c)
    dy=[0,1,2,2,1,0,0,0][k]
    hip=[71,72,73,73,73,73,73,73][k]
    # Mirror the leading leg of running pose 30. Stop above the ankle,
    # where the planted foot turns in toward the wall behind the cape.
    # Discard the wrist at the top left and the other thigh at the right.
    x0,y0=hip-16,52+dy
    leg=src[30,62:78,59:80][:,::-1].copy()
    leg[:2,0]=0
    leg[:10,13:]=0
    # Light thigh in one tone. The small triangular opening separates
    # the two segments without changing the course pose's kneecap.
    leg[leg==9]=8
    for j,end in enumerate((7,8,9,9,10,10)):
        leg[j,end:12]=8
    leg[6,7:10]=8
    leg[6,10:]=0
    leg[7,8:]=0
    # Cut back the underside of the calf, then narrow the highlight
    # as the ankle slips under the cape.
    for j,start in enumerate((1,3,5,8,11,13),10):
        leg[j,:start]=0
    for j,(lo,hi) in enumerate(((5,9),(5,11),(6,12),(8,13),(10,15),(13,16)),8):
        leg[j,lo:hi]=3
    leg[7,6:8]=3
    leg[8,5:7]=3
    leg[9,4:7]=3
    for j,row in enumerate(leg):
        for i,c in enumerate(row):
            if c in (2,3,8,11):f.putpixel((x0+i,y0+j),int(c))
    p(2,hip-3,65+dy,hip,64+dy,79,67,82,66,82,73,80,73,hip,68+dy)
    y=55+dy
    # Taper the cuff into a planted palm. The fingertips stay on x=82.
    p(3,hip,39+dy,79,45,79,47,hip,47+dy)
    for row,line in enumerate(('   x','   x','  xx',' xxx',' xxx',' xxx','  xx')):
        for col,c in enumerate(line):
            if c=='x':f.putpixel((79+col,42+row),8)
    p(4,hip-5,36+dy,hip+2,37+dy,hip+4,y,hip-6,y+1,hip-8,43+dy)
    p(5,hip-5,36+dy,hip+1,37+dy,hip+2,y-9,hip-5,y-11)
    # Recover the waist visible in the original run and hover.
    # Work locally at the hip. The pale seam is a separate layer from the train.
    H=hip
    for j,line in enumerate((
        '  445555554 ',
        '  445555555 ',
        '  455555555 ',
        '  45555555  ',
        '  55555555  ',
        '  555555AA  ',
        '  55AAAAAA  ',
        '  AAAAAAAA  ',
        '  AAAAAAA   ',
        '  AAAAAAA   ',
        '   AAAAA    ',
        '     AA     ')):
        for i,c in enumerate(line):
            x=H-9+i
            yy=46+j+dy
            if c!=' ':f.putpixel((x,yy),int(c,16))
            elif f.getpixel((x,yy)) in (4,5):f.putpixel((x,yy),0)
    for yy in range(46+dy,57+dy):
        for x in range(H+3,83):
            if f.getpixel((x,yy)) in (4,5):f.putpixel((x,yy),0)
    # Free arm folds in as the shoulder absorbs contact.
    e=hip-12
    p(8,hip-6,38+dy,hip-3,41+dy,e+3,49+dy,e-1,47+dy)
    p(3,e,45+dy,e+4,48+dy,e,51+dy,e-8,49+dy,e-8,45+dy)
    p(2,e,50+dy,e-8,48+dy,e-8,49+dy,e,51+dy)
    p(8,e-8,45+dy,e-11,42+dy,e-13,43+dy,e-12,47+dy,e-8,49+dy)
    a=np.array(f)
    face=src[57]
    for yy in range(46,72):
        for x in range(43,79):
            c=face[yy,x]
            if not c or (yy>=60 and c not in (6,7)):continue
            tail=max(0,63-x)
            twist=[.58,.61,.64,.68,.70,.69,.67,.66][k]
            xx=hip-8+70-x-round(tail*twist)
            row=yy-20+dy+round(tail*twist*.85)
            if xx<=81:a[row,xx]=c
    return a,hip,dy

# Occlusion order, pigment, control points. The back layer passes under
# the whole figure, the near layer passes over the boot but under the hair.
# Coordinates are the original sprite grid at rest, never resampled.
cuts=[
('Paroi', 'v',[
 (0,4,70,43,78,48,81,56,80,64,78,69,74,71,71,68,71,61,73,53),
 (0,5,72,42,78,45,81,52,81,61,80,66,77,70,74,71,76,66,77,59,75,52),
 (1,5,79,63,80,66,77,70,73,72,70,72,73,69,76,66,76,63),
 (1,4,71,68,73,64,76,61,75,66,72,69),
 (1,5,74,71,77,69,76,72,73,72)]),
('En suspens','l',[
 (0,4,70,42,76,49,69,55,61,56,54,54,47,51,43,45,43,42,49,45,57,45,65,41),
 (0,5,66,54,60,55,54,53,48,50,44,45,42,41,42,46,45,51,50,54,57,57,62,57),
 (0,4,70,44,77,47,79,51,79,55,76,53,72,51)]),
('Revers','v',[
 (0,4,69,43,75,43,80,50,80,61,77,66,72,72,67,72,69,67,72,60,72,54),
 (0,5,74,43,78,46,81,51,81,59,79,64,76,68,73,70,76,64,77,58,76,51),
 (1,4,72,58,76,56,77,62,74,69,70,71,67,71,70,65),
 (1,5,78,58,80,59,79,66,76,70,72,73,66,74,62,73,68,71,73,68,76,64)]),
('Course','l',[
 (0,4,70,47,75,54,67,58,55,59,48,58,42,54,41,51,48,54,60,53),
 (0,5,74,44,78,50,75,54,65,55,56,56,48,56,43,54,39,50,38,47,43,50,48,51,55,51,65,49),
 (0,4,73,46,78,49,79,56,76,54,72,55)]),
('En biais','d',[
 (0,4,69,48,76,45,80,50,78,57,73,61,64,65,55,65,45,64,55,60,64,56),
 (0,5,70,45,76,46,79,49,77,54,71,58,62,61,50,63,44,66,46,62,52,59,58,57,66,53),
 (0,4,72,46,78,46,79,53,76,57,74,54)]),
('Pli haut','v',[
 (0,4,70,44,77,45,81,52,81,59,76,62,70,62,67,60,74,56,73,49),
 (0,5,74,46,78,47,81,51,82,57,81,60,78,62,72,63,67,62,65,60,70,61,75,60,78,57)]),
('Sous le vent','b',[
 (0,4,70,45,77,45,80,52,79,59,76,65,72,68,64,70,56,69,51,66,59,66,65,64,70,60,72,54),
 (0,5,74,45,79,48,81,54,80,60,77,66,71,70,64,71,56,70,50,68,48,65,55,68,62,69,69,67,74,62,76,55),
 (0,4,75,48,77,54,76,60,72,64,74,59)]),
('Décroché','v',[
 (0,4,70,44,76,44,80,51,80,60,77,65,71,69,69,70,68,69,70,63,73,57),
 (0,5,72,43,77,45,80,50,81,56,80,61,76,65,72,68,68,72,68,68,70,64,75,59,76,54),
 (1,4,73,58,78,58,76,64,71,68,67,70,66,70,68,65),
 (1,5,76,55,80,55,79,62,75,67,70,70,66,74,65,77,64,73,65,69,69,65,74,61)])]

def study(n,j):
    k=min(7,j)
    if n==0:
        from follow import hold
        return hold(k,j-k)
    a,hip,dy=figure(k)
    title,kind,paths=cuts[n-1]
    result=a.copy()
    for front,ink,*pairs in paths:
        f=Image.new('L',(160,112))
        coords=[]
        for x,y in zip(pairs[::2],pairs[1::2]):
            t=max(0,min(1,dict(v=(y-49)/24,l=(68-x)/27,d=(70-x)/20,b=(72-x)/23)[kind]))
            phase=pi*(j-7)/6
            wave=sin(phase+1.6*(1-t))
            sweep=[-4,-3,-1,1,2,1,0,0][k] if k<7 else 1.15*wave
            if kind=='v':
                dx=sweep*t*t
                lift=[-4,-2,0,1,1,0,0,0][k]*t
            else:
                dx=-abs(sweep)*t*.25
                lift=sweep*t*t
            coords.append((min(82,round(x+(hip-73)*(1-t)+dx)), round(y+dy*(1-t)+lift)))
        ImageDraw.Draw(f).polygon(coords,ink)
        use=(np.array(f)>0)&((a==0)|((front==1)&np.isin(a,[2,3,4,5])))
        result[use]=ink
    # Bring the dark seam down from under the arm with a short diagonal.
    for i,edge in enumerate((5,4,3,2,1)):
        yy=45+dy+i
        for x in range(hip-8,hip-8+edge):
            if a[yy,x] in (4,5):result[yy,x]=4
    # Retain clean colour clusters at the hem even on in-between drawings.
    low=(result==4)&(a==0)
    for yy,xx in zip(*np.where(low)):
        zone=result[yy-1:yy+2,xx-1:xx+2]
        if (zone==4).sum()<=2 and (zone==5).sum()>1:
            result[yy,xx]=5
    # Art-direct the last four scanlines, retaining the release timing.
    if n==3:
        bottom=74+(-4,-2,0,1,1,0,0,0)[k]
        shift=(-4,-3,-1,1,2,1,0,0)[k] if k<7 else round(1.15*sin(phase))
        for iy,(left,right) in enumerate(((67,76),(65,74),(62,72),(65,69))):
            y=bottom-3+iy
            result[y]=a[y]
            result[y,left+shift:right+shift+1]=5
    # Remove isolated one-pixel burrs along nearly horizontal hems.
    for y in range(58,78):
        for x in np.flatnonzero(np.isin(result[y],[4,5]) & (a[y]==0)):
            if (not result[y+1,x] and not result[y,x-1] and not result[y,x+1]
                and result[y-1,x-1] and result[y-1,x+1]):
                result[y,x]=0
    return result

def export():
    import base64, json, io
    from pathlib import Path
    from playwright.sync_api import sync_playwright
    out=Path('../etudes/coupe')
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
    ui=Path('coupe.html').read_text().replace('@cloth@',uri).replace('@names@',json.dumps(names)).replace('@clip@',json.dumps(clip))
    marker='if(gallery.open){\n if(playing)'
    assert marker in game
    game=game.replace(marker,'if(document.getElementById("studio").open){}else '+marker)
    (out/'index.html').write_text(game.replace('</body>',ui+'</body>'))

if __name__=='__main__':export()
