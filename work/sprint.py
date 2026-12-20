"""V71. Haut du corps de la course, jambes en suspension."""
from PIL import Image
import numpy as np

# Fenêtres des gants dans les poses 26 à 37. Les bottes utilisent le même gris.
GLOVES = [(63,39,76,49),(61,42,74,51),(64,54,74,64),(70,60,79,69),
          (79,59,94,67),(81,56,96,65),(85,51,96,62),(83,53,96,64),
          (75,59,89,68),(67,54,77,66),(61,47,71,59),(61,43,74,50)]

def runner(atlas,n):
    x,y=(26+n)%7*160,(26+n)//7*112
    return np.array(atlas.crop((x,y,x+160,y+112)))

def sprint(src,n):
    # Isoler le gant avant de décaler le buste. Combler son empreinte sur
    # la cape avec les couleurs voisines, conserver le fond transparent.
    x,y,r,b=GLOVES[n]
    mask=np.zeros(src.shape[:2],bool)
    mask[y:b,x:r]=src[y:b,x:r,0]==70
    # Les doigts clairs restent solidaires du gant lorsque le bras passe devant.
    if n in (4,5,6,7,8,9):
        for j in range(y,b):
            xs=np.flatnonzero(mask[j])
            if xs.size:
                k=xs[-1]+1
                while k<r and src[j,k,0] in (250,251):
                    mask[j,k]=True
                    k+=1
    body=src.copy()
    for j,i in zip(*np.where(mask)):
        right=i+1
        while mask[j,right]:
            right+=1
        body[j,i]=src[j,right]
    # Inclinaison de deux pixels au front, un à l'épaule, zéro au bassin.
    body[:49]=np.roll(body[:49],2,axis=1)
    body[49:57]=np.roll(body[49:57],1,axis=1)
    for j,i in zip(*np.where(mask)):
        body[j,i-1]=src[j,i]
    return body

def suspended(frames):
    # Pose 36 : pied arrière étiré, genou avant remonté. Reconstituer le
    # haut du bassin que cachent le coude et le pan de cape dans cette pose.
    legs=frames[10].copy()
    waist=legs[61,68].copy()
    legs[:58]=0
    legs[58:62]=0
    legs[58:62,64:71]=waist
    legs[60:62,63:73]=waist
    legs[62,:55]=0
    # La cuisse arrière était en partie masquée par le tissu de la pose 36.
    skin=legs[64,58].copy()
    for y,left,right in [(61,61,64),(62,59,64),(63,58,65),(64,57,65),
                         (65,57,64),(66,57,63),(67,58,62)]:
        legs[y,left:right]=skin
    legs[60:64,62:66]=waist
    for n,upper in enumerate(frames):
        # Contours des avant-bras qui passent sous la ceinture. Conserver
        # aussi le bas de la cape, qui recouvre parfois la cuisse arrière.
        red=upper[:,:,0]
        mask=np.isin(red,[110,179])
        mask[:58]=True
        if n==2:
            mask[58:64,64:73]|=red[58:64,64:73]==70
        elif n==3:
            mask[58:69,70:80]|=red[58:69,70:80]==70
            mask[58:62,71:76]=True
        elif 4<=n<=8:
            left=[78,80,82,81,74][n-4]
            mask[58:68,left:]|=upper[58:68,left:,3]>0
        elif n==9:
            mask[58:66,67:77]|=red[58:66,67:77]==70
        cell=legs.copy()
        live=mask & (upper[:,:,3]>0)
        cell[live]=upper[live]
        yield cell

def build(hold=True):
    atlas=Image.open('atlas.png').convert('RGBA')
    sheet=Image.new('RGBA',(1280,336))
    frames=[sprint(runner(atlas,n),n) for n in range(12)]
    for n,pixels in enumerate(suspended(frames) if hold else frames):
        cell=Image.fromarray(pixels)
        for i in [n,n+12]:
            sheet.paste(cell,(i%8*160,i//8*112))
    return sheet
