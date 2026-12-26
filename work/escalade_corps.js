// ---- Escalade · le corps de l'héroïne -------------------------------------------------
// Aucune planche : elle est dessinée sur place, au pixel, d'après le relief exact du mur. Le mouvement vient des
// vrais grimpeurs. Un pied monte chercher sa prise (le bassin s'écarte pour laisser passer le genou), la jambe pousse
// et soulève le corps, la main opposée part au sommet de la poussée, puis le corps se tasse. Et de même de l'autre côté.
// Une main ou un pied posé garde sa place exacte, au pixel, tant qu'il tient. Tout compte en pixels du monde (unités ÷ 2).
//
// Une paroi donne : point(s), la surface à la longueur s depuis le pied du mur ; bord(y), la surface à la hauteur y ;
// repere(s), la direction moyenne du mur autour de s ; S, l'écart entre deux prises ; L, sa longueur.
const ESC_IMAGES=10                         // images par prise : assez pour être fluide, assez peu pour rester du pixel
const ESC_BUSTE=9.4,ESC_BRAS=[6.2,6.6],ESC_JAMBE=[7.4,7.4],ESC_BAS=14.6 // ESC_BAS : du pied du mur au bassin de la première prise
// Les têtes, à la taille de celle de la course (la première version, plus grosse, lui rentrait le cou). La nuque est en (3, 6).
const ESC_TETES={
 droit:['..AAAA..','.AAAAAA.','AAAAAAIA','AAAAAIIF','.AAAHFFF','..AHFFF.'],
 leve:['..AAAA..','.AAAAAIA','AAAAAIIF','AAAAAFFF','.AAAHFF.','..AHF...'],
 haut:['..AAAI..','.AAAIIF.','AAAAAFFF','AAAAHFF.','.AAAHF..','..AH....'],
 bas:['..AAA...','.AAAAAA.','AAAAAAA.','AAAAAAIA','.AAAAIIF','..AHFFF.']}
// La posture « Cambrée », choisie par Raph parmi trois : bassin contre la roche, reins creusés, buste ouvert.
// Distances au mur en pixels, à la verticale puis à 120° : bassin et épaules. genou : ce dont le bassin s'écarte quand le genou passe.
const ESC_POSTURE={bassin:[4.9,5.2],genou:1.8,epaule:[8.4,9.2],cambre:1.7,cou:2.7,pied:-14.1,tasse:.7}
const escMel=(a,b,k)=>a+(b-a)*k
const escLisse=(t,a=0,b=1)=>{t=clamp((t-a)/(b-a),0,1);return t*t*(3-2*t)}
const escBosse=(t,a,b)=>t>a&&t<b?Math.sin(Math.PI*(t-a)/(b-a)):0
const escLoin=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
// raide : 0 vers 50°, 1 à la verticale. dévers : 0 à la verticale, 1 à 120°.
const escRaide=a=>clamp((a-50)/40,0,1),escDevers=a=>clamp((a-90)/30,0,1)
// Hauteur du corps après q prises : il ne s'élève que pendant la poussée des jambes.
const escAvance=q=>Math.floor(q)+escLisse(q-Math.floor(q),.26,.80)

// Les gestes particuliers, là où la pente change : m.gestes[k] remplace le début de la prise k, avant que le mouvement reprenne.
// elan : le dévers commence, ses pieds quittent la roche, les jambes se balancent dans le vide puis retrouvent le mur.
// delie : le mur redevient facile, elle laisse tomber un bras, le secoue, puis le lance loin vers la prise suivante.
const ESC_GESTES={elan:.56,delie:.42}       // part de la prise que prend le geste ; la prise dure d'autant plus longtemps
function escPhase(m,q){
 const k=Math.floor(q+1e-9),t=q-k,nom=m.gestes?.[k],part=nom?ESC_GESTES[nom]:0
 return t<part?{q:k,nom,g:t/part}:{q:k+(t-part)/(1-part),nom,g:1}
}
const escAlea=(k,n)=>{const t=Math.sin(k*127.1+n*311.7)*43758.5453;return 2*(t-Math.floor(t))-1}
// Un point à la distance n du mur, au bassin.
const escEcart=(r,n)=>[r.p[0]+r.N[0]*n,r.p[1]+r.N[1]*n]
function escPlier(m,a,b,[l1,l2],vers,mini){
 const d=escLoin(a,b)
 let j
 if(d>=l1+l2-.01){const k=l1/(l1+l2);j=[escMel(a[0],b[0],k),escMel(a[1],b[1],k)]}
 else{
  const x=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-x*x)),ux=(b[0]-a[0])/d,uy=(b[1]-a[1])/d
  const c=[1,-1].map(s=>[a[0]+ux*x-uy*h*s,a[1]+uy*x+ux*h*s]),v=p=>p[0]*vers[0]+p[1]*vers[1]
  j=v(c[0])>v(c[1])?c[0]:c[1]
 }
 // Un coude ou un genou ne traverse jamais la roche.
 if(j[1]>m.haut)j[0]=Math.min(j[0],m.bord(j[1])-mini)
 return j
}
function escArticuler(m,o){
 // Trop loin d'un appui, le corps s'en rapproche : un membre ne s'allonge pas.
 for(let i=0;i<3;i++)for(const c of ['pres','fond'])for(const [tenu,qui,max] of [[o[c].main,o.S,o[c].lache?99:12.5],[o[c].cheville,o.H,o[c].pend?99:14.5]]){
  const d=escLoin(tenu,qui),e=(d-max)/d
  if(e>0){qui[0]+=(tenu[0]-qui[0])*e;qui[1]+=(tenu[1]-qui[1])*e}
 }
 for(const [p,n] of [[o.H,3.9],[o.S,4.6]])if(p[1]>m.haut)p[0]=Math.min(p[0],m.bord(p[1])-n)
 const [hx,hy]=o.H,[sx,sy]=o.S,d=escLoin(o.H,o.S)||1,a=[(sx-hx)/d,(sy-hy)/d]
 o.axe=a;o.dehors=[a[1],-a[0]]
 for(const c of ['pres','fond']){
  const j=o[c],e=j.ouvre
  j.epaule=[sx+a[0]*(e-.6)-o.dehors[0]*.35*e,sy+a[1]*(e-.6)-o.dehors[1]*.35*e]
  j.hanche=[hx-a[0]*.4*e,hy-a[1]*.4*e]
  j.coude=escPlier(m,j.epaule,j.main,ESC_BRAS,j.mort?[-.3,1]:[.4,1],1.4)
  j.genou=escPlier(m,j.hanche,j.cheville,ESC_JAMBE,[1,-1+.8*(j.air??(j.pend?1:0))],2.2)
 }
 const c=o.cou??2.5,b=o.cambre??.6
 o.reins=[escMel(hx,sx,.45)-o.dehors[0]*b,escMel(hy,sy,.45)-o.dehors[1]*b]
 // Le cou prolonge le dos : la tête ne rentre plus dans les épaules.
 o.nuque=[sx+a[0]*c*.7+o.penche,sy+Math.min(a[1]*c,-c*.8)]
 return o
}
// Une main ou un pied pendant la prise q. Rend sa place sur le mur, et de combien il s'en écarte.
function escAppui(m,q,cote,main){
 const [a,b,h,base]=main?[.47,.91,2.9,ESC_BUSTE+3]:[.08,.5,2.6,ESC_POSTURE.pied]
 // Des prises naturelles : jamais tout à fait à égale distance.
 const k=Math.floor(q),t=q-k,s=j=>ESC_BAS+base+m.S*j+escAlea(j,main?1:2)*(main?.8:.6)
 if((k%2===0)!==(main?cote===0:cote===1))return {s:s(k+1),n:0,tenu:true}
 if(t<=a)return {s:s(k),n:0,tenu:true}
 if(t>=b)return {s:s(k+2),n:0,tenu:true}
 const z=escLisse(t,a,b)**.9
 return {s:escMel(s(k),s(k+2),z),n:h*Math.sin(Math.PI*z**.8),tenu:false}
}
const escMain=(m,s,n)=>{const p=m.point(s),{N}=m.repere(s,3);return [p[0]+N[0]*(n+.9),p[1]+N[1]*(n+.9)]}
const escPied=(m,s,n)=>{
 const p=m.point(s),{U,N}=m.repere(s,3)
 return {cheville:[p[0]+N[0]*(n+2.2)+U[0]*.6,p[1]+N[1]*(n+2.2)+U[1]*.6],bout:[p[0]+N[0]*(n+.6),p[1]+N[1]*(n+.6)]}
}
// La pose de grimpe à l'instant q (en prises). souffle : 0 à 1, l'attente.
function escPose(m,q,souffle=0){
 const {q:v,nom,g}=escPhase(m,q),P=ESC_POSTURE
 q=v
 const k=Math.floor(q),t=q-k,elan=nom==='elan'&&g<1?escLisse(g,.02,.2)*(1-escLisse(g,.74,1)):0,delie=nom==='delie'?escLisse(g,.05,.4)*(1-escLisse(t,.25,.6)):0
 const vu=m.repere(ESC_BAS+m.S*escAvance(q)+4,11),d=escDevers(vu.angle)
 const tasse=P.tasse*((escBosse(t,.84,1.24)+escBosse(t+1,.84,1.24))+souffle)
 const u=ESC_BAS+m.S*escAvance(q)-tasse-1.6*elan
 // Le genou passe, puis la poussée ramène le bassin contre la roche : la jambe se tend, le buste s'ouvre.
 const hn=escMel(...P.bassin,d)+P.genou*escBosse(t,.04,.6)-.5*escBosse(t,.45,1)+.3*souffle+2.6*elan
 const sn=escMel(...P.epaule,d)+.5*escBosse(t,0,.42)-.9*escBosse(t,.45,1)+1.2*delie
 const H=escEcart(m.repere(u,9),hn),e=m.repere(u+Math.sqrt(Math.max(1,ESC_BUSTE**2-(sn-hn)**2)),9),S=escEcart(e,sn)
 const l=escLoin(H,S);S[0]=H[0]+(S[0]-H[0])*ESC_BUSTE/l;S[1]=H[1]+(S[1]-H[1])*ESC_BUSTE/l
 const o={H,S,penche:-.3*d,cou:P.cou,cambre:P.cambre*(1-.6*escBosse(t,.04,.6)),regard:delie>.3?'bas':d>.3?t>.12&&t<.97||elan>.2?'haut':'leve':t>.2&&t<.95?'leve':'droit'}
 ;['pres','fond'].forEach((c,i)=>{
  const a=escAppui(m,q,i,true),b=escAppui(m,q,i,false),j=o[c]={ouvre:1.1*(i===k%2?1:-1)*(escLisse(t,.3,.85)*2-1),main:escMain(m,a.s,a.n),...escPied(m,b.s,b.n)}
  if(elan){
   // Les jambes se balancent sous le bassin, l'une un peu après l'autre.
   const f=(.62-.16*i)*Math.sin(clamp((g-.1-.05*i)/.62,0,1)*Math.PI*1.55)+.06,l=13.6-1.4*i
   const x=[H[0]-Math.sin(f)*l,H[1]+Math.cos(f)*l]
   for(let n=0;n<2;n++){j.cheville[n]=escMel(j.cheville[n],x[n],elan)}
   j.bout=[escMel(j.bout[0],x[0]+.8,elan),escMel(j.bout[1],x[1]+1.8,elan)]
   j.pend=elan>.05
  }
  if(delie&&i===k%2){
   // Le bras tombe derrière elle et se secoue, deux fois.
   const w=Math.sin(clamp((g-.35)/.65,0,1)*Math.PI*4)*1.5*(g<1),x=[S[0]-3.6+w,S[1]+11.2]
   j.main=[escMel(j.main[0],x[0],delie)-2.5*Math.sin(Math.PI*delie),escMel(j.main[1],x[1],delie)];j.lache=true
  }
 })
 return escArticuler(m,o)
}
// ---- Le saut : l'élan, la détente, la prise ----
// Elle se tasse bras tendus, pousse des deux jambes, file le long du mur un bras lancé en avant, attrape la prise du bout
// de ce bras, se balance dessous, puis ramène les pieds et l'autre main. Le bras de tête est toujours celui qui est proche de nous.
// Rien n'y va à vitesse constante : la détente part d'un coup et ne fait que ralentir. Les pieds n'ont qu'un seul mouvement,
// ils traînent derrière, reviennent sur leur lancée et se posent, sans jamais s'arrêter en l'air.
// Plus il porte loin, plus il dure : ESC_AMPLE étire tout le vol, sans en changer le rythme.
const ESC_AMPLE=1.14,ESC_ELAN=.15,ESC_PRIS=.31*ESC_AMPLE,ESC_POSE=.55*ESC_AMPLE // l'élan ; puis, depuis la détente : la main touche, tout est posé (secondes)
const ESC_SAUTE=ESC_ELAN+ESC_POSE
const escFuse=(t,d,n)=>1-(1-clamp(t/d,0,1))**n   // très vite, puis de plus en plus lentement
const escVague=(t,p)=>t<=0?0:(t/p)**2*Math.exp(2-2*t/p) // monte jusqu'à p, redescend en douceur
// Tout ce qui ne change pas pendant le saut : d'où elle part, où elle arrive.
const escElan=(m,q,but)=>({but,q,de:ESC_BAS+m.S*escAvance(escPhase(m,q).q),a:ESC_BAS+m.S*but,A:escPose(m,q),B:escPose(m,but)})
function escSaut(m,j,T){
 const t=Math.max(0,T-ESC_ELAN)/ESC_AMPLE,{A,B:Z,de,a:vers}=j,P=ESC_POSTURE
 const tasse=escLisse(T,0,ESC_ELAN),elan=tasse*(1-escLisse(t,0,.14)),arc=escVague(t,.13),pris=T-ESC_ELAN>=ESC_PRIS-1e-9
 const u=escMel(de-4.6*tasse,vers,escFuse(t,.42,3.2))-.7*escVague(t-.27,.1)
 const d=escDevers(m.repere(u+4,11).angle)
 const hn=escMel(...P.bassin,d)+3.3*elan+2.2*arc,sn=escMel(...P.epaule,d)+1.6*elan+1.1*arc
 const H=escEcart(m.repere(u,9),hn),S=escEcart(m.repere(u+Math.sqrt(Math.max(1,ESC_BUSTE**2-(sn-hn)**2)),9),sn)
 // Raccord exact avec la pose de départ, puis avec celle d'arrivée.
 const e0=1-escLisse(T,0,ESC_ELAN*.8),e1=escLisse(t,.26,.55)
 for(const [p,x,y] of [[H,A.H,Z.H],[S,A.S,Z.S]])for(let n=0;n<2;n++)p[n]=escMel(escMel(p[n],x[n],e0),y[n],e1)
 const l=escMel(1,ESC_BUSTE/escLoin(H,S),(1-e0)*(1-e1));S[0]=H[0]+(S[0]-H[0])*l;S[1]=H[1]+(S[1]-H[1])*l
 const o={H,S,penche:escMel(-.3*d,Z.penche,e1),cou:P.cou,cambre:escMel(P.cambre*(1-1.7*elan)+1.5*arc,Z.cambre,e1),regard:e1>.7?Z.regard:T>.06?'haut':A.regard}
 const but=Z.pres.main
 ;['pres','fond'].forEach((n,i)=>{
  const D=A[n],F=Z[n],k={ouvre:escMel(escMel(D.ouvre,i?-1.2:1.4,escLisse(t,0,.16)),F.ouvre,e1)}
  // La main de tête vise la prise, bras tendu ; l'autre pousse vers le bas, traîne, puis rejoint le mur.
  if(i===0){
   const q=Math.min(1,12.7/escLoin(S,but)),x=[S[0]+(but[0]-S[0])*q-.8*arc,S[1]+(but[1]-S[1])*q],w=escLisse(t,0,.1)
   k.main=pris?[...but]:[escMel(D.main[0],x[0],w)-2*Math.sin(Math.PI*w),escMel(D.main[1],x[1],w)];k.lache=!pris
  }else{
   const w=escLisse(t,.03,.18),v=escLisse(t,.27,.52),x=[S[0]-2.8-1.6*arc,S[1]+11.6-1.4*arc]
   k.main=[0,1].map(z=>escMel(escMel(D.main[z],x[z],w),F.main[z],v));k.main[0]-=2.4*Math.sin(Math.PI*v);k.lache=t>0?v<1:D.lache
  }
  // Une jambe longue qui traîne, l'autre dont le genou monte ; elles se posent l'une après l'autre.
  const w=escLisse(t,.02-.02*i,.17-.03*i),v=escLisse(t,.17+.05*i,.44+.08*i),vague=escVague(t,.2)
  const f=(i?-.12:.62)*vague,L=i?escMel(14.2,10.4,vague):14.6,x=[H[0]-Math.sin(f)*L,H[1]+Math.cos(f)*L]
  k.cheville=[0,1].map(z=>escMel(escMel(D.cheville[z],x[z],w),F.cheville[z],v));k.cheville[0]-=1.4*Math.sin(Math.PI*v)
  k.bout=[0,1].map(z=>escMel(escMel(D.bout[z],x[z]+(z?1.9:.5),w),F.bout[z],v));k.bout[0]-=1.4*Math.sin(Math.PI*v)
  k.pend=t>0?v<1:D.pend;k.air=w*(1-v)
  // Une jambe ne s'allonge pas : le pied décolle quand elle est tendue.
  const z=escLoin(k.cheville,H)/14.6
  if(t>0&&z>1)for(const q of [k.cheville,k.bout])for(let n=0;n<2;n++)q[n]=H[n]+(q[n]-H[n])/z
  o[n]=k
 })
 return escArticuler(m,o)
}
// ---- À bout : un bras tient, l'autre pend ----
// La posture de grimpe, à peine relâchée : le corps garde son volume, seul le bras droit, proche de nous, quitte la roche.
// Il tombe, souple et un peu plié, se balance de moins en moins, et une petite secousse détend la main. Rien de plus.
// w : la part de cette pose (0 à 1) sur la pose de grimpe ; t : le temps écoulé depuis qu'elle ne bouge plus.
const ESC_MORT=[.8,1.3]                       // un rien de largeur en plus au bras qui tient, un rien de galbe à la poitrine
function escBrasMort(m,q,t,w){
 const o=escPose(m,q),{N}=m.repere(ESC_BAS+m.S*q,9),souffle=.5-.5*Math.cos(t*2.6)
 const r={penche:o.penche,cou:o.cou,cambre:o.cambre,regard:w>.5&&t<2.3?'bas':w>.5?'leve':o.regard}
 r.H=[o.H[0]+N[0]*.9*w,o.H[1]+(N[1]*.9+1.3)*w]
 r.S=[o.S[0]+N[0]*(2.1+.3*souffle)*w,o.S[1]+(N[1]*2.1+1.4+.3*souffle)*w]
 const l=escMel(1,escLoin(o.H,o.S)/escLoin(r.H,r.S),w);for(let n=0;n<2;n++)r.H[n]=r.S[n]+(r.H[n]-r.S[n])*l // le buste garde sa longueur
 r.fond={...o.fond,ample:ESC_MORT[0]*w}
 const c=Math.max(0,t-.2),d=escDevers(m.repere(ESC_BAS+m.S*q+4,11).angle),f=.17-.1*d+.3*Math.exp(-c*2)*Math.cos(c*6.2)+(t>1.5?.16*Math.sin((t-1.5)*17)*Math.exp(-(t-1.5)*4):0)
 r.pres={...o.pres,ouvre:escMel(o.pres.ouvre,0,w),lache:w>.05||o.pres.lache,mort:w>.5}
 r.pres.main=[escMel(o.pres.main[0],r.S[0]+.5+Math.sin(f)*11,w),escMel(o.pres.main[1],r.S[1]+Math.cos(f)*11,w)]
 r.drape=(.45+.3*d)*w;r.ample=.35*w;r.buste=ESC_MORT[1]*w                   // sans le bras devant lui, le buste paraîtrait plus fin que dans les autres poses
 return escArticuler(m,r)
}
// ---- Dévaler : à bout de forces, ses mains cèdent ----
// Elle file d'un coup le long du mur, bras tendus au-dessus d'elle, un pied qui freine loin dessous, l'autre genou plié,
// puis ralentit jusqu'à se rattraper. Cape et cheveux se soulèvent d'eux-mêmes.
const ESC_DERAPE=1.35,escFile=t=>{const x=clamp(t/ESC_DERAPE,0,1);return 1-(1+4.5*x)*(1-x)**4.5} // part de rien, file aussitôt, ralentit longtemps
const escChute=(m,q,but,A=escPose(m,q))=>({but,de:ESC_BAS+m.S*q,a:ESC_BAS+m.S*but,A,B:escPose(m,but)})
function escDevale(m,j,t){
 const {A,B:Z}=j,P=ESC_POSTURE,u=escMel(j.de,j.a,escFile(t))
 const e0=1-escLisse(t,0,.16),e1=escLisse(t,ESC_DERAPE-.42,ESC_DERAPE),file=(1-e0)*(1-e1)
 const d=escDevers(m.repere(u+4,11).angle),pend=d>.35
 const hn=escMel(...P.bassin,d)+1.7,sn=escMel(...P.epaule,d)+.3
 const H=escEcart(m.repere(u,9),hn),S=escEcart(m.repere(u+Math.sqrt(Math.max(1,ESC_BUSTE**2-(sn-hn)**2)),9),sn)
 for(const [p,x,y] of [[H,A.H,Z.H],[S,A.S,Z.S]])for(let n=0;n<2;n++)p[n]=escMel(escMel(p[n],x[n],e0),y[n],e1)
 const o={H,S,penche:escMel(escMel(-.3*d,A.penche,e0),Z.penche,e1),cou:P.cou,cambre:escMel(A.cambre,Z.cambre,e1)-.5*file,regard:e1>.7?Z.regard:'haut'}
 ;['pres','fond'].forEach((n,i)=>{
  const F=Z[n],k={ouvre:escMel(escMel(i?-.8:.8,A[n].ouvre,e0),F.ouvre,e1)}
  // Les mains frottent, l'une plus haut que l'autre ; elles tressautent un peu, sans mesure régulière.
  const v=.5*Math.sin(u*.55+i*2),s=u+ESC_BUSTE+(i?6.2:9.4)+v,M=escMain(m,s,0)
  k.main=[0,1].map(z=>escMel(escMel(M[z],A[n].main[z],e0),F.main[z],e1));k.lache=e1<1
  const l=u-(i?7.6:12.6),Q=pend?{cheville:[H[0]-Math.sin(.16-.3*i)*(13.6-2*i),H[1]+Math.cos(.16-.3*i)*(13.6-2*i)]}:escPied(m,l,.2)
  if(pend)Q.bout=[Q.cheville[0]+.6,Q.cheville[1]+1.8]
  for(const c of ['cheville','bout'])k[c]=[0,1].map(z=>escMel(escMel(Q[c][z],A[n][c][z],e0),F[c][z],e1))
  k.pend=e1<1;k.air=pend?.6*(1-e1):0
  const q=escLoin(k.cheville,H)/14.6
  if(q>1&&e1<1)for(const c of [k.cheville,k.bout])for(let z=0;z<2;z++)c[z]=H[z]+(c[z]-H[z])/q
  o[n]=k
 })
 return escArticuler(m,o)
}
// ---- Saisir le mur, passer le rebord : quelques poses choisies, reliées en douceur ----
function escDebout(x,y){
 return {H:[x,y-14.8],S:[x,y-23.4],penche:-.2,
  pres:{ouvre:0,main:[x+2.2,y-12.6],cheville:[x+1,y-2.2],bout:[x+2.6,y-.9]},
  fond:{ouvre:0,main:[x+3.4,y-13],cheville:[x-2,y-2.2],bout:[x-.4,y-.9]}}
}
function escRelier(m,clefs,t){
 let i=0
 while(i<clefs.length-2&&t>=clefs[i+1][0])i++
 const [ta,a]=clefs[i],[tb,b]=clefs[i+1],d=tb-ta,k=clamp((t-ta)/d,0,1),e=escLisse(k)
 const courbe=nom=>[0,1].map(n=>{
  const tan=j=>j<=0||j>=clefs.length-1?0:(clefs[j+1][1][nom][n]-clefs[j-1][1][nom][n])/(clefs[j+1][0]-clefs[j-1][0])
  return (2*k**3-3*k*k+1)*a[nom][n]+(k**3-2*k*k+k)*d*tan(i)+(3*k*k-2*k**3)*b[nom][n]+(k**3-k*k)*d*tan(i+1)
 })
 const o={H:courbe('H'),S:courbe('S'),penche:escMel(a.penche,b.penche,e),cou:ESC_POSTURE.cou,cambre:.5,regard:t<.4?'leve':'droit'}
 for(const c of ['pres','fond']){
  o[c]={ouvre:escMel(a[c].ouvre,b[c].ouvre,e)}
  for(const v of ['main','cheville','bout']){
   const p=a[c][v],q=b[c][v],l=.7*Math.min(2.6,.35*escLoin(p,q))*Math.sin(Math.PI*e) // le geste passe un peu au large
   o[c][v]=[escMel(p[0],q[0],e)-l,escMel(p[1],q[1],e)-l]
  }
 }
 return escArticuler(m,o)
}
function escEntree(m){
 const [x,y]=m.point(0),z=escPose(m,0),b=escDebout(x-8.2,y)
 b.H=[x-8.6,y-12.8];b.S=[x-8.4,y-21.8]         // elle se tasse avant de tendre les bras
 b.fond.main=[escMel(b.S[0],z.fond.main[0],.7),y-26]
 return [[0,escDebout(x-8.5,y)],[.45,b],[1,z]]
}
function escSortie(m){
 const [ex,ey]=m.point(m.L),{U,N,angle}=m.repere(m.L-8,8),r=escRaide(angle),a=escPose(m,m.n)
 const P=(u,n)=>[ex+U[0]*u+N[0]*n,ey+U[1]*u+N[1]*n],pied=u=>escPied(m,m.L+u,0)
 const sol=x=>({cheville:[ex+x-1,ey-2.2],bout:[ex+x+.6,ey-.9]}),main=x=>[ex+x,ey-.8]
 const fin=escDebout(ex+7.5,ey)
 Object.assign(fin.fond,sol(5.4));Object.assign(fin.pres,sol(9.5))
 return [[0,a],
  [.24,{H:P(-12.5,escMel(7.6,6.6,r)),S:P(-3.6,escMel(8.6,7.4,r)),penche:a.penche,pres:{ouvre:.8,main:main(1),...pied(-19)},fond:{ouvre:-.4,main:main(1.6),...pied(-24)}}],
  [.5,{H:P(-3.5,escMel(7.2,6.4,r)),S:[P(0,4.6)[0],ey-escMel(12,9.6,r)],penche:.6,pres:{ouvre:-.5,main:main(1),...pied(-15)},fond:{ouvre:.4,main:main(3),...pied(-11)}}],
  [.7,{H:[ex-.6,ey-8.6],S:[ex+5,ey-15.6],penche:1.4,pres:{ouvre:0,main:main(9),...pied(-10)},fond:{ouvre:0,main:main(10.5),...sol(5)}}],
  [.86,{H:[ex+5.4,ey-11.2],S:[ex+8.6,ey-19.6],penche:.6,pres:{ouvre:0,main:[ex+11.5,ey-9.5],...sol(9.5)},fond:{ouvre:0,main:[ex+12,ey-9.5],...sol(5)}}],
  [1,fin]]
}
// ---- Cape et cheveux ----
// Deux chaînes attachées à l'épaule et à la nuque, soumises à la seule pesanteur : elles tombent droit vers le sol,
// quelle que soit l'inclinaison du corps. Le dos les porte quand le mur est couché ; en dévers, elles pendent dans le vide.
const ESC_ETOFFES={cape:{long:3.9,frein:.93,larg:[1.2,1.6,1.9,1.9,1]},meche:{long:2.8,frein:.91,larg:[1.5,1.5,1.4,1.1,.5]}}
const ESC_POIDS=.2                           // pixels par pas au carré, soixante pas par seconde
const escAttache=(o,nom)=>nom==='cape'?[o.S[0]+o.dehors[0]*1.2-4.2*(o.drape??0),o.S[1]+o.dehors[1]*1.2+.6*(o.drape??0)]:[o.nuque[0]-1.3,o.nuque[1]-1.2]
function escEtoffes(o,elan=0){
 const e={}
 for(const nom in ESC_ETOFFES){
  const [x,y]=escAttache(o,nom),l=ESC_ETOFFES[nom].long
  e[nom]=[0,1,2,3,4].map(j=>[x-elan*j*l,y+Math.sqrt(1-elan*elan)*j*l])
  e[nom+'Avant']=e[nom].map(p=>[...p])
 }
 return e
}
function escPendre(e,o,temps){
 const {H,axe:a,dehors:w}=o
 for(const nom in ESC_ETOFFES){
  const {long,frein}=ESC_ETOFFES[nom],p=e[nom],v=e[nom+'Avant']
  for(let j=1;j<5;j++){
   const [x,y]=p[j],air=.004*j*(Math.sin(temps*1.9-j*.7)+.5*Math.sin(temps*3.1+j)) // un souffle, à peine
   p[j]=[x+(x-v[j][0])*frein+air,y+(y-v[j][1])*frein+ESC_POIDS];v[j]=[x,y]
  }
  p[0]=escAttache(o,nom)
  for(let i=0;i<8;i++){
   for(let j=1;j<5;j++){
    const dx=p[j][0]-p[j-1][0],dy=p[j][1]-p[j-1][1],d=Math.hypot(dx,dy)||1,k=(d-long)/d*(j===1?1:.5)
    p[j][0]-=dx*k;p[j][1]-=dy*k
    if(j>1){p[j-1][0]+=dx*k;p[j-1][1]+=dy*k}
   }
   for(let j=1;j<5;j++){
    // Le dos, jusqu'aux hanches. Plus bas, rien ne la retient.
    const dx=p[j][0]-H[0],dy=p[j][1]-H[1],h=dx*a[0]+dy*a[1],n=dx*w[0]+dy*w[1]
    const dos=(nom==='cape'?1.7:2)+Math.min(0,h)*.25
    if(h>-6&&n<dos){p[j][0]+=(dos-n)*w[0];p[j][1]+=(dos-n)*w[1]}
   }
  }
 }
}
// ---- Le dessin ----
const ESC_L=80,ESC_H=80
const escToile=document.createElement('canvas')
function escPeindre(o,e){
 const X0=Math.round(o.H[0])-46,Y0=Math.round(o.H[1])-44,A=new Array(ESC_L*ESC_H)
 const pt=(x,y,c)=>{if(x>=0&&y>=0&&x<ESC_L&&y<ESC_H)A[y*ESC_L+x]=c}
 // Un membre : les pixels dont le centre est assez près de l'os.
 const os=(a,b,ra,rb,ton)=>{
  const ax=a[0]-X0,ay=a[1]-Y0,dx=b[0]-a[0],dy=b[1]-a[1],q=dx*dx+dy*dy||1e-9,r=Math.max(ra,rb)+1
  for(let y=Math.floor(ay+Math.min(0,dy)-r);y<ay+Math.max(0,dy)+r;y++)for(let x=Math.floor(ax+Math.min(0,dx)-r);x<ax+Math.max(0,dx)+r;x++){
   const u=x+.5-ax,v=y+.5-ay,k=clamp((u*dx+v*dy)/q,0,1)
   if(Math.hypot(u-k*dx,v-k*dy)<=escMel(ra,rb,k))pt(x,y,typeof ton==='string'?ton:ton(k))
  }
 }
 const main=(p,c)=>{const x=Math.round(p[0]-1)-X0,y=Math.round(p[1]-1)-Y0;for(const [i,j] of [[0,0],[1,0],[0,1],[1,1]])pt(x+i,y+j,c)}
 const jambe=(j,peau,botte)=>{os(j.hanche,j.genou,1.75,1.45,k=>k<.5?peau:botte);os(j.genou,j.cheville,1.45,1.05,botte);os(j.cheville,j.bout,1.05,.9,botte)}
 const bras=(j,peau,gant)=>{os(j.epaule,j.coude,1.2,1.05,k=>k<.45?peau:gant);os(j.coude,j.main,1.05,.95,gant)
  // Un second trait, décalé d'une fraction de pixel : le bras s'élargit d'un pixel, toujours du même, et s'affine vers la main.
  if(j.ample){const v=[j.coude[0]-j.ample,j.coude[1]];os([j.epaule[0]-j.ample,j.epaule[1]],v,1.2,1.05,k=>k<.45?peau:gant);os(v,[escMel(v[0],j.main[0],.8),escMel(v[1],j.main[1],.8)],1.05,.8,gant)}
  main(j.main,peau)}
 bras(o.fond,'I','G');jambe(o.fond,'I','B')
 os(o.S,o.nuque,.95,.95,'F')
 os(o.reins,o.H,1.6,1.8,k=>k<.35?'D':'J');os(o.S,o.reins,1.9+(o.ample??0),1.6+(o.ample??0),k=>k<.12?'F':'D')
 if(o.buste){const c=[0,1].map(n=>escMel(o.S[n],o.reins[n],.42)-o.dehors[n]*o.buste);os(c,c,1.45,1.45,'D')} // la poitrine, un léger galbe côté roche
 jambe(o.pres,'F','C')
 for(const nom of ['cape','meche']){
  const p=e[nom],l=ESC_ETOFFES[nom].larg
  for(let j=0;j<4;j++){
   os(p[j],p[j+1],l[j],l[j+1],nom==='cape'?'D':'A')
   if(nom==='cape'&&j){
    // La doublure sombre, du côté du corps.
    const dx=p[j+1][0]-p[j][0],dy=p[j+1][1]-p[j][1],d=Math.hypot(dx,dy)||1,u=dy/d*1.6,v=-dx/d*1.6
    os([p[j][0]+u,p[j][1]+v],[p[j+1][0]+u,p[j+1][1]+v],.6,.6,'E')
   }
  }
  if(nom==='meche')os([p[1][0]+1.3,p[1][1]],[p[3][0]+1.1,p[3][1]],.55,.55,'H')
 }
 const tx=Math.round(o.nuque[0])-X0-3,ty=Math.round(o.nuque[1])-Y0-6
 ESC_TETES[o.regard].forEach((l,y)=>[...l].forEach((c,x)=>{if(c!=='.')pt(tx+x,ty+y,c)}))
 // Le bras proche passe devant les cheveux, jamais devant le visage : c'est lui qui se lit en petit.
 bras(o.pres,'F','C')
 ESC_TETES[o.regard].forEach((l,y)=>[...l].forEach((c,x)=>{if('IF'.includes(c))pt(tx+x,ty+y,c)}));main(o.pres.main,'F')
 // Un jour d'un seul point se ferme ; un éclat d'étoffe noyé dans la masse prend la couleur qui l'entoure.
 const croix=[1,-1,ESC_L,-ESC_L],coins=[ESC_L+1,-ESC_L-1,ESC_L-1,1-ESC_L]
 const surtout=v=>v.sort().reduce((m,c)=>v.filter(x=>x===c).length>v.filter(x=>x===m).length?c:m)
 for(let i=ESC_L;i<A.length-ESC_L;i++)if(!A[i]){
  const v=croix.map(d=>A[i+d]);if(v.every(Boolean)){const w=v.filter(c=>!'IF'.includes(c));A[i]=surtout(w.length?w:v)}
 }
 const avant=A.slice()
 for(let i=ESC_L+1;i<A.length-ESC_L-1;i++){
  const c=avant[i]
  if(!c||'AIF'.includes(c))continue
  const v=croix.map(d=>avant[i+d]);if(v.includes(c)||v.filter(Boolean).length<3)continue
  const w=[...v,...coins.map(d=>avant[i+d])].filter(x=>x&&!'IF'.includes(x));if(w.length)A[i]=surtout(w)
 }
 escToile.width=ESC_L;escToile.height=ESC_H
 const m=escToile.getContext('2d'),im=m.createImageData(ESC_L,ESC_H),teintes=B().couleurs
 A.forEach((c,i)=>{if(c){const n=parseInt(teintes[c].slice(1),16);im.data.set([n>>16,n>>8&255,n&255,255],i*4)}})
 m.putImageData(im,0,0)
 return [X0,Y0]
}
