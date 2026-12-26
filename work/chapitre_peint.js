// ---- Le Village et l'Arche peints · ?vallee&jeu&chapitre&peint ---------------------------------
// Inerte sans « peint ». Les plans viennent de chapitre/peindre_village.py et peindre_arche.py ; ici, on les empile et on fait
// vivre l'air entre eux. Les formes gardent leur gros pixel et glissent au point d'écran ; seuls la brume, les
// lueurs et les rayons sont lisses. Un seul vent, vers la gauche, pousse la neige, les fumées et les étoffes.
// La place est à l'abri : la vapeur y monte droit et la neige y fond.
const PEINT=CHAPITRE&&VQ.has('peint')
const CP_FIN=9160 // la suite n'est pas encore peinte : on s'arrête ici
function chapitrePeint(){
 if(!PEINT)return
 const A=VDATA.peint,{sin,cos,floor,round,max,min,abs,PI}=Math
 document.title='S1LLAGE • Le premier monde, peint'
 Object.assign(A.plans,A.arche.plans);A.niveaux.splice(-2,2,[1660,2120,-56],...A.arche.niveaux)
 ch.sols.push({l:CP_FIN,r:CP_FIN+80,t:-1400,b:-224,nom:'Fin de la peinture',lieu:'arche',pour:'arrête la promenade où la peinture s’arrête',m:'roc'})
 chBlocs()
 const camera=chCamera
 chCamera=dt=>{camera(dt);cam=min(cam,CP_FIN+200-brutL)}
 let t=0
 const agir=chTick
 chTick=(dt,suite)=>{t+=dt;agir(dt,suite)}
 const rafale=t=>.5+.3*sin(t*.23)+.2*sin(t*.57+1.3)
 const souffle=t=>.5*t-1.3*cos(t*.23)-.35*cos(t*.57+1.3)
 const doux=q=>(q=min(1,max(0,q)),q*q*(3-2*q))
 const ecran=()=>brutPoser(0,0)
 const repere=(fx,fy)=>brutPoser(...brutOrigine({fx,fy}))
 // Lueur ronde et lisse, préparée une fois par couleur.
 const ronds=new Map()
 function rond(c){
  if(!ronds.has(c)){
   const a=chToile(128,128),m=a.getContext('2d'),d=m.createRadialGradient(64,64,0,64,64,64)
   for(let i=0;i<=8;i++)d.addColorStop(i/8,c+round(255*(1-doux(i/8))**1.4).toString(16).padStart(2,'0'))
   m.fillStyle=d;m.fillRect(0,0,128,128);ronds.set(c,a)
  }
  return ronds.get(c)
 }
 function lueur(x,y,r,c,k,mode='source-over'){
  if(k<=.004||x+brutX<-r||x+brutX>brutL+r||y+brutY<-r||y+brutY>brutH+r)return
  g.globalAlpha=min(1,k);g.globalCompositeOperation=mode;g.imageSmoothingEnabled=true
  g.drawImage(rond(c),x-r,y-r,2*r,2*r)
  g.imageSmoothingEnabled=false;g.globalCompositeOperation='source-over';g.globalAlpha=1
 }
 const COUPES=new Set(['geant','colosses','tour','a_loin','a_ruine'])
 function plan(nom){
  let [u,v,fx,fy]=A.plans[nom];const im=vImages['p:'+nom];repere(fx,fy)
  // Fenêtre très haute : une masse coupée par le cadre continue vers le haut ; le premier plan, fait pour déborder, s'efface.
  const jour=v+brutY
  if(jour>0){
   if(nom.endsWith('voute'))return
   else if(COUPES.has(nom)){const a=max(0,floor(-brutX-u)),l=min(im.width-a,brutL+2);if(l>0)g.drawImage(im,a,0,l,1,u+a,v-Math.ceil(jour),l,Math.ceil(jour))}
  }
  const sx=max(0,floor(-brutX-u)),sy=max(0,floor(-brutY-v)),w=min(im.width-sx,brutL+2),h=min(im.height-sy,brutH+2)
  if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,u+sx,v+sy,w,h)
 }
 // Brume : une nappe entre deux plans, accrochée à leur glissement. y : hauteur dans le monde.
 // Elle est lissée une seule fois, à la taille de l'écran, puis posée point pour point : trois fois moins cher.
 const nappes=new Map()
 function nappe(n,h){
  const cle=n+'/'+h,L=round(512*brutK),H=round(h*brutK)
  let c=nappes.get(cle)
  if(!c||c.width!==L||c.height!==H){c=chToile(L,H);const m=c.getContext('2d');m.imageSmoothingEnabled=true;m.drawImage(vImages['p:brume'+n],0,0,L,H);nappes.set(cle,c)}
  return c
 }
 function brume(n,fx,fy,y,h,vent,k){
  const im=nappe(n,h);ecran()
  const [ox,oy]=brutOrigine({fx,fy}),x=(((ox-souffle(t)*vent)%512)+512)%512
  g.globalAlpha=k
  const Y=round((oy+y+.8*sin(t*.17+n+fx*9))*brutK)/brutK
  for(let i=-1;i*512+x<brutL;i++)g.drawImage(im,round((i*512+x)*brutK)/brutK,Y,im.width/brutK,im.height/brutK)
  g.globalAlpha=1
 }
 // Ciel et halo : composés en petit, puis agrandis d'un seul geste.
 let ciel=null
 function fond(){
  if(!ciel||ciel.width!==brutL||ciel.height!==brutH)ciel=chToile(brutL,brutH)
  const m=ciel.getContext('2d'),d=m.createLinearGradient(0,0,0,brutH),[ox,oy]=brutOrigine({fx:.06,fy:.02})
  d.addColorStop(0,A.ciel[0]);d.addColorStop(.3,'#c9cbcc');d.addColorStop(.6,A.ciel[1]);d.addColorStop(1,'#e2d6ca')
  m.fillStyle=d;m.fillRect(0,0,brutL,brutH)
  for(const [r,c,k] of [[180,'#fbecd0',.66],[74,'#fdf5e0',.78]]){m.globalAlpha=k;m.drawImage(rond(c),ox+15-r,oy-80-r,2*r,2*r)}
  m.globalAlpha=1
  ecran();g.imageSmoothingEnabled=true;g.drawImage(ciel,0,0,brutL,brutH);g.imageSmoothingEnabled=false
 }
 // Rayons : quelques colonnes de jour, presque rien, qui naissent et s'éteignent.
 const RAYONS=[[40,14,11,0],[118,26,17,4],[196,9,13,8],[262,34,23,2],[338,16,15,11],[430,24,19,6]]
 function rayons(k,c='#fff0cf'){
  ecran()
  for(const [x,w,duree,g0] of RAYONS){
   const f=max(0,sin((t+g0)/duree*2*PI))**2*k;if(f<.004)continue
   const X=(((x-cam*.1)%520)+520)%520-60,d=g.createLinearGradient(0,0,0,brutH)
   d.addColorStop(0,c);d.addColorStop(.55,c+'c0');d.addColorStop(1,c+'00')
   g.globalAlpha=f;g.fillStyle=d;g.beginPath();g.moveTo(X,0);g.lineTo(X+w,0);g.lineTo(X+w-46,brutH);g.lineTo(X-46,brutH);g.fill()
  }
  g.globalAlpha=1
 }
 const AILES=[['#...#','.#.#.','..#..'],['##.##','..#..'],['..#..','.#.#.','#...#'],['##.##','..#..']]
 function vol(fx,fy,y,n,duree,depart,sens,petit,c){
  repere(fx,fy);const q=((t+depart)%duree)/duree,large=brutL+160
  g.fillStyle=c
  for(let i=0;i<n;i++){
   const r=i+1>>1,x=round(-brutX+(sens>0?-60+q*large:brutL+60-q*large)-sens*r*(petit?6:11)+1.5*sin(t*.4+i*2)),Y=round(y-22*q+r*(i%2?3:-2)+1.2*sin(t*.5+i*1.7))
   const cyc=(t+i*.9)%5
   if(petit){const h=cyc<2.4&&floor(t*7+i)%2;g.fillRect(x-1,Y-h,1,1);g.fillRect(x,Y,1,1);g.fillRect(x+1,Y-h,1,1);continue}
   AILES[cyc<2.4?floor(t*8+i)%4:1].forEach((l,j)=>[...l].forEach((a,u)=>{if(a==='#')g.fillRect(x+u-2,Y+j,1,1)}))
  }
 }
 function fumees(nom,fx,fy,c,k0){
  repere(fx,fy)
  A.fumees.forEach(([p,x,y,k],i)=>{
   if(p!==nom||x+brutX<-70||x+brutX>brutL+90)return
   for(let j=0;j<9;j++){
    const a=((t*.11+i*.37+j/9)%1),d=(6+20*rafale(t-a*3))*a**1.4
    lueur(x-d+2.4*sin(a*7+j*2+i),y-a*58,3+15*a,c,k*k0*min(1,a*9)*(1-a)**1.3)
   }
  })
 }
 // Vapeur : elle naît chaude, monte sans vent et se défait. x, y, hauteur, force, largeur.
 function vapeurs(){
  A.vapeurs.forEach(([x,y,h,k,l],i)=>{
   if(x+brutX<-40||x+brutX>brutL+40)return
   for(let j=0;j<5;j++){const a=(t*.2+i*.31+j/5)%1;lueur(x+3*sin(a*5+j*2.4+i)*l,y-a*h,(3+9*a)*l*.8,'#fff0dc',k*min(1,a*6)*(1-a)**1.2)}
  })
 }
 // Passants : le buste est peint, les jambes sont prêtées ici. Ils s'arrêtent un instant au bout.
 function passants(){
  const [u,v]=A.plans.gens,im=vImages['p:gens']
  A.passants.forEach(([x,y,w,h,x0,x1,sol,vit],i)=>{
   const L=x1-x0,T=L/vit,P=3,c=(t+i*9.7)%(2*(T+P)),va=c<T+P,q=va?c:c-T-P,marche=q<T,X=round(va?x0+min(q,T)*vit:x1-min(q,T)*vit)
   if(X+brutX<-30||X+brutX>brutL+30)return
   const f=floor(q*vit/4.5)%4,saut=marche&&f%2?1:0,H=h-5,[a,b]=marche?[[-3,2],[-1,0],[2,-3],[0,-1]][f]:[-3,1]
   for(const [d,leve] of [[a,marche&&f===1],[b,marche&&f===3]]){brutRect(X+d,sol-6,2,leve?5:6,'#251a20');brutRect(X+d-(va?0:1),sol-(leve?2:1),3,1,'#251a20')}
   g.save();if(!va){g.translate(2*X+1,0);g.scale(-1,1)}
   g.drawImage(im,x-u,y-v,w,H,X-14,sol-h-saut,w,H);g.restore()
  })
 }
 // Le chat de l'auberge : sur le rebord, il bat de la queue et cligne.
 function chat(x,y){
  if(x+brutX<-20||x+brutX>brutL+20)return
  const c='#251a20',q=sin(t*1.3)>.2?1:0
  brutRect(x,y-5,6,5,c);brutRect(x+5,y-8,4,5,c);brutRect(x+5,y-9,1,1,c);brutRect(x+8,y-9,1,1,c)
  brutRect(x-2,y-1,3,1,c);brutRect(x-3,y-2-q,1,2,c);if(t%4.3>.18)brutRect(x+7,y-7,1,1,'#f7a851')
 }
 function etoffes(){
  for(const [x,y,w,h,c] of A.tissus){
   if(x+brutX<-40||x+brutX>brutL+40)continue
   const v=rafale(t+x*.01)
   // Usés : le bas s'effiloche, un accroc laisse voir le jour, une pièce cousue tient encore.
   const n=((x*37+y*11)%97+97)%97,ty=3+n%max(1,h-9),tx=1+n%max(1,w-3),py_=2+n*5%max(1,h-8),px_=n*3%max(1,w-3)
   for(let j=0;j<h+1;j++){
    const q=j/h,dx=round(-q*q*(1.5+5*v)+q*1.4*sin(t*2.6-j*.33+x))
    if(j<h-2&&!(w>5&&h>11&&j>=ty&&j<ty+2)){brutRect(x+dx,y+j,w,1,c)}
    else for(let i=0;i<w;i++){if(j<h-2?i<tx||i>tx+1:(i*i*3+i*5+n)%5>j-h+2)brutRect(x+dx+i,y+j,1,1,c)}
    if(w>6&&n%3&&j>=py_&&j<py_+4)brutRect(x+dx+px_,y+j,3,1,n%2?'#9b8d80':'#576477')
    if(w>4&&j<h-2){g.globalAlpha=.34;for(let i=1+(x&1);i<w-1;i+=3)brutRect(x+dx+i,y+j,1,1,'#251a20');g.globalAlpha=1}
   }
  }
 }
 function habitants(){
  const [u,v]=A.plans.gens,im=vImages['p:gens']
  for(const [x,y,w,h,q,sx,sy] of A.gens){
   if(sx!==undefined){ // peint à l'écart : le buste respire, les pieds ne bougent pas
    if(x+brutX<-w||x+brutX>brutL)continue
    const d=sin(t*1.7+q)>.35?1:0,b=h>20?9:0
    if(b)g.drawImage(im,sx-u,sy-v+h-b,w,b,x,y+h-b,w,b)
    g.drawImage(im,sx-u,sy-v,w,h-b-(b?0:d),x,y+d,w,h-b-(b?0:d));continue
   }
   if(x+brutX<-w||x+brutX>brutL)continue
   const bas=9,haut=h-bas,d=sin(t*1.7+q)>.35?1:0 // une respiration : le buste descend d'un pixel
   const X=max(x,u),W=min(w-(X-x),im.width-(X-u)),Y=max(y,v),H=haut-(Y-y)
   g.drawImage(im,X-u,Y-v+H,W,bas,X,Y+H,W,bas)
   g.drawImage(im,X-u,Y-v,W,H,X,Y+d,W,H)
  }
 }
 function lumieres(){
  A.feux.forEach(([x,y,r,k],i)=>{
   if(x+brutX<-r*1.3||x+brutX>brutL+r*1.3)return
   const v=r>50?1+.10*sin(t*9.1)+.08*sin(t*14.3+1):1+.05*sin(t*3.1+i)+.04*sin(t*7.3+i*2)
   if(r>12)lueur(x,y,r*1.1,'#ff9a4c',k*.18*v,'screen');lueur(x,y,r*.5,'#ffc27a',k*.26*v,'screen')
  })
  for(const [x,y,q] of A.balises){
   const f=doux(sin(t*1.1+q)*2-.6);brutRect(x,y,1,2,f>.3?'#e06a58':'#7a3f42');lueur(x+.5,y+1,9,'#e0604e',f*.5)
  }
  // Étincelles de la forge.
  for(let i=0;i<7;i++){const a=(t*.55+i*.143)%1;g.globalAlpha=1-a;brutRect(1272+9*sin(i*5.1+floor(t*.55+i*.143)*3)*a-8*a*a,-44-34*a,1,1,'#ffb765')}
  // Le feu de la grande place : des flammes qui bougent, quelques étincelles.
  if(!(804+brutX<-60||804+brutX>brutL+60)){
   for(let i=0;i<5;i++){const h=round(5+3*sin(t*(7+i)+i*2)+(i===2?4:0)-abs(i-2));brutRect(799+i*2,-34-h,2,h,'#e07a38');brutRect(799+i*2,-34-round(h*.6),2,round(h*.6),'#ffd58a')}
   for(let i=0;i<8;i++){const n=t*.4+i/8,a=n%1,q=floor(n)*5+i;g.globalAlpha=(1-a)*min(1,a*8);brutRect(804+8*sin(q*4.3)*a-7*a*a,-42-40*a,1,1,i%3?'#ffb765':'#ffe7a8')}
   g.globalAlpha=1
  }
  // Braises du Grand Poêle : elles montent à travers la passerelle.
  for(let i=0;i<12;i++){const n=t*.27+i/12,a=n%1,q=floor(n)*7+i;g.globalAlpha=(1-a)*min(1,a*8);brutRect(-235+11*sin(q*5.1)+5*sin(a*9+q),44-84*a,1,1,i%3?'#ffb765':'#ffe7a8')}
  g.globalAlpha=1
 }
 // Fenêtres des façades de la place, sur leur propre plan.
 function bourg(){
  const [,,fx,fy]=A.plans.bourg;repere(fx,fy)
  A.feuxBourg.forEach(([x,y,r,k],i)=>lueur(x,y,r*.8,'#ffb468',k*.2*(1+.05*sin(t*2.7+i)),'screen'))
 }
 // La seule lueur du géant : elle vient, elle s'en va, sans rythme sûr.
 function veille(){repere(.03,.02);const f=doux(sin(t*.31)*.8+.5*sin(t*.83+1)-.1);lueur(147.5,-85,17,'#ffcf8f',.2+.5*f,'screen')}
 // Neige : trois profondeurs, chacune glisse avec les plans qu'elle traverse.
 let graine=77
 const hasard=()=>(graine=Math.imul(graine,1664525)+1013904223>>>0)/4294967296
 const flocons=[[90,.55,3,4,.2],[60,.8,5.5,8,.7],[22,1,9,15,1.35]].map(([n,a,vy,vx,f])=>({a,vy,vx,f,p:Array.from({length:n},()=>[hasard()*500,hasard()*290,hasard()*6.3,.8+hasard()*.4])}))
 // La neige s'arrête au sol, et fond avant de toucher la place.
 const sousAbri=(x,y)=>{if(x<-350)return y>0;const n=A.niveaux.find(q=>x<q[1]);return !!n&&y>(n[2]===84?-30-14*sin(x*.05):n[2])}
 function neige(i){
  const {a,vy,vx,f,p}=flocons[i];ecran();const [ox,oy]=brutOrigine({fx:f,fy:f})
  g.fillStyle=i?'#fffaf0':'#fbeedd';g.globalAlpha=a
  const [mx,my]=brutOrigine({fx:1,fy:1})
  for(const [x,y,q,v] of p){
   const X=(((x+ox-souffle(t)*vx*v+1.6*sin(t*.7+q))%500)+500)%500-8,Y=(((y+oy+t*vy*v)%290)+290)%290-8
   if(i&&sousAbri(X-mx,Y-my))continue
   if(X<brutL&&Y<brutH)g.fillRect(round(X*brutK)/brutK,round(Y*brutK)/brutK,1,1)
  }
  g.globalAlpha=1
 }
 function butins(){
  for(const e of ch.elements){
   if(e.type!=='butin'||!['village','arche'].includes(e.lieu)||ch.vus.has(e.id))continue
   const x=round(e.x/2),y=round(e.y/2)
   lueur(x+.5,y-5,13,'#ffc27a',.55+.15*sin(t*2));brutRect(x-2,y-5,5,3,'#251a20');brutRect(x-1,y-6,3,5,'#251a20');brutRect(x-1,y-5,2,1,'#ffe2a0');brutRect(x,y-4,1,1,'#f0a457')
  }
 }
 const arche=scenePeinteArche({A,plan,brume,lueur,repere,ecran,doux,rafale,souffle,rond,rayons,vol,neige})
 // Les lointains du Village, du plus loin au plus proche.
 function lointains(){
 fond();plan('geant');veille();brume(2,.05,.03,-78,120,1.2,.75);plan('couronne');plan('colosses');rayons(.17)
 brume(1,.09,.04,-52,150,2,.8);vol(.1,.05,-62,7,71,20,1,true,'#a8979a')
 plan('cite');brume(2,.2,.1,-44,150,-3,.75);neige(0);arche.oubli(0)
 plan('ruines');brume(1,.4,.26,-34,150,4,.7);vol(.3,.2,-86,5,47,8,-1,false,'#75646a');rayons(.10)
 plan('hameau');fumees('hameau',.4,.3,'#d6ccc6',.4);brume(1,.46,.33,-34,120,3,.42);arche.oubli(1)
 plan('arriere');arche.perdues();fumees('arriere',.52,.4,'#d6c3b6',.5)
 brume(2,.75,.7,-30,150,-5,.34);arche.oubli(2)
 plan('bourg');bourg();plan('tour')
 }
 chRender=()=>{}
 // Si la machine ne suit pas, on peint avec moins de points, une fois pour toutes. Le jeu garde sa vitesse et son cadre.
 let avant=0,moy=16,vues=0
 const rythme=()=>{
  const m=performance.now(),d=m-avant;avant=m
  if(vAllege||d>250){vues=0;moy=16;return}
  moy+=.03*(d-moy);if(++vues>120&&moy>25){vAllege=true;valleeResize();nappes.clear()}
 }
 render=()=>{
  if(!vCapture)rythme()
  renderHud();g.globalAlpha=1;g.imageSmoothingEnabled=false
  if(arche.loin())arche.lointains();else lointains()
  arche.nuage();if(arche.la())arche.derriere()
  plan('village');fumees('village',1,1,'#d9c6b8',.55);repere(1,1);etoffes();habitants();chat(110,-9)
  plan('sol');if(arche.la())arche.devant();repere(1,1);passants();vapeurs();lumieres();butins()
  brutHeroine();repere(1,1);liApres();brutEclaboussure();neige(1);if(arche.la())arche.pres()
  if(arche.loin())arche.voute();else plan('voute')
  neige(2)
  if(ch.noms){repere(1,1);chNoms()}
  ecran();if(ch.voyage){g.globalAlpha=max(0,1-Math.abs(ch.voyage.t-.45)/.45);brutRect(0,0,brutL,brutH,'#f6e8d6');g.globalAlpha=1}
  liVoile();g.setTransform(1,0,0,1,0,0);renderHints()
 }
 window.peint={set t(v){t=v},get t(){return t}}
}
