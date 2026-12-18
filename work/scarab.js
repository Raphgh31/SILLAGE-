// V61 · Scarabraise, ennemi de base du monde du feu (planche du joueur remise
// sur grille par work/scarabraise.py), affiché à ×1,5 comme les adversaires.
// V62 : grille de 4,2 points (44 × 29 px en jeu), dessin stabilisé sans clignotement.
// Il patrouille son rebord, repère l'héroïne de face sur son niveau, prépare sa
// charge en grattant le sol (1 s), fonce sans quitter son rebord, freine dans
// la poussière puis reste un instant vulnérable. Seule la charge blesse.
// Trois coups au sabre le brisent en braises. En test automatique et dans les
// modes d'essai, il n'apparaît qu'avec ?scarabees.
const SCAR=meta.scar,SCS=1.5,SCAR_HP=3,SCAR_SPEED=330,SCAR_WALK=34
// [rangée de la planche, durée par image en ms]
const SCAR_ANIM={repos:[0,150],marche:[1,105],preparation:[2,150],charge:[3,55],freinage:[4,80],degats:[5,55],mort:[6,95]}
const scarTest=new URLSearchParams(location.search).has('scarabees')
// Quatre Scarabraises sur la route de l'arène du Gardien : un au sol avec une
// longue piste, un sur la marche haute, un dans le couloir, un en hauteur.
const SCAR_SPOTS=[{x:1300,y:0,l:1030,r:1550},{x:2008,y:-116,l:1966,r:2050},{x:2170,y:0,l:2096,r:2256},{x:1188,y:-380,l:1150,r:1226}]
// Pas de Scarabraise dans les modes d'essai du mouvement.
const scarQuiet=['mur','feline','sabre','salto','essai','boss','duel'].some(k=>new URLSearchParams(location.search).has(k))
let scarabs=[],scarFx=[],scarHud=0
function scarabReset(){
 scarabs=(navigator.webdriver||scarQuiet)&&!scarTest?[]:SCAR_SPOTS.map((p,i)=>({...p,dir:i%2?-1:1,state:'repos',anim:'repos',k:0,t:0,
  wait:.6+i*.45,hp:SCAR_HP,hurt:-1,struck:new Set(),speed:0,run:0,fade:0,from:p.x}))
 scarFx=[];scarHud=0
}
scarabReset()
function scarAnim(s,name){s.anim=name;s.k=0;s.t=0}
function scarFrame(s){return SCAR_ANIM[s.anim][0]*6+Math.min(5,s.k)}
function scarBox(s){
 const b=SCAR.boxes[scarFrame(s)]
 return s.dir>0?{l:s.x+b[0]*SCS,r:s.x+b[2]*SCS,t:s.y+b[1]*SCS,b:s.y+b[3]*SCS}:{l:s.x-b[2]*SCS,r:s.x-b[0]*SCS,t:s.y+b[1]*SCS,b:s.y+b[3]*SCS}
}
function scarSees(s){
 const dx=px-s.x
 if(downTime>0||Math.abs(py-s.y)>12||px<s.l-50||px>s.r+50)return false
 return Math.abs(dx)<230&&(Math.sign(dx)===s.dir||Math.abs(dx)<80)
}
function scarDust(s,n,back){
 for(let i=0;i<n;i++)scarFx.push({x:s.x-s.dir*(back?22:-20)+(rand()-.5)*10,y:s.y-1,vx:-s.dir*(back?30+rand()*70:-(20+rand()*50)),vy:-15-rand()*45,t:0,life:.45+rand()*.3,kind:'dust'})
}
function scarabTick(dt){
 if(!SCAR)return
 scarHud=Math.max(0,scarHud-dt)
 const box=playerBox(),sl=slashBox()
 for(const s of scarabs){
  const [,ms]=SCAR_ANIM[s.anim]
  s.t+=dt*1000
  while(s.t>=ms){s.t-=ms;s.k++}
  const loop=s.anim==='repos'||s.anim==='marche'||s.anim==='charge'
  // Charge : les images 1 et 2 (corps encore haut) servent d'entrée, la boucle tourne sur 3 à 6.
  if(s.anim==='charge'){if(s.k>=6)s.k=2+(s.k-2)%4}
  else if(loop)s.k%=6
  const done=!loop&&s.k>=6
  if(s.hurt>=0&&(s.hurt+=dt)>.12)s.hurt=-1
  const near=Math.abs(px-s.x)<320&&Math.abs(py-s.y)<120
  if(s.state==='repos'){
   s.wait-=dt
   if(scarSees(s))scarPrep(s)
   else if(s.wait<=0){s.state='marche';scarAnim(s,'marche')}
  }else if(s.state==='marche'){
   s.x+=s.dir*SCAR_WALK*dt
   if(s.x<=s.l||s.x>=s.r){s.x=clamp(s.x,s.l,s.r);s.dir*=-1;s.state='repos';scarAnim(s,'repos');s.wait=.7+rand()*.6}
   else if(scarSees(s))scarPrep(s)
  }else if(s.state==='preparation'){
   // La patte arrière gratte le sol : deux bouffées de poussière avant la charge.
   if((s.k===3||s.k===5)&&!s['dust'+s.k]){s['dust'+s.k]=1;scarDust(s,4,true)}
   if(s.k>=6&&s.t>=100){s.state='charge';scarAnim(s,'charge');s.speed=120;s.run=0;s.from=s.x;bossSound('rush',.45)}
  }else if(s.state==='charge'){
   s.speed=Math.min(SCAR_SPEED,s.speed+1800*dt)
   s.x+=s.dir*s.speed*dt;s.run+=s.speed*dt
   if(Math.random()<dt*14)scarDust(s,1,true)
   const edge=s.dir>0?s.r-s.x:s.x-s.l
   if(edge<26||s.run>390||(px-s.x)*s.dir<-70){s.state='freinage';scarAnim(s,'freinage');scarDust(s,6,false);bossSound('wave',.3)}
   if(overlap(scarBox(s),box))hurtPlayer(s.x,'Scarabraise','charge')
  }else if(s.state==='freinage'){
   s.speed=Math.max(0,s.speed-1100*dt)
   s.x=clamp(s.x+s.dir*s.speed*dt,s.l,s.r)
   if(s.speed>60&&overlap(scarBox(s),box))hurtPlayer(s.x,'Scarabraise','charge')
   if(done){s.state='repos';scarAnim(s,'repos');s.wait=1.1}
  }else if(s.state==='degats'){
   s.x=clamp(s.x-s.dir*40*dt*(1-s.k/6),s.l,s.r)
   if(done){s.state='repos';scarAnim(s,'repos');s.wait=.35}
  }else if(s.state==='mort'){
   if(s.k>=6){s.k=6;s.fade+=dt}
   if(s.fade>0&&Math.random()<dt*10)scarFx.push({x:s.x+(rand()-.5)*30,y:s.y-4,vx:(rand()-.5)*20,vy:-30-rand()*40,t:0,life:.6+rand()*.4,kind:'ember'})
   continue
  }
  if(near&&(s.state==='preparation'||s.state==='charge'))scarHud=3
  // Coups de l'héroïne : un dégât par arc.
  if(sl){
   const key=attackCount*4+sl.cut
   if(!s.struck.has(key)&&contact(sl,scarBox(s))){
    s.struck.add(key);if(s.struck.size>20){s.struck.clear();s.struck.add(key)}
    blade(s,sl,contact(sl,scarBox(s)),'Scarabraise '+scarabs.indexOf(s),'braise',1,sl.cut===1?'léger':'revers');s.hurt=0;scarHud=3
    if(s.hp<=0){s.state='mort';scarAnim(s,'mort');bossSound('boom',.45);bossSound('star',.5)}
    else{if(Math.sign(px-s.x))s.dir=Math.sign(px-s.x);s.state='degats';scarAnim(s,'degats')}
   }
  }
 }
 scarabs=scarabs.filter(s=>s.fade<1.4)
 for(const p of scarFx){p.t+=dt;p.vy+=(p.kind==='ember'?-20:280)*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.vx*=1-dt*3}
 scarFx=scarFx.filter(p=>p.t<p.life)
}
function scarPrep(s){
 s.dir=Math.sign(px-s.x)||s.dir;s.state='preparation';scarAnim(s,'preparation');s.dust3=s.dust5=0
 bossSound('growl',.6)
}
// Cœurs visibles quelques secondes autour d'une rencontre, hors des arènes.
function heartsShown(){return Math.min(1,scarHud)}
const scarWhite=[]
function scarWhiteCell(f){
 if(scarWhite[f])return scarWhite[f]
 const c=document.createElement('canvas');c.width=SCAR.w;c.height=SCAR.h
 const x=c.getContext('2d');x.drawImage(imgs.scar,f%6*SCAR.w,Math.floor(f/6)*SCAR.h,SCAR.w,SCAR.h,0,0,SCAR.w,SCAR.h)
 x.globalCompositeOperation='source-in';x.fillStyle='#ffffff';x.fillRect(0,0,SCAR.w,SCAR.h)
 return scarWhite[f]=c
}
function scarabsDraw(ox,oy){
 if(!SCAR)return
 const [ax,ay]=SCAR.anchor
 for(const s of scarabs){
  if(s.x+ox<-80||s.x+ox>wide+80)continue
  const f=scarFrame(s)
  g.save()
  g.translate(Math.round((ox+s.x)*scale),Math.round((oy+s.y)*scale))
  g.scale(s.dir*SCS*scale,SCS*scale)
  if(s.state==='degats')g.translate(reaction(s)*s.dir,0)
  if(s.fade>0)g.globalAlpha=Math.max(0,1-s.fade/1.4)
  g.drawImage(imgs.scar,f%6*SCAR.w,Math.floor(f/6)*SCAR.h,SCAR.w,SCAR.h,-ax,-ay,SCAR.w,SCAR.h)
  if(s.hurt>=0&&s.hurt<.052&&hits.flash){
   g.save();g.globalAlpha*=hits.flash*.48*(1-s.hurt/.052)
   g.drawImage(scarWhiteCell(f),-ax,-ay);g.restore()
  }
  g.restore()
 }
}
function scarabFront(ox,oy){
 for(const p of scarFx){
  const a=1-p.t/p.life,x=ox+p.x,y=oy+p.y
  if(p.kind==='dust')dot(x,y,p.t<p.life*.4?'#eecea3':'#c9af8d',a*.85)
  else if(p.kind==='spark'){dot(x,y,'#fff1c0',a);dot(x-1,y,'#f59a23',a*.8)}
  else dot(x,y,Math.floor(p.t*12)%2?'#f9b93e':'#e78f21',a)
 }
}
