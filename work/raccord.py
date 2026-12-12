"""Transfer the visible panels from the source frames, without scaling."""
from hover import src,np

# Name, source, crop x/y/w/h, left edge after a quarter turn, top, mirror
panels=[
 ('Repos',8,41,43,18,12,69,55,False),
 ('Course haute',30,38,51,24,11,69,51,False),
 ('Course basse',34,38,51,24,9,71,51,False),
 ('Fin de frappe',25,41,59,21,12,70,53,True),
 ('Retournement',15,75,56,24,10,70,51,False),
 ('Départ',26,35,51,24,12,69,51,True),
]

def adapt(n,j,a,cloth,boot,hip,dy):
    name,i,x,y,w,h,ox,oy,flip=panels[n-28]
    piece=np.rot90(src[i,y:y+h,x:x+w],-1 if i==15 else 1)
    if i==8:  # Exclude a single bodice pixel beyond the forearm.
        piece=piece.copy()
        piece[4,11]=0
    if flip:piece=piece[:,::-1]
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
