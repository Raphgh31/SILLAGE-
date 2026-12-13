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
  // Pivot around the pelvis. Match the rotated cell's anchor exactly at contact.
  const u=corner.u,k=u*u*(3-2*u),lift=Math.sin(Math.PI*u)
  x-=dir*(8*k+6*lift*lift)
  sy-=24+11*k+5*lift*lift
  g.translate(Math.round(x*scale),Math.round(sy*scale))
  g.scale(dir,1);g.rotate(-Math.PI*.5*k)
  g.translate(0,Math.round(24*scale))
 }else{
  g.translate(Math.round((x+dir*drift)*scale),Math.round((sy-rise)*scale));g.scale(flipping?rollDir:dir,1)
 }
 g.drawImage(imgs.atlas,pose%7*160,Math.floor(pose/7)*112,160,112,Math.round(-66*scale),Math.round(-94*scale),Math.round(160*scale),Math.round(112*scale))
 g.restore()
 for(let k of ['run','attack','slide','jump'])$(k+'Hint').classList.toggle('live',k==='jump'?!ground:mode===k)
}
