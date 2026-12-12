"""Direct wall contact and single-cut follow-through, in indexed sprite pixels."""
from air import src,np,Image,ImageDraw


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
    e=hip-13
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
    # Add one row through the crown and one at the neckline.
    # Anchor the braid below the jaw and keep both wall contacts fixed.
    a[:41+dy,:79]=a[1:42+dy,:79].copy()
    a[:30+dy]=a[1:31+dy].copy()
    return a,hip,dy


# Model 59. Each character represents one pixel, starting at (65,45).
INKS = dict(zip("xsmvp", range(13,18)))
TWO_PANELS = """
...sssssss
..xppppppp
..xssssssss
.sxvssssssss
.sxvmsssssss
.spxvmsssssss
.spxvmsssssss
...xvmsssssss
...xvvmsssssss
...pxvvmssssss
...pxvvmssssss
...pxvvvmssssss
...pmxvvmssssss
...pmxvvvmsssss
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
""".strip().splitlines()


def hold(k,cycle=0):
    a,hip,dy=figure(k)
    a[a==10]=8
    a[52+dy,hip-7:hip-5]=8
    collar=a[42+dy:45+dy]
    collar[collar==5]=INKS['v']
    shoulder=a[45+dy:52+dy]
    shoulder[shoulder==5]=INKS['s']
    # Preserve the selected seven landing frames. The short flap leads
    # the long panel by two frames, with a one-pixel maximum excursion.
    lift=(-3,-2,-1,0,1,1,0,0)[k]
    drift=(-2,-2,-1,0,1,1,0,0)[k]
    long=(0,1,3,5,7,8,7,5,3,2,1,0)[cycle] if k==7 else 0
    short=(0,1,2,3,3,3,2,1,0,0,0,0)[cycle] if k==7 else 0
    start=45+dy
    end=len(TWO_PANELS)-1
    bottom=45+end+lift
    for y in range(start,bottom+1):
        u=(y-start)/(bottom-start)
        r=round(u*end)
        shift=round((hip-73)*(1-u)+drift*u*u)
        for col,c in enumerate(TWO_PANELS[r]):
            if c=='.':continue
            move=(22-r<short if r>=20 and col<5 else end-r<long)
            x=65+col+shift-int(move)
            if x>=82 or a[y,x] in (6,7):continue
            if y<start+4 and a[y,x] in (2,3,8):continue
            a[y,x]=INKS[c]
    return a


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
