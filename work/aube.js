// Le décor du menu : les plans peints par vallee/calques.py, et tout ce qui vit entre eux.
// Un seul vent (de droite à gauche, avec des rafales lentes) pousse la cape, la neige, les brumes et les câbles.
// Unités : pixels du jeu, comptés depuis le cadre d'origine (320 × 180), autour duquel l'image s'étend. Les formes gardent leur gros pixel, mais glissent au pixel de l'écran : rien ne saute.
// k : points par pixel. l, h : taille de l'image. mx, my : ce qu'elle montre à gauche et au-dessus du cadre d'origine.
function aubeMenu(canvas,{k=6,l=320,h=180,mx=0,my=0}={}){
 const A=VDATA.aube,L=320,H=180,MX=80,MY=54,{sin,cos,floor,round,max,min,PI}=Math
 canvas.width=l*k;canvas.height=h*k
 const c=canvas.getContext('2d',{alpha:false})
 c.translate(mx*k,my*k)
 const toile=(w,h)=>{const t=document.createElement('canvas');t.width=w;t.height=h;return [t,t.getContext('2d')]}
 const doux=q=>(q=min(1,max(0,q)),q*q*(3-2*q))
 const rafale=t=>.5+.3*sin(t*.23)+.2*sin(t*.57+1.3)
 const souffle=t=>.5*t-1.3*cos(t*.23)-.35*cos(t*.57+1.3)                // chemin parcouru par le vent : jamais d'à-coup
 const plans=Object.fromEntries(Object.entries(A.calques).map(([n,[x,y]])=>{
  const im=vImages['a:'+n],[t,g]=toile(round(im.naturalWidth*k/6),round(im.naturalHeight*k/6))
  g.imageSmoothingQuality='high';g.drawImage(im,0,0,t.width,t.height)
  return [n,()=>c.drawImage(t,x*k,y*k)]
 }))
 const px=(x,y,w=1,h=1)=>c.fillRect(round(x*k),round(y*k),w*k,h*k)
 function lueur(x,y,r,couleur,force){
  if(force<=.004)return
  const g=c.createRadialGradient(x*k,y*k,0,x*k,y*k,r*k)
  for(let i=0;i<=5;i++)g.addColorStop(i/5,couleur+round(255*min(1,force)*(1-doux(i/5))).toString(16).padStart(2,'0'))
  c.fillStyle=g;c.fillRect((x-r)*k,(y-r)*k,2*r*k,2*r*k)
 }
 // Bruit doux, périodique en x : `tour` cases de large.
 function bruit(tour,haut,tailles,g){
  let s=g*7919+17
  const h=()=>(s=Math.imul(s,1103515245)+12345>>>0)/2147483648-1
  const o=new Float32Array(tour*haut),f=q=>q*q*(3-2*q)
  for(const [lx,ly,poids] of tailles){
   const n=tour/lx,t=Float32Array.from({length:n*(floor(haut/ly)+2)},h)
   for(let y=0;y<haut;y++)for(let x=0;x<tour;x++){
    const i=floor(x/lx),j=floor(y/ly),a=f(x/lx-i),b=f(y/ly-j),z=(q,r)=>t[r*n+q%n]
    o[y*tour+x]+=poids*((z(i,j)*(1-a)+z(i+1,j)*a)*(1-b)+(z(i,j+1)*(1-a)+z(i+1,j+1)*a)*b)
   }
  }
  return o
 }

 // Brumes : transparentes et lisses, une case pour deux pixels, étirée en douceur.
 const TOUR=320,VENT={antennes:.7,souffle:-.5,tours:1.2,colosse:1.7,sol:2.6,epave:4.2}
 const brumes=Object.fromEntries(Object.entries(A.brumes).map(([nom,[haut,bas,force,g]])=>{
  const y0=floor(haut-.3*(bas-haut)),h=Math.ceil((H-y0)/2)+3,w=TOUR+L/2+MX+2,fond=h+20,[t,q]=toile(w,fond)
  const n=bruit(TOUR,h,[[40,8,.32],[16,4,.22],[8,2,.12]],g),d=q.createImageData(w,fond)
  // Au-delà du cadre d'origine, la brume se prolonge en miroir : au-dedans, rien ne change.
  for(let y=0,i=0;y<fond;y++)for(let x=0;x<w;x++,i+=4){
   d.data[i]=230;d.data[i+1]=205;d.data[i+2]=187
   d.data[i+3]=255*force*doux((y0+y*2-haut)/(bas-haut)-.6*(.2-n[(y<h?y:2*h-2-y)*TOUR+(x+TOUR-MX/2)%TOUR]))
  }
  q.putImageData(d,0,0)
  return [nom,temps=>{
   const x=(((souffle(temps)*2*VENT[nom])%640)+640)%640
   c.imageSmoothingEnabled=true
   c.drawImage(t,-(x+MX)*k,(y0+.9*sin(temps*.17+g)-.9)*k,w*2*k,fond*2*k)
   c.imageSmoothingEnabled=false
  }]
 }))

 // Soleil : les nuages fins passent devant lui, coupés au rond de pixels.
 const [ax,ay]=A.astre,R=33,NU=544,[bandes,nb]=toile(NU+R*2+2,R)
 {
  const n=bruit(NU,R,[[34,1,1]],23)
  nb.fillStyle='#ffe3bd'
  for(let y=1;y<R;y++)for(let x=0;x<bandes.width;x++)if(n[y*NU+x%NU]> .5)nb.fillRect(x,y,1,1)
 }
 const [rond,rg]=toile(R*2*k,R*k),[disque,dg]=toile(R*2,R)
 for(let y=0;y<R;y++)for(let x=0;x<R*2;x++)if(Math.hypot(x-R,y)<R-1)dg.fillRect(x,y,1,1)
 rg.imageSmoothingEnabled=false
 function nuages(t){
  rg.globalCompositeOperation='copy'
  rg.drawImage(bandes,-round(((t*.55)%NU)*k),0,bandes.width*k,R*k)
  rg.globalCompositeOperation='destination-in'
  rg.drawImage(disque,0,0,R*2*k,R*k)
  c.globalAlpha=.72;c.drawImage(rond,(ax-R)*k,ay*k);c.globalAlpha=1
 }

 // Oiseaux : trois tailles pour trois distances. Quelques battements, puis ils planent.
 const VOL=1.3                                                          // allure de tous les oiseaux, réglée par Raph
 const AILES={
  1:['#.#/.#.','###/...','.#./#.#','###/...','#.#/.#.'],
  2:['#...#/.#.#./..#..','##.##/..#../.....','..#../.#.#./#...#','##.##/..#../.....','##.##/..#../.....'],
  3:['.#.....#./..#...#../...###...','','...###.../..#...#../.#.....#.','........./####.####/...###...']
 }
 AILES[3][1]=AILES[3][4]=AILES[3][3]
 const formes=Object.fromEntries(Object.entries(AILES).map(([n,f])=>[n,f.map(s=>s.split('/').flatMap((l,y)=>[...l].flatMap((q,x)=>q==='#'?[[x-(l.length>>1),y]]:[])))]))
 function oiseau(t,x,y,taille,g){
  if(x<-12-mx||x>l-mx+12)return
  const cycle=(t+g*3.7)%(5+g%3),bat=cycle<2.6
  for(const [i,j] of formes[taille][bat?floor(cycle*(taille===3?6:8))%4:4])px(x+i,y+j)
 }
 function volee(t,{n,duree,pause,depart,y,pente,sens,taille,ecart,couleur}){
  t*=VOL
  const large=n*ecart,trajet=L+large+20,plus=(MX+12)/trajet,q0=(t+depart)%(duree+pause)
  c.fillStyle=couleur
  // Même route et même heure qu'à l'origine, commencée plus tôt et finie plus tard.
  for(const j of [-1,0,1])for(let i=0,q=(q0+j*(duree+pause))/duree,x=sens>0?-10+q*trajet:L+10-q*trajet;i<n&&q>-plus&&q<1+plus;i++){
   const r=i+1>>1,cote=i%2?1:-.55                                       // un V inégal, comme un vrai vol
   oiseau(t,x-sens*r*ecart+1.2*sin(t*.4+i*2),y+pente*q+r*cote*ecart*.42+1.1*sin(t*.55+i*1.7),taille,i)
  }
 }
 // Ceux-là tournent autour de la grande tour : devant, puis derrière.
 function ronde(t,devant){
  t*=VOL
  for(let i=0;i<5;i++){
   const a=t*.15+i*.38+.2*sin(t*.11+i),z=sin(a)
   if(z>0!==devant)continue
   c.fillStyle=devant?'#3d3f50c4':'#77778799'
   oiseau(t,92+(44+i*2.5)*cos(a),48+i*2.4+6*z+1.5*sin(t*.3+i),1,i)
  }
 }

 // Neige : trois profondeurs, le même vent.
 let graine=77
 const hasard=()=>(graine=Math.imul(graine,1664525)+1013904223>>>0)/4294967296
 const flocons=[[70,.34,2.1,3.2],[52,.6,3.6,6],[30,.9,5.6,10]].map(([n,a,vy,vx])=>({a,vy,vx,f:Array.from({length:n},()=>[hasard()*330,hasard()*190,hasard()*6.3,.8+hasard()*.4])}))
 function neige(t,i){
  const {a,vy,vx,f}=flocons[i],s=souffle(t)*vx
  c.fillStyle='#ffffff';c.globalAlpha=a
  for(const [x,y,g,v] of f){
   const X=(((x-s*v+1.6*sin(t*.7+g))%330)+330)%330-5,Y=(y+t*vy*v)%190-5
   for(const u of [X-330,X,X+330])if(u>-mx-1&&u<l-mx)for(const w of [Y-190,Y,Y+190])if(w>-my-1&&w<h-my)px(u,w)
  }
  c.globalAlpha=1
 }

 // La voyageuse : le corps ne bouge pas. Une onde court dans la cape et les cheveux, colonne par colonne.
 // La cape est un pan uni, dessiné depuis l'épaule : seul son bord du haut prend la lumière.
 const corps=A.voyageuse.flatMap((l,y)=>[...l].flatMap((q,x)=>q==='.'||y>9&&x<18&&'DE'.includes(q)?[]:
  [{x,y,c:A.couleurs[x===18&&y>9&&q==='D'?'E':q],tif:y<9&&x<17&&'AH'.includes(q)}]))
 const PAN=17
 function cape(t,v){
  for(let i=0;i<PAN;i++){
   const u=i/(PAN-1),a=1.7*u**.8*(.55+.9*v),leve=(v-.5)*3*u,f=i*.38-t*4,coin=i===PAN-1?1:0
   const haut=round(11+1.5*u+a*sin(f)-leve)+coin,bas=round(18-1.5*u*u+a*sin(f-.55)-leve)-coin
   c.fillStyle=A.couleurs.E;px(122-i,113+haut,1,bas-haut+1)
   c.fillStyle=A.couleurs.D;px(122-i,113+haut)
  }
 }
 function voyageuse(t){
  const v=rafale(t)
  cape(t,v)
  for(const p of corps){
   const a=p.tif?(17-p.x)/8:0,dy=a*(.4+.7*v)*sin((17-p.x)*.55-t*3.7+1)
   c.fillStyle=p.c
   px(105+p.x,113+p.y+round(dy))
  }
 }
 function cables(t){
  c.fillStyle='#0d1020'
  A.cables.forEach(([a,b,creux,de,ab],i)=>{                               // de, ab : la même courbe, prolongée hors du cadre d'origine
   const s=creux+(.4+rafale(t))*.9*sin(t*.8+i*1.9),n=round(2.2*Math.hypot(b[0]-a[0],b[1]-a[1]))
   for(let j=Math.ceil(n*de);j<=n*ab;j++){const q=j/n;px(round(a[0]+(b[0]-a[0])*q),round(a[1]+(b[1]-a[1])*q+4*s*q*(1-q)))}
  })
 }

 // Signaux : quelques balises oubliées répondent encore, chacune à son rythme.
 const BALISES=[[270,29,6.5,0,'#ffb161'],[210,83,9,2.5,'#ffb161'],[133,64,11,6,'#e8f4ff'],[259,62,8,4.4,'#ffb161']]
 function balises(t){
  for(const [x,y,periode,g,couleur] of BALISES){
   const q=(t+g)%periode,f=q<1.6?sin(q/1.6*PI)**2:0
   if(!f)continue
   lueur(x+.5,y+.5,5,couleur,f*.6)
   c.globalAlpha=f;c.fillStyle='#fff0c4';px(x,y);c.globalAlpha=1
  }
 }
 const FENETRES=[[74,60],[77,60],[80,60],[80,64],[108,96],[111,96]]
 function fenetres(t){
  lueur(78.5,64.5,3.2,'#ffb161',.6+.08*sin(t*2.3)+.05*sin(t*5.1))
  c.fillStyle='#fff0c4';c.globalAlpha=.8;px(78,64);c.globalAlpha=1
  FENETRES.forEach(([x,y],i)=>{
   const f=doux((sin(t*.09+i*2.4)-.45)*5)*.75
   if(!f)return
   lueur(x+.5,y+1,2.6,'#ffb161',f*.5)
   c.globalAlpha=f;c.fillStyle='#ffdf9f';px(x,y,1,2);c.globalAlpha=1
  })
 }
 const LAMPE=53
 function lanterne(t){
  const v=1+.07*sin(t*3.1)+.05*sin(t*7.3+1)-.06*rafale(t)
  c.save();c.beginPath();c.rect(-MX*k,144*k,(133+MX)*k,80*k);c.clip()           // elle éclaire la pierre, sous elle
  c.translate(LAMPE*k,143*k);c.scale(2.4,1)
  const g=c.createRadialGradient(0,0,0,0,0,19*k)
  for(let i=0;i<=5;i++)g.addColorStop(i/5,'#a8582c'+round(255*.42*v*(1-doux(i/5))).toString(16).padStart(2,'0'))
  c.fillStyle=g;c.fillRect(-60*k,0,120*k,40*k);c.restore()
  c.fillStyle='#0b1322';px(LAMPE,128,1,15)
  lueur(LAMPE+.5,127.5,9.5,'#ffb161',.78*v)
  c.fillStyle='#fff0c4';px(LAMPE,127)
  for(let i=0;i<3;i++){                                                 // une étincelle s'échappe, de temps en temps
   const q=((t+i*3.4)%10.2)/2.4
   if(q>1)continue
   c.globalAlpha=(1-q)*.9;c.fillStyle='#ffb161'
   px(LAMPE-q*(5+9*rafale(t-q*2.4))+1.5*sin(q*7+i),126-q*15);c.globalAlpha=1
  }
 }
 // Des miettes de roche tombent encore dans le vide.
 const MIETTES=[[120,157,13,1],[139,146,17,6],[91,24,19,11],[101,166,23,15]]
 function miettes(t){
  c.fillStyle='#0d1020'
  for(const [x,y,periode,g] of MIETTES){
   const q=(t+g)%periode
   if(q<2.2)px(x,y+34*q*q),q>.25&&px(x+2,y-3+34*(q-.25)**2)
  }
 }

 // titre : 0 caché, 1 présent.
 return (t,titre=1)=>{
  c.globalAlpha=1;c.imageSmoothingEnabled=false
  plans.ciel()
  c.globalAlpha=.8+.2*sin(t*.31);plans.rayons();c.globalAlpha=1
  nuages(t)
  lueur(ax,ay,78,'#fff3d8',.13*(.5+.5*sin(t*.42)))
  {
   const q=(t+9)%19/6                                                   // une lumière fait le tour de l'anneau
   if(q<1){const a=(146+252*q)*PI/180;lueur(ax+.5+41.5*cos(a),ay+.5+41.5*sin(a),7,'#fffaf0',.8*sin(q*PI))}
  }
  plans.antennes();brumes.antennes(t)
  plans.souffle();brumes.souffle(t)
  volee(t,{n:6,duree:58,pause:9,depart:20,y:52,pente:-16,sens:1,taille:1,ecart:6,couleur:'#5f5564d0'})
  plans.tours();brumes.tours(t)
  neige(t,0);ronde(t,false)
  plans.colosse()
  brumes.colosse(t);fenetres(t);balises(t);ronde(t,true)
  volee(t,{n:5,duree:34,pause:21,depart:45,y:30,pente:14,sens:-1,taille:2,ecart:11,couleur:'#454555d0'})
  brumes.sol(t)
  if(titre>0){
   c.globalAlpha=titre;plans.titre();c.globalAlpha=1
   const f=(.5+.5*sin(t*.9))*titre                                      // le soleil du A respire, son reflet aussi
   lueur(222.2,150.3,8,'#ffb161',.30*f)
   c.save();c.translate(222*k,161.2*k);c.scale(3.2,1);c.translate(-222*k,-161.2*k);lueur(222,161.2,4.5,'#ffc98a',.45*f);c.restore()
  }
  neige(t,1)
  volee(t,{n:2,duree:15,pause:49,depart:44,y:104,pente:-46,sens:1,taille:3,ecart:17,couleur:'#262839'})
  plans.epave();brumes.epave(t);miettes(t)
  cables(t);plans.cadre()
  lanterne(t);voyageuse(t);neige(t,2)
 }
}
