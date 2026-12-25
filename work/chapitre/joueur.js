// Joueur automatique du chapitre. Il n'agit que par de vrais événements de clavier.
// Partagé par checkchapitre.py et filmchapitre.py ; il n'est pas dans le jeu.
window.joueur=(()=>{
 const tenues=new Set()
 const ev=(t,k)=>window.dispatchEvent(new KeyboardEvent(t,{code:k,bubbles:true,cancelable:true}))
 const tenir=(k,on)=>{if(on===tenues.has(k))return;on?tenues.add(k):tenues.delete(k);ev(on?'keydown':'keyup',k)}
 const taper=k=>{ev('keydown',k);apres.push([k,.03])}
 let apres=[],image=null
 const lacher=()=>{for(const k of [...tenues])tenir(k,false);for(const [k] of apres)ev('keyup',k);apres=[]}
 const aller=s=>{tenir('ArrowRight',s>0);tenir('ArrowLeft',s<0)}
 const sauter=()=>{tenir('Space',false);tenir('Space',true)}
 let horloge=0,reste=0
 function pas(){
  tick(1/240);horloge+=1/240
  apres=apres.filter(a=>(a[1]-=1/240)>0||(ev('keyup',a[0]),false))
  if(image&&(reste+=1/240)>=1/60-1e-9){reste=0;return image()}
 }
 const solEn=(x,y)=>blocks.some(b=>x>=b.l&&x<b.r&&Math.abs(b.t-y)<=9)
 // Un point à atteindre : [x, y, geste]. Rend null si tout va bien, sinon la raison.
 function*vers([X,Y,g],j){
  const debut=horloge;let vise=false,dashe=false,x0=px,y0=py,sauts=0,cote=0,dos=0
  if(g==='agir'){aller(0);for(let i=0;i<40;i++)yield pas();taper('ArrowDown');for(let i=0;i<60;i++)yield pas();return null}
  while(horloge-debut<(g==='mur'?16:9)){
   const s=Math.sign(X-px),loin=Math.abs(X-px)
   if(ground&&mode!=='vault'&&loin<14&&Math.abs(py-Y)<=9&&horloge>debut+.01){tenir('Space',false);tenir('KeyK',false);return null}
   if(ground&&mode!=='vault'){
    vise=false;dashe=false;tenir('Space',false)
    aller(loin>5?s:0)
    const face=blocks.find(b=>{const d=s>0?b.l-px-HALF:px-HALF-b.r;return d>-1&&d<(b.b>py-BODY&&b.b<=py-34&&b.t<py-60?46:15)&&b.t<py-9&&b.b>py-BODY&&!(b.b>=py-2&&py-b.t<=9+Math.max(0,d))})
    if(face&&face.b<=py-34&&face.b<py-2&&loin>5&&mode!=='slide'&&mode!=='low'&&(face.t<py-170||g!=='saut')&&!(Y<py-9&&face.t<=Y+9&&face.t>py-170)){tenir('KeyK',false);tenir('KeyK',true)}
    else if(mode==='slide'||mode==='low'){if(!overhead(px+s*30,8)&&!overhead())tenir('KeyK',false)}
    else{
     tenir('KeyK',false)
     const bord=!solEn(px+s*7,py)&&!blocks.some(b=>px+s*7>=b.l&&px+s*7<b.r&&b.t<py&&b.b>=py)
     const bas=Y>py+9
     if((g==='saut'||g==='mur')&&Math.abs(py-Y)>9){if(horloge>debut+.02||Math.abs(vx)<1){sauter();vise=true;sauts++;for(let i=0;i<4;i++)yield pas()}}
     else if(face&&!(Math.abs(py-face.t-56)<.5&&face.r-face.l>=70)&&loin>5){sauter();vise=true;for(let i=0;i<4;i++)yield pas()}
     else if(bord&&!bas&&loin>5&&g!=='tombe'){sauter();vise=true;for(let i=0;i<4;i++)yield pas()}
     else if(bord&&bas&&g!=='tombe'&&loin>130){sauter();vise=true;for(let i=0;i<4;i++)yield pas()}
    }
   }else if(mode!=='vault'){
    if(g==='mur'){
     // Rebondir d'un mur à l'autre ; près du but, garder la prise pour attraper le rebord.
     if(!cote)cote=-s||dir
     if(py<=Y+2)cote=s||cote
     aller(launchLock>.02?-lastWall:cote)
     if(wall&&wallTime>.05){if(!(wall===s&&py-Y<34)){cote=-wall;sauter()}}
    }else{
     aller(loin>5?s:0)
     if(g==='dash'&&!dashe&&!spentAir&&vy>-40&&loin>60){taper('KeyI');dashe=true}
     if(wall&&wallTime>.25)aller(-wall)
    }
   }
   const ax=px,ay=py
   yield pas()
   if(Math.abs(px-ax)>30||Math.abs(py-ay)>30){lacher();return 'chute'}
  }
  lacher();return 'trop long, en '+Math.round(px)+','+Math.round(py)+' '+mode
 }
 const monde=(l,p)=>[p[0]+l.origine[0],p[1]+l.origine[1],p[2]]
 const lieu=id=>ch.lieux.find(l=>l.id===id)
 // Aller complet, retour complet, sans le Conduit (raccourci).
 const route=()=>ch.lieux.filter(l=>!l.raccourci).flatMap(l=>l.aller.map(p=>({l:l.id,p:monde(l,p)})))
 const retour=()=>ch.lieux.filter(l=>!l.raccourci).reverse().flatMap(l=>(l.retour||[...l.aller].reverse().map(p=>[p[0],p[1]]).concat([[l.aller.x0??NaN,0]])).filter(p=>!isNaN(p[0])).map(p=>({l:l.id,p:monde(l,p)})))
 function suivre(points){
  const sauts=[],t0=horloge;let au=null,dernier=null
  for(const [j,q] of points.entries()){
   const it=vers(q.p,j);let r
   for(;;){
    const avant=ground,x=px,y=py
    r=it.next()
    if(avant&&!ground&&mode==='air')au={x,y,cam,base,pose:ch.ref+202-CH_PIEDS}
    if(!avant&&ground&&au){sauts.push({l:q.l,de:[Math.round(au.x),Math.round(au.y)],a:[Math.round(px),Math.round(py)],ex:Math.round(px-au.cam+320),ey:Math.round(202+py-au.pose),vif:Math.round(202+py-au.base),g:q.p[2]||''});au=null}
    if(r.done)break
   }
   if(r.value){lacher();return {echec:r.value,lieu:q.l,point:j,but:q.p,depuis:points[j-1]?.p,t:horloge-t0,sauts}}
  }
  lacher();return {t:horloge-t0,px,py,sauts}
 }
 return {suivre,route,retour,monde,lieu,vers,pas,tenir,lacher,set image(f){image=f},get t(){return horloge}}
})()
