
// V69 • Une seule simulation à 240 Hz pour toutes les pistes.
function dashLab(){
 // Taille du tampon indépendante du téléphone et du zoom du navigateur.
 window.removeEventListener('resize',resize)
 W.width=720;W.height=368;scale=2;wide=360;VIEW=184;g.imageSmoothingEnabled=false
 const lab=document.createElement('section')
 document.body.append(lab)
 lab.id='dashLab'
 lab.innerHTML=`<style>
 #dashLab{position:fixed;inset:0;z-index:9999;background:#151e29;color:#f8efdc;overflow:auto;padding:3vh 4vw;font:15px system-ui}
 #dashLab header,#dashLab footer{pointer-events:auto;position:static;display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:12px 0}
 #dashLab strong{font-size:21px;color:#ffb5ab;margin-right:auto}
 #dashLab select,#dashLab button{font:inherit;background:#304052;color:inherit;padding:8px;border:0;border-radius:6px;cursor:pointer}
 #dashLab canvas{display:block;position:static;width:100%;height:auto;max-height:68vh;object-fit:contain;image-rendering:pixelated}
 #dashLab input{accent-color:#ffb5ab}#dashLab [type=range]{width:100%}
 #dashLab a{color:#a1e2de}
 </style><header><strong>SILLAGE　/　Étude du dash</strong>
 <select aria-label="Variante" id="variants"><option value="all">Comparer les cinq</option></select>
 <select aria-label="Situation" id="scene"></select>
 <select id="tempo" aria-label="Vitesse"><option value="1">Temps réel</option><option value=".5">50 %</option><option value=".25">25 %</option></select>
 <a href="?v=69">Jouer ↗</a></header>
 <canvas id="lanes"></canvas>
 <input id="seekDash" aria-label="Instant" type="range" min="0" max="287" value="0">
 <footer><button id="restartDash">Comparer ↺</button><button id="playDash">Pause</button>
 <button id="prevDash">−1</button><button id="nextDash">+1</button>
 <label><input id="repeatDash" type="checkbox" checked>Boucle</label>
 <label><input id="effectsDash" type="checkbox" checked>Effets</label>
 <select id="copies" aria-label="Rémanences"><option value="0">Sans fantôme</option><option value="1">1 fantôme</option><option value="2" selected>2 fantômes</option><option value="5">5 fantômes</option></select>
 <label><input id="monoDash" type="checkbox">Silhouettes</label>
 <label><input id="gridDash" type="checkbox">Grille 16 px</label>
 <label><input id="pathDash" type="checkbox">Bassin · pieds · appuis</label>
 <output id="metrics"></output></footer>`
 const titles={V68:'V68 · Original',A:'A · Foulée',B:'B · Bond',C:'C · Fente',F:'V69 · Finale'}
 for(const [id,title] of Object.entries(titles))$('variants').add(new Option(title,id))
 for(const s of ['Repos','Marche','Course','Demi-tour','Saut','Chute','Après attaque','Fury','Retour','Réception'])$('scene').add(new Option(s,s))
 const out=$('lanes'),c=out.getContext('2d')
 let step=0,running=true,stamp=0,origin=0,speed=0,history=[],start=48
 function reset(){
  resetRoom()
  step=0;speed=0;history=[]
  const s=$('scene').value
  if(['Marche','Course'].includes(s))px=cam=-300
  axis=s==='Marche'?.42:['Course','Demi-tour'].includes(s)?1:0
  if(s==='Fury')activateFury()
  if(s==='Après attaque'){
   action('attack')
   for(let i=0;i<400&&mode==='attack';i++)tick(1/240)
  }
  if(['Saut','Chute','Réception'].includes(s)){
   keys.add('Space');jumpPress()
   const count=s==='Saut'?6:s==='Chute'?89:152
   for(let i=0;i<count;i++)tick(1/240)
  }
  origin=px+axis*63.2
 }
 function advance(n){
  if(n<step)reset()
  while(step<n){
   const s=$('scene').value
   if(step===start){
    origin=px
    if(s==='Demi-tour')axis=-1
    pressAir()
   }
   if(s==='Retour'&&step===start+51)axis=-1
   const x0=px
   tick(1/240);step++
   speed=(px-x0)*240
   if(impulse)history.push([px,py,dir,pose-AIR_FIRST,impulse.entry])
  }
 }
 function paint(){
  const choice=$('variants').value,styles=choice==='all'?Object.keys(titles):choice.split(',')
  const cols=styles.length===5?3:Math.min(styles.length,2)
  const w=720,h=368
  if(out.width!==cols*w||out.height!==Math.ceil(styles.length/cols)*h){
   out.width=cols*w;out.height=Math.ceil(styles.length/cols)*h
  }
  c.fillStyle='#151e29';c.fillRect(0,0,out.width,out.height)
  dashEffects=$('effectsDash').checked;dashMono=$('monoDash').checked;dashCount=+$('copies').value
  const side=$('scene').value==='Demi-tour'?-1:1
  const left=clamp(origin+side*68-180,px-294,px-66),top=Math.min(-142,py-108)
  cam=left+wide/2;base=top+VIEW*.75
  styles.forEach((v,j)=>{
   dashStyle=v
   render()
   c.save();c.translate(j%cols*w,Math.floor(j/cols)*h)
   c.beginPath();c.rect(2,2,w-4,h-4);c.clip()
   c.drawImage(W,0,0,w,h,0,0,w,h)
   if($('gridDash').checked){
    c.fillStyle='#20334844'
    for(let i=0;i<w;i+=32)c.fillRect(i,0,1,h)
    for(let i=0;i<h;i+=32)c.fillRect(0,i,w,1)
   }
   if($('pathDash').checked)for(const [x,y,d,k,entry] of history){
    const points=v==='F'&&entry&&k%76<17?meta.dashTracks[entry][k%76]:meta.dashTracks[v][k]
    if(!points)continue
    for(let i=0;i<3;i++){
     const [a,b]=points[i],plant=k>=76&&(i===1&&k<=93||i===2&&k>=132)
     c.fillStyle=plant?'#ffe786':['#842744','#12516d','#355440'][i]
     c.fillRect(Math.round((x+d*a-Math.round(left))*2)-2,Math.round((y+b-Math.round(top))*2)-2,4,4)
    }
   }
   c.fillStyle='#182331';c.fillRect(0,0,w,40)
   c.fillStyle=v==='F'?'#ffb5ab':'#fff3df';c.font='bold 22px system-ui';c.fillText(titles[v],18,28)
   c.restore()
  })
  $('metrics').textContent=Math.round((step-start)*1000/240)+' ms　'+Math.round(speed)+' px/s'
  $('seekDash').value=step
 }
 function play(b){running=b;stamp=0;$('playDash').textContent=b?'Pause':'Lecture'}
 function seek(n){play(false);advance(clamp(n,0,287));paint()}
 $('seekDash').oninput=e=>seek(+e.target.value)
 $('nextDash').onclick=()=>seek(step+1)
 $('prevDash').onclick=()=>seek(step-1)
 $('playDash').onclick=()=>play(!running)
 $('restartDash').onclick=$('scene').onchange=()=>{reset();play(true);paint()}
 lab.onchange=paint
 function animate(now){
  if(running){
   if(!stamp)stamp=now
   const n=Math.floor((now-stamp)*.24*Number($('tempo').value))
   if(n>0){
    stamp+=n/.24/Number($('tempo').value)
    if(step+n>287&&$('repeatDash').checked)reset()
    else{advance(Math.min(287,step+n));if(step===287)play(false)}
    paint()
   }
  }
  requestAnimationFrame(animate)
 }
 window.study={seek,reset,paint,get step(){return step}}
 reset();paint();requestAnimationFrame(animate)
}
