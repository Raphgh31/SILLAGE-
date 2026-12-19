// Self-contained mono PCM. One shared pair of quiet, damped reflections.
// Source credits and processing notes in work/audio/credits.md.
// Ground steps and landings adapted from footstep-concrete.wav by swuing (https://freesound.org/people/swuing/sounds/38873/)
// via congusbongus, Footsteps on different surfaces (https://opengameart.org/content/footsteps-on-different-surfaces).
// Filtered, shortened and layered. CC BY 3.0 https://creativecommons.org/licenses/by/3.0/
const soundMap=@soundmap@
const soundBytes=atob('@soundbank@')
const volume=$('volume'),controls=$('audioControls')
try{
 const saved=localStorage.getItem('sillage.volume')
 if(saved!==null)volume.value=saved
 muted=localStorage.getItem('sillage.muted')==='1'
}catch{}
function createMix(ac){
 const clips={},bus=ac.createGain(),out=ac.createGain()
 bus.gain.value=4
 out.gain.value=volume.valueAsNumber/100
 bus.connect(out);out.connect(ac.destination)
 for(const [seconds,level] of [[.031,.105],[.059,.052]]){
  const tap=ac.createDelay(.1),filter=ac.createBiquadFilter(),gain=ac.createGain()
  tap.delayTime.value=seconds;filter.type='lowpass';filter.frequency.value=1050
  gain.gain.value=level;bus.connect(tap).connect(filter).connect(gain).connect(out)
 }
 for(const [key,[start,length]] of Object.entries(soundMap)){
  const clip=ac.createBuffer(1,length,24000),data=clip.getChannelData(0)
  for(let i=0,k=start*2;i<length;i++,k+=2){
   const q=soundBytes.charCodeAt(k)|(soundBytes.charCodeAt(k+1)<<8)
   data[i]=(q>=32768?q-65536:q)/32768
  }
  clips[key]=clip
 }
 const voices={},takes=[0,1,2,3,2,1,0,3],rates=[1,.977,1.022,.991,1.013,.968,1.028,.989]
 let foot=-1
 function play(kind,level=1,now=ac.currentTime){
  if(kind==='step'&&now-foot<.14)return
  if(['step','wall','brake','land','plant','jump'].includes(kind))foot=now
  const i=voices[kind]||0
  voices[kind]=i+1
  const count=clips[kind+'3']?4:clips[kind+'1']?2:1
  const key=count===1?kind:kind+(takes[i%8]%count)
  const src=ac.createBufferSource(),gain=ac.createGain()
  src.buffer=clips[key]
  src.playbackRate.value=kind==='wind'?1.18:kind==='fury'?1:rates[i%8]
  gain.gain.value=level
  src.connect(gain).connect(bus);src.start(now)
 }
 return {play,out}
}
let mix,resuming=false
function soundInit(){
 if(muted)return
 try{
  if(!ctx){
   ctx=new AudioContext({latencyHint:'interactive'})
   mix=createMix(ctx)
  }
  if(ctx.state==='suspended'&&!resuming){
   resuming=true
   ctx.resume().catch(()=>{}).finally(()=>{resuming=false})
  }
 }catch{}
}
function fx(kind,level=1){
 if(!mix||muted||document.hidden)return
 if(ctx.state==='running'||(resuming&&navigator.userActivation?.isActive))mix.play(kind,level)
}
function setQuiet(){
 if(!mix)return
 const g=mix.out.gain,now=ctx.currentTime
 g.cancelScheduledValues(now)
 g.setTargetAtTime(muted||document.hidden?0:volume.valueAsNumber/100,now,.005)
}
document.addEventListener('visibilitychange',setQuiet)
const soundButton=$('sound')
function soundState(){
 $('percent').textContent=(muted?0:volume.value)+' %'
 soundButton.setAttribute('aria-pressed',String(!muted))
 soundButton.title=muted?'Activer le son':'Couper le son'
 $('waves').setAttribute('d',muted?'M16 9l6 6m-6 0 6-6':'M15 8q4 4 0 8m3-11q7 7 0 14')
}
function updateSound(){
 try{
  localStorage.setItem('sillage.volume',volume.value)
  localStorage.setItem('sillage.muted',muted?'1':'0')
 }catch{}
 soundInit();setQuiet();soundState()
}
let hideLevels
soundButton.onclick=()=>{
 muted=!muted
 if(!muted&&!volume.valueAsNumber)volume.value=65
 updateSound();soundButton.blur()
 controls.classList.add('open')
 clearTimeout(hideLevels)
 hideLevels=setTimeout(()=>controls.classList.remove('open'),2000)
}
volume.oninput=()=>{muted=!volume.valueAsNumber;updateSound()}
volume.onpointerup=()=>volume.blur()
volume.onkeydown=e=>{
 if(e.key==='Escape'||e.key==='Enter'){volume.blur();controls.classList.remove('open')}
 e.stopPropagation()
}
document.addEventListener('pointerdown',e=>{if(!controls.contains(e.target))controls.classList.remove('open')})
soundState()
