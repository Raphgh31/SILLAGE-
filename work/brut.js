
// ---- Vallée des Dormeurs · vue E, 320 × 180 --------------------------------------
// Le monde et ses mesures ne changent pas : un pixel de cette image vaut deux unités
// du moteur (scale = ½). Tout ce fichier compte en pixels de l'image, donc en unités
// divisées par deux. Décor peint par work/vallee/peindre320.py.
const B=()=>VDATA.brut
function brutRect(x,y,w,h,c){g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.max(1,Math.round(w)),Math.max(1,Math.round(h)))}
function brutOrigine(p){return [Math.round(160-cam*p.fx/2),Math.round(101-base*p.fy/2)]}
function brutPlan(nom){
 const p=B().plans[nom],im=vImages['e:'+nom],[cx,cy]=brutOrigine(p),x=cx+p.u,y=cy+p.v
 if(p.haut&&y>0){g.fillStyle=p.haut;g.fillRect(0,0,320,y)}
 const sx=Math.max(0,-x),sy=Math.max(0,-y),w=Math.min(p.w-sx,320-x-sx),h=Math.min(p.h-sy,180-y-sy)
 if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,x+sx,y+sy,w,h)
 if(p.bas&&y+p.h<180){g.fillStyle=p.bas;g.fillRect(0,y+p.h,320,180)}
}
// ---- Héroïne à demi-grain ----
// La pose de repos est dessinée à la main (heroine_petite.py). Les autres sont
// réduites par vote en attendant d'être reprises une à une.
const brutPoses=[new Map(),new Map()]
let brutTeintes=null
function brutVote(cell){
 const s=cell.getContext('2d').getImageData(0,0,160,112).data,out=new Uint32Array(80*56)
 const lire=(x,y)=>{
  if(x<0||y<0||x>159||y>111)return 0
  const i=(y*160+x)*4
  return s[i+3]<128?0:(s[i]<<16|s[i+1]<<8|s[i+2])+16777216
 }
 // La peau et la ceinture sont fines : elles comptent un peu plus que l'étoffe.
 const fins=new Set([0xfbe4db,0xd5afa1].map(k=>everydayPalette.get(k)+16777216))
 for(let y=0;y<56;y++)for(let x=0;x<80;x++){
  const voix=new Map()
  let plein=0
  for(let v=-1;v<3;v++)for(let u=-1;u<3;u++){
   const centre=(u===0||u===1)&&(v===0||v===1),c=lire(x*2+u,y*2+v),k=centre?4:1
   if(centre&&c)plein++
   if(c)voix.set(c,(voix.get(c)||0)+k*(fins.has(c)?1.35:1))
  }
  if(plein<2)continue
  let n=0
  for(const [c,k] of voix)if(k>n){n=k;out[y*80+x]=c}
 }
 // Un pixel seul de sa couleur, entouré d'une autre, n'est que du bruit.
 const net=out.slice()
 for(let y=1;y<55;y++)for(let x=1;x<79;x++){
  const i=y*80+x,c=out[i],v=[out[i-1],out[i+1],out[i-80],out[i+80]]
  if(v.includes(c)||[out[i-81],out[i-79],out[i+79],out[i+81]].includes(c))continue
  const [a]=v.filter(q=>v.filter(z=>z===q).length>1)
  if(a!==undefined)net[i]=a
 }
 return net
}
function brutFigure(i,hot){
 const cle=dashStyle+i,cache=brutPoses[+hot]
 if(cache.has(cle))return cache.get(cle)
 const pixels=brutVote(tintedCell(i,hot)),repos=meta.clips.repos.indexOf(i)
 if(repos>=0){
  // Mêmes appuis que la planche d'origine : le bas et la gauche de la silhouette.
  let bas=0,gauche=80
  pixels.forEach((c,k)=>{if(c){bas=Math.max(bas,k/80|0);gauche=Math.min(gauche,k%80)}})
  if(!brutTeintes){
   const origine=colorsFor(1)
   brutTeintes=palettes.map(p=>new Map([...origine].map(([k,c])=>[c,p.get(k)])))
  }
  const lignes=B().repos[Math.floor(repos*4/meta.clips.repos.length)]
  pixels.fill(0)
  lignes.forEach((l,y)=>[...l].forEach((a,x)=>{
   const c=parseInt(B().couleurs[a]?.slice(1),16)
   if(c>=0)pixels[(bas-lignes.length+1+y)*80+gauche+x]=(brutTeintes[+hot].get(c)??c)+16777216
  }))
 }
 const a=document.createElement('canvas');a.width=80;a.height=56
 const m=a.getContext('2d'),d=m.createImageData(80,56)
 pixels.forEach((c,k)=>{if(c)d.data.set([c>>16&255,c>>8&255,c&255,255],k*4)})
 m.putImageData(d,0,0)
 cache.set(cle,a)
 return a
}
// ---- Lumières : disques pleins à trois tons, sans dégradé ----
function brutHalo(x,y,rx,ry,c,k){
 if(k>0&&x+rx>0&&x-rx<320&&y+ry>0&&y-ry<180)valleePalier(x,y,rx,ry,c,k)
}
function brutClef(x,y,h,k){
 if(!k)return
 brutHalo(x,y,17,21,'#ffc46b',k*.8)
 const n=Math.round(h*k)
 for(let j=-n;j<=n;j++){
  const w=Math.round(3*(1-Math.abs(j)/h))
  brutRect(x-w,y+j,2*w+1,1,w?'#ffc46b':'#fff0b8')
  if(w>1)brutRect(x-w+2,y+j,2*w-3,1,'#fff0b8')
 }
}
function brutFoyers(){
 const [x,y]=brutOrigine(B().plans.vestiges),{arche,tempe}=B().reperes
 brutClef(x+arche[0],y+arche[1],9,valleeCharge(259))
 brutClef(x+tempe[0],y+tempe[1],7,valleeCharge(1975,.32))
}
function brutMachines(ox,oy){
 for(const [n,u,v,r] of [[1782,891,-124,2],[1975,987,-128,6],[2712,1356,-125,2]]){
  const k=valleeCharge(n),x=ox+u,y=oy+v
  if(!k||x<-60||x>380)continue
  brutHalo(x,y,r*4+4,r*4+4,'#ea8b42',k*(.7+.1*Math.sin(vTemps*3)))
  for(let j=-r;j<=r;j++){
   const w=Math.round(Math.sqrt(r*r-j*j)*k)
   brutRect(x-w,y+j,2*w+1,1,'#ffedaa')
  }
 }
 // Vitres de la cabine : elles s'allument l'une après l'autre.
 for(let i=0;i<4;i++)if(valleeCharge(2712,.13*i)<.5)for(let j=0;j<4;j++)
  brutRect(ox+1337+i*10,oy-152+j*5,7,5,['#17202f','#1d2a3f','#24344d','#2d405b'][j])
 brutHalo(ox+1828,oy-196,40,48,'#fff0b8',valleeCharge(3656)*.6)
}
function brutSignaux(ox,oy){
 for(const [u,v,grand] of B().plans.jeu.bornes){
  const x=ox+u,y=oy+v-(grand?11:1),n=grand?19:11
  if(x<-40||x>330)continue
  const t=vTemps*6+u*2
  for(let i=1;i<n;i++){
   const k=i/n,b=Math.sin(i*.54-t)*1.2+Math.sin(i*.28-t*.52)*1.4
   brutRect(x+i,y+4+k*(b+2),1,(grand?4:3)*(1-k*.75),b<0?'#7d3532':'#bd5038')
  }
  brutHalo(x,y,6,6,'#ea8b42',.4+.14*Math.sin(t*.35))
  brutRect(x-1,y-1,3,3,'#bd5038')
  brutRect(x,y-1,1,1,'#ffedaa')
 }
}
function brutFeux(ox,oy){
 for(const [u,v,i] of B().reperes.piles){
  const k=valleeCharge([905,1070,1217][i]),x=ox+u,y=oy+v
  if(!k)continue
  brutHalo(x,y+1,11,9,'#ea8b42',k*.6)
  for(let j=0;j<=i;j++)brutRect(x+2*j-i,y,1,3,'#fff0b8')
  for(let j=0;j<6;j++){
   const a=Math.sin(vTemps*2.7+j*7.7)
   if(a>-.5)brutRect(x-3+2*a,oy+VDATA.lieu.eau/2+4+j*2,6+4*a-j*.6,1,j<3?'#fcc46a':'#ea8b42')
  }
 }
}
function brutOiseaux(ox,oy){
 const depart=vEveils.get(259)
 for(const [i,[u,v]] of [[135,-71],[146,-71],[244,-83]].entries()){
  const t=depart===undefined?0:Math.max(0,vTemps-depart-.07-i*.19)
  if(t>4)continue
  const x=Math.round(ox+u+t*76),y=Math.round(oy+v-3-t*37-17*(1-Math.exp(-4*t))-2*Math.sin(13*t)),c='#0c1420'
  if(x<-12||x>332)continue
  brutRect(x-2,y,5,2,c);brutRect(x+2,y-1,2,2,c);brutRect(x+4,y,1,1,'#5b6f8a')
  if(!t){brutRect(x-4,y+1,2,1,c);brutRect(x,y+2,1,1,c)}
  else{
   const a=Math.round(Math.sin(17*t+i))
   for(let j=1;j<5;j++){brutRect(x-j,y-1+j*a,2,1,c);brutRect(x+j,y-1+j*a,1,1,c)}
  }
 }
 const [x,y]=brutOrigine(B().plans.vestiges),t=vTemps%48
 for(let i=0;i<5;i++){
  const u=Math.round(x-150+t*34-i*9),v=Math.round(y-104+i%3*5+4*Math.sin(i+t*.8)),b=Math.round(Math.sin(t*7+i))
  if(u<-4||u>324)continue
  brutRect(u,v,1,1,'#3f5069');brutRect(u-1,v+b,1,1,'#3f5069');brutRect(u+1,v+b,1,1,'#3f5069')
 }
}
// ---- Lagon ----
// Reflet de la scène ligne à ligne, voilé en trois paliers, rides pleines.
const brutMiroir=document.createElement('canvas');brutMiroir.width=320;brutMiroir.height=180
function brutLagon(ox,oy){
 const eau=valleeEaux()[0],l=Math.max(0,ox+eau.l/2-20),r=Math.min(320,ox+eau.r/2+34),y=oy+VDATA.lieu.eau/2-22
 if(r<=l||y>=180||y<=0)return
 brutMiroir.getContext('2d').drawImage(W,0,0)
 g.save();g.beginPath();g.rect(l,y,r-l,180);g.clip()
 for(let j=0;j<180-y;j++){
  const v=Math.max(0,y-1-Math.floor(j*1.5)),q=j>>1
  const dx=Math.round((Math.sin(q*2.3+vTemps*1.6)+Math.sin(q*5.1+vTemps*2.3))*(.45+j*.018))
  g.drawImage(brutMiroir,0,v,320,1,dx,y+j,320,1)
  if(dx)g.drawImage(brutMiroir,dx>0?0:319,v,1,1,dx>0?0:320+dx,y+j,Math.abs(dx),1)
 }
 for(const [a,b,k] of [[0,9,.26],[9,24,.42],[24,180,.58]]){
  g.globalAlpha=k;brutRect(l,y+a,r-l,b-a,'#3f5069')
 }
 g.globalAlpha=1
 for(let j=3;j<180-y;j+=4){
  const pas=97,s=((Math.imul(j+7,15731)%pas)-Math.round(cam/2*(.56+.44*Math.min(1,j/29))))%pas
  const w=Math.round(5+j*.18+3*Math.sin(j+vTemps*1.7))
  for(let x=s;x<320;x+=pas){
   brutRect(x,y+j,w,1,'#a8bccd')
   if(j%8===3)brutRect(x+w+3,y+j+1,w>>1,1,'#7088a2')
  }
 }
 brutRect(l,y,r-l,1,'#eaf2f5')
 g.restore()
}
const brutOmbre=document.createElement('canvas');brutOmbre.width=80;brutOmbre.height=56
function brutReflet(ox,oy){
 const e=valleeEaux().find(e=>px+40>e.l&&px-40<e.r)
 if(!e||py>VDATA.lieu.eau)return
 const m=brutOmbre.getContext('2d')
 m.globalCompositeOperation='source-over';m.clearRect(0,0,80,56)
 m.drawImage(brutFigure(pose,!!furyLeft),0,0)
 m.globalCompositeOperation='source-in';m.fillStyle=B().plans.jeu.miroir;m.fillRect(0,0,80,56)
 const s=VDATA.lieu.eau/2,pieds=Math.round(oy+2*s-py/2)
 g.save();g.beginPath();g.rect(ox+e.l/2,oy+s+1,(e.r-e.l)/2,180);g.clip()
 for(let j=0;j<56;j++){
  const rang=47-j
  if((rang+Math.floor(vTemps*3))%3===0)continue
  g.save();g.translate(Math.round(ox+px/2)+Math.round(.8*Math.sin(vTemps*2.1+rang*.9)),pieds+rang-1);g.scale(dir,1)
  g.drawImage(brutOmbre,0,j,80,1,-33,0,80,1);g.restore()
 }
 g.restore()
}
function brutEclaboussure(ox,oy){
 const e=vEclabousse
 if(!e)return
 const k=e.t/.5,x=ox+e.x/2,y=oy+VDATA.lieu.eau/2
 for(let i=0;i<6;i++){
  const a=(i-2.5)*.5,r=2+k*10
  brutRect(x+Math.sin(a)*r,y-Math.cos(a)*r*(1-k)*.9,1,1,'#ffffff')
 }
 brutRect(x-2-k*5,y,4+k*10,1,'#eaf2f5')
}
function brutNeige(){
 const rafale=Math.sin(vTemps*.85)*7+Math.sin(vTemps*1.72)*1.5
 for(let i=1;i<=62;i++){
  const h1=(Math.imul(i,2654435761)>>>0)/4294967296,h2=(Math.imul(i*i,1597334677)>>>0)/4294967296
  const prof=i%5,vit=7+prof*3+h2*6,par=.37+prof*.21
  const x=((h1*350-cam/2*par+vTemps*vit*.58+rafale*par+Math.sin(vTemps*1.1+i)*3)%350+350)%350-15
  const y=((h2*205+vTemps*vit-base/2*par)%205+205)%205-12
  brutRect(x,y,prof===4&&i%3===0?2:1,1,prof<2?'#c2d2de':prof<3?'#eaf2f5':'#ffffff')
 }
}
function brutRender(){
 renderHud()
 g.globalAlpha=1
 if(!vallee.pret()){g.fillStyle='#8ca3ba';g.fillRect(0,0,320,180);return}
 const ox=Math.round(160-cam/2),oy=Math.round(101-base/2)
 for(const n of ['ciel','loin','chaine','vestiges'])brutPlan(n)
 brutFoyers()
 brutPlan('coteau')
 brutLagon(ox,oy)
 brutReflet(ox,oy)
 brutPlan('jeu')
 brutOiseaux(ox,oy);brutMachines(ox,oy);brutSignaux(ox,oy)
 // L'héroïne garde le dessin partagé du moteur, en unités : il se met à l'échelle seul.
 const u=ox*2,v=oy*2
 const active=blocks.filter(b=>b.r+u>-40&&b.l+u<wide+40&&b.t+v<VIEW+40&&b.b+v>-40)
 const sols=vSols.filter(b=>b.r+u>-40&&b.l+u<wide+40)
 if(ground&&px>=1660&&px<2080)sols.unshift({l:px-10,r:px+10,t:py})
 const eaux=valleeEaux().map(e=>({l:e.l,r:e.r,t:VDATA.lieu.eau,b:VDATA.lieu.eau+400}))
 drawHeroine(u,v,[...active,...eaux],sols,B().plans.jeu.ombre)
 brutEclaboussure(ox,oy)
 brutPlan('avant')
 for(const b of active)if(b.m==='pierre'&&px>=b.l&&px<b.r&&py<=b.t){
  const w=clamp(17-(b.t-py)*.12,3,17),l=Math.max(b.l,px-w)/2,r=Math.min(b.r,px+w)/2
  brutRect(ox+l,oy+Math.floor(b.t/2),r-l,1,B().plans.jeu.ombre)
 }
 brutFeux(ox,oy)
 brutPlan('lisiere')
 brutNeige()
 if(vSortie){
  g.globalAlpha=clamp(Math.ceil((1-Math.abs(vSortie-.32)/.32)*5)/5,0,1)
  g.fillStyle='#8ca3ba';g.fillRect(0,0,320,180);g.globalAlpha=1
 }
 renderHints()
}
