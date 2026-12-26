// ---- Énergie · un cercle à côté d'elle, dans l'essai d'escalade seulement --------------------
// Règles de Raph : elle ne pèse pas, mais on ne peut pas l'ignorer. L'escalade se compte en distance : une jauge pleine
// suffit tout juste pour un mur de dix à douze fois sa taille, et pas si elle saute.
// Tout est ici : ce que coûte chaque geste, comment l'énergie revient, le dessin du cercle.
const EN={
 course:100/45,                                       // par seconde : quarante-cinq secondes de course
 saut:5,                                              // vingt sauts
 taille:31,grimpe:[[70,17.5],[90,13.5],[105,10.5],[120,7.5]], // fois sa taille (31 pixels) grimpées avec une jauge pleine, selon l'angle
 bond:[[70,15],[90,19],[105,22],[120,26]],           // le saut en escalade : une fois et demie le prix de la même distance grimpée
 repos:32,pendue:7,apres:14,                                   // par seconde : arrêtée au sol ; immobile sur un mur sans dévers ; après avoir dévalé
 retour:15,rechute:55,tient:97,lache:3                // à bout : de quoi repartir au sol, et après avoir dévalé un mur ; angle au-delà duquel on ne se repose plus ; secondes avant de dévaler
}
// Trois façons de la retrouver sans s'arrêter, à choisir par Raph. L'arrêt complet marche dans les trois.
const EN_MODES={souffle:'Second souffle',rebord:'Rebords',glissade:'Glissade'}
const EN_SOUFFLE={part:.65,attente:.45,debit:15}       // ce qui revient seul d'un effort d'escalade, après quel répit, à quelle vitesse
const EN_REBORD=40,EN_GLISSE=14                        // au passage d'un rebord ; par seconde de glissade
const en={e:100,plafond:100,mode:'souffle',vide:false,seuil:EN.retour,calme:0,libre:false,don:0,vu:0,cote:-1,frein:1}
// Une dépense. En « second souffle », le plafond baisse moins que l'énergie : l'écart reviendra de lui-même.
function enDepense(c,effort){
 en.plafond=Math.max(0,en.plafond-(effort&&en.mode==='souffle'?c*(1-EN_SOUFFLE.part):c))
 en.e=Math.max(0,en.e-c)
 if(effort)en.calme=0
 if(en.e<=0&&!en.vide){en.vide=true;en.libre=false}
}
// Grimper de tant de pixels, à cet angle.
const enPente=(l,angle)=>100*l/(EN.taille*escTable(EN.grimpe,angle))
function enRend(c){en.e=Math.min(100,en.e+c);en.plafond=Math.max(en.plafond,en.e);if(en.e>=en.seuil){en.vide=false;en.seuil=EN.retour}}
function enTic(dt){
 en.calme+=dt
 // À bout sur un mur, rien ne revient tant qu'elle n'a pas dévalé.
 const bloque=esc.p&&en.vide&&!en.libre
 if(!esc.p){
  if(ground&&mode==='run')enDepense(EN.course*dt)
  if(ground&&mode==='idle'&&age>.2)enRend(EN.repos*dt)
  if(en.mode==='glissade'&&ground&&(mode==='slide'||mode==='low'))enRend(EN_GLISSE*dt)
 }else if(!bloque&&esc.clip==='cycle'&&esc.repos>.3&&(en.vide||escAngle()<=EN.tient))enRend((en.vide?EN.apres:EN.pendue)*dt)
 if(en.don>0&&!bloque){const d=Math.min(en.don,90*dt);en.don-=d;enRend(d)}
 if(!bloque&&en.mode==='souffle'&&en.calme>EN_SOUFFLE.attente&&en.e<en.plafond)enRend(Math.min(en.plafond-en.e,EN_SOUFFLE.debit*dt))
 // À bout de souffle au sol, elle court un peu moins vite, rien d'autre.
 en.frein+=((en.vide?.82:1)-en.frein)*(1-Math.exp(-dt*5))
 en.vu=clamp(en.vu+(en.e<97||en.don>0?dt*7:-dt*2.2),0,1)
 en.cote+=(-dir-en.cote)*(1-Math.exp(-dt*9))
}
function enPlein(){Object.assign(en,{e:100,plafond:100,vide:false,seuil:EN.retour,calme:0,libre:false,don:0,vu:0,frein:1})}
// L'anneau : neuf pixels, un seul vert, un trou au milieu. Ce qui est dépensé disparaît, depuis le haut, dans le sens des aiguilles.
const EN_VERT='#35b86b',EN_POINTS=[]
for(let y=-4;y<=4;y++)for(let x=-4;x<=4;x++){
 const d=Math.hypot(x,y)
 if(d<4.5&&d>2.3)EN_POINTS.push({x,y,part:1-((Math.atan2(x,-y)/(2*Math.PI))+1)%1})
}
function enDessiner(){
 if(en.vu<=0)return
 const m=esc.p?escLisse(esc.mort):0,x=Math.round(px/2+en.cote*(13+9*m)),y=Math.round(py/2-32-2*m) // bras pendant, elle s'écarte du mur : l'anneau aussi
 brutCadre(B().plans.jeu)
 g.globalAlpha=en.vu
 // À bout : l'anneau entier, à peine visible, pour ne pas confondre vide et plein.
 if(en.vide){g.globalAlpha=en.vu*.3;for(const q of EN_POINTS)brutRect(x+q.x,y+q.y,1,1,EN_VERT);g.globalAlpha=en.vu}
 for(const q of EN_POINTS)if(q.part<=en.e/100)brutRect(x+q.x,y+q.y,1,1,EN_VERT)
 g.globalAlpha=1
}
function enInit(){
 const saute=startJump,allure=pace
 startJump=(...a)=>{enDepense(EN.saut);saute(...a)}
 pace=()=>allure()*en.frein
 window.energie=en
}
