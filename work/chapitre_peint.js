// ---- Le Village peint · ?vallee&jeu&chapitre&peint ---------------------------------
// Inerte sans « peint ». Les plans viennent de chapitre/peindre_village.py ; ici, on les empile et on fait
// vivre l'air entre eux. Les formes gardent leur gros pixel et glissent au point d'écran ; seuls la brume, les
// lueurs et les rayons sont lisses. Un seul vent, vers la gauche, pousse la neige, les fumées et les étoffes.
const PEINT=CHAPITRE&&VQ.has('peint')
const CP_FIN=3560 // la suite n'est pas encore peinte : on s'arrête ici
function chapitrePeint(){
 if(!PEINT)return
 const A=VDATA.peint,{sin,cos,floor,round,max,min,PI}=Math
 document.title='S1LLAGE • Le Village, première peinture'
 ch.sols.push({l:CP_FIN,r:CP_FIN+80,t:-1400,b:-112,nom:'Fin de la peinture',lieu:'village',pour:'arrête la promenade où la peinture s’arrête',m:'roc'})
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
 function plan(nom){
  const [u,v,fx,fy]=A.plans[nom],im=vImages['p:'+nom];repere(fx,fy)
  const sx=max(0,floor(-brutX-u)),sy=max(0,floor(-brutY-v)),w=min(im.width-sx,brutL+2),h=min(im.height-sy,brutH+2)
  if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,u+sx,v+sy,w,h)
 }
 // Brume : une nappe entre deux plans, accrochée à leur glissement. y : hauteur dans le monde.
 // Elle est lissée une seule fois, à la taille de l'écran, puis posée point pour point : trois fois moins cher.
 const nappes=new Map()
 function nappe(n,h){
  const cle=n+'/'+h,L=round(512*brutK)+1,H=round(h*brutK)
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
  d.addColorStop(0,A.ciel[0]);d.addColorStop(.34,'#cbdadd');d.addColorStop(.62,A.ciel[1]);d.addColorStop(1,'#d3e0e1')
  m.fillStyle=d;m.fillRect(0,0,brutL,brutH)
  for(const [r,c,k] of [[170,'#f4f2e2',.62],[74,'#fbf8ea',.75]]){m.globalAlpha=k;m.drawImage(rond(c),ox+15-r,oy-80-r,2*r,2*r)}
  m.globalAlpha=1
  ecran();g.imageSmoothingEnabled=true;g.drawImage(ciel,0,0,brutL,brutH);g.imageSmoothingEnabled=false
 }
 // Rayons : quelques colonnes de jour, presque rien, qui naissent et s'éteignent.
 const RAYONS=[[40,14,11,0],[118,26,17,4],[196,9,13,8],[262,34,23,2],[338,16,15,11],[430,24,19,6]]
 function rayons(k){
  ecran()
  for(const [x,w,duree,g0] of RAYONS){
   const f=max(0,sin((t+g0)/duree*2*PI))**2*k;if(f<.004)continue
   const X=(((x-cam*.1)%520)+520)%520-60,d=g.createLinearGradient(0,0,0,brutH)
   d.addColorStop(0,'#fbfaf0');d.addColorStop(.55,'#fbfaf0c0');d.addColorStop(1,'#fbfaf000')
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
 function etoffes(){
  for(const [x,y,w,h,c] of A.tissus){
   if(x+brutX<-40||x+brutX>brutL+40)continue
   const v=rafale(t+x*.01)
   for(let j=0;j<h;j++){
    const q=j/h,dx=round(-q*q*(1.5+5*v)+q*1.4*sin(t*2.6-j*.33+x)),manque=j>h-4?(j*7+x)%3:0
    brutRect(x+dx,y+j,w-manque,1,c)
    if(w>4){g.globalAlpha=.34;for(let i=1+(x&1);i<w-1;i+=3)brutRect(x+dx+i,y+j,1,1,'#14141d');g.globalAlpha=1}
   }
  }
 }
 function habitants(){
  const [u,v]=A.plans.gens,im=vImages['p:gens']
  for(const [x,y,w,h,q] of A.gens){
   if(x+brutX<-w||x+brutX>brutL)continue
   const bas=9,haut=h-bas,d=sin(t*1.7+q)>.35?1:0 // une respiration : le buste descend d'un pixel
   const X=max(x,u),W=min(w-(X-x),im.width-(X-u)),Y=max(y,v),H=haut-(Y-y)
   g.drawImage(im,X-u,Y-v+H,W,bas,X,Y+H,W,bas)
   g.drawImage(im,X-u,Y-v,W,H,X,Y+d,W,H)
  }
 }
 function lumieres(){
  A.feux.forEach(([x,y,r,k],i)=>{
   const v=r>50?1+.10*sin(t*9.1)+.08*sin(t*14.3+1):1+.05*sin(t*3.1+i)+.04*sin(t*7.3+i*2)
   lueur(x,y,r*1.25,'#ff9a4c',k*.34*v,'screen');lueur(x,y,r*.5,'#ffc27a',k*.3*v,'screen')
  })
  for(const [x,y,q] of A.balises){
   const f=doux(sin(t*1.1+q)*2-.6);brutRect(x,y,1,2,f>.3?'#e06a58':'#7a3f42');lueur(x+.5,y+1,9,'#e0604e',f*.5)
  }
  // Étincelles de la forge.
  for(let i=0;i<7;i++){const a=(t*.55+i*.143)%1;g.globalAlpha=1-a;brutRect(792+9*sin(i*5.1+floor(t*.55+i*.143)*3)*a-8*a*a,-44-34*a,1,1,'#ffb765')}
  g.globalAlpha=1
 }
 // Neige : trois profondeurs, chacune glisse avec les plans qu'elle traverse.
 let graine=77
 const hasard=()=>(graine=Math.imul(graine,1664525)+1013904223>>>0)/4294967296
 const flocons=[[90,.55,3,4,.2],[60,.8,5.5,8,.7],[22,1,9,15,1.35]].map(([n,a,vy,vx,f])=>({a,vy,vx,f,p:Array.from({length:n},()=>[hasard()*500,hasard()*290,hasard()*6.3,.8+hasard()*.4])}))
 function neige(i){
  const {a,vy,vx,f,p}=flocons[i];ecran();const [ox,oy]=brutOrigine({fx:f,fy:f})
  g.fillStyle=i?'#ffffff':'#f4f8f7';g.globalAlpha=a
  for(const [x,y,q,v] of p){
   const X=(((x+ox-souffle(t)*vx*v+1.6*sin(t*.7+q))%500)+500)%500-8,Y=(((y+oy+t*vy*v)%290)+290)%290-8
   if(X<brutL&&Y<brutH)g.fillRect(round(X*brutK)/brutK,round(Y*brutK)/brutK,1,1)
  }
  g.globalAlpha=1
 }
 function butins(){
  for(const e of ch.elements){
   if(e.type!=='butin'||e.lieu!=='village'||ch.vus.has(e.id))continue
   const x=round(e.x/2),y=round(e.y/2)
   lueur(x+.5,y-5,13,'#ffc27a',.55+.15*sin(t*2));brutRect(x-2,y-5,5,3,'#1b1c27');brutRect(x-1,y-6,3,5,'#1b1c27');brutRect(x-1,y-5,2,1,'#ffe2a0');brutRect(x,y-4,1,1,'#f0a457')
  }
 }
 chRender=()=>{}
 render=()=>{
  renderHud();g.globalAlpha=1;g.imageSmoothingEnabled=false
  fond();plan('couronne');plan('colosses');rayons(.17)
  brume(1,.09,.04,-20,150,2,.7);vol(.1,.05,-62,7,71,20,1,true,'#8fa3ad')
  plan('cite');brume(2,.2,.1,-22,150,-3,.72);neige(0)
  plan('ruines');brume(1,.4,.26,-14,150,4,.66);vol(.3,.2,-86,5,47,8,-1,false,'#5b6b78');rayons(.10)
  plan('arriere');fumees('arriere',.52,.4,'#a3b3bb',.42)
  brume(2,.75,.7,-6,150,-5,.55)
  plan('tour');brume(1,1,1,-34,120,6,.22)
  plan('village');fumees('village',1,1,'#9babb4',.5);repere(1,1);etoffes();habitants()
  plan('sol');repere(1,1);lumieres();butins()
  brutHeroine();repere(1,1);brutEclaboussure();neige(1)
  brume(2,1.15,1.1,44,130,9,.4)
  plan('devant');plan('voute');neige(2)
  if(ch.noms){repere(1,1);chNoms()}
  ecran();if(ch.voyage){g.globalAlpha=max(0,1-Math.abs(ch.voyage.t-.45)/.45);brutRect(0,0,brutL,brutH,'#e2eae7');g.globalAlpha=1}
  g.setTransform(1,0,0,1,0,0);renderHints()
 }
 window.peint={set t(v){t=v},get t(){return t}}
}
