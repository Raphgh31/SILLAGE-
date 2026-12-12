"""Direct wall contact and single-cut follow-through, in indexed sprite pixels."""
from air import src,np,Image,ImageDraw

from math import sin,pi

def hold(k,cycle=0):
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
    # Use the long panel's ink from the run. Keep the V8 leg boundary.
    ink=int(src[30,57,51])
    tip=[75,77,79,81,81,80,79,79][k]
    low=[74,76,79,81,82,82,81,81][k]
    top=Image.new('L',f.size)
    ImageDraw.Draw(top).polygon((hip-2,45+dy,hip+3,46+dy,80,53,81,63,82,67,82,low-4,tip,low,tip-3,low-6,tip-5,low-4,hip-4,y+6,hip-5,y),ink)
    # Soft folds below the shoulder and in the lee of the hair.
    shade=12
    folds=ImageDraw.Draw(top)
    folds.polygon((hip-3,49+dy,hip,48+dy,hip-3,56+dy,hip-4,59+dy),shade)
    folds.polygon((hip+1,51+dy,hip+3,56+dy,hip+5,64+dy,hip+4,69+dy,hip+3,64+dy,hip+2,60+dy),shade)
    folds.polygon((hip+2,56+dy,hip+4,62+dy,hip+4,66+dy,hip+3,61+dy),4)
    # Slight return at the wall side of the cloth.
    folds.polygon((81,60,81,66,79,71,79,68),shade)
    top=top.crop((0,0,f.width,71))
    f.paste(top,(0,0),top.point(lambda i:255 if i else 0))
    # A small travelling wave trails down the hem. The first seven
    # drawings absorb the landing once, then only the hem moves.
    length=[8,9,10,12,13,13,12,12][k]
    start=[69,70,71,72,72,71,71,71][k]
    for j in range(3,length):
        u=(j+1)/length
        phase=2*pi*cycle/12
        shift=sin(phase-3*u+3)*1.75*u if k==7 else [0,-1,0,1,1,0,-.4,0][k]*u
        left=round(start+(71-start)*u+4.0*sin(u*pi)+shift)
        if j==3:left=round((left+start+1)/2)
        if j==4:left-=1
        right=82 if j<6 else min(82,round(82-9*((j-5)/(length-6))**1.65+shift))
        right=max(left,right)
        d.line((left,68+j,right,68+j),ink)
        # Let the shadow follow the curl at the hem.
        if u>=.5:
            width=1 if u<.68 else 2
            d.line((left,68+j,min(left+width-1,right),68+j),shade)
        if j>=length-3:
            d.point((left,68+j),4)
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
    return soft_lining(rest_panel(a,hip,dy,k+cycle),dy)


def soft_lining(panel,dy):
    """Study 35 with a narrower centre. Keep the original shoulder contact."""
    widths=(6,5,5,4,4, 4,4,4,4,4,3,3,3,3,3,3, 3,2,2,1,1,1)
    for row,width in enumerate(widths):
        y=49+dy+row
        shadow=np.flatnonzero(panel[y]==4)
        panel[y,shadow]=5
        panel[y,shadow[:width]]=12
        panel[y,shadow[:max(0,4-row)]]=4
    return panel


def rest_panel(a,hip,dy,j):
    """Study 28. Use the V12 cloth as a mask to retain every contact pixel."""
    cloth=np.isin(a,[4,5,12])
    cloth[:49+dy]=False
    boot=Image.new('L',(a.shape[1],a.shape[0]))
    ImageDraw.Draw(boot).polygon((hip-3,65+dy,hip,64+dy,79,67,82,66,82,73,80,73,hip,68+dy),2)
    piece=np.rot90(src[8,43:55,41:59]).copy()
    piece[4,11]=0  # Exclude a bodice pixel beyond the forearm.
    ox,oy,w=69,55,len(piece)
    b=a.copy()
    b[cloth]=np.array(boot)[cloth]
    k=min(7,j)
    # The upper seam follows the torso. At contact the hem catches up
    # one drawing later. In suspension it only moves one pixel.
    lift=(-2,-1,0,1,1,0,0,0)[k]
    tip=(-1,-1,0,0,1,1,0,0)[k]
    moving_rows=4 if j<7 else (0,0,0,0,1,2,4,4,4,3,1,0)[j-7]
    top=oy+lift
    panel=np.zeros_like(a)
    for m,line in enumerate(piece):
        yy=top+m
        xx=ox+round((hip-73)*max(0,1-m/16))
        if m>=w-moving_rows:xx+=tip if j<7 else -1
        keep=np.where(np.isin(line,[4,5]))[0]
        if len(keep):
            assert xx+max(keep)<83
            panel[yy,xx+keep]=line[keep]
    # Complete the hidden ankle where the shorter panel reveals it.
    for yy in range(64+dy,69+dy):
        b[yy,hip-3:hip+2]=np.where(cloth[yy,hip-3:hip+2],2,b[yy,hip-3:hip+2])
    for yy in range(49+dy,65+dy):
        seam=np.flatnonzero(cloth[yy])
        if not len(seam):continue
        row=np.flatnonzero(panel[yy])
        start=seam[0]
        end=row[0]-1 if len(row) else seam[-1]
        if yy<=61+dy:
            end=max(end,min(seam[-1],hip+5+min(1,(yy-49-dy)//3)))
        if yy>=62+dy:
            end=max(end,hip-1)
        if yy>=58+dy:start+=min(2,(yy-57-dy)//2)
        for xx in range(start,end+1):
            if not panel[yy,xx] and cloth[yy,xx]:
                panel[yy,xx]=4 if xx<hip-2+(yy-49-dy)//4 else 5
    use=(panel>0)&(cloth|(a==0))
    b[use]=panel[use]
    assert not b[:,83:].any() and np.array_equal(a[~cloth&(a>0)],b[~cloth&(a>0)])
    return b

def finish():
    # The first slash ends facing back. Fold the grip and turn through
    # the hanging-hair pose, then open into the low hover.
    a=src[18].copy()
    a[30:53,:63]=0
    f=Image.fromarray(a.astype('uint8'));d=ImageDraw.Draw(f)
    d.polygon((65,47,68,51,60,55,54,51,56,48),3)
    d.polygon((54,46,57,47,56,51,53,50),8)
    d.line((54,49,60,55),1,2)
    d.line((52,48,48,43),11)
    a=np.array(f)
    for y in range(66,89):
        a[y,:63]=np.roll(a[y,:63],round((y-66)*.27))
    for x in range(77,102):
        a[:,x]=np.roll(a[:,x],round((x-77)*.28))
    b=np.roll(src[57],(-15,-4),(0,1))
    b[56:,69:]=0
    b[60:,58:]=src[6,60:,58:]
    b[56:60,64:73]=src[6,56:60,64:73]
    return [a,b,np.roll(src[6],-1,0),np.roll(src[7],-2,0),np.roll(src[8],-4,0)]
