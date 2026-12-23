// ---- Premier chapitre · dessin en gris ---------------------------------------------
// Tout compte en pixels de l'image (unités ÷ 2), comme brut.js. Les familles se lisent
// par la valeur : porteur sombre à bord clair, décor pâle sans bord, usage blanc cerné,
// danger hachuré, machine presque noire.
const CG={ciel:['#d9dde1','#d3d8dd','#cdd2d8'],loin:'#c6ccd3',loin2:'#bec5cd',couronne:'#e9ecee',
 salle:'#a9b0ba',salle2:'#a1a9b3',decor:'#b7bec7',decor2:'#a4acb7',decor3:'#c6ccd3',
 porte:'#565e6b',porte2:'#4c5460',bord:'#f1f3f5',ombre:'#333a45',
 usage:'#f6f7f8',trait:'#262c36',danger:'#8a929e',eau:'#9aa5b1',eau2:'#c3cbd3',machine:'#20252e'}
const chToiles=new Map()
function chToile(w,h){const a=document.createElement('canvas');a.width=Math.max(1,w);a.height=Math.max(1,h);return a}
// Pinceau au pixel : polygones pleins sans lissage, traits d'un pixel.
function chPinceau(m,ox,oy){
 const P={
  r:(x,y,w,h,c)=>{m.fillStyle=c;m.fillRect(Math.round(x)-ox,Math.round(y)-oy,Math.max(1,Math.round(w)),Math.max(1,Math.round(h)))},
  poly:(pts,c)=>{
   const ys=pts.map(p=>p[1]),a=Math.floor(Math.min(...ys)),b=Math.ceil(Math.max(...ys))
   for(let y=a;y<b;y++){
    const xs=[]
    for(let i=0;i<pts.length;i++){
     const [x0,y0]=pts[i],[x1,y1]=pts[(i+1)%pts.length],Y=y+.5
     if((y0<=Y)!==(y1<=Y))xs.push(x0+(Y-y0)*(x1-x0)/(y1-y0))
    }
    xs.sort((p,q)=>p-q)
    for(let i=0;i+1<xs.length;i+=2)if(Math.round(xs[i+1])>Math.round(xs[i]))P.r(xs[i],y,Math.round(xs[i+1])-Math.round(xs[i]),1,c)
   }
  },
  trait:(x0,y0,x1,y1,c,e=1)=>{
   const n=Math.max(1,Math.ceil(Math.max(Math.abs(x1-x0),Math.abs(y1-y0))))
   for(let i=0;i<=n;i++)P.r(x0+(x1-x0)*i/n-(e-1)/2,y0+(y1-y0)*i/n-(e-1)/2,e,e,c)
  },
  disque:(x,y,r,c,ry=r)=>{for(let j=-Math.floor(ry);j<=ry;j++){const w=r*Math.sqrt(Math.max(0,1-(j/(ry+.5))**2));P.r(x-w,y+j,2*w+1,1,c)}},
  anneau:(x,y,r,e,c,a0=0,a1=2*Math.PI)=>{
   for(let j=-Math.ceil(r);j<=r;j++)for(let i=-Math.ceil(r);i<=r;i++){
    const d=Math.hypot(i,j);if(d>r||d<r-e)continue
    const a=(Math.atan2(j,i)+2*Math.PI)%(2*Math.PI)
    if(a0<=a1?a>=a0&&a<=a1:a>=a0||a<=a1)P.r(x+i,y+j,1,1,c)
   }
  }
 }
 return P
}
// ---- Formes de décor : l, r, t, b en pixels ----
const CH_FORMES={
 maison(P,l,r,t,b,d){
  const w=r-l,toit=d.toit==='plat'?6:Math.round((b-t)*.42),y=t+toit
  P.r(l+4,y,w-8,b-y,CG.decor)
  if(d.toit==='plat'){P.r(l,t,w,toit,CG.decor2)}
  else{P.poly([[l-2,y+3],[l+w*.42,t],[l+w*.58,t],[r+2,y+3]],CG.decor2);P.r(r-w*.28,t-4,6,toit*.7,CG.decor2)}
  const n=Math.max(1,Math.floor((b-y)/52))
  for(let e=0;e<n;e++)for(let x=l+14;x<r-20;x+=30)if(e||x>l+40)P.r(x,y+12+e*46,9,13,CG.decor2)
  P.r(l+16,b-30,15,30,CG.decor2);P.r(l+18,b-28,11,28,CG.decor3)
 },
 etal(P,l,r,t,b){
  P.r(l+4,t+4,4,b-t-4,CG.decor2);P.r(r-8,t+4,4,b-t-4,CG.decor2)
  P.poly([[l-4,t+18],[l+6,t],[r-6,t],[r+4,t+18]],CG.decor)
  for(let x=l+4;x<r-8;x+=16)P.r(x,t+8,8,12,CG.decor3)
  P.r(l+12,b-20,r-l-24,4,CG.decor2);P.r(l+16,b-16,r-l-32,16,CG.decor)
 },
 arbre(P,l,r,t,b){
  const x=(l+r)/2,h=b-t
  P.poly([[x-5,b],[x-2,t+h*.4],[x+2,t+h*.4],[x+6,b]],CG.decor2)
  for(const [a,u,v] of [[.62,-.42,.36],[.5,.44,.22],[.42,-.3,.08],[.4,.16,0]]){
   const y=t+h*a,X=x+(r-l)*u,Y=t+h*v
   P.trait(x,y,(x+X)/2+3,(y+Y)/2+4,CG.decor2,3);P.trait((x+X)/2+3,(y+Y)/2+4,X,Y,CG.decor2,2)
   P.trait((x+X)/2+3,(y+Y)/2+4,X+(u<0?14:-14),Y+4,CG.decor2,1)
  }
 },
 lampe(P,l,r,t,b){const x=(l+r)/2;P.r(x-1,t+6,3,b-t-6,CG.decor2);P.r(x-4,b-4,9,4,CG.decor2);P.r(x-5,t,11,3,CG.decor2);P.r(x-3,t+3,7,9,CG.decor3)},
 borne(P,l,r,t,b){P.poly([[l,b],[l+2,t+6],[(l+r)/2,t],[r-2,t+6],[r,b]],CG.decor2);P.r((l+r)/2-1,t+9,3,8,CG.decor3)},
 arche(P,l,r,t,b){
  const w=r-l,e=Math.max(10,w*.13),R=w/2,cx=(l+r)/2,ry=Math.min(R,(b-t)*.62)
  for(let y=0;y<ry;y++){
   const u=1-y/ry,x=R*Math.sqrt(1-u*u),ri=R-e,rj=ry-e,ui=(ry-y)/rj,xi=ui<1?ri*Math.sqrt(1-ui*ui):0
   P.r(cx-x,t+y,x-xi,1,CG.decor);P.r(cx+xi,t+y,x-xi,1,CG.decor)
  }
  P.r(l,t+ry,e,b-t-ry,CG.decor);P.r(r-e,t+ry,e,b-t-ry,CG.decor)
  P.r(l-3,t+ry-2,e+6,4,CG.decor2);P.r(r-e-3,t+ry-2,e+6,4,CG.decor2)
  P.poly([[cx-e*.5,t-4],[cx+e*.5,t-4],[cx+e*.28,t+e+6],[cx-e*.28,t+e+6]],CG.decor2)
  for(let y=t+ry+14;y<b;y+=22){P.r(l,y,e,1,CG.decor2);P.r(r-e,y,e,1,CG.decor2)}
 },
 pylone(P,l,r,t,b){
  const w=r-l
  P.r(l+3,t,w-6,b-t,CG.decor);P.r(l,t,w,8,CG.decor2);P.r(l+3,t+8,3,b-t,CG.decor2);P.r(r-6,t+8,3,b-t,CG.decor2)
  for(let y=t+30;y<b;y+=60){P.r(l+3,y,w-6,2,CG.decor2);P.r(l+w/2-4,y+18,8,22,CG.decor3)}
 },
 fut(P,l,r,t,b){
  P.r(l,t,r-l,b-t,CG.decor)
  for(const u of [0,.28,.72,.985])P.r(l+(r-l)*u,t,4,b-t,CG.decor2)
  for(let y=t+40;y<b;y+=110){P.r(l,y,r-l,3,CG.decor2);for(const u of [.12,.5,.86])P.r(l+(r-l)*u-4,y+36,8,26,CG.decor3)}
 },
 tour(P,l,r,t,b){const x=(l+r)/2;P.poly([[l,b],[x-3,t],[x+3,t],[r,b]],CG.decor2)},
 potence(P,l,r,t,b){const x=(l+r)/2;P.r(x-3,t,6,b-t,CG.decor2);P.r(l-6,t+4,r-l+12,4,CG.decor2);P.trait(x,t+30,l-4,t+7,CG.decor2,2);P.trait(x,t+30,r+4,t+7,CG.decor2,2)},
 cable(P,l,r,t,b,d){
  const [e,f]=d.bouts?d.bouts.map(v=>v/2):[t,t],s=b-(e+f)/2
  let v=null
  for(let x=l;x<=r;x++){const u=(x-l)/(r-l),y=Math.round(e+(f-e)*u+4*s*u*(1-u));P.r(x,Math.min(y,v??y),1,Math.abs(y-(v??y))+1,CG.decor2);v=y}
 },
 chaine(P,l,r,t,b){const x=Math.round((l+r)/2);for(let y=t;y<b;y+=5){P.r(x-1,y,3,3,CG.decor2);P.r(x,y+3,1,2,CG.decor2)}},
 roue(P,l,r,t,b){
  const x=(l+r)/2,y=(t+b)/2,R=(r-l)/2
  P.anneau(x,y,R,7,CG.decor2);P.disque(x,y,9,CG.decor2)
  for(let i=0;i<8;i++){const a=i*Math.PI/4+.2;P.trait(x,y,x+Math.cos(a)*(R-5),y+Math.sin(a)*(R-5),CG.decor2,3)}
 },
 contrepoids(P,l,r,t,b){const x=(l+r)/2;P.r(x-1,t,3,b-t-50,CG.decor2);P.r(l,b-50,r-l,50,CG.decor);P.r(l,b-50,r-l,4,CG.decor2);P.r(l,b-26,r-l,2,CG.decor2)},
 cheminee(P,l,r,t,b){const w=r-l;for(const [u,h] of [[0,0],[.45,24],[.8,8]]){P.r(l+w*u,t+h,w*.17,b-t-h,CG.decor);P.r(l+w*u-2,t+h,w*.17+4,5,CG.decor2)}},
 antenne(P,l,r,t,b){
  const x=(l+r)/2,w=r-l,h=b-t
  P.poly([[l,b],[l+w*.2,t+h*.62],[r-w*.2,t+h*.62],[r,b]],CG.decor)
  P.poly([[x-w*.14,t+h*.62],[x-3,t],[x+3,t],[x+w*.14,t+h*.62]],CG.decor2)
  for(const [v,u] of [[.2,.16],[.34,.24],[.48,.32]])P.r(x-w*u,t+h*v,w*u*2,4,CG.decor2)
  P.r(l-4,b-6,w+8,6,CG.decor2)
 },
 banniere(P,l,r,t,b){P.r(l,t,2,b-t,CG.decor2);for(let i=2;i<r-l;i++)P.r(l+i,t+4+Math.sin(i*.2)*2+i*.1,1,11-i*.16,i%14<7?CG.decor:CG.decor2)},
 gare(P,l,r,t,b){
  const w=r-l,h=b-t,y=t+h*.32
  P.r(l,y,w,b-y,CG.decor);P.r(l-6,y-4,w+12,6,CG.decor2)
  P.poly([[l+w*.32,y-4],[l+w*.36,t+14],[l+w*.5,t],[l+w*.64,t+14],[l+w*.68,y-4]],CG.decor)
  P.disque(l+w/2,t+h*.2,13,CG.decor2);P.disque(l+w/2,t+h*.2,10,CG.decor3)
  for(let i=0;i<5;i++){
   const cx=l+w*(.1+.2*i),R=w*.065
   P.disque(cx,y+34,R,CG.salle);P.r(cx-R,y+34,2*R+1,b-y-34,CG.salle);P.r(cx-1,y+34-R,2,b-y-34+R,CG.decor2)
  }
 },
 immeuble(P,l,r,t,b,d){
  const p=d.nom.includes('penché')?16:0
  P.poly([[l,b],[l+p,t+6],[l+p+18,t],[r+p,t+4],[r,b]],CG.decor)
  for(let y=t+18;y<b-16;y+=24)for(let x=l+10;x<r-12;x+=20)if((x*7+y*3)%5)P.r(x+p*(b-y)/(b-t),y,8,12,CG.decor2)
 },
 salle(P,l,r,t,b){
  P.r(l,t,r-l,b-t,CG.salle)
  for(let x=l+40;x<r;x+=80)P.r(x,t,2,b-t,CG.salle2)
  for(let y=t+50;y<b;y+=100)P.r(l,y,r-l,1,CG.salle2)
 },
 roc(P,l,r,t,b){
  const pts=[[l,t]],n=Math.max(3,Math.round((r-l)/60))
  pts.push([r,t]);for(let i=n;i>=0;i--)pts.push([l+(r-l)*i/n,b-((i*37)%11)*(b-t)/22])
  P.poly(pts,CG.decor2)
 },
 dormeur(P,l,r,t,b){
  const w=r-l,h=b-t,q=([u,v])=>[l+u*w,t+v*h]
  // Profil tourné vers la droite, yeux clos, pris jusqu'aux épaules.
  P.poly([[0,1],[.03,.9],[.16,.83],[.22,.72],[.15,.56],[.13,.36],[.2,.17],[.33,.05],[.48,0],[.62,.04],[.71,.12],[.755,.22],[.765,.31],
   [.755,.37],[.8,.46],[.845,.535],[.835,.565],[.785,.58],[.795,.62],[.785,.645],[.795,.67],[.775,.7],[.77,.76],[.73,.81],[.62,.83],[.56,.85],[.57,.92],[.72,.95],[.8,1]].map(q),CG.decor)
  const c=q([.33,.42]);P.anneau(c[0],c[1],w*.085,5,CG.decor2);P.disque(c[0],c[1],w*.035,CG.decor2)
  const arc=(u0,v0,u1,v1,k,e)=>{for(let i=0;i<=40;i++){const s=i/40,[x,y]=q([u0+(u1-u0)*s,v0+(v1-v0)*s+k*Math.sin(Math.PI*s)]);P.r(x,y,e,e,CG.decor2)}}
  arc(.6,.4,.72,.405,.03,4);arc(.58,.315,.735,.32,-.03,3);arc(.72,.64,.785,.645,.006,3)
  for(const v of [.12,.22])arc(.2+v*.1,v+.08,.62,v-.06,-.05,2)
 }
}
// ---- Toiles : un décor et un appui par lieu, peints une fois ----
let chMasque=null
function chPreparer(){
 for(const l of ch.lieux){
  const bs=[l,...ch.decors.filter(d=>d.lieu===l.id),...ch.sols.filter(s=>s.lieu===l.id)]
  const bas=Math.max(...ch.decors.filter(d=>d.lieu===l.id).map(d=>d.b),l.b)
  l.boite={x:Math.floor(Math.min(...bs.map(b=>b.l))/2)-12,y:Math.floor(Math.min(...bs.map(b=>b.t))/2)-12,
   r:Math.ceil(Math.max(...bs.map(b=>b.r))/2)+12,b:Math.ceil(Math.max(bas,...ch.sols.filter(s=>s.lieu===l.id).map(s=>s.b))/2)+4}
 }
}
function chToilesDe(l){
 if(chToiles.has(l.id))return chToiles.get(l.id)
 const {x,y,r,b}=l.boite,w=r-x,h=b-y
 const fond=chToile(w,h),P=chPinceau(fond.getContext('2d'),x,y)
 const ds=ch.decors.filter(d=>d.lieu===l.id)
 for(const passe of [1,0])for(const d of ds)if((d.forme==='salle')===!!passe)CH_FORMES[d.forme](P,d.l/2,d.r/2,d.t/2,d.b/2,d)
 // Vides et eau.
 for(const v of ch.vides.filter(v=>v.lieu===l.id)){
  if(v.type==='eau'){
   P.r(v.l/2,v.surface/2,(v.r-v.l)/2,b-v.surface/2,CG.eau)
   P.r(v.l/2,v.surface/2,(v.r-v.l)/2,1,CG.bord)
   for(let j=6;v.surface/2+j<b;j+=9)for(let i=(j*13)%50;i<(v.r-v.l)/2-24;i+=58)P.r(v.l/2+i,v.surface/2+j,14+j%7,1,CG.eau2)
  }else{
   const y0=v.limite/2-50
   for(let j=0;y0+j<v.fond/2;j++)for(let i=0;i<(v.r-v.l)/2;i++)if((i+j)%12<2&&(i*7+j*3)%16<16*Math.min(1,j/70,(v.fond/2-y0-j)/110))P.r(v.l/2+i,y0+j,1,1,CG.danger)
  }
 }
 // Appuis : bord supérieur clair, contour sombre, trame discrète.
 const sol=chToile(w,h),m=sol.getContext('2d'),q=new Uint8Array(w*h)
 for(const s of ch.sols){
  const a=Math.max(0,s.l/2-x),c=Math.min(w,s.r/2-x),e=Math.max(0,s.t/2-y),f=Math.min(h,s.b/2-y),k=s.lieu===l.id?1:2
  for(let j=Math.round(e);j<f;j++)for(let i=Math.round(a);i<c;i++)q[j*w+i]=q[j*w+i]===1?1:k
 }
 const im=m.createImageData(w,h),T=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16))
 const [cb,co,cp,cq]=[CG.bord,CG.ombre,CG.porte,CG.porte2].map(T)
 const V=(i,j)=>i<0||i>=w?1:j<0?0:j>=h?1:q[j*w+i]
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  if(q[j*w+i]!==1)continue
  let c=cp
  if(!V(i,j-1)||!V(i,j-2))c=cb
  else if(!V(i,j+1)||!V(i-1,j)||!V(i+1,j))c=co
  else if((i+x+8000)%16===0&&(j+y+8000)%4<2||!V(i,j-3))c=cq
  im.data.set([...c,255],(j*w+i)*4)
 }
 m.putImageData(im,0,0)
 const t={fond,sol,x,y};chToiles.set(l.id,t);return t
}
// ---- Fond lointain : la montagne et la Couronne, vues de partout ----
let chLoin=null
function chFond(){
 g.setTransform(brutK,0,0,brutK,0,0)
 CG.ciel.forEach((c,i)=>brutRect(0,Math.round(i*brutH/3),brutL,Math.ceil(brutH/3)+1,c))
 if(!chLoin){
  chLoin=chToile(520,420);const P=chPinceau(chLoin.getContext('2d'),0,0),x=260
  P.poly([[40,420],[120,300],[150,292],[186,196],[204,188],[236,96],[250,90],[258,74],[268,88],[282,96],[318,206],[338,212],[372,300],[404,312],[490,420]],CG.loin)
  P.poly([[262,76],[268,88],[282,96],[318,206],[338,212],[372,300],[404,312],[490,420],[330,420],[290,250],[268,150]],CG.loin2)
  P.disque(x,52,12.4,CG.couronne)
  for(const [a,b] of [[2.25,3.95],[4.15,5.25],[5.45,.95]])P.anneau(x,52,20.4,4,'#a6aeb9',a,b)
 }
 const fx_=-(cam-1600)*.012,fy=-base*.007
 brutPoser(brutDX-128+fx_,brutDY-14+fy);g.drawImage(chLoin,0,0)
 // Deux crêtes, de plus en plus proches.
 for(const [f,h,amp,pas,c] of [[.06,150,16,46,'#bcc3cb'],[.13,166,12,34,'#b3bac4']]){
  const y0=h-base*f*.32
  brutPoser(brutDX-cam*f/2,brutDY)
  for(let i=Math.floor((cam*f/2-pas-brutDX)/pas);i*pas<cam*f/2+320+brutDX;i++){
   const u=n=>((Math.imul(n,2654435761)>>>0)/4294967296)*amp
   for(let k=0;k<pas;k+=2){const y=y0-u(i)+(u(i)-u(i+1))*k/pas-Math.abs(k-pas/2)*.12;if(y+brutDY<brutH)brutRect(i*pas+k,y,2,brutH-brutDY-y,c)}
  }
 }
}
// ---- Éléments d'usage : blancs, cernés de sombre ----
const CH_CORPS={
 personne:['...XXXX...','..XooooX..','.XooooooX.','.XooooooX.','..XooooX..','..XXooXX..','.XooooooX.','XooooooooX','XooooooooX','XoXooooXoX','XoXooooXoX','XoXooooXoX','XoXooooXoX','XoXooooXoX','XoXooooXoX','XXXooooXXX','..XooooX..','..XooooX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','..XoXXoX..','.XooXXooX.','.XXXXXXXX.'],
 butin:['....X....','...XoX...','..XoooX..','.XoooooX.','XoooooooX','.XoooooX.','..XoooX..','...XoX...','....X....']
}
function chMotif(m,x,y,vide){m.forEach((l,j)=>[...l].forEach((a,i)=>{if(a==='X'||a==='o'&&!vide)brutRect(x+i,y+j,1,1,a==='X'?CG.trait:CG.usage)}))}
function chCerne(x,y,w,h,c=CG.usage){brutRect(x,y,w,h,CG.trait);brutRect(x+1,y+1,w-2,h-2,c)}
function chElement(e){
 const x=Math.round(e.x/2),y=Math.round(e.y/2)
 if(!brutVu(x,60))return
 const vu=ch.vus.has(e.id)
 if(['marchand','medecin','habitant'].includes(e.type)){
  const p=CH_CORPS.personne
  if(e.type==='habitant')chMotif(p.slice(0,18).concat(p.slice(24)),x-5,y-24)
  else chMotif(p,x-5,y-30)
  if(e.type==='marchand'){chCerne(x+8,y-14,20,4);chCerne(x+10,y-10,3,10);chCerne(x+23,y-10,3,10);chCerne(x+13,y-19,6,5);chCerne(x+20,y-17,5,3)}
  if(e.type==='medecin'){brutRect(x-1,y-22,2,6,CG.trait);brutRect(x-3,y-20,6,2,CG.trait)}
 }else if(e.type==='butin'){
  brutRect(x-6,y-2,13,2,CG.trait);brutRect(x-5,y-2,11,1,CG.usage)
  if(!vu)brutHalo(x,y-12,11,9,'#ffffff',.6)
  chMotif(CH_CORPS.butin,x-4,y-16+(vu?0:Math.round(Math.sin(ch.t*2.2+x))),vu)
 }else if(e.type==='repere'){
  chCerne(x-3,y-4,7,4);chCerne(x-1,y-30,3,27);chCerne(x-4,y-38,9,9,vu?CG.usage:CG.decor2)
  if(vu)brutHalo(x,y-34,16,14,'#ffffff',.7)
  if(ch.reprise===e)brutRect(x-1,y-35,3,3,CG.trait)
 }else if(e.type==='levier'){
  const k=ch.ouvertes.has(e.agit)?1:-1
  for(let i=0;i<14;i++)brutRect(x+k*i*.6-1,y-6-i,3,2,CG.trait)
  chCerne(x+k*9-3,y-24,7,7);chCerne(x-7,y-6,15,6)
 }else if(e.type==='station'||e.type==='quai'){
  const on=ch.station,s=e.type==='station'?1:0,h=s?46:22
  if(on)brutHalo(x,y-h+8,s?64:26,s?52:22,'#ffffff',.65+.12*Math.sin(ch.t*1.6))
  chCerne(x-18-6*s,y-5,37+12*s,5);chCerne(x-9,y-h,3,h-4);chCerne(x+7,y-h,3,h-4);chCerne(x-12,y-h-4,25,5)
  const c=on?CG.usage:CG.decor2
  if(s){brutRect(x-5,y-34,11,18,CG.trait);brutRect(x-4,y-33,9,16,c);brutRect(x-1,y-29,3,8,CG.trait)}
  else{brutRect(x-3,y-15,7,7,CG.trait);brutRect(x-2,y-14,5,5,c)}
 }else if(e.type==='banc'){chCerne(x-13,y-9,27,4);chCerne(x-10,y-5,3,5);chCerne(x+8,y-5,3,5)}
 else if(e.type==='scelle'){
  chCerne(x-12,y-42,25,42,CG.decor2);brutRect(x-9,y-39,19,36,CG.porte)
  for(let i=0;i<16;i++){brutRect(x-8+i,y-29+i,2,1,CG.usage);brutRect(x+7-i,y-29+i,2,1,CG.usage)}
 }else if(e.type==='fin'){
  chCerne(x-1,y-34,3,34);chCerne(x-9,y-40,19,8)
 }
}
function chGrille(p){
 const l=p.l/2,t=p.t/2,w=(p.r-p.l)/2,h=(p.b-p.t)/2
 if(!brutVu(l+w/2,w))return
 brutRect(l,t,w,h,CG.trait)
 if(w>h)for(let i=2;i<w-2;i+=6)brutRect(l+i,t+1,4,h-2,CG.usage)
 else{for(let i=2;i<w-2;i+=5)brutRect(l+i,t,3,h,CG.usage);for(let j=14;j<h;j+=24)brutRect(l,t+j,w,2,CG.trait)}
}
function chMachine(e){
 const large=e.r-e.l,v=e.rang>1?26:34,T=2*large/v,u=((ch.t+e.l)%T)/T,k=u<.5?2*u:2-2*u,sens=u<.5?1:-1
 const x=(e.l+large*k)/2,y=e.y/2,s=e.rang>1?1.45:1
 if(!brutVu(x,40))return
 const [bx,by]=[brutX,brutY]
 brutPoser(bx+x,by+y);g.scale(sens,1)
 const w=Math.round(16*s),h=Math.round(20*s)
 for(let j=0;j<h-3;j++){const c=Math.min(w,w*.55+j*1.6);brutRect(-c,-h+j,2*c,1,CG.machine)}
 for(const i of [-.7,-.05,.55])brutRect(w*i,-4,5,4-(Math.floor(ch.t*5+i*4)%2),CG.machine)
 brutRect(w*.35,-h*.62,6*s,2,CG.usage)
 brutPoser(bx,by)
}
// ---- Repères de conception et noms ----
function chTexte(s,x,y,taille=5,c='#11151b'){
 g.font=`600 ${taille}px system-ui,sans-serif`;g.textAlign='center';g.textBaseline='alphabetic'
 g.lineJoin='round';g.lineWidth=2.2;g.strokeStyle='#ffffffe6';g.strokeText(s,x,y);g.fillStyle=c;g.fillText(s,x,y)
}
function chNoms(tout=false){
 const vu=(l,r,t,b)=>tout||r/2+brutX>0&&l/2+brutX<brutL&&b/2+brutY>0&&t/2+brutY<brutH,faits=new Set()
 const centre=(l,r)=>tout?(l+r)/4:clamp((l+r)/4,Math.max(l/2,-brutX)+4,Math.min(r/2,brutL-brutX)-4)
 for(const d of ch.decors)if(vu(d.l,d.r,d.t,d.b)&&!['chaine','salle','cable'].includes(d.forme))chTexte(d.nom,centre(d.l,d.r),Math.max(d.t/2+14,tout?-1e9:-brutY+30),4.2,'#59626f')
 for(const s of ch.sols){
  if(!vu(s.l,s.r,s.t,s.b)||s.pente&&faits.has(s.nom+s.lieu))continue
  faits.add(s.nom+s.lieu);chTexte(s.nom,centre(s.l,s.r),s.t/2+9,4.6)
 }
 for(const p of ch.portes)if(vu(p.l,p.r,p.t,p.b))chTexte(p.nom,(p.l+p.r)/4,p.b/2+8,4.6)
 for(const e of ch.elements)if(vu(e.x-40,e.x+40,e.y-90,e.y))chTexte(e.nom,e.x/2,e.y/2-(({butin:21,banc:13,levier:28,station:56,quai:32,repere:42,scelle:46,fin:44})[e.type]||35),4.6)
 for(const e of ch.ennemis)if(vu(e.l,e.r,e.y-60,e.y))chTexte(e.nom+' · rang '+'I'.repeat(e.rang),(e.l+e.r)/4,e.y/2-36,4.6)
}
function chPlan(){
 const cadre=(b,c,e=1)=>{const l=b.l/2,t=b.t/2,w=(b.r-b.l)/2,h=(b.b-b.t)/2;brutRect(l,t,w,e,c);brutRect(l,t+h-e,w,e,c);brutRect(l,t,e,h,c);brutRect(l+w-e,t,e,h,c)}
 for(const l of ch.lieux)cadre(l,'#ffffff')
 for(const c of ch.combats){cadre(c,'#11151b');g.globalAlpha=.1;brutRect(c.l/2,c.t/2,(c.r-c.l)/2,(c.b-c.t)/2,'#11151b');g.globalAlpha=1;chTexte(c.nom+' · combat, rang '+'I'.repeat(c.rang),(c.l+c.r)/4,c.t/2+8,4.6)}
 for(const c of ch.cadrages){cadre(c,'#7b8491');chTexte('cadre : '+c.nom,(c.l+c.r)/4,c.t/2-2,4.2)}
 for(const l of ch.lieux){
  const [ox,oy]=l.origine,ligne=(pts,plein)=>{
   for(let i=1;i<pts.length;i++){
    const [a,b]=pts[i-1],[c,d]=pts[i],n=Math.max(1,Math.hypot(c-a,d-b)/2)
    for(let k=0;k<n;k+=plein?3:7){const u=k/n;brutRect((ox+a+(c-a)*u)/2,(oy+b+(d-b)*u)/2-17,plein?2:3,plein?2:1,plein?'#11151b':'#ffffff')}
   }
  }
  ligne(l.aller,!l.raccourci)
  for(const d of l.detours)ligne([d.depuis,...d.pas],false)
  if(l.gaine)ligne(l.gaine,false)
 }
}
function chMonde(vu=()=>true){
 const vis=ch.lieux.filter(l=>vu(l.boite)).map(chToilesDe)
 for(const t of vis)g.drawImage(t.fond,t.x,t.y)
 for(const t of vis)g.drawImage(t.sol,t.x,t.y)
 for(const e of ch.elements)chElement(e)
 for(const p of ch.portes)if(!ch.ouvertes.has(p.id))chGrille(p)
 for(const e of ch.ennemis)chMachine(e)
}
function chRender(){
 renderHud()
 g.globalAlpha=1;chFond()
 const jeu=B().plans.jeu
 brutCadre(jeu)
 chMonde(b=>b.r+brutX>0&&b.x+brutX<brutL&&b.b+brutY>0&&b.y+brutY<brutH)
 g.globalAlpha=1;brutHeroine();brutCadre(jeu);brutEclaboussure()
 const e=chProche()
 if(e&&!ch.voyage){
  const x=Math.round(e.x/2),y=Math.round(e.y/2)-(e.type==='station'?60:36)+Math.round(Math.sin(ch.t*4))
  for(let i=0;i<5;i++)brutRect(x-5+i,y+i,11-2*i,1,CG.trait)
  for(let i=0;i<3;i++)brutRect(x-2+i,y+1+i,5-2*i,1,CG.usage)
 }
 if(ch.plan)chPlan()
 if(ch.noms)chNoms()
 g.setTransform(brutK,0,0,brutK,0,0)
 if(ch.noms||ch.plan){const l=chLieu();g.font='600 7px system-ui';chTexte(l.nom,brutL/2,12,7)}
 if(ch.voyage){g.globalAlpha=clamp(Math.ceil((1-Math.abs(ch.voyage.t-.45)/.45)*6)/6,0,1);brutRect(0,0,brutL,brutH,'#eef0f2');g.globalAlpha=1}
 g.setTransform(1,0,0,1,0,0)
 renderHints()
}
