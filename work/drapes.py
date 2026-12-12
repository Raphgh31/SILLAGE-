"""New cloth in front of the bent leg, separate from the V14 game."""
from coupe import figure, Image, np, pal
from follow import hold

# Resting scanline keys: y, left edge, end of lining (exclusive), right edge.
# The opening stays continuous from the shoulder to the hem.
cuts=[
 ('Tombé droit',4,[
 (48,66,69,78),(51,66,68,79),(56,67,69,80),(63,68,70,80),
 (67,69,71,79),(70,69,70,78),(71,69,69,77),(72,70,70,74)]),
 ('Pan croisé',4,[
 (48,66,69,78),(51,66,69,80),(55,66,70,80),(59,65,70,79),
 (63,63,68,77),(66,61,65,73),(68,60,62,69),(69,60,60,66),(70,61,61,63)]),
 ('Pli souple',12,[
 (48,66,70,78),(51,66,69,79),(55,67,70,80),(59,68,72,80),
 (63,68,73,79),(66,67,71,77),(69,66,68,74),(70,66,66,72),(71,66,66,69)]),
 ('Sur le genou',4,[
 (48,66,69,78),(51,66,68,79),(54,65,67,79),(57,64,66,78),
 (61,62,65,77),(63,61,65,74),(65,60,64,70),(66,60,62,67),(67,61,61,65)]),
 ('Ourlet oblique',4,[
 (48,66,70,78),(52,66,69,79),(56,67,69,79),(60,68,71,80),
 (64,70,72,80),(67,71,73,79),(69,72,74,79),(71,74,75,79),(72,76,76,79)]),
 ('Drapé court',4,[
 (48,66,69,78),(51,66,70,79),(56,67,72,80),(61,67,73,80),
 (64,66,71,78),(66,66,68,76),(67,67,67,73)]),
 ('Biais léger',12,[
 (48,66,69,78),(51,66,68,79),(54,67,69,79),(58,67,69,78),
 (62,65,67,76),(66,64,65,74),(70,64,64,71),(72,64,64,69),(73,66,66,68)]),
 ('Grand pli',4,[
 (48,66,70,78),(51,66,70,79),(56,67,72,80),(60,68,72,80),
 (64,69,72,79),(68,69,71,78),(71,68,69,77),(74,67,67,75),(75,69,69,74)])]

def study(n,j):
    k=min(7,j)
    if n==0:return hold(k,j-k)
    a,hip,dy=figure(k)
    title,ink,keys=cuts[n-1]
    profile=np.array(keys)
    last=keys[-1][0]
    # The loose edge arrives slightly after the shoulders settle.
    lift=(-3,-2,-1,0,1,1,0,0)[k]
    shift=(-2,-2,-1,0,1,1,0,0)[k]
    sway=(0,0,0,0,0,0,0,0,1,2,4,6,6,5,3,2,1,0,0)[j]
    bottom=last+lift
    out=a.copy()
    # Only a small edge of the original pale waist survives in one cut.
    out[a==10]=8
    for v,l,r in [(45,68,71),(46,67,70),(47,66,69)]:
        for x in range(l+hip-73,r+hip-72):
            if a[v+dy,x] in (4,5):out[v+dy,x]=4
    for y in range(48+dy,bottom+1):
        t=(y-48-dy)/(bottom-48-dy)
        row=48+t*(last-48)
        xoff=round((hip-73)*(1-t)+shift*t*t)
        if bottom-y<sway:xoff-=1
        left,seam,right=[round(np.interp(row,profile[:,0],col))+xoff for col in profile.T[1:]]
        if n==7 and 53<=y-dy<=56:
            for x in range(hip-7,hip-7+(1,2,2,1)[y-dy-53]):
                if a[y,x]==10:out[y,x]=10
            left=max(left,hip-7+(1,2,2,1)[y-dy-53])
        for x in range(left,min(81,right)+1):
            if a[y,x] in (6,7):continue
            c=ink if x<seam else 5
            if row<51 and x<seam:c=4
            # Extra planes belong to the fabric and travel with the silhouette.
            if n==3 and 51<=row<=55 and x==left:c=4
            if n==1 and 54<=row<69:
                if x==seam and row<64:c=12
                if x>=right-1 and row>=62:c=4
            if n==2 and row>=61:
                if x>=right-round((row-61)*.27) and x>left+1 and row<69:c=4
            if n==4 and row>=56:
                if x>=right-max(0,round((row-56)*.36)):c=4
                if row>=64:c=5
            if n==6:
                if row>=57 and x<seam and x>left+1:c=12
                if row>=64 and x<=seam:c=12
                if row>=66:c=5
            if n==7 and row>=66 and x>right-2:c=4
            if n==8 and row>54:
                if x>=right-1 and row>61:c=4
                if 57<=row<72 and seam<=x<=seam+1:c=12
                if row>=73:c=5
            out[y,x]=c
    # No lifted hook at the edge. The boot is always occluded by the drape.
    assert np.any(np.isin(a[60:],[2,3]) & np.isin(out[60:],[4,5,12]))
    assert not np.any(out[:,83:])
    return out

def export():
    import base64, json, io
    from pathlib import Path
    from playwright.sync_api import sync_playwright
    out=Path('../etudes/drapes')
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
    ui=Path('drapes.html').read_text().replace('@cloth@',uri).replace('@names@',json.dumps(names)).replace('@clip@',json.dumps(clip))
    marker='if(gallery.open){\n if(playing)'
    assert marker in game
    game=game.replace(marker,'if(document.getElementById("studio").open){}else '+marker)
    (out/'index.html').write_text(game.replace('</body>',ui+'</body>'))

if __name__=='__main__':export()
