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
  feux.push([x,y+m.getTransform().f,r])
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
  m.moveTo(0,0);m.lineTo(236,0);m.lineTo(232,296);m.lineTo(260,353);m.lineTo(330,478);m.lineTo(0,450);m.clip()
  plan('vestiges',-1800,542,1.4,.93)
  m.restore()
 }
 m.globalCompositeOperation='multiply'
 ciel([[0,'#475d84'],[.55,'#476887'],[.9,'#94b2cd'],[1,'#96bbd5']])
 m.globalCompositeOperation='source-over'
 ciel([[0,'#01132b18'],[.6,'#08172904'],[.92,'#93cbdf80'],[1,'#88c3d4']])
 // Les galeries fuient vers la passe. Les retours de corniche matérialisent
 // l'épaisseur des murs et les ombres sous les encorbellements.
 function corniche(x,y,l,retour){
  const u=x+l
  for(const [dy,h,color] of [[4,7,'#091525'],[1,5,'#334d6b'],[0,1,'#93b7cd']]){
   bloc(color,x,y+dy,l,h)
   pan(color,[u,y+dy],[u+retour,y+dy+8],[u+retour,y+dy+8+h],[u,y+dy+h])
  }
  bloc('#b5d7e2',x+4,y-1,l*.62,1)
  for(let i=7;i<l-4;i+=13){
   pan('#132239',[x+i-4,y+9],[x+i+4,y+9],[x+i,y+18],[x+i-2,y+18])
   bloc('#526c87',x+i-3,y+10,1,6)
  }
 }
 function baie(x,y,r,h,vitre){
  // Intrados, voussure et renfoncement du vitrage.
  for(const [d,color] of [[3,'#405976'],[2,'#101d33'],[0,'#2d405b'],[-1,'#091729']]){
   const a=r+d
   for(let j=-a;j<=a;j++){
    const v=round(Math.sqrt(a*a-j*j))
    bloc(color,x+j,y-v,1,h+v)
   }
  }
  bloc('#314864',x-r,y,2,h)
  bloc('#56778e',x+r,y,1,h)
  if(vitre){
   bloc('#753f36',x-2,y,5,h-3)
   bloc('#284562',x-1,y+1,3,h-6)
   bloc('#8bb7cd',x,y+3,1,h-11)
   bloc('#142438',x-3,y+h*.63,7,2)
  }
 }
 function aile(x,y,l,n){
  const w=Math.floor(l/n)
  bloc('#192c46',x,y,l,478-y)
  bloc('#334d68',x+l,y+8,15,478-y)
  bloc('#516d85',x+l,y+9,2,478-y)
  for(let i=0;i<n;i++){
   const u=x+round((i+.5)*w)
   baie(u,y+29,Math.floor(w*.31),52,i===1)
   bloc('#405975',x+i*w,y+17,2,68)
   bloc('#0f1f34',x+i*w+2,y+20,3,68)
   bloc('#273a50',u-1,y+38,2,41)
   bloc('#0a192d',u-1,y-13,2,15)
  }
  bloc('#455971',x,y-11,l,1)
  corniche(x-3,y,l+6,15)
  corniche(x-3,y+81,l+6,15)
 }
 function beffroi(x,y,w){
  const a=x-w,b=x+w
  bloc('#14263f',a,y,2*w,478-y)
  bloc('#314762',x+4,y, w-4,478-y)
  pan('#324961',[a,y],[x,y-2*w],[b,y])
  pan('#5a758c',[x,y-2*w],[b,y],[x+5,y])
  bloc('#b8d2df',x,y-2*w-17,1,19)
  bloc('#94c7d8',x-1,y-2*w-19,3,3)
  baie(x,y+21,Math.floor(w*.4),47,true)
  for(const u of [a-2,b-4]){
   bloc('#101f32',u,y,6,478-y)
   bloc('#4b6986',u+4,y,2,478-y)
  }
  corniche(a-5,y,2*w+10,6)
  corniche(a-4,y+68,2*w+8,7)
 }
 // Les câbles de la ligne arrivent sur les trois isolateurs de tête.
 // Les gaines de métal suivent les pans coupés du bâti.
 function gaine(...trajet){
  for(const [largeur,ton,decalage] of [[4,'#09162a',1],[2,'#253b56',0],[1,'#67849b',-1]]){
   m.beginPath()
   for(const [x,y] of trajet)m.lineTo(x+decalage,y+decalage)
   m.lineWidth=largeur;m.strokeStyle=ton;m.stroke()
  }
  m.lineWidth=1
 }
 function isolateur(x,y,actif){
  bloc('#091525',x-6,y,13,70)
  bloc('#31465b',x-4,y,9,66)
  bloc('#192c42',x-2,y,5,64)
  bloc('#58758a',x,y,1,63)
  for(let i=0;i<5;i++){
   const v=y+4+i*5
   bloc('#0f1f30',x-7,v,15,4)
   bloc('#496177',x-6,v,12,2)
   bloc('#91a4aa',x-4,v,8,1)
  }
  bloc('#101b2c',x-4,y+33,9,22)
  bloc(actif?'#315978':'#425975',x-1,y+36,3,14)
  if(actif)bloc('#9ddde9',x,y+37,1,10)
  for(const v of [y+31,y+54,y+64])bloc('#718797',x-5,v,11,2)
 }
 function relais(cote){
  // Trois arrivées, un collecteur et deux conduites de retour.
  const panne=cote>0
  for(const x of [87,117,147]){
   isolateur(x,22,!panne||x===117)
   const prise=121+(x-117)/3
   gaine([x,109],[x,115],[x+Math.sign(prise-x)*Math.min(11,Math.abs(prise-x)),126],[prise,126],[prise,140])
   bloc('#24364f',x-5,108,10,5)
   bloc('#6c8597',x-4,112,8,1)
  }
  pan('#071329',[99,129],[143,129],[138,156],[121,178],[104,156])
  pan('#456581',[101,130],[141,130],[136,155],[121,174],[106,155])
  pan('#142a43',[102,131],[140,131],[135,155],[121,172],[107,155])
  bloc('#70899c',101,129,40,1)
  for(const x of [111,121,131]){
   const h=x===121?29:19
   bloc('#071729',x-2,133,5,h+2)
   bloc('#32516c',x+2,134,1,h)
   if(!panne||x===121){
    bloc('#457899',x-1,135,3,h-2)
    bloc('#bceafa',x,136,1,h-6)
   }
  }
  astre(m,121,146,panne?19:31,panne?'#7fdaff32':'#7fdaff48')
  for(const x of [111,121,131])gaine([x,179],[x,185],[x-9,194],[x-9,208])
  bloc('#12223b',96,197,31,5)
  bloc('#658194',97,197,29,1)
  for(const y of [235,248]){
   gaine([43,y+18],[61,y],[84,y])
   bloc('#344962',63,y-5,6,9)
   bloc('#879ba5',64,y-4,2,7)
  }
  // Bobine extérieure sur consoles. Le capot droit s'est décroché.
  bloc('#071427',24,164,34,132)
  bloc('#304a64',27,169,28,119)
  bloc('#101d2d',31,170,20,118)
  bloc('#2b455b',37,171,8,117)
  for(let i=0;i<16;i++){
   const y=188+i*5
   if(panne&&i>8&&i<14)continue
   bloc('#122539',29,y,24,4)
   bloc('#304761',30,y,22,2)
   bloc('#597486',38,y,11,1)
   bloc('#21384e',31,y,5,3)
  }
  for(const y of [166,273]){
   bloc('#0b192c',19,y,44,14)
   bloc('#39536c',22,y,39,9)
   bloc('#728b9b',24,y,36,2)
   for(const x of [26,54])bloc('#122239',x,y+4,3,3)
  }
  for(const x of [25,51]){
   bloc('#0d1d32',x,180,6,93)
   bloc('#4d6272',x+3,180,2,93)
  }
  if(panne){
   pan('#101e34',[25,221],[55,229],[48,262],[18,254])
   pan('#3c5166',[25,221],[52,229],[46,257],[19,252])
   fil('#92a9b5',[25,221],[52,229],0)
   for(let i=0;i<4;i++)fil('#172941',[30-i,232+4*i],[45-i,236+4*i],0)
   for(const [x,y] of [[27,225],[48,231],[22,249]])bloc('#92a9b5',x,y,2,2)
   fil('#0c1729',[20,250],[49,242],22)
  }else{
   bloc('#16283f',35,180,11,93)
   bloc('#506a7b',43,180,2,93)
   bloc('#264762',39,203,2,42)
   bloc('#7597ae',39,215,1,24)
  }
 }
 function cadran(x,y,cote){
  // Un oculus profond, sous deux anneaux fendus. Les lamelles
  // ne prennent la lumière que sur leur tranche.
  for(const [r,color] of [[40,'#071424'],[38,'#415b72'],[37,'#182a42'],[33,'#0a1a31'],[29,'#324967'],[28,'#081528']]){
   m.fillStyle=color;m.beginPath();m.arc(x,y,r,0,2*PI);m.fill()
  }
  function arc(r,a,b,ton){
   for(let t=a;t<b;t+=.65/r)bloc(ton,x+r*cos(t),y+r*sin(t),1,1)
  }
  for(let i=0;i<8;i++){
   const a=i*PI/4+cote*.19
   const pt=(r,d)=>[x+r*cos(a+d),y+r*sin(a+d)]
   pan(i%2?'#152942':'#102239',pt(10,0),pt(25,.32),pt(25,.98),pt(14,.64))
   pan('#36526d',pt(10,0),pt(25,.32),pt(25,.37))
   arc(24,a+.1,a+.64,'#3e5e79')
   arc(35,a+.04,a+.46,i%3?'#293f59':'#618198')
   for(let j=0;j<5;j++){
    const [u,v]=pt(31,j*.157)
    bloc(j?'#33506b':'#88a4b7',u,v,1,1)
   }
  }
  const eveil=cote<0
  arc(14,-2.8,-.4,'#5f859e')
  arc(14,.34,2.77,'#355572')
  bloc('#52768e',x,y-34,1,65)
  astre(m,x,y,32,eveil?'#63cfff68':'#508fc642')
  pan(eveil?'#a1e6f4':'#557792',[x,y-14],[x+3,y],[x,y+13],[x-3,y])
  pan('#102438',[x,y-9],[x+2,y],[x,y+8],[x-2,y])
  bloc(eveil?'#e7fcff':'#8cb3c6',x,y-4,1,8)
  for(let i=-26;i<27;i++)bloc('#95b4c9',x+i,y-Math.sqrt(1600-i*i),1,1+(i%7===0))
 }
 function bastion(cote){
  m.save()
  if(cote>0){m.translate(960,0);m.scale(-1,1)}
  // Une seconde enceinte, volontairement dissymétrique dans la profondeur.
  m.globalAlpha=.48
  aile(243,318,86,5)
  beffroi(287,cote<0?270:295,10)
  m.globalAlpha=.93
  aile(167,265,90,4)
  beffroi(213,169,16)
  fil('#192b42',[177,109],[213,142],17)
  fil('#293c53',[213,148],[287,cote<0?250:275],42)
  m.globalAlpha=1
  bloc('#1b2b44',0,313,196,169)
  bloc('#314764',172,313,24,169)
  bloc('#4b657d',196,315,2,162)
  for(const x of [190,182,179]){
   bloc('#18293f',x,320,2,149)
  }
  // Arêtes de la tour, arcs de décharge, conduits et parements.
  for(const [x,w] of [[54,17],[175,16]]){
   bloc('#12223b',x,0,w,364)
   bloc('#324966',x+w*.48,0,w*.5,352)
   bloc('#587391',x+w-2,0,2,347)
   for(let y=21;y<332;y+=31){
    bloc('#091525',x,y,w,2);bloc('#415979',x+3,y+2,w-3,1)
   }
  }
  for(const x of [87,117,147]){
   baie(x,17,10,80,false)
   bloc('#425470',x+2,14,2,79)
   bloc('#233752',x-4,14,3,79)
  }
  for(let j=0;j<3;j++){
   const x=87+30*j
   bloc('#405974',x-11,49,22,3)
   bloc('#0c1b31',x-10,52,21,3)
   bloc('#172b45',x-8,20,15,28)
   bloc('#5a758a',x+6,21,1,27)
  }
  corniche(45,99,144,14)
  bloc('#10213b',70,179,115,159)
  bloc('#243951',84,183,86,150)
  bloc('#344962',163,184,18,144)
  for(let y=195;y<=320;y+=13){
   bloc('#192c49',74,y,107,1)
   for(let x=80+y%2*13;x<179;x+=26)bloc('#182941',x,y,1,13)
  }
  corniche(48,170,137,19)
  corniche(68,300,126,21)
  for(const x of [95,127,159]){
   baie(x,339,10,130,false)
   bloc('#203451',x-4,333,4,125)
   bloc('#5c7892',x,334,1,122)
  }
  for(const x of [20,47]){
   bloc('#0e1e33',x,121,15,343)
   bloc('#38516c',x+9,121,6,297)
   bloc('#658098',x+14,121,1,290)
   for(let j=151;j<400;j+=48)bloc('#14243a',x-2,j,19,6)
  }
  // Les deux retours descendent dans les puits derrière la passerelle.
  for(const x of [95,127]){
   bloc('#0c1a2c',x-5,332,10,68)
   bloc('#263c52',x-3,332,6,68)
   bloc('#58758b',x+1,333,1,65)
   for(let v=344;v<397;v+=17)bloc('#314860',x-5,v,10,4)
  }
  for(const x of [95,127]){
   const u=x===95?102:120
   gaine([u,278],[u,285],[x,292],[x,300])
   bloc('#354d62',x-5,295,10,5)
   bloc('#879ba5',x-4,295,8,1)
  }
  for(let u=73;u<=144;u+=10)bloc('#14243a',u,289,2,11)
  bloc('#16263b',72,288,74,2)
  bloc('#788da2',72,288,74,1)
  relais(cote)
  cadran(112,245,cote)
  pan('#0d1d32',[0,371],[46,312],[68,312],[68,463],[0,463])
  pan('#233b59',[0,380],[64,312],[70,312],[70,439],[0,451])
  pan('#57708b',[0,366],[46,311],[68,311],[0,382])
  pan('#121f36',[0,371],[48,320],[52,320],[0,384])
  pan('#688399',[0,366],[46,311],[58,311],[48,315])
  for(const x of [5,17,29,41]){
   const y=362-x*1.12
   bloc('#0b192c',x,y,4,374-y)
   bloc('#304963',x+4,y,2,374-y)
  }
  corniche(-6,373,77,6)
  m.restore()
 }
 for(const s of [-1,1])bastion(s)
 ciel([[0,'#010a1b62'],[.56,'#03132a30'],[1,'#18375400']])
 ciel([[0,'#12224000'],[.56,'#24345b00'],[.9,'#6896b58d'],[1,'#a9baccbd']])
 // Les hautes tours encadrent une nef d'air sombre.
 for(const s of [-1,1]){
  m.save()
  if(s>0){m.translate(960,0);m.scale(-1,1)}
  fil('#0b1528',[0,31],[186,86],36)
  fil('#122136',[0,21],[186,86],23)
  bloc('#091528',182,81,8,11)
  bloc('#91a4ba',183,81,6,2)
  bloc('#7196b4',185,85,2,3)
  for(const [u,v,h] of [[43,69,32],[85,91,12],[146,98,27]]){
   bloc('#152b45',u,v,1,h);bloc('#0e1e32',u-2,v+h,5,12)
   bloc('#a5cde4',u,v+h+2,1,7)
  }
  // Givre sur les consoles des tours.
  for(const [x,y,l] of [[69,99,70],[80,170,63],[93,300,100],[248,265,14]]){
   bloc('#7094b0',x,y,l,1)
   for(let j=0;j<l;j+=4){
    const k=hasard()
    if(k>.55)bloc('#d2ecfcab',x+j,y-1,4,1)
    if(k>.85)bloc('#8cb2c481',x+j,y+1,1,1+k*7)
   }
  }
  // Étendards d'émail mat, ajourés à leur extrémité.
  const y=197
  bloc('#15243b',150,y,40,4);bloc('#b7d1dc',151,y-1,37,1)

  pan('#101e37',[155,y+4],[177,y+4],[173,y+89],[168,y+102],[168,y+80],[161,y+93])
  pan('#274055',[157,y+4],[171,y+4],[167,y+76],[162,y+87])
  pan('#385769',[157,y+4],[161,y+4],[162,y+86])
  bloc('#678fa4',165,y+9,1,60)
  pan('#95bacc',[165,y+20],[169,y+33],[165,y+46],[161,y+33])
  pan('#1f3954',[165,y+24],[168,y+33],[165,y+42],[163,y+33])
  // Quelques aiguilles de givre le long des arêtes à l'abri du vent.
  for(const [u,v,h] of [[54,105,22],[60,105,10],[156,176,15],[180,176,22],[77,306,18],[82,306,8],[148,306,13]]){
   pan('#98cce075',[u,v],[u+3,v],[u+1,v+h+(s>0?4:0)])
   bloc('#c2edff68',u,v,1,h*.45)
  }
  m.restore()
 }
 astre(m,480,232,351,'#031026f8')
 astre(m,480,299,217,'#041026e9')
 voile(m,m.createLinearGradient(0,325,0,476),[[0,'#3c5a8000'],[.55,'#8eafca4a'],[1,'#aac3d5ed']])
 astre(m,480,367,160,'#031026ad')
 astre(m,480,63,70,'#89cdff38')
 // Signe suspendu dans la couronne.
 bloc('#eac997',480,25,1,60)
 pan('#ffe2a5',[480,33],[485,54],[480,76],[475,54])
 pan('#7f503b',[480,45],[482,54],[480,63],[478,54])
 astre(m,480,53,24,'#ffc47198')
 m.save();m.translate(0,28)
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
 dune(435,47,4,0,'#7195b4','#395c82','#add2df96')
 dune(448,42,6,2,'#96b8d0','#52739b','#e6fbff98')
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
 dune(460,26,4,3,'#b4cde4','#6382aa','#f3fcffac')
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
  const k=(i+1)/14,y=452+92*k*k,x=470-205*k*k+sin(k*5)*22*k+(i%2?7:-7)*k
  bloc('#d0eaf899',x,y+1,2+8*k,1+3*k)
  bloc('#152f518a',x,y,2+8*k,1+3*k)
 }
 m.save();m.beginPath();m.rect(0,449,960,91);m.clip()
 plan('lisiere',12,578)
 m.restore()
 m.restore()
 voile(m,m.createLinearGradient(0,434,0,540),[[0,'#06112900'],[1,'#040c1fd7']])
 astre(m,480,510,141,'#04132bdd')
 // Des nappes irrégulières de densité variable. Le relief de chaque
 // nappe est mis en cache et dérive indépendamment des autres plans.
 function banc(){
  const toile=document.createElement('canvas')
  toile.width=520;toile.height=144
  const pinceau=toile.getContext('2d')
  for(let i=0;i<125;i++){
   const u=hasard(),r=16+hasard()*51
   const x=75+u*370,y=72+sin(7*u)*14+hasard()*29-14
   pinceau.save()
   pinceau.translate(x,y);pinceau.scale(1,.19+hasard()*.37)
   const d=pinceau.createRadialGradient(0,0,0,0,0,r)
   d.addColorStop(0,'#dcf2ff2b');d.addColorStop(1,'#b1dae800')
   pinceau.fillStyle=d;pinceau.fillRect(-r,-r,r*2,r*2)
   pinceau.restore()
  }
  return toile
 }
 const brumes=[banc(),banc(),banc()]
 function brume(t){
  for(const [i,x,y,a,v] of [[0,82,366,.23,.089],[1,824,381,.25,.069],
      [2,236,421,.46,.115],[0,699,435,.45,.092],[1,13,402,.37,.11],[2,976,405,.43,.075]]){
   const k=t*v+x
   c.globalAlpha=a*(.68+.13*sin(2*k))
   c.drawImage(brumes[i],round(x-260+52*sin(k)),round(y-72+6*cos(1.7*k)))
  }
  c.globalAlpha=1
 }
 return t=>{
  brume(t)
  // Seul le relais ouest répond encore, par intermittence.
  c.globalAlpha=.12+.58*((1+cos(t*.68))*.5)**4
  astre(c,112,245,21,'#73dbff88')
  c.fillStyle='#ddfaff'
  c.fillRect(112,236,1,18)
  c.globalAlpha=1
  for(const [x,y,r] of feux){
   c.globalAlpha=.6+.2*sin(t*1.7+x)
   astre(c,x,y,r*.54,'#ffbd687e')
  }
  c.globalAlpha=1
  // Poudre soulevée le long des crêtes par le vent.
  for(let i=0;i<108;i++){
   const k=(i*.618+t*(.15+i%3*.037))%1
   const x=(i*163)%1080-140+k*168
   const y=477+i%18-38*((x-480)/480)**2-14*sin(k*PI)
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
