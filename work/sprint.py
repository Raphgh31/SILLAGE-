"""V70. Les deux dashs reprennent le cycle de course de l'atlas."""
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

def build():
    atlas=Image.open('atlas.png').convert('RGBA')
    sheet=Image.new('RGBA',(1280,336))
    for n in range(12):
        cell=Image.fromarray(sprint(runner(atlas,n),n))
        for i in [n,n+12]:
            sheet.paste(cell,(i%8*160,i//8*112))
    return sheet
