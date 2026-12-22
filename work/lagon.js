// Le Lagon sous la neige. Peinture à 960 × 540, composée seulement à
// l'ouverture du tableau. Les flocons et les feux ont leur propre horloge.
function lagonHiver(m,c,plan,voile,astre){
 let graine=931
 const hasard=()=>((graine=Math.imul(1664525,graine)+1013904223>>>0)/4294967296)
 const {sin,cos,round,PI}=Math
 const feux=[]
 function bloc(teinte,x,y,l,h){
  m.fillStyle=teinte;m.fillRect(round(x),round(y),round(l),round(h))
 }
 function pan(teinte,...points){
  m.fillStyle=teinte;m.beginPath()
  for(const [x,y] of points)m.lineTo(round(x),round(y))
  m.fill()
 }
 function fil(teinte,a,b,creux){
  for(let x=a[0];x<=b[0];x++){
   const k=(x-a[0])/(b[0]-a[0])
   bloc(teinte,x,a[1]+(b[1]-a[1])*k+4*creux*k*(1-k),1,2)
  }
 }
 function lueur(x,y,r){
  astre(m,x,y,r,'#ff934467')
  feux.push([x,y,r])
 }
 function ciel(tons){voile(m,m.createLinearGradient(0,0,0,450),tons)}
 ciel([[0,'#030b1a'],[.46,'#11304c'],[.79,'#64709d'],[1,'#add8e0']])
 // L'éclipse laisse dépasser son anneau derrière le nom.
 astre(m,480,118,270,'#498ab9ad')
 for(let i=0;i<470;i++){
  const x=hasard()*960,y=hasard()*270
  bloc(i%5?'#bcdfef61':'#def9ff',x,y,1,1)
  if(i%34===0){
   bloc('#a9d8e8',x-2,y,5,1);bloc('#a9d8e8',x,y-3,1,7)
   astre(m,x,y,10,'#bde6ff82')
  }
 }
 const cy=147
 astre(m,480,66,100,'#bdeaffaf')
 m.beginPath();m.arc(480,cy,88,0,2*PI);m.fillStyle='#0a1c33';m.fill()
 for(const r of [88,95,107]){
  for(let i=-170;i<=170;i++){
   const a=i/106
   if(r>90&&Math.abs(i)%69<7)continue
   bloc(r===88?'#fff5ce':r===95?'#dbfaff96':'#d7faff47',480+r*sin(a),cy-r*cos(a),1,r===88?2:1)
  }
 }
 for(const s of [-1,1]){
  for(let i=1;i<=13;i++){
   const a=i*.094
   for(let r=99;r<(i%4?102:110);r++)bloc('#bbdbeaac',480+s*r*sin(a),cy-r*cos(a),1,1)
  }
 }

 // Crêtes de part et d'autre du passage et brume qui engloutit les bases.
 plan('loin',-3,461,1.14,.39)
 plan('chaine',-192,486,1.13,.5)
 ciel([[0,'#07142400'],[.47,'#24425c00'],[.89,'#889fbcca'],[1,'#a5cfdb']])
 for(let i=0;i<2;i++){
  m.save()
  if(i){m.translate(960,0);m.scale(-1,1)}
  m.beginPath()
  m.moveTo(0,0);m.lineTo(236,0);m.lineTo(232,296);m.lineTo(260,353);m.lineTo(330,450);m.lineTo(0,450);m.clip()
  plan('vestiges',-1800,542,1.4,.93)
  m.restore()
 }
 m.globalCompositeOperation='multiply'
 ciel([[0,'#475d84'],[.55,'#476887'],[.9,'#94b2cd'],[1,'#96bbd5']])
 m.globalCompositeOperation='source-over'
 ciel([[0,'#01132b18'],[.6,'#08172904'],[.92,'#93cbdf80'],[1,'#88c3d4']])
 // Les hautes tours encadrent une nef d'air sombre.
 for(const s of [-1,1]){
  const x=480+s*354
  for(let i=-1;i<=1;i++){
   bloc('#16283f',x+i*10-3,138,7,26)
   bloc('#c07854',x+i*10-1,141,3,20)
   bloc('#ffe9b2',x+i*10,143,1,15)
  }
  lueur(x,150,50)
  m.save()
  if(s>0){m.translate(960,0);m.scale(-1,1)}
  fil('#0b1528',[0,31],[186,86],36)
  fil('#122136',[0,21],[186,86],23)
  bloc('#091528',182,81,8,11)
  bloc('#91a4ba',183,81,6,2)
  bloc('#b87854',185,85,2,3)
  for(const [u,v,h] of [[43,69,32],[85,91,12],[146,98,27]]){
   bloc('#152b45',u,v,1,h);bloc('#0e1e32',u-2,v+h,5,12)
   bloc('#de9366',u,v+h+2,1,7)
  }
  // Givre sur les consoles des tours.
  for(const [x,y,l] of [[36,145,73],[80,166,63],[93,302,100],[64,358,37]]){
   bloc('#7094b0',x,y,l,1)
   for(let j=0;j<l;j+=4){
    const k=hasard()
    if(k>.55)bloc('#d2ecfcab',x+j,y-1,4,1)
    if(k>.85)bloc('#8cb2c481',x+j,y+1,1,1+k*7)
   }
  }
  // Étendards d'émail mat, ajourés à leur extrémité.
  const y=197
  bloc('#15243b',141,y,49,4);bloc('#b7d1dc',147,y-1,37,1)

  pan('#563947',[153,y+4],[179,y+4],[178,y+83],[169,y+105],[169,y+91],[161,y+98],[153,y+65])
  pan('#854844',[156,y+4],[172,y+4],[168,y+85],[164,y+92],[156,y+65])
  bloc('#d69967',166,y+12,1,49)
  pan('#efb677',[166,y+20],[170,y+31],[166,y+40],[162,y+31])
  m.restore()
 }
 astre(m,480,232,351,'#031026f8')
 astre(m,480,299,217,'#041026e9')
 ciel([[0,'#2e668200'],[.76,'#5389a000'],[1,'#d4c6ce80']])
 astre(m,480,367,160,'#031026ad')
 astre(m,480,63,70,'#89cdff38')
 // Signe suspendu dans la couronne.
 bloc('#eac997',480,25,1,60)
 pan('#ffe2a5',[480,33],[485,54],[480,76],[475,54])
 pan('#7f503b',[480,45],[482,54],[480,63],[478,54])
 astre(m,480,53,24,'#ffc47198')
 // Chaque congère a un dos éclairé et une lèvre bleue côté ombre.
 function dune(y0,pente,amplitude,phase,haut,bas,reflet){
  const degrade=m.createLinearGradient(0,y0-Math.abs(pente)*.45,0,y0+48)
  degrade.addColorStop(0,haut);degrade.addColorStop(1,bas)
  for(let x=0;x<960;x++){
   const z=(x-480)/480
   const y=round(y0-pente*z*z+amplitude*(sin(x*.017+phase)+.36*sin(x*.047-phase)+.15*sin(x*.112))+.65*hasard())
   bloc(degrade,x,y,1,541-y)
   bloc(reflet,x,y,1,1+sin(x*.035+phase)*1.5)
   if(hasard()<.22)bloc(reflet,x,y+3+hasard()*9,1+hasard()*6,1)
  }
 }
 dune(435,56,4,0,'#7195b4','#395c82','#add2df96')
 dune(448,53,6,2,'#b0d5e6','#52739b','#e6fbff98')
 // Bornes qui convergent vers le col. Les dernières sont presque noyées.
 for(const s of [-1,1]){
  for(const [d,y,h] of [[101,443,12],[159,445,23],[249,445,42],[394,455,96]]){
   const x=480+d*s,b=round(h*.15),t=y-h
   pan('#102237',[x-b,y+10],[x-b*.5,t],[x+b*.5,t],[x+b,y+10])
   bloc('#496682',x-b*.4,t,b*.45,h)
   bloc('#0a192d',x-b,t,b*2,b*.7+2)
   bloc('#e0f7ff',x-b,t-1,b*2,2)
   bloc('#f9ad58',x-b*.21,t+b+1,b*.42,h*.32)
   bloc('#fff5b9',x-b*.1,t+b+2,Math.max(1,b*.2),h*.24)
   if(h>=42){
    bloc('#7896ae',x-b,t+b*.65,2*b,1)
    bloc('#213659',x-b*.87,t+h*.65,1.74*b,h*.09)
    bloc('#8095ac',x-b*.87,t+h*.65,1.74*b,1)
    bloc('#ffc078',x-1,t+h*.66,2,h*.06)
    pan('#eafaff',[x-b-2,t],[x-3,t-3],[x+b,t-2],[x+b+2,t],[x+b-3,t+1],[x-b,t+1])
   }
   lueur(x,t+h*.29,h*.52)
  }
 }
 dune(460,26,4,3,'#dfedfb','#6382aa','#f3fcffac')
 for(const x of [86,231,729,874]){
  const y=x===86||x===874?440:455
  pan('#7e99bb',[x-13,y-4],[x+8,y-3],[x+54,y+6],[x+11,y+2],[x-24,y-1])
  pan('#e2f4ff',[x-24,y],[x-9,y-7],[x+4,y-4],[x+14,y-5],[x+31,y+1],[x+4,y-2])
 }
 dune(493,51,9,1,'#779bbd','#273d65','#cbecff8a')
 dune(523,46,6,5,'#4a688d','#142a48','#99bacc8c')
 // Marques du vent et scintillements sur la neige tassée.
 for(let i=0;i<405;i++){
  const x=hasard()*960,y=455+hasard()*85
  bloc(i%5?'#24375d33':'#f3ffff88',x,y,1+hasard()**4*13,1)
 }
 for(let i=0;i<14;i++){
  const k=(i+1)/14,y=452+92*k*k,x=480-139*k*k+sin(k*5)*22*k+(i%2?7:-7)*k
  bloc('#d0eaf899',x,y+1,2+8*k,1+3*k)
  bloc('#152f518a',x,y,2+8*k,1+3*k)
 }
 m.save();m.beginPath();m.rect(0,449,960,91);m.clip()
 plan('lisiere',12,590)
 m.restore()
 voile(m,m.createLinearGradient(0,447,0,540),[[0,'#06112900'],[1,'#040c1fa8']])
 astre(m,480,525,109,'#04132bdd')
 return t=>{
  for(const [x,y,r] of feux){
   c.globalAlpha=.6+.2*sin(t*1.7+x)
   astre(c,x,y,r*.54,'#ffbd687e')
  }
  c.globalAlpha=1
  // Poudre soulevée le long des crêtes par le vent.
  for(let i=0;i<108;i++){
   const k=(i*.618+t*(.15+i%3*.037))%1
   const x=(i*163)%1080-140+k*168
   const y=449+i%18-43*((x-480)/480)**2-14*sin(k*PI)
   c.globalAlpha=.53*sin(k*PI)
   c.fillStyle='#f0fbff'
   c.fillRect(round(x),round(y),1+i%3,1)
  }
  c.globalAlpha=1
  for(let i=0;i<232;i++){
   const k=i%4,x=(i*127+t*(9+k*5)+6*sin(t+i))%966
   c.globalAlpha=(.28+.17*k)*(Math.abs(x-480)<192?.33:1)
   c.fillRect(round(x),round((i*i*31+t*(12+k*5))%547),k===3?2:1,k===3?2:1)
  }
  c.globalAlpha=1
 }
}
