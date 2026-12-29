"""Le dragon de Raph, en pixels, dans la pose exacte de son dessin.
Toutes les coordonnées sont relevées sur la dernière image de sa vidéo (1080 x 1416)."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import squelette as sq
S=.15; MX,MY=85,49; X0,Y0=236-MX/.15,118-MY/.15; W,H=252,236; K=6   # marge pour les ailes ouvertes
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def P(p): return ((p[0]-X0)*S,(p[1]-Y0)*S)
def courbe(pts,ferme=True,n=8):
    """Passe par tous les points ; un point suivi de 1 est un angle vif."""
    q=[(p[0],p[1]) for p in pts]; vif=[len(p)>2 for p in pts]; N=len(q); o=[]
    for i in range(N if ferme else N-1):
        a,b=np.array(q[i],float),np.array(q[(i+1)%N],float)
        z=np.array(q[i-1] if ferme or i else q[i],float); c=np.array(q[(i+2)%N] if ferme or i+2<N else q[(i+1)%N],float)
        ta=(b-a)*.5 if vif[i] else (b-z)*.5; tb=(b-a)*.5 if vif[(i+1)%N] else (c-a)*.5
        for k in range(n):
            t=k/n; o.append(tuple((2*t**3-3*t*t+1)*a+(t**3-2*t*t+t)*ta+(3*t*t-2*t**3)*b+(t**3-t*t)*tb))
    if not ferme:o.append(q[-1])
    return o
def grand(pts):
    im=Image.new('L',(W*K,H*K)); ImageDraw.Draw(im).polygon([(P(p)[0]*K,P(p)[1]*K) for p in courbe(pts)],fill=1)
    return np.asarray(im).astype(bool)
def tube(pts):
    im=Image.new('L',(W*K,H*K)); d=ImageDraw.Draw(im); q=np.array(pts,float)
    for a,b in zip(q,q[1:]):
        for t in np.linspace(0,1,24):
            x,y,r=a+(b-a)*t; x,y=P((x,y)); r*=S; d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=1)
    return np.asarray(im).astype(bool)
def petit(m,s=.47): return m.reshape(H,K,W,K).mean((1,3))>=s
def net(m):
    """Retire les pixels qui dépassent seuls du bord d'une patte."""
    return m&(nd.convolve(m.astype(int),[[0,1,0],[1,0,1],[0,1,0]],mode='constant')>1)
def trait(pts,dans=None,ferme=False,droit=False):
    """Trait d'un pixel, sans marche doublée."""
    c=[P(p) for p in (pts if droit else courbe(pts,ferme))]; L=[]
    for a,b in zip(c,c[1:]):
        n=max(1,int(max(abs(b[0]-a[0]),abs(b[1]-a[1]))*4))
        for i in range(n+1):
            x,y=int(a[0]+(b[0]-a[0])*i/n),int(a[1]+(b[1]-a[1])*i/n)
            if not L or L[-1]!=(x,y): L.append((x,y))
    i=1
    while i<len(L)-1:
        (a,b),(c1,d),(e,f)=L[i-1:i+2]
        if abs(a-e)==1 and abs(b-f)==1 and (c1==a or d==b) and (c1==e or d==f): L.pop(i)
        else: i+=1
    m=np.zeros((H,W),bool)
    for x,y in L:
        if 0<=x<W and 0<=y<H: m[y,x]=True
    return m if dans is None else m&dans

# ---------------------------------------------------------------- relevé du dessin
V=1
CORPS=[(345,632),(372,602),(420,572),(500,548),(580,538),(660,548),(730,570),(772,590),(800,640),(790,690),(740,735),(690,740),(640,706),(600,687),(540,678),(487,686),(440,720),(385,725),(352,690)]
# les pattes de Raph : cuisse ronde, pied court et arrondi (forme de la photo, proportions de la vidéo)
def _p(q,ax,ay,bx,by,k=.355): return [(bx+(p[0]-ax)*k,by+(p[1]-ay)*k,*p[2:]) for p in q]
AR=lambda q:_p(q,70,265,370,660); AV=lambda q:_p(q,810,430,656,694)
CUISSE=AR([(70,250),(76,400),(145,535),(228,608),(300,636),(352,612),(384,520),(388,300),(345,140),(200,60)])
PIED=AR([(330,495),(392,520),(445,572),(494,628),(522,676),(518,716),(484,736),(436,728),(385,702),(335,664),(296,620),(296,555)])   # fin, dans la continuité de la cuisse
CUISSE2=AR([(370,240),(540,235),(527,380),(490,480),(452,530),(385,532)])
EPAULE=AV([(1100,120),(960,215),(868,322),(806,432),(836,530),(868,612),(900,700),(940,770),(1000,790),(1052,745),(1062,660),(1040,560),(1022,476),(1062,410),(1100,320),(1130,220)])
# la patte avant du fond, d'un seul morceau : son haut est caché dans le poitrail et le cou, aucun vide ne peut s'ouvrir au-dessus d'elle
PATTE2=[(690,640),(684,740),(668,772),(644,797),(617,820),(613,839),(629,852),(652,849),(681,834),(712,806),(740,770),(768,744),(800,722),(822,690),(810,640)]
AILE2=[(832,284,V),(872,300),(905,322),(912,350,V),(885,372),(850,430),(806,492,V),(818,530),(819,580),(800,612),(762,600),(728,470,V),(756,400),(790,325)]   # l'aile lointaine du dessin, pour la pose fixe
# le haut de cette même patte, dans l'ombre du cou : peint sur le corps, donc toujours collé à lui
OMBRE_COU=[(712,712),(738,694),(772,688),(806,692),(830,704),(806,724),(768,746),(740,772),(712,806),(700,760)]
HANCHE,GARROT=(430,650),(730,640)
# la tête et le cou, relevés sur la photo du dessin à l'encre (référence choisie par Raph)
E_,NX,NY=.0372,112.5,99.5
def T(q): return [((NX+(p[0]-1085)*E_)/S+236,(NY+(p[1]-1095)*E_)/S+118,*p[2:]) for p in q]
TETE=[(-150,60),(100,95),(230,140),(370,196),(500,262),(620,350),(750,466),(850,556),(955,636),(1012,735),(1052,850),(1068,965),(1072,1055),(1050,1098),(950,1108),(850,1096),(735,1062),(660,1000),(595,915),(490,860),(370,785),(250,768),(140,800),(0,826),(-130,870),(-400,780),(-420,300)]
CORNE1=[(235,300,V),(400,425),(500,500),(610,575,V),(570,712,V),(480,630),(365,500)]
CORNE2=[(826,130,V),(900,290),(955,430),(990,560),(996,690,V),(890,600),(845,400)]
OREILLE1=[(590,385,V),(672,460),(724,545),(726,640,V),(660,665),(612,640,V),(585,520)]
OREILLE2=[(825,380,V),(875,440),(905,520),(895,590,V),(790,530,V),(788,450)]
JOUE=[(362,765,V),(450,752),(540,798),(650,806),(735,842,V),(650,886),(565,910),(480,875),(415,825)]
BARBE=[(345,632,V),(430,682),(560,700),(630,748,V),(560,800),(450,755)]
# les yeux, posés au pixel sur la tête : (colonne, ligne, couleur)
def _oeil(x0,y0,lignes,tons): return [(x0+i,y0+j,tons[s]) for j,l in enumerate(lignes) for i,s in enumerate(l) if s!='.']
_N='#1d2932'
YEUX={
'fente':_oeil(102,92,['n.......','.nnn....','..oonn..','....oon.','.......n'],dict(n=_N,o='#e8a94c')),
'encre':_oeil(101,92,['n........','nnn......','.nnnnn...','...nnnnn.','.......nn'],dict(n='#141d24')),
'amande':_oeil(101,91,['.nnn.....','n.oPnn...','..oPoonn.','...Poooan','....aaa..'],dict(n=_N,a='#a8742f',o='#efb556',P='#151b20')),
'givre':_oeil(102,92,['n.......','.nnnn...','..bbbnn.','...bwbbn','.....bb.'],dict(n=_N,b='#93bcc6',w='#eef6f4')),
'losange':_oeil(103,91,['..b..','.bob.','bowob','.bob.','..b..'],dict(b='#8a5f33',o='#e8a94c',w='#fff0b8')),
'cape':_oeil(101,91,['.nnn.....','n.cPnn...','..cPccnn.','...Pccctn','....ttt..'],dict(n=_N,t='#14616f',c='#35b0b4',P='#10181d')),
}
PAL={ # contour, 4 tons du corps ; toile : contour, 3 tons ; os ; loin : contour, 2 tons ; corne ; œil
'ardoise':dict(croc='#c9d3cf',t='#1b2733',c=['#2c3f4b','#3f5763','#587581','#809da0'],m=['#3a4354','#4c5769','#626d7c','#75828e'],os='#7e9498',l=['#303f4b','#3a4b57'],ombre=['#1e2b34','#273641'],k=['#0f151a','#3d4852'],o='#e8a94c',o2='#1b2733',g='#c9d5d2'),
'papier':dict(croc='#ffffff',t='#46565f',c=['#7f939a','#a9b9ba','#cdd8d4','#eef2ea'],m=['#83959d','#a3b3b8','#bfcbcb','#dbe3e1'],os='#eef2ea',l=['#46565f','#5a6b75'],k=['#1a242d','#46525c'],o='#1a242d',o2='#46565f',g='#2a363f'),
'lichen':dict(croc='#e6e4cf',t='#1c2b29',c=['#2c433e','#3f5f55','#5d8070','#8fa98f'],m=['#5a4438','#7a5b45','#9a7754','#b5916a'],os='#a9b596',l=['#1e2d2c','#2a3d39'],k=['#15191b','#4b4a44'],o='#f0b050',o2='#1c2b29',g='#d8d6bf')}

def bord(m): return m&~nd.binary_erosion(m,nd.generate_binary_structure(2,1))
def bombe(g,r=99):
    """Hauteur, en pixels, d'une forme gonflée en rond."""
    x=nd.distance_transform_edt(g)/K; r=min(r,x.max()); return np.sqrt(np.maximum(0,r*r-(r-np.minimum(x,r))**2))
def eclaire(h,seuils,lum=(-.35,-.80,.48)):
    """La même lumière que `volume`, sur un relief composé : tronc et pattes y sont une seule matière."""
    h=nd.gaussian_filter(h,K*.8); gy,gx=np.gradient(h); gy=gy*K; gx=gx*K
    L=(-gx*lum[0]-gy*lum[1]+lum[2])/np.sqrt(gx*gx+gy*gy+1)
    return nd.median_filter(np.digitize(nd.gaussian_filter(L.reshape(H,K,W,K).mean((1,3)),.6),seuils),3)
def volume(g,p,seuils=(.30,.60,.86),lum=(-.35,-.80,.48),r=9):
    """Un seul éclairage pour tout le corps : la forme est gonflée, puis la lumière lue en quatre tons francs."""
    d=nd.distance_transform_edt(g)/K; h=np.sqrt(np.maximum(0,r*r-(r-np.minimum(d,r))**2)); h=nd.gaussian_filter(h,K*1.1)
    gy,gx=np.gradient(h); gy=gy*K; gx=gx*K
    n=np.sqrt(gx*gx*1+gy*gy*1+1); L=(-gx*lum[0]-gy*lum[1]+lum[2])/n
    L=nd.gaussian_filter(L.reshape(H,K,W,K).mean((1,3)),1.1); t=np.digitize(L,seuils)
    return nd.median_filter(t,3)
class Dessin:
    def __init__(s,pal): s.a=np.zeros((H,W,4),np.uint8); s.p=pal
    def met(s,m,c): s.a[m]=(*rgb(c),255)
    def masse(s,pts,r=9,cerne=True,seuils=(.30,.60,.86),dec=0,sauf=None):
        g=grand(pts); m=petit(g); t=np.clip(volume(g,s.p,seuils,r=r)-dec,0,3)
        if sauf is not None: m&=~sauf
        for i in range(4): s.met(m&(t==i),s.p['c'][i])
        if cerne: s.met(bord(petit(g))&m,s.p['t'])
        return m

def entre(a,b,u,n=40):
    """Courbe intermédiaire entre deux doigts : la toile est tendue de l'un à l'autre."""
    def par(c):
        q=np.array(courbe(c,False)); l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.linspace(0,l[-1],n)
        return np.c_[np.interp(t,l,q[:,0]),np.interp(t,l,q[:,1])]
    return par(a)*(1-u)+par(b)*u
def cerner(D,m,ou=None,haut=None):
    """Contour de la matière elle-même : adouci du côté du jour, plein dessous."""
    b=bord(m); jour=b&~np.roll(m,1,0)
    if ou is not None: b&=ou; jour&=ou
    D.met(b,D.p['t']); D.met(jour,haut or D.p['c'][0])
def corne(D,forme):
    """Corne toute noire (demande de Raph) : sa silhouette suffit."""
    D.met(petit(grand(T(forme)),.45),D.p['k'][0])
def oreille(D,forme,ton,cote):
    m=petit(grand(T(forme)),.45); D.met(m,ton); D.met(bord(m),cote); D.met(m&~np.roll(m,-1,1),D.p['t']); D.met(m&~np.roll(m,1,0),D.p['t'])
def pres(a,b,r):
    """Pixels à moins de r du segment a-b (coordonnées du dessin)."""
    yy,xx=np.mgrid[0:H,0:W]; a,b=np.array(P(a)),np.array(P(b)); e=b-a; u=np.clip(((xx+.5-a[0])*e[0]+(yy+.5-a[1])*e[1])/(e@e+1e-6),0,1)
    return np.hypot(xx+.5-a[0]-u*e[0],yy+.5-a[1]-u*e[1])<r*S
def peindre_aile(D,A,loin,dy):
    p=D.p; b=lambda q:(q[0],q[1]+dy,*q[2:])
    F=[[b(q) for q in l] for l in A['doigts']]; B=[[b(q) for q in l] for l in A['bords']]; ep,co,po,fl=[b(A[k]) for k in ('ep','coude','poignet','flanc')]
    v=lambda q:(q[0],q[1],1)
    pans=[]
    for i in range(3):
        l=courbe(F[i],False)
        if i<2: l=l+courbe([F[i][-1]]+B[i]+[F[i+1][-1]],False)+courbe(F[i+1],False)[::-1]
        else: l=l+courbe([v(F[2][-1])]+B[2]+[v(fl)],False)+[ep,co,po]
        im=Image.new('L',(W*K,H*K)); ImageDraw.Draw(im).polygon([(P(q)[0]*K,P(q)[1]*K) for q in l],fill=1); pans.append(petit(np.asarray(im).astype(bool)))
    k=pans[0]|pans[1]|pans[2]; os=[trait(l) for l in F]; k|=os[0]|os[1]|os[2]
    k=nd.binary_fill_holes(k) if False else k
    bras=petit(tube([(*ep,24),(*co,16),(*po,6)]),.42)
    if loin:
        k|=bras; D.met(k,p['l'][1])
        for o in os[1:]: D.met(o,p['l'][0])
        D.met(bord(k),p['l'][0]); return
    m=p['m'][1:] if A['dessus'] else p['m'][:3]
    D.met(k,m[1]); L=F+[[po,co,ep]]
    for i in range(3):
        for u0,u1,tn in ((0,.30,0),(.72,1,2)): D.met(plein(np.r_[entre(L[i],L[i+1],u0),entre(L[i],L[i+1],u1)[::-1]])&pans[i],m[tn])
        D.met(trait([tuple(q) for q in entre(L[i],L[i+1],.52)[14:34]],pans[i],droit=True),m[0])
    D.met(bord(k)&~pres(fl,ep,11),p['t'])
    for i in (2,1,0):
        o=os[i]
        if i: D.met(np.roll(o,1,0)&k&~o,p['t']); D.met(o,p['os'])
        else: D.met(o,p['t']); D.met(np.roll(o,-1 if A['dessus'] else 1,0)&k&~o,p['os'])   # l'os de devant, cerné du côté du ciel
    fond=pres(ep,ep,34); D.met(bras,p['c'][2]); D.met(bord(bras)&~fond,p['t'])
    h=bras&~np.roll(bras,1,1); D.met(np.roll(h,1,1)&bras&~bord(bras)&~fond,p['c'][3])
def tourne(q,o,a,dy):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return [(o[0]+(x-o[0])*c-(y-o[1])*s,o[1]+(x-o[0])*s+(y-o[1])*c+dy,*r) for x,y,*r in q]
def pose_sur(D,E,dy):
    """Pose un calque dessiné au repos, déplacé d'un nombre entier de pixels : ses détails ne scintillent jamais."""
    a=np.roll(E.a,dy,0); m=a[...,3]>0; D.a[m]=a[m]
def tete(p):
    """Deux calques fixes : derrière le crâne, devant le crâne."""
    c=p['c']; yy,xx=np.mgrid[0:H,0:W]; R=Dessin(p); corne(R,CORNE2); oreille(R,OREILLE2,c[0],p['t'])
    D=Dessin(p)
    D.met(petit(grand(T([(700,520),(860,610),(960,720),(1020,850),(1050,985),(1000,950),(900,830),(760,760),(660,720)]))),c[2])
    D.met(trait(T([(860,600),(950,690),(1005,800)])),c[3])
    D.met(petit(grand(T([(640,850),(740,850),(800,960),(900,1030),(1000,1070),(860,1085),(740,1050),(660,980)]))),c[0])
    k=petit(grand(T(BARBE)),.45); D.met(k,c[2]); D.met(trait(T(BARBE[:4])),p['t'])
    D.met(petit(grand(T(JOUE)),.45),p['k'][0])
    corne(D,CORNE1); oreille(D,OREILLE1,c[0],c[1])
    return R,D
def adoucir(a,p):
    """La règle des décors, pour le dragon aussi : pas de trait noir. Un contour est la matière qu'il borde,
    à peine plus sombre dessous, un peu plus claire dessus, là où tombe le jour."""
    v=a[...,3]>0; c=a[...,:3].astype(float); tr=v&((c==rgb(p['t'])).all(-1)|(c==rgb(p['l'][0])).all(-1)); noirs=(c==rgb(p['k'][0])).all(-1)
    ciel=~v; haut=v&np.roll(ciel,1,0); bas=v&~haut&(np.roll(ciel,-1,0)|np.roll(ciel,1,1)|np.roll(ciel,-1,1)); m=v&~tr&~noirs
    f=lambda x: nd.uniform_filter(x.astype(float),(5,5)); n=f(m); moy=np.dstack([f(np.where(m,c[...,k],0)) for k in range(3)])/np.maximum(n,1e-3)[...,None]
    k=np.where(haut,1.05,np.where(bas,.80,.74))[...,None]; ok=n>.01
    c=np.where((tr&ok)[...,None],moy*k,c)
    # l'arête du dos et des ailes, prise dans le jour
    noir=v&(c==rgb(p['k'][0])).all(-1); e=haut&~tr&m&~noir; c=np.where(e[...,None],np.maximum(c,np.minimum(255,moy*1.04)),c)
    o=a.copy(); o[...,:3]=np.clip(np.round(c/3)*3,0,255); return o
def dos(g,x0=325,x1=880,s=46):
    """Adoucit la ligne du dos : bosses et creux se fondent, la grande courbe reste."""
    a,b=[int((x-X0)*S*K) for x in (x0,x1)]; q=int(s*S*K); h=g.argmax(0).astype(float); h[~g.any(0)]=np.nan
    l=h[a:b]; x=np.arange(len(l)); l=np.interp(x,x[~np.isnan(l)],l[~np.isnan(l)])
    y=np.pad(l,3*q,mode='reflect',reflect_type='odd'); y=nd.gaussian_filter1d(y,q)[3*q:-3*q]
    w=np.clip(np.minimum(x,len(l)-1-x)/(1.5*q),0,1); w=w*w*(3-2*w); y=l*(1-w)+y*w
    o=g.copy(); yy=np.arange(g.shape[0])[:,None]
    o[:,a:b]=(g[:,a:b]|(yy<l+K))&(yy>=y); return o
def dessiner(nom,t=0,repos=True,oeil='givre'):
    p=PAL[nom]; D=Dessin(p); c=p['c']; SE=(.22,.52,.84); SEP=(.16,.50,.90); SEPI=(.10,.62,.90); SEA=(.25,.44,.90); GAL=1.35   # les pattes, minces, sont un peu plus galbées que le tronc
    hb,hp,ht=sq.corps(t,repos); ent=lambda v:int(round(v*S))
    def dy(x):
        """Le dos ondule d'une seule courbe, du bassin à la nuque : jamais d'angle à l'épaule."""
        f=lambda a,b: (lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
        return hb+(hp-hb)*f(400,700)+(ht-hp)*f(690,860)
    suit=lambda q:[(a[0],a[1]+dy(a[0]),*a[2:]) for a in q]
    def tons(m,g,r):
        z=volume(g,p,SE,r=r)
        for i in range(4): D.met(m&(z==i),c[i])
    def sombre(q):
        o=p.get('ombre',p['l']); m=net(petit(grand(q))); D.met(m,o[1]); D.met(bord(m),o[0])
    R,V=tete(p)
    ar,av=sq.patte(t,repos,7,.22),sq.patte(t,repos,6,.16); ar2,av2=sq.patte(t,repos,7,.28),sq.patte(t,repos,7,.22)
    # 1. au loin : aile, pattes, corne
    peindre_aile(D,sq.aile(.09 if repos else t,-1),True,hp)
    sombre(tourne(CUISSE2,HANCHE,ar2,hb)); sombre(tourne(PATTE2,GARROT,av2,hp)); pose_sur(D,R,ent(ht))
    # 2. queue, tronc, cou et tête : un seul volume
    g=tube(sq.queue(t,repos))|grand(suit(CORPS))|grand(suit(T(TETE))); g=dos(g); m=petit(g); tons(m,g,10); cerner(D,m)
    v=petit(grand(suit([(486,668),(560,660),(650,690),(662,725),(600,700),(540,690),(486,700)])))&m&~bord(m); D.met(v,c[0])
    # 3. les pattes proches, dont le haut se fond dans le corps
    q=petit(grand(tourne(OMBRE_COU,GARROT,av2*.5,hp))); o=p.get('ombre',p['l']); D.met(q,o[1]); D.met(q&bord(D.a[...,3]>0),o[0])
    yy=np.mgrid[0:H,0:W][0]; Y=(np.arange(H*K)[:,None]+.5)/K; tronc=bombe(g,10)
    for morceaux,o,a,h,(y0,y1) in (((CUISSE,PIED),HANCHE,ar,hb,(610,690)),((EPAULE,),GARROT,av,hp,(624,684))):
        # la patte naît du tronc : son relief monte peu à peu, puis passe devant lui
        u=np.clip((Y-(y0+h-Y0)*S)/((y1-y0)*S),0,1); u=u*u*(3-2*u); R_=tronc
        for q in morceaux:
            f=grand(tourne(q,o,a,h)); k=net(petit(f)); r=bombe(f); R_=np.where(f,np.maximum(R_*(1-u),r*GAL*u+R_*(1-u)),R_)
            z=np.clip(eclaire(R_,SEA if q is EPAULE else SEPI if q is PIED else SEP),0,2 if q is PIED else 3); ici=k&(yy>=(y0+h-Y0)*S)
            l,n=nd.label((z>=2)&k,np.ones((3,3))); t_=np.bincount(l.ravel()); z=np.where((l>0)&(t_[l]<14),0,z)   # pas d'éclat isolé
            for n in range(3):   # ni de point sombre ou clair perdu, qui clignoterait d'une image à l'autre
                l,_=nd.label((z==n)&k); t_=np.bincount(l.ravel()); e=(l>0)&(t_[l]<6); z=np.where(e,nd.median_filter(np.where(e,1,z),5),z)
            for n in range(4): D.met(ici&(z==n),c[n])
            b_=bord(k)&(yy>=(y0+.95*(y1-y0)+h-Y0)*S); D.met(b_&~cuisse if q is PIED else b_,p['t'])
            cuisse=nd.binary_erosion(k) if q is CUISSE else np.zeros_like(k)
    # 4. la tête, puis l'aile proche
    pose_sur(D,V,ent(ht)); peindre_aile(D,sq.aile(t,1,repos),False,hp)
    # propreté : pas de miette isolée, pas de petit trou entre l'aile et le ventre
    v=D.a[...,3]>0; l,n=nd.label(v,np.ones((3,3))); z=np.bincount(l.ravel()); D.a[(z[l]<12)&v]=0
    if not repos: v=D.a[...,3]>0; l,n=nd.label(~v); z=np.bincount(l.ravel()); D.met((z[l]<60)&~v,p['l'][1])
    D.a=adoucir(D.a,p); h=ent(ht)
    for x,y,ton in YEUX[oeil]:
        if D.a[y+MY+h,x+MX,3]: D.a[y+MY+h,x+MX,:3]=rgb(ton)
    return D.a
def plein(q):
    im=Image.new('L',(W*K,H*K)); ImageDraw.Draw(im).polygon([(P(p)[0]*K,P(p)[1]*K) for p in q],fill=1)
    return petit(np.asarray(im).astype(bool))
if __name__=='__main__':
    # python work/dragon/dragon.py : refait dragon.png (pose fixe) et vol.png (24 images de 252 x 236, une toutes les 50 ms)
    import os; from multiprocessing import Pool
    N=24; ICI=os.path.dirname(os.path.abspath(__file__))
    with Pool(4) as P_: F=P_.starmap(dessiner,[('ardoise',0,True)]+[('ardoise',i/N,False) for i in range(N)])
    Image.fromarray(F[0]).save(ICI+'/dragon.png'); Image.fromarray(np.concatenate(F[1:],1)).save(ICI+'/vol.png')
