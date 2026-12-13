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
const palettes=[1,2].map(n=>new Map(pigments.map(row=>[row[0],row[n]])))
const coloredCells=[new Map(),new Map()]
function tintedCell(i,hot){
 const cache=coloredCells[+hot],palette=palettes[+hot]
 if(cache.has(i))return cache.get(i)
 const cell=document.createElement('canvas')
 cell.width=160;cell.height=112
 const ctx=cell.getContext('2d')
 const [source,j,cols]=i>=331?[imgs.approach,i-331,8]:[imgs.atlas,i,7]
 ctx.drawImage(source,j%cols*160,Math.floor(j/cols)*112,160,112,0,0,160,112)
 const pixels=ctx.getImageData(0,0,160,112),d=pixels.data
 for(let j=0;j<d.length;j+=4){
  const rgb=palette.get(d[j]<<16|d[j+1]<<8|d[j+2])
  if(rgb!==undefined){d[j]=rgb>>16;d[j+1]=rgb>>8&255;d[j+2]=rgb&255}
 }
 ctx.putImageData(pixels,0,0)
 cache.set(i,cell)
 return cell
}
// Two windblown filaments, drawn behind the cape in local sprite space.
function embers(t){
 const flying=mode==='air'&&!wall&&runningJump&&Math.abs(vx)>180
 const sprint=flying||mode==='run'||mode==='climb'
 const burst=Math.max(0,1-t/.32)
 for(let j=0;j<2;j++){
  const n=Math.round((flying?24:sprint?37:9)+burst*15-j*6)
  for(let i=0;i<n;i++){
   const h=Math.round(Math.sin(t*21-i*.22+j)*1.6)
   const x=sprint?-12-i:-11-j*7+h
   const y=sprint?-38+j*5+h+(flying?Math.round(-vy*i/1300):0):-28-i
   if(i>n-5&&i<n-2)continue
   rect(x,y,1,i<n*.48?2:1,j?'#ff6462':'#ffea95')
  }
 }
 // Fine sparks shed at different speeds, with a brief four-point glint.
 if(sprint)for(let i=0;i<4;i++){
  const p=(t*(1.55+i*.19)+i*.37)%1
  const x=Math.round(-28-39*p),y=Math.round(-37+5*i-11*p*p+2*Math.sin(i+p*5))
  g.globalAlpha=1-p*p
  rect(x,y,p<.46?3:1,1,i%2?'#ff9651':'#fff4aa')
  if(i===2&&p>.38&&p<.55){
   rect(x+1,y-1,1,3,'#fffada')
   rect(x,y,3,1,'#fffada')
  }
 }
 g.globalAlpha=1
 for(let i=0;i<5;i++){
  const p=(t*2+i*.2)%1
  const x=sprint?-24-p*32:-19+i*9+Math.round(Math.sin(p*6+i)*3)
  const y=sprint?-23-i*4-p*8-(flying?vy*p/45:0):-16-p*42
  rect(x,y,p<.6?2:1,p<.6?2:1,i%2?'#ff603e':'#ffed9c')
 }
}
function rect(x,y,w,h,fill){
 const left=Math.round(x*scale),top=Math.round(y*scale)
 g.fillStyle=fill
 g.fillRect(left,top,Math.max(1,Math.round((x+w)*scale)-left),Math.max(1,Math.round((y+h)*scale)-top))
}
function render(){
 const button=$('fury'),meter=$('meter')
 const label=furyLeft||recharge?Math.ceil(furyLeft||recharge)+' s':padMode?'R2':'U'
 if(meter.textContent!==label)meter.textContent=label
 button.classList.toggle('active',!!furyLeft)
 button.classList.toggle('cool',!!recharge)
 button.style.setProperty('--fill',100*(recharge?1-recharge/FURY_REST:furyLeft?furyLeft/FURY_TIME:1)+'%')
 const ox=wide/2-cam,oy=VIEW*.75-base
 const bg=g.createLinearGradient(0,0,0,W.height)
 bg.addColorStop(0,'#939597');bg.addColorStop(.52,'#b2b4b6');bg.addColorStop(1,'#939597')
 g.fillStyle=bg;g.fillRect(0,0,W.width,W.height)
 // Seams give a stationary scale reference while running.
 for(let x=mod(ox,64);x<wide;x+=64)rect(x,0,.58,VIEW,'#2123261c')
 for(let y=mod(oy,64);y<VIEW;y+=64)rect(0,y,wide,.58,'#2123261c')
 const activeBlocks=blocks.filter(b=>b.r+ox>-20&&b.l+ox<wide+20&&b.t+oy<VIEW+20&&b.b+oy>-20)
 for(const b of activeBlocks){
  const x=b.l+ox,y=b.t+oy,w=b.r-b.l,h=b.b-b.t
  rect(x+6,y+9,w,h,'#15171a20')
 }
 for(const b of activeBlocks){
  const x=b.l+ox,y=b.t+oy,w=b.r-b.l,h=b.b-b.t
  rect(x,y,w,h,'#444648')
  rect(x+1,y+1,w-2,h-2,b.t===0?'#55575a':'#5f6164')
  rect(x+1,y+1,w-2,2,'#848689')
  rect(x+1,y+3,1,h-4,'#ffffff28')
  rect(x+w-3,y+1,2,h-2,'#0000001c')
  rect(x+1,y+h-4,w-2,3,'#00000022')
  if(b.t===0){
   for(let p=mod(ox,64);p<wide;p+=64)rect(p,y+3,.7,h,'#1516183a')
   for(let p=y+64;p<VIEW;p+=64)rect(0,p,wide,.7,'#1516183a')
  }
 }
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
 if(floating){
  rise=height-meta.hover.offsets[pose-63];drift=.62*Math.sin(phaseOf(age))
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
 const floor=activeBlocks.filter(b=>px>=b.l&&px<=b.r&&b.t>=py-.01).sort((a,b)=>a.t-b.t)[0]
 if(floor){
  const h=floor.t-py+height
  const spread=mode==='slide'||mode==='low'?31:clamp(20-h*.12,5,20)
  const l=Math.max(ox+floor.l,x-spread),r=Math.min(ox+floor.r,x+spread)
  g.save();g.globalAlpha=clamp(.65-h*.003,0,.65)
  rect(l,oy+floor.t,r-l,2,'#18191ac0')
  rect(l+2,oy+floor.t+2,Math.max(1,r-l-4),1,'#18191a99');g.restore()
 }
 g.save()
 // Occlude any loose hair or effects beyond solid walls.
 g.beginPath();g.rect(0,0,W.width,W.height)
 for(const b of activeBlocks){
  const left=Math.round((b.l+ox)*scale),top=Math.round((b.t+oy)*scale)
  g.rect(left,top,Math.round((b.r+ox)*scale)-left,Math.round((b.b+oy)*scale)-top)
 }
 g.clip('evenodd')
 if(corner){
  // Place the authored hip in world space, independently of camera smoothing.
  const [hx,hy]=meta.approach[pose-331]
  const edge=Math.round((ox+corner.end+dir*HALF)*scale)
  const floorY=Math.round((oy+corner.y)*scale)
  const dx=Math.round((66-hx)*Math.round(160*scale)/160)
  const dy=Math.round((57-hy)*Math.round(112*scale)/112)
  g.translate(edge-dir*(dx+Math.round(-66*scale)),floorY-dy-Math.round(-94*scale))
  g.scale(dir,1)
 }else{
  g.translate(Math.round((x+dir*drift)*scale),Math.round((sy-rise)*scale));g.scale(flipping?rollDir:dir,1)
 }
 if(furyLeft){
  g.save()
  if(corner){
   // Only the streamers turn. The character is rasterised at native resolution.
   g.translate(0,-37*scale)
   g.rotate(-Math.PI*.5*corner.u**1.5)
   g.translate(0,30*scale)
  }else if(mode==='climb'){
   g.translate(-8*scale,-35*scale);g.rotate(-Math.PI/2);g.translate(0,24*scale)
  }
  embers(FURY_TIME-furyLeft)
  g.restore()
 }
 g.drawImage(tintedCell(pose,!!furyLeft),0,0,160,112,Math.round(-66*scale),Math.round(-94*scale),Math.round(160*scale),Math.round(112*scale))
 g.restore()
 for(let k of ['run','attack','slide','jump'])$(k+'Hint').classList.toggle('live',k==='jump'?!ground:mode===k)
}
