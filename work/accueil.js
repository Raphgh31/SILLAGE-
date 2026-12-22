// Le titre est un tableau indépendant du monde simulé. Le fond est composé une
// fois par variante, à partir des mêmes plans que la traversée.
function paysageTitre(canvas,scene){
 const fond=document.createElement('canvas'),w=960,h=540
 fond.width=canvas.width=w;fond.height=canvas.height=h
 const m=fond.getContext('2d'),c=canvas.getContext('2d')
 m.imageSmoothingEnabled=c.imageSmoothingEnabled=false
 const arche=scene===2,lagon=scene===1
 function voile(ctx,grad,tons){
  tons.forEach(([pos,color])=>grad.addColorStop(pos,color))
  ctx.fillStyle=grad;ctx.fillRect(0,0,w,h)
 }
 function astre(ctx,x,y,r,color){
  voile(ctx,ctx.createRadialGradient(x,y,0,x,y,r),[[0,color],[1,color.slice(0,7)+'00']])
 }
 function plan(n,x,y,k=1,opacity=1){
  const p=plane(n)
  m.globalAlpha=opacity
  m.drawImage(vImages[n],Math.round(x+p.u*k),Math.round(y+p.v*k),Math.round(p.w*k),Math.round(p.h*k))
  m.globalAlpha=1
 }
 function trait(points,color,ep=1){
  m.strokeStyle=color;m.lineWidth=ep;m.beginPath()
  for(const [x,y] of points)m.lineTo(x,y)
  m.stroke()
 }
 const sx=arche?261:lagon?480:715,sy=lagon?144:171
 voile(m,m.createLinearGradient(0,0,0,465),arche?
  [[0,'#1b243e'],[.32,'#995461'],[.65,'#ef995c'],[1,'#302138']]:
  [[0,'#061325'],[.42,lagon?'#1f4659':'#355b80'],[.78,'#9cc8d8'],[1,'#233751']])
 astre(m,sx,sy,305,arche?'#ffcd83':'#8accff98')
 for(let i=1;i<200;i++){
  m.fillStyle=i%9?'#e1f4ff66':'#ffffff'
  m.fillRect((i*i*31+41*i)%960,(i*1837)%235,1,1)
 }
 m.fillStyle=arche?'#ffe9b7':'#d7f6ff'
 m.beginPath();m.arc(sx,sy,lagon?78:60,0,Math.PI*2);m.fill()
 plan('loin',220,417,1.3,.49)
 plan('chaine',-94,443,1.2,.64)
 if(lagon){
  for(let i=0;i<2;i++){
   m.save()
   if(i){m.translate(w,0);m.scale(-1,1)}
   m.beginPath();m.rect(0,0,480,540);m.clip()
   plan('vestiges',-1800,542,1.4)
   m.restore()
  }
 }else if(arche)plan('vestiges',-137,526,1.55)
 else plan('vestiges',-692,558,1.51)
 m.globalCompositeOperation='multiply'
 voile(m,m.createLinearGradient(0,0,0,435),[[0,arche?'#ffbf95':'#bfdcff'],[.78,arche?'#bd6666':'#6987ad'],[1,'#314361']])
 m.globalCompositeOperation='source-over'
 astre(m,sx,sy,218,arche?'#ffb05b99':'#c5edff60')
 if(!lagon){
  // Surplomb au premier plan, taillé dans la falaise à l'arbre.
  m.save()
  if(!arche){m.translate(960,0);m.scale(-1,1)}
  m.beginPath();m.rect(0,140,357,400);m.clip()
  for(const n of ['jeu','avant'])plan(n,345-1566*1.65,413+216*1.65,1.65)
  m.restore()
 }
 // Les câbles ferment le haut de l'image, loin de la typographie.
 if(!lagon){
  m.save()
  if(arche){m.translate(960,0);m.scale(-1,1)}
  for(const [dy,ep] of [[0,2],[13,1],[-28,4]]){
   const pts=[]
   for(let i=0;i<400;i++){
    const y=49+dy-.00193*(i-226)**2
    pts.push([560+i,y])
    if(ep===2&&[162,266,326].includes(i)){
     const x=560+i
     trait([[x,y],[x,y+23]],'#0b1528',2)
     trait([[x,y+21],[x,y+40]],'#101a2d',6)
     trait([[x,y+24],[x,y+35]],'#d48451',1)
    }
   }
   trait(pts,'#0e1a2e',ep)
  }
  m.restore()
 }
 const ombre=m.createLinearGradient(arche?960:0,0,arche?0:960,0)
 if(lagon){
  voile(m,m.createLinearGradient(0,0,0,540),[[0,'#05132461'],[.34,'#0a1c3077'],[.79,'#051123a9'],[1,'#071423a3']])
  astre(m,480,255,360,'#041022ff')
 }else voile(m,ombre,[[0,'#060f20fa'],[.26,'#09162cf7'],[.47,'#0b1930ca'],[.72,'#0c203117'],[1,'#05122933']])
 voile(m,m.createLinearGradient(0,375,0,540),[[0,'#030c1d00'],[1,'#020a18ed']])
 if(!lagon){
  m.save();m.beginPath();m.rect(0,415,960,125);m.clip()
  plan('lisiere',arche?-25:903,558,1);m.restore()
 }
 return t=>{
  c.drawImage(fond,0,0)
  if(arche){
   astre(c,263,104,52,'#ffb85455')
   c.fillStyle='#ffdc96';c.fillRect(261,76,6,40)
   astre(c,263,176,68,'#ffe19f55')
  }else if(!lagon){
   astre(c,614,271,52,'#ffb35a45')
   astre(c,614,271,12,'#ffdc9999')
  }
  if(lagon){
   for(const x of [126,834]){
    for(let i=0;i<4;i++){
     c.fillStyle=i===2?'#ffe9b8':'#cb8555'
     c.fillRect(x-13+i*8,144,3,17)
    }
    astre(c,x,153,43,'#ffac5649')
   }
   for(let i=0;i<104;i++){
    const d=Math.round((1+i*.047)*Math.sin(i*42+t*1.3))
    c.drawImage(fond,0,388-i*3,960,1,d,436+i,960,1)
   }
   voile(c,c.createLinearGradient(0,436,0,540),[[0,'#4286a649'],[1,'#050e20e9']])
   for(let i=0;i<25;i++){
    c.fillStyle='#98dcff55'
    c.fillRect(480+Math.round(68*Math.sin(i*417+t*.23)),437+i*2,Math.round(19+16*Math.sin(i+t)),1)
   }
  }else{
   const x=arche?256:704
   c.save();c.translate(x,414);c.scale(arche?1:-1,1)
   const poses=meta.clips.repos
   c.drawImage(tintedCell(poses[Math.floor(t*1000/meta.idle_ms)%poses.length],false),-132,-188+Math.round(3*Math.sin(t*2)),320,224)
   c.restore()
   const feu=arche?306:654
   astre(c,feu,324,44,'#ff7b32a1')
   c.fillStyle='#ffcb73';c.fillRect(feu-3,321,7,7)
   c.fillStyle='#fff4c2';c.fillRect(feu-1,322,3,4)
   for(let i=0;i<49;i++){
    c.fillStyle=i%12<8?'#a53224':'#df5034'
    c.fillRect(feu+(arche?i:-i),339+Math.round(i*.11*Math.sin(t*5-i*.17)),1,10-Math.floor(i/6))
   }
  }
  for(let i=1;i<310;i++){
   const k=i%4
   c.globalAlpha=.23+.13*k+.12*Math.sin(i+t*2)
   c.fillStyle=arche?'#ffeac9':'#fff'
   c.fillRect(Math.floor((i*97+t*(5+k*4)+7*Math.sin(t+i))%970),Math.floor((i*i*187+t*(12+k*7))%548),k===3?2:1,k===3?2:1)
  }
  c.globalAlpha=1
 }
}

// Lettrage dessiné pour le jeu. La clef en cuivre traverse le A.
const vTitreLogo=`<svg viewBox="0 0 480 130" role="img" aria-label="Sillage">
<g fill="currentColor" stroke="none">
<path d="M53 30Q44 19 29 20C4 21 3 48 24 60L39 69C61 82 48 104 31 102Q10 101 7 82L5 82L6 102Q18 108 31 107C61 107 70 76 46 61L26 49C8 37 19 24 31 24Q49 24 52 41H54V20Z"/>
<path id="i" d="M76 22H108V24L97 26V101L108 103V105H76V103L86 101V26L76 24Z"/>
<path id="l" d="M124 22H156V24L145 26V100H169Q180 99 185 84H187L183 105H124V103L134 101V26L124 24Z"/>
<path d="M193 22H225V24L214 26V100H238Q247 99 251 90L279 20L312 101L321 103V105H287V103L299 101L289 75H263L253 101L263 103V105H193V103L203 101V26L193 24ZM265 70H287L276 42Z" fill-rule="evenodd"/>
<path d="M393 30Q379 20 362 20C300 20 302 108 363 107Q380 107 395 99V74L403 71V69H371V71L384 74V98C321 126 316 21 363 24Q389 24 393 44H395V20Z"/>
<path d="M416 22H472L473 39H471L465 27H437V59H458L462 49H464V74H462L458 64H437V100H465L474 85H476L472 105H416V103L426 101V26L416 24Z"/>
</g><g stroke="#ffca86" stroke-width="1" fill="none">
<path d="M279 2L282 10L279 18L276 10Z M265 115H293 M279 110V127"/>
<path d="M0 115H255M303 115H480" opacity=".58"/></g></svg>`

let vAccueil=null
function accueilInit(){
 if(!VALLEE||['jeu','capture','volumes'].some(k=>VQ.has(k)))return
 document.title='Sillage • La ligne muette'
 const css=document.createElement('style')
 css.textContent=`
 body.titreOuvert :is(header,footer,#touch,#vueLabel){visibility:hidden!important}
 #titreJeu{position:fixed;inset:0;background:#081323;z-index:20;overflow:hidden;color:#f8f2e5;
  --u:min(1vw,1.7778dvh);font-family:Georgia,'Times New Roman',serif}
 #titreJeu[hidden]{display:none}
 #titreJeu canvas{position:absolute;width:100%;height:100%;object-fit:cover}
 #titreJeu .centre{position:absolute;left:26%;top:48%;transform:translate(-50%,-50%);width:calc(40 * var(--u));text-align:center}
 #titreJeu[data-scene="1"] .centre{left:50%}
 #titreJeu[data-scene="2"] .centre{left:74%}
 #titreJeu svg{width:100%;height:auto;filter:drop-shadow(0 3px 8px #081124aa)}
 #titreJeu h1{margin:0;font:inherit;line-height:0}
 #titreJeu h2{color:#f7ce97;letter-spacing:.31em;text-transform:uppercase;font:500 calc(1.13 * var(--u)) system-ui;letter-spacing:.38em;margin:calc(1.3 * var(--u)) 0 calc(4.2 * var(--u))}
 #titreJeu button{background:none;border:0;border-radius:0;color:#d4dfeb;position:relative;
  font:normal calc(2.12 * var(--u)) Georgia,serif;height:calc(4.3 * var(--u));letter-spacing:.06em;outline:none}
 #titreJeu h2:before,#titreJeu h2:after{content:'';display:inline-block;width:10%;height:1px;background:linear-gradient(90deg,transparent,#dfb776);vertical-align:middle;margin:0 4%}
 #titreJeu h2:after{transform:rotate(180deg)}
 #titreJeu .choix{display:flex;flex-direction:column;align-items:center}
 #titreJeu .choix button{min-width:55%}
 #titreJeu .choix button.actif{color:#ffdaa3;text-shadow:0 0 17px #ffae5696}
 #titreJeu .actif:before,#titreJeu .actif:after{content:'';position:absolute;top:50%;width:calc(4 * var(--u));height:calc(.88 * var(--u));background:currentColor;clip-path:polygon(0 46%,73% 42%,87% 0,100% 50%,87% 100%,73% 58%,0 54%)}
 #titreJeu .actif:before{left:0;transform:translate(-65%,-50%)}
 #titreJeu .actif:after{right:0;transform:translate(65%,-50%) rotate(180deg)}
 #titreJeu .serie{display:flex;align-items:center;justify-content:center;position:absolute;bottom:4%;left:50%;transform:translateX(-50%);font:500 max(11px,calc(1 * var(--u))) system-ui;letter-spacing:.22em;text-transform:uppercase;color:#b1c6dc;white-space:nowrap}
 #titreJeu .serie button{font:normal max(26px,calc(2.45 * var(--u))) Georgia;min-width:44px;min-height:36px;color:#edc590}
 #titreJeu .serie span{min-width:14em;text-align:center}
 #titreJeu .serie button:hover,#titreJeu .serie button:focus-visible{color:white;text-shadow:0 0 9px white}
 #titreJeu p{margin:0 auto 1.5em;font:normal max(12px,calc(1.25 * var(--u)))/1.6 system-ui;color:#d4dfeb}
 #titreJeu .second h1{width:62%;margin:auto}
 #titreJeu .second h2{margin-bottom:calc(2 * var(--u))}
 #titreJeu .second .choix button{font-size:calc(1.85 * var(--u))}
 #titreJeu .actif strong{color:#fff3ce}
 #titreJeu strong{color:#9bcbd8;letter-spacing:0;font-weight:400}
 #titreJeu .choix .regler{padding:0 9px;display:inline-grid;place-items:center;min-width:30px;height:100%}
 #titreJeu .regler:hover{color:white}
 #titreJeu.ferme{pointer-events:none;animation:disparition .45s ease both}
 @keyframes disparition{to{opacity:0}}
 @media(max-aspect-ratio:4/3){
 #titreJeu{--u:min(1.6vw,1.65dvh)}
 #titreJeu .centre,#titreJeu[data-scene] .centre{left:50%;width:min(78vw,65dvh)}
 #titreJeu canvas{opacity:.52}
 #titreJeu .choix button,#titreJeu .second .choix button{height:6.4dvh;font-size:min(5vw,3dvh)}
 #titreJeu h2{font-size:min(3vw,1.8dvh);margin-bottom:5dvh}
 }
 @media(max-aspect-ratio:3/4){
 #titreJeu canvas{height:44dvh;opacity:1;mask-image:linear-gradient(black 68%,transparent)}
 #titreJeu[data-scene="2"] canvas{object-position:9% center}
 #titreJeu[data-scene="0"] canvas{object-position:91% center}
 #titreJeu[data-scene] .centre{top:64%;width:min(82vw,56dvh)}
 #titreJeu h2{margin-bottom:2.6dvh}
 #titreJeu .second p{font-size:min(3.2vw,1.65dvh)}
 }
 @media(max-height:500px){#titreJeu .choix button,#titreJeu .second .choix button{height:8.7dvh;font-size:4.4dvh}
 #titreJeu p{font-size:3.1dvh}#titreJeu .serie{bottom:1%}}
 @media(prefers-reduced-motion:reduce){#titreJeu.ferme{animation:none}}
 `
 document.head.append(css)
 const panneau=document.createElement('section')
 panneau.id='titreJeu'
 panneau.setAttribute('aria-label','Menu de Sillage')
 panneau.innerHTML=`<canvas aria-hidden="true"></canvas><div class="centre"><h1>${vTitreLogo}</h1>
 <h2></h2><p></p><div class="choix"></div></div>
 <div class="serie"><button aria-label="Paysage précédent">‹</button><span aria-live="polite"></span><button aria-label="Paysage suivant">›</button></div>`
 document.body.append(panneau)
 const el=s=>panneau.querySelector(s),choix=el('.choix')
 const memoire=(k,def)=>{try{return localStorage.getItem('sillage.'+k)??def}catch{return def}}
 const garder=(k,v)=>{try{localStorage.setItem('sillage.'+k,v)}catch{}}
 let scene=Number(memoire('titre',2)),dessin=null,temps=0,lecture=true
 if(![0,1,2].includes(scene))scene=2
 let courant='titre',index=0,actions=[],pause=false,attente=false,precedent='',liberer=false
 const reduit=matchMedia('(prefers-reduced-motion: reduce)').matches
 let mouvement=memoire('animation',reduit?'0':'1')==='1'
 const cadrage=memoire('cadre','B')
 if(!VQ.has('vue')&&Object.hasOwn(VUES,cadrage))valleeVue(cadrage)
 function variante(d){
  scene=(scene+d+3)%3;garder('titre',scene);dessin=null
  panneau.dataset.scene=scene
  el('.serie span').textContent=['Le Dormeur','Le Lagon','L’Arche'][scene]
 }
 function selection(i,focus=true){
  index=(i+actions.length)%actions.length
  ;[...choix.children].forEach((b,j)=>{
   b.classList.toggle('actif',j===index)
   b.tabIndex=0
  })
  if(focus)choix.children[index].focus({preventScroll:true})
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
  if(courant!=='titre')afficher('titre')
  else if(pause)fermer()
 }
 function afficher(page,i=0){
  courant=page
  const accueil=page==='titre'
  el('.centre').classList.toggle('second',!accueil)
  el('h2').textContent={titre:pause?'Pause':'La ligne muette',options:'Réglages',credits:'Crédits',abandon:'Retour au titre'}[page]
  const texte=el('p')
  texte.hidden=accueil||page==='options'
  texte.innerHTML=page==='credits'?'Raphgh31 · Création et direction artistique<br>Développement avec Codex<br><br>Sons · HaelDB et artisticdude (CC0)<br>Pas sur sol dur · swuing et congusbongus<br>CC BY 3.0 · Extraits filtrés et superposés':page==='abandon'?'La traversée en cours sera perdue.':''
  const changer=(nom,valeur,fn)=>[nom,d=>{fn(d);afficher(page,index)},valeur]
  if(accueil){
   actions=[[pause?'Reprendre':'Jouer',jouer],['Réglages',()=>afficher('options')],['Crédits',()=>afficher('credits')]]
   if(pause)actions.push(['Retour au titre',()=>afficher('abandon')])
   else if(navigator.userAgent.includes('Electron/'))actions.push(['Quitter',()=>window.close()])
  }else if(page==='options'){
   actions=[
    changer('Volume',(muted?0:volume.value)+' %',d=>{
     volume.value=clamp((muted?0:volume.valueAsNumber)+d*5,0,100)
     muted=!volume.valueAsNumber;updateSound()
    }),
    changer('Cadrage',vue,d=>{valleeVue('ABC'[('ABC'.indexOf(vue)+d+3)%3]);garder('cadre',vue)}),
    changer('Animation du menu',mouvement?'Oui':'Non',()=>{mouvement=!mouvement;garder('animation',+mouvement)}),
    ['Retour',retour]]
  }else if(page==='abandon')actions=[['Annuler',retour],['Confirmer',()=>{pause=false;valleeReset();afficher('titre')}]]
  else actions=[['Retour',retour]]
  choix.replaceChildren()
  actions.forEach(([nom,fn,valeur],j)=>{
   const b=document.createElement('button')
   b.textContent=nom
   if(valeur)b.insertAdjacentHTML('beforeend',`<strong><span class="regler" data-d="-1">‹</span>${valeur}<span class="regler">›</span></strong>`)
   b.onpointermove=e=>{if(e.pointerType==='mouse'&&index!==j)selection(j)}
   b.onfocus=()=>selection(j,false)
   b.onclick=e=>{selection(j);agir(Number(e.target.dataset.d)||1)}
   choix.append(b)
  })
  selection(i)
 }
 function agir(d){
  if(attente)return
  soundInit();actions[index][1](d);valleeCloche(220+index*55)
 }
 function ouvrir(enJeu){
  clear();lecture=true;pause=enJeu;panneau.hidden=false
  document.body.classList.add('titreOuvert')
  afficher('titre')
 }
 function commande(k){
  if(attente)return
  if(k==='haut'||k==='bas'){
   selection(index+(k==='haut'?-1:1));soundInit();valleeCloche(440+index*55)
  }
  if(k==='gauche'||k==='droite'){
   const d=k==='gauche'?-1:1
   if(actions[index][2])agir(d);else variante(d)
  }
  if(k==='valider')agir(1)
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
  if(document.activeElement.closest('.serie')&&['Space','Enter'].includes(e.code))document.activeElement.click()
  else commande(touches[e.code])
 },true)
 el('.serie button').onclick=()=>variante(-1)
 el('.serie button:last-child').onclick=()=>variante(1)
 const bouton=document.createElement('button')
 bouton.textContent='Ⅱ';bouton.className='icon';bouton.title='Pause (Échap)'
 bouton.setAttribute('aria-label','Pause')
 bouton.onclick=()=>ouvrir(true)
 $('reset').before(bouton)
 variante(0);ouvrir(false)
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
   if(mouvement)temps+=dt
   if(!dessin||mouvement){
    dessin??=paysageTitre(el('canvas'),scene)
    dessin(temps)
   }
  }
  return true
 }
}
