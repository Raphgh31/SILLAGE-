// ---- Essai de combat en 320 × 180 · ?vallee&jeu&combat ---------------------------
// Une salle en blocs gris au format de la Vallée, pour juger la taille et la lisibilité
// d'un combat. Inerte sans « combat ». La silhouette est neutre et provisoire : ce n'est
// pas un dessin d'ennemi. Elle reprend les règles du Scarabraise (scarab.js) : préavis
// d'une seconde, charge, freinage, ouverture, trois coups.
const COMBAT=VALLEE&&VQ.has('combat')
const EC={large:66,haut:42,vitesse:330,marche:34,preavis:1,vie:3}
// Trois situations : une seule à plat, une sur une corniche étroite, deux ensemble.
const EC_LIEUX=[{x:760,y:0,l:560,r:980},{x:1400,y:-116,l:1290,r:1540},{x:2010,y:0,l:1860,r:2420},{x:2330,y:0,l:1860,r:2420}]
const EC_BLOCS=[[-400,0,-600,400],[0,2700,0,400],[1140,1240,-58,0],[1240,1590,-116,0],[2700,3100,-600,400]]
let ecMachines=[],ecEclats=[],ecDepart=90
function ecPlacer(){
 ecMachines=EC_LIEUX.map((p,i)=>({...p,i,dir:i%2?1:-1,etat:'ronde',t:0,hp:EC.vie,v:0,run:0,hurt:-1,recul:0,coups:new Set()}))
 ecEclats=[]
}
function ecBoite(m){return {l:m.x-EC.large/2+4,r:m.x+EC.large/2-4,t:m.y-EC.haut+4,b:m.y}}
function ecVoit(m){
 const dx=px-m.x
 return Math.abs(py-m.y)<=12&&px>=m.l-50&&px<=m.r+50&&Math.abs(dx)<230&&(Math.sign(dx)===m.dir||Math.abs(dx)<80)
}
function ecPasser(m,etat){m.etat=etat;m.t=0}
function ecPoussiere(m,n,sens){
 for(let i=0;i<n;i++)ecEclats.push({x:m.x+sens*30,y:m.y-2,vx:sens*(30+rand()*80),vy:-20-rand()*60,t:0,vie:.35+rand()*.3,c:'#dfe4ea'})
}
function ecMachine(m,dt){
 m.t+=dt
 if(m.hurt>=0&&(m.hurt+=dt)>.14)m.hurt=-1
 if(m.recul){m.x=clamp(m.x+m.recul*dt,m.l,m.r);m.recul*=Math.max(0,1-dt*9);if(Math.abs(m.recul)<4)m.recul=0}
 if(m.etat==='mort')return
 if(m.etat==='ronde'||m.etat==='pause'){
  if(m.etat==='ronde'){
   m.x+=m.dir*EC.marche*dt
   if(m.x<=m.l||m.x>=m.r){m.x=clamp(m.x,m.l,m.r);m.dir*=-1;ecPasser(m,'pause')}
  }else if(m.t>.9)ecPasser(m,'ronde')
  if(ecVoit(m)){m.dir=Math.sign(px-m.x)||m.dir;ecPasser(m,'preavis');bossSound('growl',.5)}
 }else if(m.etat==='preavis'){
  if(rand()<dt*9)ecPoussiere(m,1,-m.dir)
  if(m.t>=EC.preavis){ecPasser(m,'charge');m.v=120;m.run=0;bossSound('rush',.45)}
 }else if(m.etat==='charge'){
  m.v=Math.min(EC.vitesse,m.v+1800*dt)
  m.x+=m.dir*m.v*dt;m.run+=m.v*dt
  if(rand()<dt*24)ecPoussiere(m,1,-m.dir)
  if((m.dir>0?m.r-m.x:m.x-m.l)<26||m.run>390||(px-m.x)*m.dir<-70){ecPasser(m,'frein');ecPoussiere(m,6,m.dir)}
 }else if(m.etat==='frein'){
  m.v=Math.max(0,m.v-1100*dt);m.x=clamp(m.x+m.dir*m.v*dt,m.l,m.r)
  if(m.t>.48)ecPasser(m,'ouverte')
 }else if(m.etat==='ouverte'){if(m.t>1.1)ecPasser(m,'ronde')}
 else if(m.etat==='touchee'){if(m.t>.4)ecPasser(m,'pause')}
 // Seule la charge blesse.
 if((m.etat==='charge'||(m.etat==='frein'&&m.v>60))&&overlap(ecBoite(m),playerBox()))hurtPlayer(m.x,'machine','charge')
 const s=slashBox()
 if(!s)return
 const cle=attackCount*4+s.cut,point=contact(s,ecBoite(m))
 if(!point||m.coups.has(cle))return
 m.coups.add(cle);m.hp--;m.hurt=0;m.recul=dir*150
 feedback(m.hp?(s.cut===1?'léger':'revers'):'mort',...point,dir,'sabre','machine '+m.i,1,m.etat,'pierre',cle)
 if(m.hp){m.dir=Math.sign(px-m.x)||m.dir;ecPasser(m,'touchee')}
 else{
  ecPasser(m,'mort');bossSound('wave',.4)
  for(let i=0;i<14;i++)ecEclats.push({x:m.x+(rand()-.5)*50,y:m.y-8-rand()*28,vx:dir*60+(rand()-.5)*200,vy:-80-rand()*170,t:0,vie:.6+rand()*.5,c:i%3?'#4b566b':'#8e9bad',gros:i%2})
 }
}
function ecTick(dt,base){
 if(downTime>0){
  downTime-=dt;vTemps+=dt
  if(downTime<=0){hearts=HEARTS;ecPlacer();valleePlace(ecDepart,0,1);invuln=.8}
  return
 }
 base(dt)
 if(px>1650)ecDepart=1690
 for(const m of ecMachines)ecMachine(m,dt)
 for(const e of ecEclats){e.t+=dt;e.vy+=520*dt;e.x+=e.vx*dt;e.y+=e.vy*dt}
 ecEclats=ecEclats.filter(e=>e.t<e.vie)
}
// ---- Dessin : tout compte en pixels de l'image, comme brut.js ----
const EC_CORPS=[[-9,13],[-12,18],[-14,22],[-15,25],[-16,27],[-16,28],[-16,29],[-16,30],[-16,31],[-15,31],[-15,32],[-14,32],[-13,31]]
function ecDessiner(m){
 if(m.etat==='mort')return
 const [cx,cy]=brutOrigine(B().plans.jeu),x=cx+m.x/2,y=cy+m.y/2
 if(x<-40||x>360)return
 brutPoser(x,y);g.save();g.scale(m.dir,1)
 const pre=m.etat==='preavis',charge=m.etat==='charge',blanc=m.hurt>=0&&m.hurt<.05
 const k=pre?Math.min(1,m.t/.25):0,ox=pre?-Math.round(3*k)+(m.t>.7&&Math.floor(m.t*24)%2):charge?2:0
 const bas=m.etat==='ouverte'?2:0,ton=c=>blanc?'#ffffff':c
 g.globalAlpha=.4;brutRect(-15,0,30,1,'#1c2433');g.globalAlpha=1
 // Trois appuis courts.
 for(let i=0;i<3;i++){const p=m.etat==='ronde'?Math.floor(m.t*6+i)%2:0;brutRect(-12+i*10,-4-p,4,4,ton('#1c2433'))}
 EC_CORPS.forEach(([l,w],j)=>{
  const Y=-17+j+bas
  brutRect(l+ox,Y,w,1,ton(j===0||j===12?'#1c2433':j<4?'#8e9bad':j<9?'#5f6b80':'#444f63'))
  brutRect(l+ox,Y,1,1,ton('#1c2433'));brutRect(l+ox+w-1,Y,1,1,ton('#1c2433'))
 })
 // Une fente : pâle en ronde, elle rougit et s'élargit avant la charge, s'éteint après.
 const oeil=m.etat==='ouverte'||m.etat==='touchee'?'#1c2433':charge?'#ffffff':pre?(Math.floor(m.t*10)%2?'#ff5c4d':'#ffd0c4'):'#dfe8f0'
 brutRect(5+ox,-11+bas,pre||charge?9:6,pre||charge?3:2,oeil)
 g.restore()
 if(pre){const h=Math.round(3+2*k);brutRect(-1,-24-h,2,h,'#ff5c4d');brutRect(-1,-22,2,2,'#ff5c4d')}
}
function ecImpacts(){
 brutCadre(B().plans.jeu)
 for(const e of ecEclats){g.globalAlpha=clamp(2*(1-e.t/e.vie),0,1);brutRect(e.x/2,Math.min(e.y,0)/2-(e.gros?2:1),e.gros?2:1,e.gros?2:1,e.c)}
 g.globalAlpha=1
 for(const e of hits.events){
  const a=(hits.time-e.at)/.12
  if(a>=1)continue
  const r=Math.round(3+7*a)
  for(const [u,v] of [[1,0],[-1,0],[0,1],[0,-1],[.7,.7],[-.7,.7],[.7,-.7],[-.7,-.7]])brutRect(e.x/2+u*r,e.y/2+v*r,2,2,e.target==='héroïne'?'#ff5c4d':'#ffffff')
 }
}
function ecRender(){
 renderHud()
 g.globalAlpha=1;g.setTransform(brutK,0,0,brutK,0,0)
 for(const [y,h,c] of [[0,60,'#b9c1cb'],[60,45,'#c4cbd3'],[105,75,'#ced4da']])brutRect(0,y,320,h,c)
 // Fond en deux profondeurs, pour sentir la vitesse sans rien raconter.
 for(const [f,pas,l,h,c] of [[.25,90,34,70,'#adb6c2'],[.5,130,46,46,'#a0abb8']]){
  brutPoser(-cam*f/2,0)
  for(let i=Math.floor((cam*f/2-60)/pas);i*pas<cam*f/2+340;i++){const H=h+(Math.abs(i*37)%5)*7;brutRect(i*pas,140-H,l,H+40,c)}
 }
 brutCadre(B().plans.jeu)
 for(const b of blocks){
  const x=b.l/2,y=b.t/2,w=(b.r-b.l)/2,h=(b.b-b.t)/2
  brutRect(x,y,w,h,'#566073');brutRect(x,y,w,2,'#e8edf2')
  for(let u=Math.ceil(x/16)*16;u<x+w;u+=16)brutRect(u,y+2,1,h-2,'#4d5769')
 }
 for(const m of ecMachines)ecDessiner(m)
 g.globalAlpha=playerAlpha();brutHeroine();g.globalAlpha=1
 ecImpacts()
 g.setTransform(brutK,0,0,brutK,0,0)
 for(let i=0;i<HEARTS;i++)HEART.forEach((r,j)=>[...r].forEach((a,k)=>{if(a==='#')brutRect(8+i*11+k,8+j,1,1,i<hearts?'#c8453f':'#8a94a3')}))
 if(downTime>0){g.globalAlpha=clamp(1-downTime/1.1,0,1);brutRect(0,0,320,180,'#1c2433');g.globalAlpha=1}
 g.setTransform(1,0,0,1,0,0)
 renderHints()
}
function essaiCombat(){
 if(!COMBAT)return
 Object.assign(VDATA.lieu,{blocs:EC_BLOCS.map(([l,r,t,b])=>({l,r,t,b,m:'roc'})),vides:[],depart:[90,0],camera:[-40,2740],sortie:Infinity,filet:900})
 // Le sol passe aux trois quarts de l'image : la place sert à voir venir, pas à montrer le sol.
 VDATA.brut.rail=[-62,-62]
 vEntier=true
 valleeRelais=()=>{}
 const base=tick,reprise=valleeReset
 tick=dt=>ecTick(dt,base)
 render=ecRender
 resetRoom=()=>{ecDepart=90;reprise();hearts=HEARTS;downTime=0;ecPlacer()}
 $('reset').onclick=()=>{resetRoom();$('reset').blur()}
 resetRoom()
}
