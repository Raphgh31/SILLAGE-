// Original, everyday, Fury. Keep the source video and atlas untouched.
const pigments=[
 [0x03010a,0x211522,0x261424],[0x242427,0x352331,0x392136],
 [0x46474b,0x573e4a,0x704050],[0x6e5385,0x753744,0xa32646],
 [0xb396ce,0xbd6055,0xff5560],[0xd38e92,0xb46a44,0xff8945],
 [0xfdced1,0xe9b86e,0xfff6ba],[0xfbe4db,0xf6d0b1,0xffdfbf],
 [0xd5afa1,0xc68a73,0xde9574],[0xaed0ee,0xc88c51,0xffc457],
 [0xfafafa,0xfff6e5,0xfffcef],[0x6d5081,0x733744,0x99203d],
 [0x85649a,0x904145,0xd13649],[0x9971ac,0x9e4948,0xe44350],
 [0xa67dbd,0xaf554f,0xf84a5a],[0x906aa3,0x984547,0xdc404d]
]
// Alternate costumes are opt-in. The active Fury palette stays constant.
const looks=[
 ['Or miel · Corail'],
 ['Nacre · Pétrole','171d2d 222839 39455a 104059 16788b 94a3b8 f9f3e5 f6d2b5 c88775 e9a763 fff8ea'],
 ['Abricot · Indigo','211c34 28233e 504560 38316b 5954a2 c67358 ffb586 f9d9c0 cc9278 80d2cf fff7eb'],
 ['Glycine · Aubergine','20172e 32203e 584565 522047 873968 9073c2 d9c7ff fbd7c3 c08983 e6aa66 fff6fc'],
 ['Cuivre · Encre','121d30 19273b 344761 132948 274976 aa4634 f08753 f5c7a6 c4816e 68c3c6 fff0db'],
 ['Glacier · Prune','211e38 292738 45405d 49244e 793e71 49849e 9de1eb f5cfb6 c48e7b f0ae83 fffaf4'],
 ['Minuit · Safran','111629 1c2236 3a435e 985424 e9a93b 252544 464976 fbd9c3 c98570 7dc1c1 fff2dc']
]
function colorsFor(n){
 if(!n)return new Map(pigments.map(row=>[row[0],row[1]]))
 const inks=looks[n][1].split(' ').map(hex=>parseInt(hex,16))
 // Preserve the five local shades of the wall mantle.
 for(const t of [0,.31,.57,.8,.44]){
  let rgb=0
  for(const shift of [0,8,16]){
   const lo=inks[3]>>shift&255,hi=inks[4]>>shift&255
   rgb|=Math.round(lo+(hi-lo)*t)<<shift
  }
  inks.push(rgb)
 }
 return new Map(pigments.map(([key],j)=>[key,inks[j]]))
}
const paletteQuery=new URLSearchParams(location.search)
const costume=Number(paletteQuery.get('palette')??1)
// Hair, shadow, core, glints, rim. The fabric stays in the everyday palette.
const flares=[
 ['Marée',0x86fff3,0x32b5ce,'#f4ffff','#52ffea','#158db6'],
 ['Solstice',0xffe084,0xe68c43,'#fffbd7','#ffc04e','#ff8848'],
 ['Boréale',0xe8c5ff,0xa182ef,'#fff5ff','#e1acff','#9281ff']
]
const variant=Number(paletteQuery.get('fury'))-1
let flare=flares[variant]||flares[0]
function lit(base,style){
 const p=new Map(base)
 p.set(0xfdced1,style[1]);p.set(0xd38e92,style[2])
 p.set(0xaed0ee,parseInt(style[3].slice(1),16))
 p.set(0xfafafa,0xffffff)
 return p
}
const everydayPalette=colorsFor(Number.isInteger(costume)&&looks[costume]?costume:1)
const palettes=[everydayPalette,lit(everydayPalette,flare)]
$('fury').style.setProperty('--spark',flare[4])
const coloredCells=[new Map(),new Map()]
function tintedCell(i,hot){
 const cache=coloredCells[+hot],palette=palettes[+hot]
 const running=dashStyle==='run'&&i>=AIR_FIRST&&i<CAT_FIRST
 const id=running?'run'+i:i
 if(cache.has(id))return cache.get(id)
 const cell=document.createElement('canvas')
 cell.width=160;cell.height=112
 const ctx=cell.getContext('2d')
 const [source,j,cols]=i>=AIR_FIRST?[running?imgs.movingLegs:imgs.impulse,i-AIR_FIRST,8]:i>=331?[imgs.approach,i-331,8]:[imgs.atlas,i,7]
 ctx.drawImage(source,j%cols*160,Math.floor(j/cols)*112,160,112,0,0,160,112)
 const pixels=ctx.getImageData(0,0,160,112),d=pixels.data
 for(let j=0;j<d.length;j+=4){
  const rgb=palette.get(d[j]<<16|d[j+1]<<8|d[j+2])
  if(rgb!==undefined){d[j]=rgb>>16;d[j+1]=rgb>>8&255;d[j+2]=rgb&255}
 }
 // A one-pixel highlight follows the upper silhouette of the actual cloth.
 if(hot){
  const rim=parseInt(flare[4].slice(1),16)
  for(let j=640;j<d.length;j+=4){
   if(!d[j+3]||d[j-637])continue
   const c=d[j]<<16|d[j+1]<<8|d[j+2]
   if(c===palette.get(0xb396ce)||c===palette.get(0x6e5385)||c===flare[1]){
    d[j]=rim>>16;d[j+1]=rim>>8&255;d[j+2]=rim&255
   }
  }
 }
 ctx.putImageData(pixels,0,0)
 cache.set(id,cell)
 return cell
}
// Two windblown filaments, drawn behind the cape in local sprite space.
function embers(t){
 const flying=mode==='air'&&!wall&&runningJump&&Math.abs(vx)>180
 const sprint=!!impulse||flying||mode==='run'||mode==='climb'
 const burst=Math.max(0,1-t/.32)
 // The ignition contracts into a pair of trails. Burst is tied to ability time.
 if(burst>0){
  g.save();g.globalAlpha=burst*.9
  for(let a=0;a<12;a++){
   const angle=a*Math.PI/6
   for(let j=0;j<5;j++){
    const r=14+32*(1-burst)+j
    rect(Math.round(Math.cos(angle)*r),-36+Math.round(Math.sin(angle)*r),2,2,j<2?flare[3]:flare[4])
   }
  }
  g.restore()
 }
 for(let j=0;j<2;j++){
  const n=Math.round((flying?24:sprint?37:9)+burst*15-j*6)
  for(let i=0;i<n;i++){
   const h=Math.round(Math.sin(t*21-i*.22+j)*(flare===flares[2]?3.1:1.6))
   const x=sprint?-12-i:-11-j*7+h
   const y=sprint?-38+j*5+h+(flying?Math.round(-vy*i/1300):0):-28-i
   if(i>n-5&&i<n-2)continue
   rect(x,y,1,i<n*.48?2:1,j?flare[4]:flare[3])
  }
 }
 // Fine sparks shed at different speeds, with a brief four-point glint.
 if(sprint)for(let i=0;i<4;i++){
  const p=(t*(1.55+i*.19)+i*.37)%1
  const x=Math.round(-28-39*p),y=Math.round(-37+5*i-11*p*p+2*Math.sin(i+p*5))
  g.globalAlpha=1-p*p
  rect(x,y,p<.46?3:1,1,i%2?flare[5]:flare[3])
  if((i===2||flare===flares[1])&&p>.38&&p<.55){
   rect(x+1,y-1,1,3,flare[3])
   rect(x,y,3,1,flare[3])
  }
 }
 g.globalAlpha=1
 for(let i=0;i<5;i++){
  const p=(t*2+i*.2)%1
  const x=sprint?-24-p*32:-19+i*9+Math.round(Math.sin(p*6+i)*3)
  const y=sprint?-23-i*4-p*8-(flying?vy*p/45:0):-16-p*42
  rect(x,y,p<.6?2:1,p<.6?2:1,i%2?flare[4]:flare[3])
 }
}
function rect(x,y,w,h,fill){
 const left=Math.round(x*scale),top=Math.round(y*scale)
 g.fillStyle=fill
 g.fillRect(left,top,Math.max(1,Math.round((x+w)*scale)-left),Math.max(1,Math.round((y+h)*scale)-top))
}
// L'image dessinée : la planche d'origine, ou sa version à demi-grain dans la vue
// 320 × 180 de la vallée (work/brut.js). Partout ailleurs, rien ne change.
function figure(i,hot){return VALLEE&&vue==='E'?brutFigure(i,hot):tintedCell(i,hot)}
// World-space effects, clipped by the same level geometry as the player.
const echoCache=new Map()
function ghost(e){
 const image=figure(e.pose,e.hot),key=dashStyle+":"+e.pose+":"+e.hot+":"+image.width
 if(!echoCache.has(key)){
  const c=document.createElement('canvas')
  c.width=image.width;c.height=image.height
  const ctx=c.getContext('2d')
  ctx.drawImage(image,0,0)
  ctx.globalCompositeOperation='source-in'
  ctx.fillStyle=e.hot?flare[4]:'#19667d'
  ctx.fillRect(0,0,c.width,c.height)
  echoCache.set(key,c)
 }
 return echoCache.get(key)
}
function dust(b,ox,oy,braking){
 const p=b.time/(braking ? b.duration : .28)
 g.save()
 g.translate(Math.round((ox+b.x)*scale),Math.round((oy+b.y)*scale))
 g.scale(b.side,1)
 for(let j=0;j<7;j++){
  const u=Math.max(0,p-j*.024),r=Math.round((braking?b.radius:8)*(1-u)*Math.sin(Math.min(1,u*7)*1.57)*(1-j*.07))
  if(r<1)continue
  const x=Math.round((braking?1:-1)*(3+j*3+(14+j*4)*(1-(1-u)**3)))
  const y=-Math.round(r*.55+u*(8+j%3*10))
  g.globalAlpha=(1-u)*.74
  for(let k=-r;k<=r;k++){
   const h=Math.round(Math.sqrt(r*r-k*k)*1.35)
   rect(x-h,y+k,h*2+1,1,k<-.45*r?'#fff5d9':k<r*.25?'#dedbca':'#929599')
  }
 }
 g.restore()
}
function gust(ox,oy){
 const t=wake.time/.14
 if(t<1){
  g.save()
  g.globalAlpha=.65*(1-t)
  for(const [d,h,len] of [[6,30,25],[22,22,13]]){
   const x=wake.x+wake.side*(d+t*42),w=Math.round(len*(1-t))
   rect(ox+x+(wake.side<0?-w:0),oy+wake.y+(wake.floor?0:25)-h,w,1,furyLeft?flare[4]:'#e0f6f7')
  }
  g.restore()
 }
 if(wake.floor)dust(wake,ox,oy,false)
}
function drawDash(ox,oy){
 if(!dashEffects)return
 if(wake)gust(ox,oy)
 if(brakeDust)dust(brakeDust,ox,oy,true)
 const trail=dashCount?echoes.slice(-dashCount):[]
 for(const e of trail){
  g.save()
  // Rémanences unies : la signature du dash, de plus en plus pâles.
  g.globalAlpha=(e.hot?.58:.52)*Math.max(0,1-e.time/.084)**1.35
  g.translate(Math.round((ox+e.x)*scale),Math.round((oy+e.y)*scale))
  g.scale(e.side,1)
  g.drawImage(ghost(e),Math.round(-66*scale),Math.round(-94*scale),Math.round(160*scale),Math.round(112*scale))
  g.restore()
 }
}
function renderHud(){
 $('airHint').classList.toggle('used',spentAir)
 $('airHint').classList.toggle('live',!!impulse)
 const button=$('fury'),meter=$('meter')
 const label=furyLeft||recharge?Math.ceil(furyLeft||recharge)+' s':padMode?'R2':'U'
 if(meter.textContent!==label)meter.textContent=label
 button.classList.toggle('active',!!furyLeft)
 button.classList.toggle('cool',!!recharge)
 button.style.setProperty('--fill',100*(recharge?1-recharge/FURY_REST:furyLeft?furyLeft/FURY_TIME:1)+'%')
}
function render(){
 renderHud()
 // Caméra calée sur la grille : tout le décor tombe sur des pixels entiers.
 const ox=Math.round(wide/2-cam)+kick(false),oy=Math.round(VIEW*.75-base)+kick(true)
 const bg=g.createLinearGradient(0,0,0,W.height)
 bg.addColorStop(0,'#939597');bg.addColorStop(.52,'#b2b4b6');bg.addColorStop(1,'#939597')
 g.fillStyle=bg;g.fillRect(0,0,W.width,W.height)
 // Seams give a stationary scale reference while running.
 for(let x=mod(ox,64);x<wide;x+=64)rect(x,0,1,VIEW,'#21232612')
 for(let y=mod(oy,64);y<VIEW;y+=64)rect(0,y,wide,1,'#21232612')
 bossBack(ox,oy)
 const activeBlocks=blocks.filter(b=>b.r+ox>-20&&b.l+ox<wide+20&&b.t+oy<VIEW+20&&b.b+oy>-20)
 for(const b of activeBlocks){
  const x=b.l+ox,y=b.t+oy,w=b.r-b.l,h=b.b-b.t
  rect(x+6,y+9,w,h,'#15171a20')
 }
 for(const b of activeBlocks){
  const x=b.l+ox,y=b.t+oy,w=b.r-b.l,h=b.b-b.t
  rect(x,y,w,h,'#444648')
  // Les corniches de l'arène sont plus claires pour se détacher du gris du boss.
  rect(x+1,y+1,w-2,h-2,b.t===0?'#55575a':b.arena?'#76787d':'#5f6164')
  rect(x+1,y+1,w-2,2,b.arena?'#a6a8ac':'#848689')
  rect(x+1,y+3,1,h-4,'#ffffff28')
  rect(x+w-3,y+1,2,h-2,'#0000001c')
  rect(x+1,y+h-4,w-2,3,'#00000022')
  if(b.t===0){
   for(let p=mod(ox,64);p<wide;p+=64)rect(p,y+3,1,h,'#15161826')
   for(let p=y+64;p<VIEW;p+=64)rect(0,p,wide,1,'#15161826')
  }
 }
 drawMarks(ox,oy)
 scarabsDraw(ox,oy)
 faucheDraw(ox,oy)
 bastionDraw(ox,oy)
 drawHeroine(ox,oy,activeBlocks)
 bossFront(ox,oy)
 renderHints()
}
// L'héroïne, son ombre et ses effets. Partagé avec le prototype de la vallée
// (work/vallee.js), qui fournit ses propres sols et la teinte de l'ombre.
function drawHeroine(ox,oy,activeBlocks,floors=activeBlocks,shade='#18191a'){
 let x=ox+px,sy=oy+py
 // Keep the planted hand fixed while the camera tracks smoothly.
 if(vault&&(vault.suspended?vault.index<=22:vault.index>=5&&vault.index<=14)){
  const [dx,dy]=(vault.suspended?meta.mantle:meta.vault).track[vault.index]
  x=ox+vault.edge+vault.side*dx;sy=oy+vault.top+dy
 }
 const floating=mode==='idle'&&pose>=63&&pose<=86
 const takingOff=mode==='idle'&&entryLeft>0&&!compactLanding
 const height=floating?floatHeight(age):0
 let rise=0,drift=0
 if(impulse?.ground)rise=impulse.hover*Math.max(0,1-impulse.time*24)**2
 else if(floating){
  rise=height-meta.hover.offsets[pose-63];drift=.62*Math.sin(phaseOf(age))
 // En 320 × 180, brutHeroine porte la lévitation dans le repère, au point d'écran près.
  if(VALLEE&&vue==='E')rise=drift=0
 }else if(mode==='dodge'&&age<.068){
  const k=age/.068
  rise=dodgeHover*(1-k*k*(3-2*k))
 }else if(takingOff){
  const p=1-entryLeft/.16
  rise=-5+10*p*p*(3-2*p)
 }else if(mode==='air'&&wall)rise=-4
 else if(mode==='air'&&launchRise){
  // Carry the current hover height into the push-off, with no delay.
  const k=clamp(airTime/.16,0,1)
  rise=launchRise*(1-k*k*(3-2*k))
 }
 // Immobiliser le point d'appui entre les poses, même au stick partiel.
 if(feline?.run&&pose>=CAT_FIRST+42){
  const n=pose-CAT_FIRST-42
  const offset=n*5-(px-feline.origin)*dir
  drift=clamp(offset,-6,6)*clamp((10-n)/4,0,1)
 }
 const floor=floors.filter(b=>px>=b.l&&px<=b.r&&b.t>=py-.01).sort((a,b)=>a.t-b.t)[0]
 if(floor){
  const h=floor.t-py+height
  const spread=mode==='slide'||mode==='low'?31:clamp(20-h*.12,5,20)
  const l=Math.max(ox+floor.l,x-spread),r=Math.min(ox+floor.r,x+spread)
  g.save();g.globalAlpha=clamp(.65-h*.003,0,.65)
  rect(l,oy+floor.t,r-l,2,shade+'c0')
  rect(l+2,oy+floor.t+2,Math.max(1,r-l-4),1,shade+'99');g.restore()
 }
 g.save()
 // Occlude any loose hair or effects beyond solid walls.
 g.beginPath();g.rect(0,0,W.width,W.height)
 for(const b of activeBlocks){
  const left=Math.round((b.l+ox)*scale),top=Math.round((b.t+oy)*scale)
  g.rect(left,top,Math.round((b.r+ox)*scale)-left,Math.round((b.b+oy)*scale)-top)
 }
 g.clip('evenodd')
 drawDash(ox,oy)
 if(corner){
  // Three short sparks split around the palm only on impact.
  const strike=(pose-331-60)/17
  if(strike>=0&&strike<1){
   const edge=ox+corner.end+dir*HALF
   g.save();g.globalAlpha=1-strike*strike
   for(const [dx,dy] of [[5,-12],[12,-7],[6,9]]){
    const x=edge-dir*(2+Math.round(dx*strike)),y=oy+corner.y-91+Math.round(dy*strike)
    rect(x,y,2,2,dy>0?flare[4]:flare[3])
   }
   g.restore()
  }
  // Place the authored hip in world space, independently of camera smoothing.
  const [hx,hy]=meta.approach[pose-331]
  const edge=Math.round((ox+corner.end+dir*HALF)*scale)
  const floorY=Math.round((oy+corner.y)*scale)
  const dx=Math.round((66-hx)*Math.round(160*scale)/160)
  const dy=Math.round((57-hy)*Math.round(112*scale)/112)
  g.translate(edge-dir*(dx+Math.round(-66*scale)),floorY-dy-Math.round(-94*scale))
  g.scale(dir,1)
 }else{
  g.translate(Math.round((x+dir*drift)*scale),Math.round((sy-rise)*scale));g.scale(spin?spin.side:flipping?rollDir:dir,1)
 }
 if(furyLeft&&dashEffects){
  g.save()
  if(corner){
   // Only the streamers turn. The character is rasterised at native resolution.
   g.translate(0,-37*scale)
   g.rotate(-Math.PI*.5*clamp((pose-331-72)/40,0,1)**1.5)
   g.translate(0,30*scale)
  }else if(mode==='climb'){
   g.translate(-8*scale,-35*scale);g.rotate(-Math.PI/2);g.translate(0,24*scale)
  }
  embers(FURY_TIME-furyLeft)
  g.restore()
 }
 // Garder le visage lisible pendant le passage le plus rapide.
 const phase=impulse?impulse.time*240:0
 const flash=clamp(Math.min((phase-3)/6,(43-phase)/9),0,1)
 g.globalAlpha=playerAlpha()*(dashEffects?1-.22*flash:1)
 if(dashMono)g.filter='brightness(0)'
 const image=figure(pose,!!furyLeft)
 g.drawImage(image,0,0,image.width,image.height,Math.round(-66*scale),Math.round(-94*scale),Math.round(160*scale),Math.round(112*scale))
 g.restore()
}
function renderHints(){
 $('spinHint').classList.toggle('live',!!spin)
 for(let k of ['run','attack','slide','jump'])$(k+'Hint').classList.toggle('live',k==='jump'?!ground:mode===k)
}
