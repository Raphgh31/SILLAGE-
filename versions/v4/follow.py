"""Wall pivot and the single-cut follow-through, in indexed sprite pixels."""
from air import brace,src,np,Image,ImageDraw

def hold(k):
    # Wall face is x=83. Keep palm and both toes pinned while the hips turn.
    a=brace(4)
    if k==0:
        for x in range(28,53):
            rows=np.where(np.isin(a[:,x],[4,5]))[0]
            vals=a[rows,x];a[rows,x]=0
            a[rows+round(10*((53-x)/25)**1.4),x]=vals
        return a
    f=Image.fromarray(np.zeros_like(a,dtype='uint8'));d=ImageDraw.Draw(f)
    def p(c,*v):d.polygon(v,c)
    u=min(4,k)
    hip=55+u*3
    # Folded far leg under the torso and near boot pushing into the wall.
    p(9,hip-4,56,hip+3,55,72,48,75,54,hip+2,62,hip-5,61)
    p(2,68,51,73,48,76,51,78,61,82,66,82,75,79,75,77,69,72,64,70,57)
    p(3,68,51,73,49,75,51,75,55,71,57,68,55)
    p(10,hip-6,50,hip+3,50,hip+5,57,hip,62,hip-7,59)
    knee=65-3*u
    p(8,hip-5,55,hip+2,59,hip,63,knee,60,knee-2,55)
    p(3,knee-1,54,knee+5,55,knee+5,62,75,74,79,78,82,78,82,87,80,87,76,81,knee-2,65,knee-4,58)
    p(2,knee-3,60,knee+2,64,76,77,76,80,knee-2,66)
    d.line((77,79,79,83),2)
    # One gloved hand remains planted at the original contact.
    p(9,hip,36,hip+4,35,74,44,74,49,70,48,hip,42)
    p(3,72,42,79,45,79,49,71,49)
    p(8,78,44,80,44,81,41,82,41,82,49,79,50)
    # Violet coat settles behind the hip.
    tip=[0,39,47,56,64,68,69,68][k]
    low=[0,65,72,76,80,81,80,80][k]
    p(4,hip-6,42,hip+3,45,hip+5,58,tip+8,low-4,tip+3,low-6,tip,low,tip-3,low-4,hip-6,54)
    p(5,hip-4,48,hip+1,49,tip+3,low-9,tip,low-3,tip-2,low-5)
    p(5,hip-7,35,hip+2,35,hip+4,43,hip+2,54,hip-6,53,hip-9,43)
    p(4,hip-8,43,hip,46,hip+2,53,hip-6,53)
    # Bent elbow moves out to balance the shoulders.
    e=hip-9-u
    p(8,hip-6,37,hip-2,40,e+3,50,e-2,48)
    p(3,e-1,45,e+4,49,e,53,e-9,51,e-10,46)
    p(2,e,51,e-9,50,e-10,48,e-10,51,e,53)
    p(8,e-9,45,e-13,43,e-15,44,e-13,49,e-9,50)
    a=np.array(f)
    # Original profile and bangs. Hair falls down along the back of the neck.
    if k==1:
        head=brace(4)
        mask=np.isin(head,[6,7,8,9]) & (np.indices(a.shape)[0]<46)
        a[mask]=head[mask]
    else:
        face=src[57]
        for y in range(46,72):
            for x in range(43,79):
                c=face[y,x]
                if not c or (y>=60 and c not in (6,7)):continue
                tail=max(0,63-x)
                twist=[0,0,.05,.22,.46,.62,.68,.66][k]
                xx=hip-8+70-x-round(tail*twist)
                yy=y-20+round(tail*twist*.85)
                if xx<=81:a[yy,xx]=c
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
