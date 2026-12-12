from pathlib import Path
s=Path('sunset/game.html').read_text()
s=s.replace('</style>',Path('room.css').read_text()+'</style>').replace('Terrain d’essai en vue de côté','Salle grise de test des mouvements').replace('<nav>','''<nav>
<button class="icon" id="reset" title="Retour au départ (R)" aria-label="Retour au départ"><svg viewBox="0 0 24 24"><path d="M3 11a9 9 0 1 1 2.5 7M3 4v7h7"/></svg></button>''')
s=s.replace('<div class="hint" id="attackHint">','''<div class="hint" id="jumpHint"><div class="pair"><kbd style="font-size:12px">Espace</kbd><b class="pad">△</b></div>Saut / mur</div>
<div class="hint" id="attackHint">''')
s=s.replace('</svg></button></div></div>\n<dialog','''</svg></button><button data-act="jump" aria-label="Saut et saut mural"><svg viewBox="0 0 24 24"><path d="m4 12 8-8 8 8m-8-7v15"/></svg></button></div></div>
<dialog''')
s=s.replace('<button>Source · 594</button>','<button>Saut</button><button>Appui mural</button><button>Source · 594</button>')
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
s=s[:s.index('function dust')] +s[s.index('// Position in sprite'):]
s=s[:s.index('let entryLeft=0')]+Path('room.js').read_text()+Path('paint.js').read_text()+s[s.index('let tab=0'):]
s=s.replace('tab===4','tab===6').replace('tab!==4','tab!==6').replace('k===4','k===6')
s=s.replace("id>=87?slide.hold_frame_ms:k===3?meta.idle_ms:meta.normalized_ms","k===5?80:(id>=87&&id<95)?slide.hold_frame_ms:k===3?meta.idle_ms:meta.normalized_ms")
s=s.replace("','Minutage du premier","','12 poses adaptées du film. En jeu, la vitesse verticale détermine la pose.','6 poses · Appuie de nouveau sur le bouton de saut au contact du mur pour rebondir.','Minutage du premier")
s=s.replace("setTab(mode==='attack'","setTab(!ground?(wall?5:4):mode==='attack'")
s=s.replace(' const ox=wide/2-cam',' document.body.classList.toggle("high",base< -32)\n const ox=wide/2-cam')
Path('game.html').write_text(s)
