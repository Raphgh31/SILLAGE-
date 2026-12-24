// Le menu : un seul choix à la fois, en grand dans la roche, entre deux losanges. Le décor est dans aube.js.
let vAccueil=null
function accueilInit(){
 if(!VALLEE||['jeu','capture','volumes'].some(k=>VQ.has(k)))return
 document.title='S1LLAGE • La ligne muette'
 const css=document.createElement('style')
 // --u : un pixel du décor. --ox, --oy : où commence à l'écran le cadre d'origine de 320 × 180, sur lequel tout se cale (voir cadrer). --m : la même unité pour le menu, plus grande sur un téléphone tenu droit.
 css.textContent=`
 @font-face{font-family:Fil;src:url(${VDATA.aube.police})}
 body.titreOuvert :is(header,footer,#touch,#vueLabel){visibility:hidden!important}
 #titreJeu{position:fixed;inset:0;background:#0d1020;z-index:20;overflow:hidden;color:#ffe9bd;touch-action:none;user-select:none;-webkit-user-select:none;
  --u:3px;--ox:0px;--oy:0px;--m:var(--u);font-family:Fil,system-ui,sans-serif}
 #titreJeu[hidden]{display:none}
 #titreJeu .vue{position:absolute;left:var(--x);top:var(--y);width:calc(var(--l) * var(--u));height:calc(var(--h) * var(--u));overflow:hidden}
 #titreJeu canvas{position:absolute;inset:0;width:100%;height:100%;animation:aubeLever 1.6s ease-out both}
 @keyframes aubeLever{from{opacity:0}}
 #titreJeu h1{position:absolute;width:1px;height:1px;margin:0;overflow:hidden;clip-path:inset(50%)}
 #titreJeu nav{position:absolute;left:calc(var(--ox) + 53 * var(--u));top:calc(var(--oy) + 157 * var(--u));width:0;height:0}
 #titreJeu button{box-shadow:none;background:none;border:0;border-radius:0;padding:0;margin:0;color:inherit;font:inherit;outline:none;cursor:pointer;position:absolute;top:0;left:0;transform:translate(-50%,-50%)}
 #titreJeu .choix{white-space:nowrap;letter-spacing:0;line-height:1.2;font-size:calc(12.86 * var(--taille,1) * var(--m));padding:0 calc(2 * var(--m));
  text-shadow:0 0 calc(1.5 * var(--m)) #ff9d4599,0 0 calc(4 * var(--m)) #ff9d4566}
 #titreJeu .value .choix{top:calc(2 * var(--m))}
 #titreJeu .legende{position:absolute;margin:0;transform:translate(-50%,-50%);top:calc(-8.6 * var(--m));white-space:nowrap;font-size:calc(5.2 * var(--m));line-height:1.2;color:#d8a878}
 #titreJeu .arrive{animation:motArrive .2s .08s ease-out both}
 #titreJeu .part{animation:motPart .1s ease-in both;pointer-events:none}
 @keyframes motArrive{from{opacity:0;translate:calc(var(--sens) * 9 * var(--m)) 0}}
 @keyframes motPart{to{opacity:0;translate:calc(var(--sens) * -9 * var(--m)) 0}}
 #titreJeu .losange{width:calc(18 * var(--m));height:calc(20 * var(--m));top:calc(.5 * var(--m));left:calc(var(--cote) * (var(--ecart) + 2.8) * var(--m));display:grid;place-items:center}
 #titreJeu .losange svg{width:calc(11.2 * var(--m));height:calc(6.4 * var(--m));overflow:visible;transform:scaleX(var(--cote));transition:translate .3s cubic-bezier(.2,.8,.3,1)}
 #titreJeu .losange .halo{fill:#ff8a35;stroke:none;filter:blur(1.5px);opacity:.42;transition:opacity .5s}
 #titreJeu .losange .coeur{fill:#ff8a35;stroke:none;opacity:.12;transition:opacity .5s}
 #titreJeu .losange .trait{fill:none;stroke:#f08a3c;stroke-width:2.2}
 #titreJeu .losange:is(.pousse,:focus-visible) .halo,#titreJeu .regle .losange .halo{opacity:1;transition-duration:.06s}
 #titreJeu .losange:is(.pousse,:focus-visible) .coeur,#titreJeu .regle .losange .coeur{opacity:.6;transition-duration:.06s}
 #titreJeu .losange.pousse svg{translate:calc(var(--cote) * 1.7 * var(--m)) 0;transition-duration:.06s}
 @media(hover:hover){#titreJeu .losange:hover .halo{opacity:.8}}
 #titreJeu .credits{position:absolute;margin:0;left:calc(var(--ox) + 217 * var(--u));top:calc(var(--oy) + 146 * var(--u));transform:translate(-50%,-50%);
  font-size:calc(5 * var(--u));line-height:1.45;text-align:center;white-space:nowrap;color:#0f4a59;transition:opacity .6s}
 #titreJeu .credits[hidden]{display:block;opacity:0;pointer-events:none}
 #titreJeu.ferme{pointer-events:none;animation:disparition .45s ease both}
 @keyframes disparition{to{opacity:0}}
 /* Téléphone tenu droit : le décor en haut, resserré ; la roche noire continue dessous et porte le menu. */
 @media(max-aspect-ratio:1/1){
 #titreJeu{--u:.5vw!important;--m:min(.86vw,.62dvh)}
 #titreJeu .vue{width:100vw;height:90vw;inset:0 0 auto;mask-image:linear-gradient(#000 91%,transparent)}
 #titreJeu canvas{width:160vw;left:-50vw}
 #titreJeu nav{left:50vw;top:max(66dvh,calc(90vw + 16 * var(--m)))}
 #titreJeu .credits{left:50vw;top:calc(max(66dvh,90vw + 16 * var(--m)) + 27 * var(--m));color:#d8a878;font-size:min(3.4vw,2dvh)}
 }
 @media(prefers-reduced-motion:reduce){#titreJeu,#titreJeu *{animation:none!important;transition:none!important}}
 `
 document.head.append(css)
 const losange=(cote,nom)=>`<button class="losange" style="--cote:${cote}" aria-label="${nom}"><svg viewBox="-2.8 -3.2 11.2 6.4" aria-hidden="true">
 <clipPath id="losange${cote}"><path id="tour${cote}" d="M-2.8 0Q-.97-1.1 0-3.2Q2.9-1.1 8.4 0Q2.9 1.1 0 3.2Q-.97 1.1-2.8 0Z"/></clipPath>
 <use class="halo" href="#tour${cote}"/><use class="coeur" href="#tour${cote}"/><use class="trait" href="#tour${cote}" clip-path="url(#losange${cote})"/></svg></button>`
 const panneau=document.createElement('section')
 panneau.id='titreJeu'
 panneau.setAttribute('aria-label','Menu de S1LLAGE')
 panneau.innerHTML=`<div class="vue"><canvas aria-hidden="true"></canvas><h1>S1LLAGE</h1></div>
 <p class="credits" hidden>Raphgh31 · Création et direction artistique<br>Développement avec Codex<br>Sons · HaelDB et artisticdude (CC0)<br>Pas sur sol dur · swuing et congusbongus<br>CC BY 3.0 · Extraits filtrés et superposés</p>
 <nav><p class="legende"></p>${losange(-1,'Choix précédent')}<button class="choix"></button>${losange(1,'Choix suivant')}</nav>`
 document.body.append(panneau)
 const el=s=>panneau.querySelector(s),nav=el('nav'),fleches=[...panneau.querySelectorAll('.losange')]
 const memoire=(k,def)=>{try{return localStorage.getItem('sillage.'+k)??def}catch{return def}}
 const garder=(k,v)=>{try{localStorage.setItem('sillage.'+k,v)}catch{}}
 let dessin=null,temps=0,lecture=true,refaire=true,titre=0,leger=false,lenteur=0,avant=0
 let courant='titre',index=0,actions=[],regle=false,pause=false,attente=false,precedent='',liberer=false
 const reduit=matchMedia('(prefers-reduced-motion: reduce)').matches
 const droit=matchMedia('(max-aspect-ratio:1/1)')
 let mouvement=memoire('animation',reduit?'0':'1')==='1'
 const cadrage=memoire('cadre320','E')
 if(!VQ.has('vue')&&Object.hasOwn(VUES,cadrage))valleeVue(cadrage)
 // Le menu vise 320 × 180 (CH_MENU), le cadre d'origine : pixels entiers, écran rempli. Téléphone tenu droit : le cadre d'origine.
 let format={k:6}
 function cadrer(){
  const r=devicePixelRatio||1,dw=Math.round(innerWidth*r),dh=Math.round(innerHeight*r)
  if(droit.matches)format={k:Math.max(innerWidth,innerHeight*1.6)*r<=1000?3:6}
  else{
   const f=chTailler(dw,dh,CH_MENU),z=f.zoom||Math.min(dw/f.l,dh/f.h),[mx,my]=chMarge(f.l,f.h)
   const x=Math.round((dw-f.l*z)/2),y=Math.round((dh-f.h*z)/2),s=(n,v)=>panneau.style.setProperty('--'+n,v)
   format={k:!f.zoom?3:z<=7||z%2?z:z/2,l:f.l,h:f.h,mx,my}
   s('l',f.l);s('h',f.h);s('u',z/r+'px');s('x',x/r+'px');s('y',y/r+'px');s('ox',(x+mx*z)/r+'px');s('oy',(y+my*z)/r+'px')
  }
  dessin=null;refaire=true
 }
 let tarde
 window.addEventListener('resize',()=>{clearTimeout(tarde);tarde=setTimeout(cadrer,120)})
 // Les losanges se calent sur le mot le plus long de la page : ils ne bougent pas quand on défile.
 const regleMot=document.createElement('canvas').getContext('2d')
 function caler(){
  regleMot.font='100px Fil'
  const large=Math.max(...actions.map(a=>regleMot.measureText(a.valeur?.()??a.nom).width))*.1286
  const taille=Math.min(1,56/large)
  nav.style.setProperty('--taille',taille)
  nav.style.setProperty('--ecart',Math.max(24,large*taille/2)+7)
 }
 document.fonts.load('100px Fil').then(caler)
 function montrer(sens=0){
  const a=actions[index],vieux=el('.choix:not(.part)'),mot=document.createElement('button'),valeur=a.valeur?.()
  mot.className='choix'
  mot.textContent=valeur??a.nom
  mot.setAttribute('aria-label',valeur===undefined?a.nom:a.nom+' '+valeur)
  mot.onclick=()=>agir()
  nav.querySelectorAll('.part').forEach(e=>e.remove())
  if(sens){
   nav.style.setProperty('--sens',sens)
   mot.classList.add('arrive')
   const ombre=vieux.cloneNode(true)
   ombre.classList.replace('arrive','part')||ombre.classList.add('part')
   ombre.setAttribute('aria-hidden','true');ombre.tabIndex=-1
   ombre.onanimationend=()=>ombre.remove()
   nav.append(ombre)
   if(reduit)ombre.remove()
  }
  vieux.replaceWith(mot)
  const legende=valeur!==undefined?a.nom:courant==='abandon'?'Quitter la traversée ?':pause&&courant==='titre'?'Pause':''
  el('.legende').textContent=legende
  nav.classList.toggle('value',!!legende)
  nav.classList.toggle('regle',regle)
  fleches.forEach(f=>f.hidden=actions.length<2)
  mot.focus({preventScroll:true})
 }
 function pousser(d){
  const f=fleches[d<0?0:1]
  f.classList.add('pousse')
  clearTimeout(f.repos);f.repos=setTimeout(()=>f.classList.remove('pousse'),190)
 }
 function tourner(d){
  pousser(d);soundInit()
  if(regle){actions[index].regler(d);montrer()}
  else if(actions.length>1){index=(index+d+actions.length)%actions.length;montrer(d)}
  valleeCloche(440+index*55)
 }
 function fermer(){
  if(attente||!vallee.pret()||!imgs.atlas?.naturalWidth)return
  attente=true;liberer=true;clear()
  valleeRender()
  panneau.classList.add('ferme')
  setTimeout(()=>{
   panneau.hidden=true;lecture=false;attente=false;last=0
   panneau.classList.remove('ferme')
   document.body.classList.remove('titreOuvert');clear()
  },reduit?0:430)
 }
 function jouer(){
  if(!pause){valleeReset();vGel=false;vRalenti=1;vPas=0;vEclabousse=null}
  fermer()
 }
 function retour(){
  if(regle){regle=false;montrer()}
  else if(courant!=='titre')afficher('titre')
  else if(pause)fermer()
 }
 function afficher(page,i=0){
  courant=page;index=i;regle=false;refaire=true
  el('.credits').hidden=page!=='credits'
  if(page==='titre'){
   actions=[{nom:pause?'Reprendre':'Jouer',fn:jouer},{nom:'Réglages',fn:()=>afficher('options')},{nom:'Crédits',fn:()=>afficher('credits')}]
   if(pause)actions.push({nom:'Accueil',fn:()=>afficher('abandon')})
   else if(navigator.userAgent.includes('Electron/'))actions.push({nom:'Quitter',fn:()=>window.close()})
  }else if(page==='options'){
   actions=[
    {nom:'Volume',continu:true,valeur:()=>String(muted?0:volume.value),regler:d=>{
     volume.value=clamp((muted?0:volume.valueAsNumber)+d*5,0,100)
     muted=!volume.valueAsNumber;updateSound()
    }},
    {nom:'Cadrage',valeur:()=>vue,regler:d=>{valleeVue('ABCDE'[('ABCDE'.indexOf(vue)+d+5)%5]);garder('cadre320',vue)}},
    {nom:'Animation',valeur:()=>mouvement?'Oui':'Non',regler:()=>{mouvement=!mouvement;garder('animation',+mouvement)}},
    {nom:'Retour',fn:retour}]
  }else if(page==='abandon')actions=[{nom:'Annuler',fn:retour},{nom:'Confirmer',fn:()=>{pause=false;valleeReset();afficher('titre')}}]
  else actions=[{nom:'Retour',fn:retour}]
  caler();montrer()
 }
 // Valider : ouvre une page, change une valeur, ou prend en main un réglage continu (les losanges restent allumés).
 function agir(){
  if(attente)return
  const a=actions[index]
  soundInit()
  if(a.fn)a.fn()
  else{a.continu?regle=!regle:a.regler(1);montrer()}
  valleeCloche(220+index*55)
 }
 function ouvrir(enJeu){
  clear();lecture=true;pause=enJeu;panneau.hidden=false
  document.body.classList.add('titreOuvert')
  afficher('titre')
 }
 function commande(k){
  if(attente)return
  if(k==='gauche'||k==='droite')tourner(k==='gauche'?-1:1)
  if(k==='haut'||k==='bas'){
   const a=actions[index]
   if(a.regler){a.regler(k==='haut'?1:-1);soundInit();montrer();valleeCloche(440+index*55)}
   else tourner(k==='haut'?-1:1)
  }
  if(k==='valider')agir()
  if(k==='retour')retour()
 }
 const touches={ArrowUp:'haut',ArrowDown:'bas',ArrowLeft:'gauche',ArrowRight:'droite',Enter:'valider',Space:'valider',Escape:'retour'}
 window.addEventListener('keydown',e=>{
  if(gallery.open||e.altKey||e.ctrlKey||e.metaKey||e.code==='F11')return
  if(!lecture){
   if(e.code==='Escape'&&!e.repeat&&!document.fullscreenElement){e.stopImmediatePropagation();ouvrir(true)}
   return
  }
  e.stopImmediatePropagation()
  if(e.code==='Tab')return
  e.preventDefault()
  if(e.repeat&&!e.code.startsWith('Arrow'))return
  if(document.activeElement.closest('.losange')&&['Space','Enter'].includes(e.code))document.activeElement.click()
  else commande(touches[e.code])
 },true)
 fleches.forEach((f,i)=>{f.onclick=()=>tourner(i?1:-1)})
 // Au doigt : glisser d'un côté fait défiler.
 let doigt=null
 panneau.onpointerdown=e=>{doigt=e.pointerType==='mouse'?null:e.clientX}
 panneau.onpointerup=e=>{
  const d=doigt===null?0:e.clientX-doigt
  doigt=null
  if(Math.abs(d)>45&&!attente)tourner(d<0?1:-1)
 }
 droit.onchange=cadrer
 cadrer()
 const bouton=document.createElement('button')
 bouton.textContent='Ⅱ';bouton.className='icon';bouton.title='Pause (Échap)'
 bouton.setAttribute('aria-label','Pause')
 bouton.onclick=()=>ouvrir(true)
 $('reset').before(bouton)
 ouvrir(false)
 return dt=>{
  let pad
  try{pad=Array.from(navigator.getGamepads()).find(p=>p?.connected)}catch{}
  const b=i=>pad?.buttons[i]?.pressed
  const k=b(9)?'start':b(0)?'valider':b(1)?'retour':b(12)||pad?.axes[1]<-.6?'haut':b(13)||pad?.axes[1]>.6?'bas':b(14)||pad?.axes[0]<-.6?'gauche':b(15)||pad?.axes[0]>.6?'droite':''
  if(k&&k!==precedent&&!liberer){
   if(k==='start'){if(!lecture)ouvrir(true);else if(pause)fermer();else commande('valider')}
   else if(lecture)commande(k)
  }
  precedent=k
  if(!b(0)&&!b(1)&&!b(9))liberer=false
  if(!lecture&&liberer){impactFrame(dt);render();return true}
  if(!lecture)return false
  if(vallee.pret()){
   // Le titre sort de la brume ; il s'efface devant les crédits, sauf quand ils ont leur place dessous.
   const but=courant==='credits'&&!droit.matches?0:1
   if(mouvement){temps+=dt;titre+=Math.sign(but-titre)*Math.min(Math.abs(but-titre),dt/(but?1.5:.5))}
   else if(titre!==but){titre=but;refaire=true}
   if(mouvement||refaire||!dessin){
    // Machine lente : même décor, peint avec quatre fois moins de points.
    const top=performance.now(),q=top-avant
    avant=top
    if(mouvement&&!leger&&q<400&&(lenteur=lenteur*.97+q*.03)>30){leger=true;dessin=null}
    dessin??=aubeMenu(el('canvas'),{...format,k:leger?Math.min(3,format.k):format.k})
    dessin(temps,titre*titre*(3-2*titre));refaire=false
   }
  }
  return true
 }
}
