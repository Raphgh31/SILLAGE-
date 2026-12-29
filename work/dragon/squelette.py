"""Squelette du dragon. Coordonnées du dessin de Raph (x vers la droite, y vers le bas) ; ailes calculées en trois dimensions.

Un battement, t de 0 à 1 :
  0     ailes en haut, la pose dessinée par Raph
  0-.45 descente : l'aile s'ouvre et pousse, le corps monte avec un peu de retard
  .45-1 remontée : poignet et doigts se plient, l'aile revient refermée, le corps retombe
Ce qui est loin de l'épaule suit toujours en retard : main, doigts, queue, pattes."""
import math, numpy as np
from scipy.interpolate import CubicSpline
S=.15; PX=1/S
def cle(*k):
    """Courbe périodique passant par des clés (t, valeur)."""
    t=[a for a,_ in k]+[1+k[0][0]]; v=[b for _,b in k]+[k[0][1]]; c=CubicSpline(t,v,bc_type='periodic')
    return lambda x: float(c((x-t[0])%1+t[0]))
BAT =cle((0,80),(.10,63),(.24,18),(.36,-16),(.46,-28),(.56,-18),(.72,20),(.88,61))        # angle de l'épaule
PLI =cle((0,1.0),(.10,.66),(.24,.16),(.38,.10),(.48,.42),(.60,.80),(.74,.98),(.88,1.05))   # 0 ouverte, 1 comme dessinée
AVANT=cle((0,0),(.25,2),(.46,6),(.62,3),(.80,-2))                                          # l'aile basse passe vers l'avant
VRILLE=cle((0,0),(.12,10),(.25,24),(.40,12),(.50,-8),(.68,-40),(.84,-22))                        # le bord arrière traîne : en haut à la descente, en bas à la remontée
CORPS_Y=cle((0,11),(.20,26),(.46,-5),(.68,-27),(.86,-9))                                     # + = plus bas
RETARD=(0,.015,.055,.165)                                                       # du bras au bout des doigts
CAM=(-.32,.20)                                                                              # ce que devient un pas vers nous
EP=np.array([750.,606.]); COUDE=(712,466); POIGNET=(886,209)
DOIGTS=[[(800,184),(700,151),(642,146),(594,166),(507,234),(407,324),(296,430),(268,590)],
        [(790,208),(690,210),(600,262),(505,355),(436,448),(401,520)],
        [(840,226),(800,262),(720,318),(650,366),(582,412),(530,498),(499,584)]]
OUVERT=[(110,126),(133,158),(164,190)]     # direction du premier et du dernier os de chaque doigt, aile ouverte
FESTON=[[(286,535),(322,475),(362,455),(388,464),(396,500)],[(424,492),(452,432),(488,407),(507,430),(506,490)]]
LAMBEAU=[(520,540),(556,494),(606,470,1),(582,530,1),(624,508,1),(600,552)]
FLANC=np.array([640.,592.])
ANCRE=[(0,-3),(1,-3)]
def ang(a,b): return math.degrees(math.atan2(-(b[1]-a[1]),b[0]-a[0]))%360
def lg(a,b): return math.hypot(b[0]-a[0],b[1]-a[1])
def assise(p,a,b,u=None):
    """p écrit le long du bord a-b, puis en hauteur vers l'intérieur de la toile : il garde sa taille quand l'aile s'étire."""
    a,b,p=[np.array(v[:2],float) for v in (a,b,p)]; e=b-a; L=np.hypot(*e); return min(.96,max(.03,(p-a)@e/L/L)), abs(e[0]*(p-a)[1]-e[1]*(p-a)[0])/L
def pose(uh,a,b,anc,k=1):
    e=b-a; L=np.linalg.norm(e)+1e-6; e=e/L; h=(anc-a)-((anc-a)@e)*e; h=h/(np.linalg.norm(h)+1e-6); return a+uh[0]*L*e+uh[1]*k*h
LONG=(1.10,1.13,1.17); REPLI=.80      # ailes de Raph allongées (bras, avant-bras, doigts) et moins refermées au repos
OUVRE=cle((0,1),(.18,1),(.42,0),(.60,0),(.76,0),(.90,.62))                          # en haut l'aile reste ouverte ; à la remontée elle se referme toujours
def aile(t,cote=1,repos=False):
    """Points écran d'une aile. cote=1 : la proche ; -1 : l'autre."""
    f=(lambda d:REPLI) if repos else (lambda d:PLI(t-d)*(1-(1-REPLI)*OUVRE(t-d))); av=0 if repos else AVANT(t)
    def os(p,L,th,d):
        ph=math.radians(90 if repos else BAT(t-d)); th=math.radians(th-av)
        al=0 if repos else math.radians(VRILLE(t-d)); n=np.array([0,math.cos(ph),-math.sin(ph)])
        return p+L*(math.cos(th)*(math.cos(al)*np.array([1.,0,0])-math.sin(al)*n)+math.sin(th)*np.array([0,math.sin(ph),math.cos(ph)]))
    o=np.zeros(3); a0=ang(EP,COUDE); a1=ang(COUDE,POIGNET)
    co=os(o,LONG[0]*lg(EP,COUDE),a0+(1-f(0))*4,RETARD[0]); po=os(co,LONG[1]*lg(COUDE,POIGNET),a1+(1-f(0))*20,RETARD[1])
    D=[]
    for i,(q,(u0,u1)) in enumerate(zip(DOIGTS,OUVERT)):
        q=[POIGNET]+q; n=len(q)-1; p=po; l=[po]
        for k in range(n):
            r=k/(n-1); re=ang(q[k],q[k+1]); d=RETARD[2]+(RETARD[3]-RETARD[2])*(.75*r+.25*i/2)
            p=os(p,LONG[2]*lg(q[k],q[k+1])*(.45+.55*min(1,f(d)) if i==1 and k==n-1 else 1),re+(1-f(d))*(u0+(u1-u0)*r-re),d); l.append(p)
        D.append(l)
    ech=1 if cote==1 else .90; dz=0 if cote==1 else -70
    def vue(p,z=0): return np.array([EP[0]+ech*p[0]+(CAM[0] if cote==1 else CAM[0]*.62)*(cote*ech*p[2]+dz), EP[1]-ech*p[1]+CAM[1]*(cote*ech*p[2]+dz)])
    R=[q[-1] for q in DOIGTS]; B=[l[-1] for l in D]; fl=np.array([FLANC[0]-EP[0],EP[1]-FLANC[1],0.])
    # la toile se gonfle contre l'air : vers le haut quand l'aile descend
    gonfle=0 if repos else -(BAT(t-.05+.02)-BAT(t-.05-.02))/.04*.045
    bords=[]
    for i in (0,1):
        s=[]
        for k,p in enumerate(FESTON[i]):
            q=pose(assise(p,R[i],R[i+1]),B[i],B[i+1],D[i][-3],.60+.55*min(1,f(.1))); q=q+np.array([0,gonfle*math.sin(math.pi*(k+1)/6),0]); s.append(tuple(vue(q)))
        bords.append(s)
    s=[]
    for p in LAMBEAU:
        s.append((*vue(pose(assise(p,R[2],FLANC),B[2],fl,co)),*p[2:]))
    bords.append(s)
    # quelle face voit-on ? le dessus, plus clair, quand l'aile est basse
    a,b=B[0]-po,B[2]-po; n=np.cross(a,b); oeil=np.array([-CAM[0]*0+.3*cote,.25,1.*cote]); 
    dessus=(n@oeil)*(n[1])>0
    return dict(ep=vue(o),coude=vue(co),poignet=vue(po),doigts=[[tuple(vue(p)) for p in l] for l in D],bords=bords,flanc=tuple(vue(fl)),dessus=dessus)
QUEUE=[(440,632,62),(362,686,45),(303,760,33),(281,830,26),(288,900,25),(318,955,22),(365,993,18),(420,1008,15),(470,1007,14),(515,986,13),(551,944,10),(575,876,2)]
def corps(t,repos=False):
    """Décalages verticaux, au pixel entier : bassin, poitrine, tête. La tête reste presque immobile, comme chez l'oiseau."""
    if repos: return 0,0,0
    e=lambda v: round(v*S)*PX
    return e(CORPS_Y(t-.05)),e(CORPS_Y(t)),e(.40*CORPS_Y(t-.10))
def queue(t,repos=False):
    q=QUEUE; o=[np.array(q[0][:2],float)]; hb=corps(t,repos)[0]; n=len(q)-1; tot=0
    for k in range(n):
        a=math.radians(ang(q[k],q[k+1])); u=(k+1)/n
        d=0 if repos else math.radians((2+15*u**1.15)*math.sin(2*math.pi*(t-.30-.42*u)))
        o.append(o[-1]+lg(q[k],q[k+1])*np.array([math.cos(a+d),-math.sin(a+d)]))
    return [(p[0],p[1]+hb,q[i][2]) for i,p in enumerate(o)]
def patte(t,repos,amp,ret):
    """Les pattes pendent : elles balancent après le corps."""
    return 0 if repos else amp*math.sin(2*math.pi*(t-ret))
