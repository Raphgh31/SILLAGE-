from pathlib import Path
s=Path('sunset/game.html').read_text().replace('0,48 à 1,6 s','0,48 à 1,2 s')
s=s.replace('</style>',Path('room.css').read_text()+'</style>').replace('Terrain d’essai en vue de côté','Salle grise de test des mouvements').replace('<nav>','''<nav>
<button class="icon" id="reset" title="Retour au départ (R)" aria-label="Retour au départ"><svg viewBox="0 0 24 24"><path d="M3 11a9 9 0 1 1 2.5 7M3 4v7h7"/></svg></button>''')
s=s.replace('<div class="hint" id="attackHint">','''<div class="hint" id="jumpHint"><div class="pair"><kbd style="font-size:12px">Espace</kbd><b class="pad">△</b></div>Saut / mur</div>
<div class="hint" id="attackHint">''')
s=s.replace('</svg></button></div></div>\n<dialog','''</svg></button><button data-act="jump" aria-label="Saut et rebond mural"><svg viewBox="0 0 24 24"><path d="m4 12 8-8 8 8m-8-7v15"/></svg></button></div></div>
<dialog''')
s=s.replace('<button>Source · 594</button>','<button>Saut en course</button><button>Appui mural</button><button>Saut vertical</button><button>Salto avant</button><button>Voltige</button><button>Virage glissé</button><button>Suspension</button><button>Source · 594</button>')
s=s.replace("scale=W.height/360","scale=W.height/464").replace('padMode=false,particles=[]','padMode=false')
s=s.replace("if(gallery.open)return\n if(mode==='slide'", "if(gallery.open)return\n if(m==='jump'){jumpPress();return}\n if(!ground||mode==='low')return\n if(mode==='slide'")
s=s.replace("fx('slide');dust(7)","fx('slide')")
s=s.replace(' if(axis||att||sl)device(true)',""" const jump=btn(3)||btn(4),reset=btn(9)
 if(axis||att||sl||jump||reset)device(true)
 if(reset&&!past[3])resetRoom()
 if(jump&&!past[2])jumpPress()""").replace('past=[att,sl]','past=[att,sl,jump,reset]')
s=s.replace(" if(!['KeyA'", """ if(k==='KeyR'){if(!e.repeat)resetRoom();return}
 if(!['ArrowUp','KeyW','KeyZ','KeyA'""")
s=s.replace("if(['KeyJ','KeyO','Space'].includes(k))","if(['Space','ArrowUp','KeyW','KeyZ'].includes(k))jumpPress();if(['KeyJ','KeyO'].includes(k))")
s=s.replace("axis=0;queued='';last=0","axis=0;queued='';jumpRequest=0;last=0")
s=s.replace("['attack','slide'].includes(b.dataset.act)","['jump','attack','slide'].includes(b.dataset.act)")
s=s.replace("const stick=gp.axes[0]||0, lim=axis?.17:.27", "const stick=gp.axes[0]||0")
s=s.replace("Math.abs(stick)>lim?Math.sign(stick):0","stickCurve(stick)")
s=s.replace("dir=direction()||dir;mode=m","dir=Math.sign(direction())||dir;mode=m")
s=s.replace(" if(mode==='slide'||mode==='attack'){",""" if(mode==='attack'&&m==='attack'&&!followUp){
  followUp=true
  return
 }
 if(mode==='slide'||mode==='attack'){""")
s=s.replace("age>1.04-.16", "attackOpen()")
s=s.replace("mode=m;age=0;queued='';","mode=m;age=0;queued='';followUp=false;if(m==='attack')startAttack();")
s=s.replace('if(att&&!past[0])action', 'if((btn(2)&&!past[4])||(btn(raw?0:1)&&!past[5]))action')
s=s.replace('past=[att,sl,jump,reset]', 'past=[att,sl,jump,reset,btn(2),btn(raw?0:1)]')
s=s.replace('Enchaînement</div>', 'Attaque ×2</div>')
s=s[:s.index('function dust')] +s[s.index('// Position in sprite'):]
s=s[:s.index('let entryLeft=0')]+Path('room.js').read_text()+Path('paint.js').read_text()+Path('boss.js').read_text()+Path('scarab.js').read_text()+Path('fauche.js').read_text()+Path('bastion.js').read_text()+Path('impacts.js').read_text()+'/*@vallee.js@*/'+s[s.index('let tab=0'):]
s=s.replace('tab===4','tab===11').replace('tab!==4','tab!==11').replace('k===4','k===11')
s=s.replace("id>=87?slide.hold_frame_ms:k===3?meta.idle_ms:meta.normalized_ms","k===5?80:(id>=87&&id<95)?slide.hold_frame_ms:k===3?meta.idle_ms:meta.normalized_ms")
s=s.replace("','Minutage du premier","','12 poses · En course, l’extension est plus brève. Les rebonds gardent le rythme d’origine.','Appui fixe de 1,4 s · Saute pour rebondir ou pousse vers le vide pour lâcher.','11 poses en vol et 6 à la réception · Le rythme suit la hauteur du saut. Une direction à la réception relance la course.','31 poses · Archive · Salto avant en pause.','24 poses · Saut de chat · Cours vers les petites marches pour les enchaîner.','12 poses · Inverse la direction en pleine course.','24 poses · Pousse vers la paroi quand les mains atteignent le rebord en hauteur.','Minutage du premier")
s=s.replace("setTab(mode==='attack'","setTab(meta.clips.virage.includes(pose)?9:!ground?(vault?(vault.suspended?10:8):wall?5:flipping?7:runningJump?4:6):mode==='attack'")
s=s.replace(' let total=0;starts=', ''' if(k===5){
  const {entry,entry_ms,loop_ms}=meta.wall_motion
  durations=ids.map((_,j)=>j<entry?entry_ms:loop_ms)
 }
 if(k===4)durations=meta.run_jump_ms
 if(k===9)durations=meta.turn_ms
 if(k===10)durations=meta.mantle.ms
 if(k===8)durations=meta.vault.ms
 if(k===7){
  durations=meta.salto_ms
  if(flipping&&rollFromRun)ids=meta.salto_run
 }
 if(k===6)durations=[...meta.vertical.flight_ms,...meta.vertical.landing_ms]
 let total=0;starts=''')
s=s.replace(' if(active===i)return', """ if(tab===6){
  const [body,...legs]=meta.vertical.sources[frame]
  const origin=legs.length?'Buste '+body+' · Jambes '+legs.join(' et '):'Pose '+body
  $('note').textContent=(frame<meta.vertical.flight?'En vol':'Réception')+' · Atlas d’origine (départ à 0) · '+origin
 }
 if(active===i)return""")
s=s.replace("mode==='idle'?3:0)}", "mode==='idle'?3:0);if(!ground&&ids.includes(pose))show(ids.indexOf(pose))}")
s=s.replace(' const ox=wide/2-cam',' document.body.classList.toggle("high",base< -32)\n const ox=wide/2-cam')
s=s.replace('<button>Attaques</button>', '<button>Deux coups</button><button id="solo">Un coup</button>')
s=s.replace("tabs=[...$('tabs').children]", "tabs=[...$('tabs').children].filter(b=>b.id!=='solo')")
s=s.replace('function setTab(k){', """let solo=false
$('solo').onclick=()=>setTab(2,true)
function setTab(k,single=false){
 solo=single
 $('solo').classList.toggle('on',solo)""")
s=s.replace(' if(k===1)ids=', ' if(solo)ids=[...meta.clips.attaques.slice(0,19),...meta.return_clip]\n if(k===1)ids=')
s=s.replace("toggle('on',k===j)","toggle('on',!solo&&k===j)")
s=s.replace(' tiles.scrollLeft=0;show(0)', """ if(solo)$('note').textContent='Un appui · Premier arc et retour. Appuie une deuxième fois avant la fin du geste pour enchaîner.'
 tiles.scrollLeft=0;show(0)""")
s=s.replace("mode==='idle'?3:0);if(!ground&&ids.includes(pose))","mode==='idle'?3:0,mode==='attack'&&!followUp);if((!ground||mode==='attack'||tab===9)&&ids.includes(pose))")
# The optional HD frames are restored separately in a Git checkout.
s=s.replace("if(location.protocol==='file:'){$('offline').hidden=true;$('images').hidden=true}", """$('images').hidden=$('hd').hidden=true
if(location.protocol==='file:')$('offline').hidden=true
else if(new URLSearchParams(location.search).has('hd')){
 const optional=(id,path)=>fetch(path,{method:'HEAD'}).then(r=>{
  if(r.ok&&!r.headers.get('content-type')?.includes('text/html'))$(id).hidden=false
 }).catch(()=>{})
 optional('images','Images.zip')
 optional('hd','hd/0000.png')
}""")
s=s.replace('c.clearRect(0,0,160,112);c.drawImage',"""c.clearRect(0,0,160,112)
 const suspended=meta.clips.suspension.includes(i)
 const n=(suspended?meta.clips.suspension:meta.clips.voltige).indexOf(i)
 if(n>=0){
  const [x,y]=(suspended?meta.mantle:meta.vault).track[n]
  c.fillStyle='#41465a';c.fillRect(66-x,94-y,160,112)
  c.fillStyle='#959bb5';c.fillRect(66-x,94-y,160,1)
 }
 c.drawImage""")
# Keep the original game template and source film intact.
s=s.replace('tab===11','tab===12').replace('tab!==11','tab!==12').replace('k===11','k===12')
s=s.replace('<button>Source · 594','<button>Salto arrière</button><button>Source · 594')
s=s.replace("','Minutage du premier","','68 poses · Archive · Salto arrière en pause.','Minutage du premier")
s=s.replace(' if(k===10)durations',' if(k===11)durations=meta.back_ms\n if(k===10)durations')
s=s.replace('setTab(meta.clips.virage','setTab(meta.clips.esquive.includes(pose)?11:meta.clips.virage').replace('||tab===9)','||tab===9||tab===11)')
s=s.replace(" if(m==='jump')", """ if(m==='dodge'){pressAir();return}
 if(mode==='dash'&&m!=='jump')return
 if(mode==='dodge'&&m!=='jump'){
  if(age>=touchTime-.10){queued=m;ttl=.13}
  return
 }
 if(m==='jump')""")
s=s.replace(' if(axis||att||sl||jump||reset)',""" const dodge=btn(6)||(gp.buttons[6]?.value||0)>(past[6] ? .18 : .35)
 if(dodge&&!past[6]&&!reset)action('dodge')
 if(axis||att||sl||jump||reset||dodge)""").replace('btn(raw?0:1)]','btn(raw?0:1),dodge]')
s=s.replace("'KeyK','Space'", "'KeyI','KeyK','Space'").replace("keys.add(k)","keys.add(k);if(k==='KeyI')action('dodge')")
s=s.replace("['jump','attack','slide']", "['jump','attack','slide','dodge']")
s=s.replace('tab===12','tab===13').replace('tab!==12','tab!==13').replace('k===12','k===13')
s=s.replace('<button>Source · 594','<button>Course murale</button><button>Source · 594')
s=s.replace("','Minutage du premier","','Impulsion et foulée · Active Fury (R2 ou U) et cours à fond vers un grand mur. Maintiens pour monter, relâche pour prendre appui ou saute pour rebondir.','Minutage du premier")
s=s.replace(' if(k===11)durations',' if(k===12){ids=[...meta.approach.map((_,i)=>331+i),...ids.slice(8),...ids.slice(0,8)];durations=[...meta.approach.map(()=>1000/240),...meta.wall_run.ms]}\n if(k===11)durations')
s=s.replace('setTab(meta.clips.esquive','setTab(corner?12:meta.clips.ascension.includes(pose)?12:meta.clips.esquive')
s=s.replace(' const suspended=meta.clips.suspension.includes(i)',""" if(meta.clips.ascension.includes(i)){
  c.fillStyle='#41465a';c.fillRect(83,0,77,112)
  c.fillStyle='#959bb5';c.fillRect(83,0,1,112)
 }
 const suspended=meta.clips.suspension.includes(i)""")
s=s.replace('</style>',"""#fury{position:relative;width:112px;padding:0;gap:7px;overflow:hidden;font-variant-numeric:tabular-nums;letter-spacing:.04em}
#fury::after{content:'';position:absolute;bottom:0;left:0;height:3px;width:var(--fill,100%);background:#ffbb89}
#fury.active{background:#713424ed;border-color:#ffc093;color:#fff4db}
#fury.cool{color:#ddd;background:#292930c9}
#fury.cool::after{background:#bbc6de}
#fury small{font-size:11px}
@media(max-width:620px){#fury{width:84px;font-size:12px;gap:4px}#brand{max-width:23vw}}
@media(max-width:355px){#brand{display:none}header{justify-content:flex-end}}
</style>""").replace('<nav>', '<nav><button id="fury" title="Fury · U / R2">FURY <small id="meter">U</small></button>')
s=s.replace(" if(dodge&&!past", """ const fury=btn(7)||(gp.buttons[7]?.value||0)>(past[7] ? .18 : .35)
 if(fury&&!past[7]&&!reset)activateFury()
 if(dodge&&!past""").replace('||reset||dodge)','||reset||dodge||fury)').replace(',dodge]',',dodge,fury]')
s=s.replace("'KeyI','KeyK'", "'KeyU','KeyI','KeyK'").replace("keys.add(k);","keys.add(k);if(k==='KeyU')activateFury();")
s=s.replace(" c.drawImage(imgs.atlas,i%7*160,Math.floor(i/7)*112,160,112,0,0,160,112)", """ if(i>=331){
  const [hx,hy]=meta.approach[i-331]
  c.fillStyle='#41465a';c.fillRect(66-hx,0,100,112);c.fillRect(0,57-hy,160,112)
 }
 if(tab===13)c.drawImage(imgs.atlas,i%7*160,Math.floor(i/7)*112,160,112,0,0,160,112)
 else c.drawImage(tintedCell(i,tab===12||!!furyLeft),0,0)""")
s=s.replace("function loop(now){",Path("looks.js").read_text()+Path('dash.js').read_text()+"\nfunction loop(now){")
s=s.replace("then(()=>requestAnimationFrame(loop))","then(()=>paletteQuery.has('dash')?dashLab():paletteQuery.has('nuancier')?showLooks():requestAnimationFrame(loop))")
s=s.replace("kind==='step'?", "kind==='wind'?[.19,2400,190,.23]:kind==='plant'?[.115,560,76,.32]:kind==='step'?")
s=s.replace('</style>','.sansdash :is(#airHint,#touch button[data-act=air]){display:none}\n</style>',1)
s=s.replace('<div class="hint" id="attackHint">','<div class="hint" id="airHint"><div class="pair"><kbd>I</kbd><b class="pad">L2</b></div>Dash</div><div class="hint" id="attackHint">')
s=s.replace('<button data-act="jump"', '<button data-act="air" aria-label="Dash au sol ou en vol">»</button><button data-act="jump"').replace("pointers.set(e.pointerId,b.dataset.act);","pointers.set(e.pointerId,b.dataset.act);if(b.dataset.act==='air')action('dodge');")
s=s.replace('if(i>=331){','if(i>=331&&i<AIR_FIRST){')
s=s.replace('<button>Source · 594</button>','<button>Source · 594</button><button>Dash en vol</button><button>Dash au sol</button>')
s=s.replace('ids=k===13?', 'ids=k>=14?Array.from({length:12},(_,n)=>(k===14?AIR_FIRST:GROUND_FIRST)+n):k===13?')
s=s.replace(' if(k===11)durations=', ' if(k>=14)durations=Array(12).fill(k===14?16:15)\n if(k===11)durations=')
s=s.replace('setTab(corner?12:', 'setTab(impulse?(impulse.ground?15:14):corner?12:').replace(" if(solo)$('note')"," if(k===14)$('note').textContent='Dash aérien · L2 ou I en vol. Une charge par saut.'\n if(solo)$('note')")
s=s.replace("paletteQuery.has('nuancier')?", "paletteQuery.has('nuancier')||paletteQuery.has('furies')?")
s=s.replace('#fury.active{background:#713424ed;border-color:#ffc093;color:#fff4db}', '#fury.active{background:#103949ed;border-color:var(--spark);color:#fff}#fury.active::after{background:var(--spark)}#airHint.used{opacity:.42}@media(max-width:760px){#airHint{display:none}}')
s=s.replace('if((!ground||','if((impulse||!ground||').replace(" if(k===14)$('note')"," if(k===15)$('note').textContent='Dash au sol · L2 ou I. Maintiens la direction pour repartir en course.'\n if(k===14)$('note')")
s=s[:s.index('function soundInit(){')]+Path('sound.js').read_text()+s[s.index("$('full').onclick"):]
s=s.replace("ctx,noise,queued","ctx,queued")
s=s.replace(' if(fury&&!past[7]'," if((axis||att||sl||jump||dodge||fury)&&!ctx)soundInit()\n if(fury&&!past[7]")
s=s.replace('<button class="icon" id="sound"', '<div id="audioControls"><button class="icon" id="sound"').replace('<button class="icon" id="full"', '''<div id="levels"><label for="volume">Bruitages <output id="percent"></output></label><input id="volume" type="range" min="0" max="100" step="1" value="65"></div></div><button class="icon" id="full"''')
s=s.replace('</style>',"""#audioControls{position:relative;display:flex}
#levels{position:absolute;right:0;top:100%;width:174px;padding:12px 15px 9px;border-radius:10px;background:#1a222bf5;color:#f5f5ee;visibility:hidden;transition:visibility 0s .17s;box-shadow:0 6px 20px #1113}
#audioControls:hover #levels,#audioControls:focus-within #levels,#audioControls.open #levels{visibility:visible;transition:none}
#levels label{display:flex;justify-content:space-between;font-size:13px;font-weight:600}
#percent{color:#86e9db;font-variant-numeric:tabular-nums}
#volume{width:100%;margin:7px 0 0;accent-color:#73d8cb;cursor:pointer;touch-action:none}
</style>""",1)
# Pirouette aérienne et accès direct par un petit bond.
s=s.replace(" if(m==='dodge'){pressAir()", """ if(m==='spin'||(m==='attack'&&mode==='air')){startSpin();return}
 if(m==='dodge'){pressAir()""")
s=s.replace("'KeyJ','KeyU'", "'KeyL','KeyJ','KeyU'").replace("if(k==='KeyU')activateFury()", "if(k==='KeyL')action('spin');if(k==='KeyU')activateFury()")
s=s.replace(" const jump=btn(3)", " const pirouette=btn(11)\n const jump=btn(3)").replace("||dodge||fury)", "||dodge||fury||pirouette)")
s=s.replace(" if(jump&&!past[2])jumpPress()", " if(jump&&!past[2])jumpPress()\n if(pirouette&&!past[8]&&!reset)action('spin')").replace(",dodge,fury]",",dodge,fury,pirouette]")
s=s.replace('<div class="hint" id="slideHint">','<div class="hint" id="spinHint" style="display:none"><div class="pair"><kbd>L</kbd><b class="pad">R3</b></div>Pirouette</div>\n<div class="hint" id="slideHint">')
s=s.replace('<button data-act="attack"', '<button data-act="spin" aria-label="Pirouette au sabre" style="display:none">↻</button><button data-act="attack"').replace("['jump','attack','slide','dodge']", "['jump','attack','slide','dodge','spin']")
s=s.replace('</style>',"""@media(max-width:980px){footer{gap:1.55vw}.hint{gap:5px}}
@media(max-width:760px){#runHint{display:none}}
@media(max-width:435px){#touch .row{gap:3px}#touch button,#touch button[data-act=jump]{width:12vw;min-width:0;padding:0}}
</style>""",1)
s=s.replace('<button>Dash au sol</button>', '<button>Dash au sol</button><button>Pirouette</button>')
s=s.replace('ids=k>=14?', 'ids=k===16?spinMS.map((_,n)=>SPIN_FIRST+n):k>=14?').replace(' if(k>=14)durations=', ' if(k===16)durations=spinMS\n else if(k>=14)durations=')
s=s.replace('setTab(impulse?', 'setTab(spin?16:impulse?').replace(" if(k===15)$('note')"," if(k===16)$('note').textContent='Pirouette · L ou R3 pour le petit bond. En vol, utilise aussi la commande d’attaque.'\n if(k===15)$('note')")

# V59 · Grille unique. Le canvas a la résolution du jeu (un pixel = un pixel de
# jeu) et l'écran l'agrandit d'un facteur entier, au plus proche voisin : tous
# les pixels ont exactement la même taille, effets et dégradés compris.
s=s.replace("let scale=1,wide=640,","let VIEW=464,zoom=1,scale=1,wide=640,")
s=s.replace(""" let ratio=Math.min(2,devicePixelRatio||1);W.width=Math.round(innerWidth*ratio);W.height=Math.round(innerHeight*ratio);scale=W.height/464;wide=W.width/scale;g.imageSmoothingEnabled=false""",""" const ratio=devicePixelRatio||1,dw=Math.round(innerWidth*ratio),dh=Math.round(innerHeight*ratio)
 // V60 · Grille fine : un pixel de l'héroïne = 2 points du canvas, un pixel des
 // adversaires à ×1,5 = 3 points. L'écran agrandit le canvas d'un facteur entier
 // (zoom pair en points d'écran par pixel de l'héroïne), vue d'environ 380 pixels.
 let z=2,best=1e9
 for(let k=2;k<=12;k+=2){const e=Math.abs(dh/k-380);if(e<best){best=e;z=k}}
 zoom=z
 W.width=Math.ceil(dw/(z/2));W.height=Math.ceil(dh/(z/2))
 W.style.width=W.width*(z/2)/ratio+'px';W.style.height=W.height*(z/2)/ratio+'px'
 scale=2;wide=W.width/2;VIEW=W.height/2;g.imageSmoothingEnabled=false""")
s=s.replace("gamepad();while(dt>0){let d=Math.min(dt,1/240);tick(d);dt-=d}render()", "gamepad();impactFrame(dt);render()")
s=s.replace("function action(m){", """function action(m){
 if(hits.locked&&hits.stop>0&&!gallery.open){
  if(hits.inputs.length<6)hits.inputs.push(m)
  return
 }""")
# Prototype ?vallee : initialisé quand tout le moteur est défini.
assert s.count("Promise.all(Object.entries(assets).map")==1
s=s.replace("Promise.all(Object.entries(assets).map","valleeInit()\nPromise.all(Object.entries(assets).map")
# Inséré en dernier : les remplacements ci-dessus ne touchent pas le code du prototype.
s=s.replace('/*@vallee.js@*/',Path('vallee.js').read_text()+Path('brut.js').read_text()+Path('essai_combat.js').read_text()+Path('chapitre.js').read_text()+Path('chapitre_dessin.js').read_text()+Path('chapitre_arche.js').read_text()+Path('chapitre_peint.js').read_text()+Path('bastion_ligne.js').read_text()+Path('escalade_corps.js').read_text()+Path('energie.js').read_text()+Path('escalade.js').read_text())
s=s.replace(' gamepad();impactFrame(dt);render()', ' if(!vAccueil?.(dt)){gamepad();impactFrame(dt);render()}')
s=s.replace('valleeInit()\nPromise.all', Path('aube.js').read_text()+Path('accueil.js').read_text()+'\nvalleeInit()\nessaiCombat()\nchapitreInit()\nchapitrePeint()\nbastionLigne()\nescaladeInit()\nvAccueil=accueilInit()\nPromise.all')
Path('game.html').write_text(s)
