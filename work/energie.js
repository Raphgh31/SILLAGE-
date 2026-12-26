// ---- Énergie · un cercle à côté d'elle, dans l'essai d'escalade seulement --------------------
// Règle de Raph : elle ne doit jamais peser. Courir et sauter ne coûtent presque rien, seule l'escalade se compte.
// Tout est ici : ce que coûte chaque geste, comment l'énergie revient, le dessin du cercle.
const EN={
 course:100/90,                                       // par seconde : une minute trente de course
 saut:5,                                              // vingt sauts
 grimpe:[[70,1.35],[90,1.7],[105,2.2],[120,2.8]],     // par seconde, selon l'angle du mur
 bond:[[70,8],[90,10],[105,13],[120,17]],             // le saut en escalade, le geste le plus cher
 repos:32,pendue:7,                                   // par seconde : arrêtée au sol ; immobile sur un mur sans dévers
 retour:15,tient:97,lache:1.3                         // à bout : de quoi repartir ; au-delà de cet angle, elle ne tient plus que ce temps
}
// Trois façons de la retrouver sans s'arrêter, à choisir par Raph. L'arrêt complet marche dans les trois.
const EN_MODES={souffle:'Second souffle',rebord:'Rebords',glissade:'Glissade'}
const EN_SOUFFLE={part:.65,attente:.45,debit:15}       // ce qui revient seul d'un effort d'escalade, après quel répit, à quelle vitesse
const EN_REBORD=40,EN_GLISSE=14                        // au passage d'un rebord ; par seconde de glissade
const en={e:100,plafond:100,mode:'souffle',vide:false,calme:0,peine:0,don:0,vu:0,cote:-1,eclat:0,frein:1}
// Une dépense. En « second souffle », le plafond baisse moins que l'énergie : l'écart reviendra de lui-même.
function enDepense(c,effort){
 en.plafond=Math.max(0,en.plafond-(effort&&en.mode==='souffle'?c*(1-EN_SOUFFLE.part):c))
 en.e=Math.max(0,en.e-c)
 if(effort)en.calme=0
 if(en.e<=0)en.vide=true
}
function enRend(c){en.e=Math.min(100,en.e+c);en.plafond=Math.max(en.plafond,en.e);if(en.e>=EN.retour)en.vide=false}
function enTic(dt){
 en.calme+=dt
 if(!esc.p){
  if(ground&&mode==='run')enDepense(EN.course*dt)
  if(ground&&mode==='idle'&&age>.2)enRend(EN.repos*dt)
  if(en.mode==='glissade'&&ground&&(mode==='slide'||mode==='low'))enRend(EN_GLISSE*dt)
 }else if(esc.clip==='cycle'&&esc.repos>.3&&escAngle()<=EN.tient)enRend(EN.pendue*dt)
 if(en.don>0){const d=Math.min(en.don,90*dt);en.don-=d;enRend(d)}
 if(en.mode==='souffle'&&en.calme>EN_SOUFFLE.attente&&en.e<en.plafond)enRend(Math.min(en.plafond-en.e,EN_SOUFFLE.debit*dt))
 // À bout de souffle au sol, elle court un peu moins vite, rien d'autre.
 en.frein+=((en.vide?.82:1)-en.frein)*(1-Math.exp(-dt*5))
 en.vu=clamp(en.vu+(en.e<97||en.don>0?dt*7:-dt*2.2),0,1)
 en.cote+=(-dir-en.cote)*(1-Math.exp(-dt*9))
 en.eclat=Math.max(0,en.eclat-dt)
}
function enPlein(){Object.assign(en,{e:100,plafond:100,vide:false,calme:0,peine:0,don:0,vu:0,eclat:0,frein:1})}
// Le cercle : treize pixels, deux d'épaisseur, il se vide dans le sens des aiguilles depuis le haut.
const EN_POINTS=[]
for(let y=-7;y<=7;y++)for(let x=-7;x<=7;x++){
 const d=Math.hypot(x,y)
 if(d<7.3&&d>3.2)EN_POINTS.push({x,y,bord:d>6.3||d<4.2,part:((Math.atan2(x,-y)/(2*Math.PI))+1)%1})
}
function enDessiner(){
 if(en.vu<=0)return
 const x=Math.round(px/2+en.cote*17),y=Math.round(py/2-35),e=en.e/100,p=en.plafond/100
 const bas=en.vide||en.e<22,clair=en.eclat>0?'#ffffff':bas?(en.vide&&Math.sin(vTemps*14)>0?'#ffd9a8':'#ef9a4e'):'#8ff0cf'
 brutCadre(B().plans.jeu)
 g.globalAlpha=en.vu
 for(const q of EN_POINTS){
  if(!q.bord)brutRect(x+q.x,y+q.y,1,1,q.part<e?clair:q.part<p?'#5a9a92':'#66747f')
  else if(Math.hypot(q.x,q.y)>5)brutRect(x+q.x,y+q.y,1,1,'#3c4a56')
 }
 g.globalAlpha=1
}
function enInit(){
 const saute=startJump,allure=pace
 startJump=(...a)=>{enDepense(EN.saut);saute(...a)}
 pace=()=>allure()*en.frein
 window.energie=en
}
