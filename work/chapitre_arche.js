// ---- L'Arche peinte · suite du Village (?vallee&jeu&chapitre&peint) ------------------
// Les plans viennent de chapitre/peindre_arche.py. « o » apporte les outils de chapitre_peint.js : même gros pixel,
// même vent, même brume. Ici tout est froid et vaste ; l'ambre est rare et signale ce que les anciens ont laissé allumé.
function scenePeinteArche(o){
 const {A,plan,brume,lueur,repere,ecran,doux,rafale,souffle,rond,rayons,vol,neige}=o,B=A.arche,{sin,cos,floor,round,max,min,abs,PI}=Math
 const AXE=3965,temps=()=>window.peint.t,milieu=()=>cam/2
 // Dans l'axe, les arches s'emboîtent : le jour s'ouvre un peu, puis se referme.
 const axe=()=>Math.exp(-(((milieu()-AXE)/85)**2))
 let ciel=null
 function fond(){
  if(!ciel||ciel.width!==brutL||ciel.height!==brutH)ciel=chToile(brutL,brutH)
  const m=ciel.getContext('2d'),d=m.createLinearGradient(0,0,0,brutH),[ox,oy]=brutOrigine({fx:.06,fy:.02}),x=ox+round(.06*AXE),y=oy-119-2+66,k=axe()
  d.addColorStop(0,'#93a9b2');d.addColorStop(.34,'#b9c8ca');d.addColorStop(.68,'#dbe2de');d.addColorStop(1,'#dfe6e3')
  m.globalAlpha=1;m.fillStyle=d;m.fillRect(0,0,brutL,brutH)
  for(const [r,c,a] of [[210,'#e9ebe0',.62+.14*k],[96,'#f6f3e4',.6+.25*k]]){m.globalAlpha=a;m.drawImage(rond(c),x-r,y-r,2*r,2*r)}
  m.globalAlpha=1;ecran();g.imageSmoothingEnabled=true;g.drawImage(ciel,0,0,brutL,brutH);g.imageSmoothingEnabled=false
 }
 function lointains(){
  const k=axe()
  if(milieu()<NAIT)return // tout est blanc : rien à peindre derrière
  fond();plan('a_couronne');brume(3,.08,.03,-96,120,1.2,.7);plan('a_loin');brume(4,.12,.05,-92,130,-1.6,.55)
  plan('a_trois');rayons(.12+.12*k,'#fbf6e2');vol(.17,.07,-120,9,83,30,-1,true,'#8197a0');brume(3,.18,.08,-66,130,2,.72)
  plan('a_cite');brume(4,.24,.1,-60,130,2.6,.6);neige(0);voile(naitre(130,480))
  plan('a_deux');brume(3,.36,.18,-44,130,-3,.62);vol(.42,.22,-112,5,59,12,1,false,'#5d747f');voile(naitre(60,410))
  plan('a_une');lueurs('a_une');brume(4,.58,.36,-26,130,4,.6)
  plan('a_proche');brume(3,.84,.7,2,130,-5,.5);voile(naitre(0,360))
 }
 function lueurs(nom){
  const [,,fx,fy]=B.plans[nom],t=temps();repere(fx,fy)
  B.feux.forEach(([n,x,y,r,k],i)=>{
   if(n!==nom||x+brutX<-r*2||x+brutX>brutL+r*2)return
   const v=.8+.2*sin(t*.9+i*1.9)+.05*sin(t*5.3+i);lueur(x,y,r*1.5,'#e8963f',k*.16*v,'screen');lueur(x,y,r*.6,'#ffcf8a',k*.34*v,'screen')
  })
 }
 function herbes(){
  const t=temps(),c=['#1c2a2b','#46585a']
  for(const [x,y,h,q] of B.herbes){
   if(x+brutX<-12||x+brutX>brutL+12)continue
   const v=rafale(t+x*.012)
   for(let j=0;j<h;j++){const a=j/h;brutRect(x-round(a*a*(1.5+4.5*v)*h/7+a*.8*sin(t*3.1+x)),y-1-j,1,1,j>h-2&&q?'#c3d0cf':c[q])}
  }
 }
 // Le vent arrache la neige du bord de la chaussée : de longs filets bas, qui s'effacent.
 function poudrerie(){
  const t=temps(),v=rafale(t)
  for(let i=0;i<40;i++){
   const n=(t*.21+i/40)%1,q=floor(t*.21+i/40)*40+i,x0=((q*197.3)%2560)+2140,x=round(x0-n*(50+60*v)),s=B.niveaux.find(p=>x0<p[1]);if(!s||x<s[0]||x+brutX<-30||x+brutX>brutL+30)continue
   g.globalAlpha=.6*v*min(1,n*6)*(1-n);const l=8+q%15;for(let u=0;u<l;u+=1)if((u*7+q)%4)brutRect(x+u,s[2]-1-round(5*n+1.4*sin(u*.3+q+t*2)),1,1,'#eef3f0')
  }
  g.globalAlpha=1
 }
 // Des grains se détachent de l'Arche, longtemps après : elle tombe encore.
 function poussiere(){
  const t=temps()
  for(const [x,y,d,p] of [[3916,-262,11,0],[4085,-300,17,6],[4172,-240,14,3]]){
   const a=(t+p)%d;if(a>2.6)continue
   for(let i=0;i<9;i++){const b=a-i*.09;if(b<0||b>1.6)continue;g.globalAlpha=.7*(1-b/1.6);brutRect(x+(i*5)%7-3-2*b,y+46*b*b+(i*3)%5,1,1,'#7d949b')}
  }
  g.globalAlpha=1
 }
 // La machine de la rive : elle fait encore sa ronde, une lanterne basse, de la neige sur le dos.
 function machine(){
  const t=temps(),[u0,v0]=B.plans.a_bete,im=vImages['p:a_bete']
  for(const e of ch.ennemis){
   if(e.lieu!=='arche')continue
   const large=e.r-e.l,T=2*large/34,u=((ch.t+e.l)%T)/T,k=u<.5?2*u:2-2*u,sens=u<.5?1:-1,x=(e.l+large*k)/2,y=e.y/2
   if(!brutVu(x,50))continue
   const [bx,by]=[brutX,brutY],pas=large*k/2/9,saut=sin(pas*2*PI)>.4?1:0
   brutPoser(bx+round(x),by+y);g.scale(sens,1)
   for(const [px,d,c] of [[-13,.5,'#1b272f'],[-3,.0,'#1b272f'],[8,.5,'#1b272f'],[-10,0,'#2f414c'],[1,.5,'#2f414c'],[11,0,'#2f414c']]){ // six pattes à deux segments
    const q=(((pas*sens+d)%1)+1)%1,av=q<.6?3-q*10:-3+(q-.6)*15,lv=q<.6?0:round(3*sin((q-.6)/.4*PI)),fx=round(px+av),gy=-9-saut
    for(let j=0;j<5;j++)brutRect(round(px+(px>0?1:-1)*j*.6),gy+j,2,1,c)
    const gx=round(px+(px>0?3:-3)),n=max(2,4-lv);for(let j=0;j<=n;j++)brutRect(round(gx+(fx-gx)*j/n),-4+j,j===n?2:1,1,c)
   }
   g.drawImage(im,u0,v0-saut)
   g.globalAlpha=1;brutPoser(bx,by)
   const oy=y-19-saut,f=.75+.25*sin(t*2.1);lueur(x+sens*21,oy+2,20,'#e8a552',.34*f,'screen');lueur(x+sens*25,y-2,15,'#ffcf8a',.2*f,'screen')
  }
 }
 // Le pont, de 2124 à 3540 : le Village s'efface du plus loin au plus proche, le milieu est blanc, et vers les trois quarts
 // les ruines naissent, les plus proches d'abord. On ne voit jamais les deux mondes à la fois.
 const MILIEU=2832,NAIT=3050
 const perdre=(a,b)=>doux((milieu()-a)/(b-a)),naitre=(a,b)=>1-doux((milieu()-NAIT-a)/(b-a))
 function voile(k){
  if(k<.004)return
  const q=doux((milieu()-2250)/480),t=(a,b)=>round(a+(b-a)*q);ecran();g.globalAlpha=min(1,k)
  g.fillStyle=`rgb(${t(233,226)},${t(226,233)},${t(216,231)})`;g.fillRect(0,0,brutL,brutH);g.globalAlpha=1
 }
 const oublis=[[2130,2560],[2200,2700],[2330,MILIEU]]
 // Dans le blanc, l'air garde du mouvement : de grandes nappes lentes, derrière elle puis, plus fines, devant.
 const blanc=()=>perdre(2350,2780)*(1-doux((milieu()-NAIT-60)/330))
 function nuage(){
  const k=blanc();if(k<.004)return
  if(milieu()>=MILIEU&&milieu()<NAIT)voile(1)
  brume(3,.35,.3,-150,150,5,.7*k);brume(4,.6,.5,-70,150,-6,.75*k);brume(3,.9,.8,-10,150,8,.8*k)
 }
 // Devant : la brume monte du vide et avale les piles. Le tablier, lui, reste net.
 function pres(){
  const k=blanc();if(k<.004)return
  ecran();const y=brutOrigine({fx:1,fy:1})[1]-32,d=g.createLinearGradient(0,y,0,y+74);d.addColorStop(0,'#e2e9e700');d.addColorStop(.45,'#e2e9e7a8');d.addColorStop(1,'#e2e9e7')
  g.globalAlpha=k;g.fillStyle=d;g.fillRect(0,y,brutL,max(0,brutH-y));g.globalAlpha=1
  brume(4,1.1,1,-46,110,-14,.55*k)
 }
 return {
  loin:()=>milieu()>=MILIEU,oubli:i=>voile(perdre(...oublis[i])),perdues(){plan('a_perdues')},pres,la:()=>milieu()>1900,lointains,nuage,
  derriere(){plan('a_ruine');lueurs('a_ruine');brume(4,1,1,-190,130,7,.34)},
  devant(){plan('a_sol');lueurs('a_sol');repere(1,1);herbes();poudrerie();poussiere();if(!liMachine(lueur))machine()},
  voute(){plan('a_voute')},
 }
}
