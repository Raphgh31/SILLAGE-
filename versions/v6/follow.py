"""Direct wall contact and single-cut follow-through, in indexed sprite pixels."""
from air import src,np,Image,ImageDraw

def hold(k):
    # Wall at x=83. Both contacts stay fixed through the compression.
    f=Image.fromarray(np.zeros_like(src[0],dtype='uint8'));d=ImageDraw.Draw(f)
    def p(c,*v):d.polygon(v,c)
    dy=[0,1,2,2,1,0,0,0][k]
    hip=[71,72,73,73,73,73,73,73][k]
    # Tucked thigh, rounded knee, calf and ankle. The toe stays under the cape.
    # Palette 8/9 for skin, 3/2 for the lit and shaded planes of the boot.
    leg=(
        '  333888888',
        ' 33338888889',
        ' 333388888999',
        '3333388999999',
        '233332  99999',
        '233332',
        ' 233333',
        '  2333333',
        '   23333333',
        '    223333333',
        '     222333333',
        '       22233333',
        '          223333',
        '            22333',
        '              2333')
    for row,line in enumerate(leg):
        for col,c in enumerate(line):
            if c!=' ':f.putpixel((hip-14+col,54+dy+row),int(c))
    p(3,hip+2,66+dy,79,67,82,66,82,73,80,73,hip+2,69+dy)
    d.line((82,67,82,73),2)
    y=55+dy
    # Back hand and fitted bodice.
    p(3,hip,39+dy,79,45,79,49,hip,48+dy)
    p(8,78,45,80,44,81,41,82,41,82,49,79,50)
    p(4,hip-5,36+dy,hip+2,37+dy,hip+4,y,hip-6,y+1,hip-8,43+dy)
    p(5,hip-5,36+dy,hip+1,37+dy,hip+2,y-9,hip-5,y-11)
    # Cape covers the rear leg. A narrow blue fold catches the light.
    tip=[75,77,79,81,81,80,79,79][k]
    low=[74,76,79,81,82,82,81,81][k]
    p(4,hip-2,41+dy,hip+3,43+dy,81,53,82,67,82,low-4,tip,low,tip-3,low-6,tip-5,low-4,hip-4,y+6,hip-5,y)
    p(5,hip-2,45+dy,hip+2,46+dy,80,57,81,low-6,tip,low-2,tip-4,low-10,hip-4,y+3)
    p(10,hip+1,49+dy,hip+3,52+dy,tip+1,low-8,tip-1,low-11,hip,57+dy)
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
