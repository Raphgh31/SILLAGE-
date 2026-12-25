
// ---- Vallée des Dormeurs · vue E, 320 × 180 --------------------------------------
// Le monde et ses mesures ne changent pas : un pixel de cette image vaut deux unités
// du moteur (scale = ½). Tout ce fichier compte en pixels de l'image, donc en unités
// divisées par deux. Décor peint par work/vallee/peindre320.py.
//
// Stabilité : l'image compte 320 × 180 gros pixels, mais le canvas a la finesse de
// l'écran (brutK points par pixel). Chaque plan glisse d'un seul tenant, au point
// d'écran près, au lieu de sauter d'un gros pixel à la fois à son propre moment.
// brutCadre(plan) pose le repère : tout se dessine ensuite en pixels entiers du plan,
// donc rien ne tremble par rapport au dessin qui le porte.
let brutK=1,brutX=0,brutY=0
// Taille de l'image, et décalage du cadre de 320 × 180 dedans. Seul le premier chapitre les change.
let brutL=320,brutH=180,brutDX=0,brutDY=0
function brutPoser(x,y){
 const X=Math.round(x*brutK),Y=Math.round(y*brutK)
 brutX=X/brutK;brutY=Y/brutK
 g.setTransform(brutK,0,0,brutK,X,Y)
}
function brutCadre(p){const [x,y]=brutOrigine(p);brutPoser(x,y)}
// Visible à l'écran, pour un point du repère courant.
function brutVu(x,m){return x+brutX>-m&&x+brutX<brutL+m}
const B=()=>VDATA.brut
function brutRect(x,y,w,h,c){g.fillStyle=c;g.fillRect(Math.round(x),Math.round(y),Math.max(1,Math.round(w)),Math.max(1,Math.round(h)))}
function brutOrigine(p){return [160+brutDX-cam*p.fx/2,101+brutDY-base*p.fy/2]}
function brutPlan(nom){
 const p=B().plans[nom],im=vImages['e:'+nom]
 brutCadre(p)
 const sx=Math.max(0,Math.floor(-brutX-p.u)),sy=Math.max(0,Math.floor(-brutY-p.v))
 const w=Math.min(p.w-sx,322),h=Math.min(p.h-sy,182)
 if(p.haut){g.fillStyle=p.haut;g.fillRect(p.u,p.v-200,p.w,200)}
 if(w>0&&h>0)g.drawImage(im,sx,sy,w,h,p.u+sx,p.v+sy,w,h)
 if(p.bas){g.fillStyle=p.bas;g.fillRect(p.u,p.v+p.h,p.w,200)}
}
// ---- Héroïne à demi-grain ----
// La pose de repos est dessinée à la main (heroine_petite.py). Les autres sont
// réduites par vote, puis nettoyées : mains garanties, miettes retirées.
// Trois tailles existent (35, 31 et 28 px) : seul le dessin change, jamais le corps ni les mouvements.
const brutPoses=[new Map(),new Map()]
let brutTeintes=null
// Hauteur de l'héroïne au repos, en pixels. Choix de Raph : 31. L'original en a 69 ; chaque taille est réduite directement depuis lui.
let brutTaille=31
function brutChoisirTaille(n){
 if(!B().repos[n])return
 brutTaille=n
 for(const c of [...brutPoses,echoCache])c.clear()
}
// Le point qui ne bouge pas quand elle rapetisse : les pieds en général, la paume sur un rebord,
// le flanc contre un mur. En points de la planche d'origine (160 × 112, pieds en 66, 94).
function brutAncre(i){
 const {mur,suspension,voltige,ascension}=meta.clips
 if(mur.includes(i)||meta.return_clip.includes(i)||ascension.includes(i))return [83,94]
 for(const [clip,suivi,a,b] of [[suspension,meta.mantle.track,0,23],[voltige,meta.vault.track,5,14]]){
  const n=clip.indexOf(i)
  if(n<0)continue
  const [dx,dy]=suivi[clamp(n,a,b)],k=Math.min(1,n<a?n/a:n>b?1-(n-b)/(clip.length-b):1)
  return [66-dx*k,94-dy*k]
 }
 if(i>=331&&i<AIR_FIRST){
  // Course vers la paroi puis appui : du pied au sol jusqu'au flanc contre le mur.
  const [hx,hy]=meta.approach[i-331]
  return [66+17*clamp((97+hx)/80,0,1),Math.min(94,57-hy)]
 }
 return [66,94]
}
// ---- Couleurs unies ----
// L'original a trois fois plus de détails que l'image n'a de pixels : à la réduction, chaque détail gagnait
// ou perdait son vote d'une pose à l'autre, et clignotait. On simplifie donc l'original avant de le réduire :
// une seule couleur par membre et par étoffe. La tête et la chevelure ne sont pas touchées.
// Trois habillements des bras. Chaque lettre : bras proche, avant-bras proche, bras du fond, avant-bras du fond.
const BRUT_BRAS={manches:'EEBB',nus:'FFII',gants:'FCIB'}
let brutBras='manches'
function brutChoisirBras(n){
 if(!BRUT_BRAS[n])return
 brutBras=n
 for(const c of [...brutPoses,echoCache])c.clear()
}
const BRUT_LETTRES=new Map([0x03010a,0x242427,0x46474b,0x6e5385,0xb396ce,0xd38e92,0xfdced1,0xfbe4db,0xd5afa1,0xaed0ee,0xfafafa].map((k,i)=>[k,'GBCEDHAFIJK'[i]]))
function brutUnir(s,i,palette){
 const L=160,N=160*112,o=new Array(N).fill(''),ton={},lettre=new Map()
 for(const [k,l] of BRUT_LETTRES){ton[l]=palette.get(k);lettre.set(ton[l],l)}
 // Les plis de la cape contre un mur : quatre tons de trop.
 for(const k of [0x6d5081,0x85649a,0x9971ac,0xa67dbd,0x906aa3])lettre.set(palette.get(k),'D')
 for(let j=0;j<N;j++)if(s[j*4+3]>127)o[j]=lettre.get(s[j*4]<<16|s[j*4+1]<<8|s[j*4+2])||'?'
 const cote=[-1,1,-L,L],autour=[...cote,-L-1,-L+1,L-1,L+1]
 const taches=dans=>{
  const vus=new Uint8Array(N),l=[]
  for(let j=0;j<N;j++){
   if(vus[j]||!dans(o[j]))continue
   const t=[j];vus[j]=1
   for(let k=0;k<t.length;k++)for(const d of cote){const n=t[k]+d;if(n>=0&&n<N&&!vus[n]&&dans(o[n])){vus[n]=1;t.push(n)}}
   l.push(t)
  }
  return l
 }
 // Remplace une tache par ce qui l'entoure, de proche en proche.
 const fondre=(t,permis)=>{
  let reste=t
  for(const j of t)o[j]='!'
  while(reste.length){
   const mis=[]
   for(const j of reste){
    const n={}
    for(const d of autour){const c=o[j+d]||' ';if(c!=='!'&&permis.includes(c))n[c]=(n[c]||0)+1}
    const v=Object.entries(n).sort((a,b)=>b[1]-a[1])[0]
    if(v)mis.push([j,v[0]])
   }
   if(!mis.length){for(const j of reste)o[j]='';break}
   for(const [j,c] of mis)o[j]=c===' '?'':c
   reste=reste.filter(j=>o[j]==='!')
  }
 }
 // Les bras. Ceux des premières poses sont relevés à la main (heroine_bras.py) : bout du gant, coude, épaule,
 // puis 1 pour le bras du fond, 2 pour un bout de bras illisible à retirer. Les poses récentes ont un poignet noir
 // qui ne sert qu'aux bras : on part de lui et on remonte l'avant-bras, puis le bras.
 const peindre=(j,haut,fond)=>{o[j]=BRUT_BRAS[brutBras][(fond?2:0)+(haut?0:1)].toLowerCase()}
 const dedans=(j,x0,y0,x1,y1,r)=>{
  const x=j%L+.5,y=(j/L|0)+.5,k=clamp(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2||1),0,1)
  return Math.hypot(x-x0-k*(x1-x0),y-y0-k*(y1-y0))<=r
 }
 const suivre=(depart,permis,pas)=>{
  const vus=new Set(depart),l=[]
  let bord=[...depart]
  for(let k=0;k<pas&&bord.length;k++){
   const suite=[]
   for(const j of bord)for(const d of cote){const n=j+d;if(!vus.has(n)&&o[n]&&permis.includes(o[n])){vus.add(n);suite.push(n);l.push(n)}}
   bord=suite
  }
  return l
 }
 const releves=B().bras?.[i]
 if(releves)for(const [mx,my,cx,cy,ex,ey,fond] of releves){
  const perdu=[]
  for(let j=0;j<N;j++){
   const gant='GBC'.includes(o[j]||'.')&&dedans(j,mx,my,cx,cy,5.6)
   if(fond===2){if(gant||(o[j]==='I'&&dedans(j,mx,my,cx,cy,5.6)))perdu.push(j);continue}
   if(gant||(o[j]===(fond?'I':'F')&&dedans(j,cx,cy,ex,ey,4.6)))peindre(j,!gant,fond)
  }
  if(perdu.length)fondre(perdu,'DEJ ')
 }else if(i>=154){
  const membres=[],mains=new Set()
  // Une main : un petit îlot de peau tenu par le poignet, loin de l'étoffe et des cheveux. Elle reste nue.
  for(const t of taches(c=>c==='F'||c==='I')){
   const bord=t.flatMap(j=>cote.map(d=>o[j+d]))
   if(t.length<46&&bord.filter(c=>c==='G').length>2&&bord.filter(c=>c&&'DEAHJ'.includes(c)).length<3)for(const j of t)mains.add(j)
  }
  for(const t of taches(c=>c==='G')){
   if(t.length<10)continue
   let clair=0,sombre=0
   for(const j of t)for(const d of cote){if(o[j+d]==='F')clair++;if(o[j+d]==='I')sombre++}
   const fond=sombre>clair,manche=suivre(t,fond?'B':'C',8)
   const haut=suivre(fond?[...t,...manche]:manche,fond?'I':'F',10)
   membres.push([t,0,fond],[manche,0,fond],[haut.filter(j=>!mains.has(j)),1,fond])
  }
  for(const [t,haut,fond] of membres)for(const j of t)peindre(j,haut,fond)
 }
 // Fourreau : une barre noire de deux pixels qui paraissait et disparaissait pendant la course.
 if(i<104||i>115&&i<119||i>=319&&i<331||i>=443&&i<467)for(const t of taches(c=>c==='G'))if(t.length<130)fondre(t,'DEJA ')
 if(i<130||i>=139&&i<143)for(const t of taches(c=>c==='G'))if(t.reduce((n,j)=>n+j%L,0)/t.length<66)fondre(t,'DEJA ')
 // Trous de la culotte, éclats blancs hors de la chevelure, taches perdues.
 for(const t of taches(c=>c==='')){
  const bord=t.length<60?t.flatMap(j=>cote.map(d=>o[j+d])).filter(Boolean):[]
  if(bord.length&&bord.every(c=>'JFICB'.includes(c))&&bord.filter(c=>c==='J').length*3>bord.length)fondre(t,'J')
 }
 for(const t of taches(c=>c==='K'))if(t.length<8&&!t.some(j=>autour.some(d=>'AH'.includes(o[j+d]||'.'))))fondre(t,'JFICBDE')
 for(const t of taches(c=>c==='B'||c==='C'))if(t.length<30)fondre(t,'DEJ')
 // Une jambe, un ton : celui qui domine autour. La jambe du fond, sombre, garde l'avantage sur ses reflets.
 const penche=i<6||i>10&&i<104||i>=443&&i<467?1.3:1
 // Debout, les deux jambes se touchent : les genoux clairs les séparent, on les garde.
 const debout=i>5&&i<11||i>103&&i<107||i>112&&i<130||i>138&&i<143
 for(let tour=0;tour<2&&!debout;tour++){
  const avant=o.slice()
  for(let j=0;j<N;j++){
   if(avant[j]!=='B'&&avant[j]!=='C')continue
   let k=0
   for(let v=-5;v<=5;v++)for(let u=-5;u<=5;u++)if(u*u+v*v<=26){const c=avant[j+v*L+u];k+=c==='B'?penche:c==='C'?-1:0}
   o[j]=k>0?'B':'C'
  }
 }
 if(!debout)for(const t of taches(c=>c==='C'))if(t.length<70&&t.flatMap(j=>cote.filter(d=>o[j+d]==='B')).length>5)fondre(t,'B')
 // La cape et le haut : un seul ton. Le bras, plus sombre, s'y détache.
 for(let j=0;j<N;j++)if(o[j]==='E')o[j]='D'
 for(const t of taches(c=>c==='D'))if(t.length<16)fondre(t,'JFI ')
 const fin={f:'F',i:'I',c:'C',b:'B',e:'E'}
 for(let j=0;j<N;j++){
  const c=fin[o[j]]||o[j]
  if(c==='?')continue
  if(!c){s[j*4+3]=0;continue}
  const v=ton[c];s[j*4]=v>>16;s[j*4+1]=v>>8&255;s[j*4+2]=v&255;s[j*4+3]=255
 }
 return s
}
const brutPart=(c,r,i)=>Math.max(0,Math.min(i+1,c+r)-Math.max(i,c-r))
function brutVote(cell,taille=35,[ax,ay]=[66,94],pose=-1,palette=palettes[0]){
 const s=cell.getContext('2d').getImageData(0,0,160,112).data,out=new Uint32Array(80*56)
 if(pose>=0)brutUnir(s,pose,palette)
 const lire=(x,y)=>{
  if(x<0||y<0||x>159||y>111)return 0
  const i=(y*160+x)*4
  return s[i+3]<128?0:(s[i]<<16|s[i+1]<<8|s[i+2])+16777216
 }
 // La peau et la ceinture sont fines : elles comptent un peu plus que l'étoffe.
 const fins=new Set([0xfbe4db,0xd5afa1].map(k=>everydayPalette.get(k)+16777216))
 // r : points d'origine par pixel. Le centre du pixel compte quatre fois plus que son pourtour.
 const r=70/taille
 for(let y=0;y<56;y++)for(let x=0;x<80;x++){
  const voix=new Map(),cx=ax+(x+.5-ax/2)*r,cy=ay+(y+.5-ay/2)*r
  let plein=0
  for(let v=Math.floor(cy-r);v<cy+r;v++)for(let u=Math.floor(cx-r);u<cx+r;u++){
   const c=lire(u,v)
   if(!c)continue
   const centre=brutPart(cx,r/2,u)*brutPart(cy,r/2,v),k=brutPart(cx,r,u)*brutPart(cy,r,v)+3*centre
   plein+=centre
   voix.set(c,(voix.get(c)||0)+k*(fins.has(c)?1.35:1))
  }
  if(plein<r*r/2-1e-6)continue
  let n=0
  for(const [c,k] of voix)if(k>n){n=k;out[y*80+x]=c}
 }
 return brutNettoyer(out,fins,brutMains(s,out,r,ax,ay))
}
const BRUT_AUTOUR=[-1,1,-80,80,-81,-79,79,81]
// Les mains sont trop petites pour gagner un vote : elles disparaissaient une image sur deux.
// On les retrouve dans l'original (un îlot de peau qui touche un gant) et on leur garantit leur place.
function brutMains(s,out,r,ax,ay){
 const peau=everydayPalette.get(0xfbe4db),ombre=everydayPalette.get(0xd5afa1)
 const gants=new Set([0x03010a,0x242427,0x46474b,...(brutBras==='manches'?[0x6e5385]:[])].map(k=>everydayPalette.get(k)))
 const lire=j=>s[j*4+3]<128?-1:s[j*4]<<16|s[j*4+1]<<8|s[j*4+2]
 const vus=new Uint8Array(160*112),mains=new Set()
 for(let j=0;j<vus.length;j++){
  if(vus[j]||(lire(j)!==peau&&lire(j)!==ombre))continue
  const ilot=[j];let gant=0,autre=0,vide=0,clair=0
  vus[j]=1
  for(let k=0;k<ilot.length;k++){
   const q=ilot[k],x=q%160,y=q/160|0
   if(lire(q)===peau)clair++
   for(const [u,v] of [[1,0],[-1,0],[0,1],[0,-1]]){
    if(x+u<0||x+u>159||y+v<0||y+v>111)continue
    const n=q+u+v*160,c=lire(n)
    if(c===peau||c===ombre){if(!vus[n]){vus[n]=1;ilot.push(n)}}
    else if(c<0)vide++
    else if(gants.has(c))gant++
    else autre++
   }
  }
  // Une main : petite, tenue par un gant, au bout de quelque chose.
  if(ilot.length<8||ilot.length>42||gant<3||vide<3||autre>gant)continue
  const poids=new Map()
  for(const q of ilot){
   const x=Math.floor((q%160+.5-ax)/r+ax/2),y=Math.floor(((q/160|0)+.5-ay)/r+ay/2)
   if(x<0||y<0||x>79||y>55)continue
   poids.set(y*80+x,(poids.get(y*80+x)||0)+1)
  }
  const n=clamp(Math.round(ilot.length/(r*r)),2,5),c=(clair*2>=ilot.length?peau:ombre)+16777216
  for(const [q] of [...poids].sort((a,b)=>b[1]-a[1]).slice(0,n)){out[q]=c;mains.add(q)}
 }
 return mains
}
// Ce que la réduction laisse derrière elle : miettes détachées, trous d'épingle, pixels seuls de leur couleur.
// La tête et la chevelure gardent leur dessin (choix de Raph) : on n'y retire que les pixels vraiment isolés.
function brutNettoyer(brut,fins,mains){
 const cheveux=new Set(palettes.flatMap(p=>[0xfdced1,0xd38e92,0xfafafa].map(k=>p.get(k)+16777216)))
 const tete=j=>cheveux.has(out[j])||BRUT_AUTOUR.some(d=>cheveux.has(out[j+d]))
 const out=brut.slice()
 for(let y=1;y<55;y++)for(let x=1;x<79;x++){
  const j=y*80+x,c=brut[j]
  if(!tete(j)||mains.has(j)||BRUT_AUTOUR.some(d=>brut[j+d]===c))continue
  const v=BRUT_AUTOUR.slice(0,4).map(d=>brut[j+d]),a=v.find((q,k)=>v.indexOf(q)!==k)
  if(a!==undefined)out[j]=a
 }
 const taches=meme=>{
  const vus=new Uint8Array(out.length),l=[]
  for(let j=0;j<out.length;j++){
   if(vus[j]||!out[j])continue
   const t=[j];vus[j]=1
   for(let k=0;k<t.length;k++)for(const d of BRUT_AUTOUR){
    const n=t[k]+d
    if(vus[n]||!out[n]||(meme&&out[n]!==out[j]))continue
    vus[n]=1;t.push(n)
   }
   l.push(t)
  }
  return l
 }
 // La couleur la plus présente autour, si elle domine.
 const voisine=(j,sauf)=>{
  const n=new Map()
  for(const [k,d] of BRUT_AUTOUR.entries()){const c=out[j+d];if(c&&c!==sauf)n.set(c,(n.get(c)||0)+(k<4?2:1))}
  return [...n].sort((a,b)=>b[1]-a[1])[0]
 }
 for(const t of taches(false))if(t.length<4)for(const j of t)out[j]=0
 for(let j=81;j<out.length-81;j++)if(!out[j]&&BRUT_AUTOUR.slice(0,4).every(d=>out[j+d]))out[j]=voisine(j,0)[0]
 for(const t of taches(true)){
  const max=fins.has(out[t[0]])?1:2
  if(t.length>max)continue
  // Une pointe qui dépasse (dague, mèche, bout de cape) se garde ; un éclat noyé dans la masse part.
  for(const j of t){
   if(mains.has(j)||tete(j)||BRUT_AUTOUR.slice(0,4).filter(d=>out[j+d]).length<3)continue
   const v=voisine(j,out[j])
   if(v&&v[1]>=5)out[j]=v[0]
  }
 }
 return out
}
function brutFigure(i,hot){
 const cle=dashStyle+i,cache=brutPoses[+hot]
 if(cache.has(cle))return cache.get(cle)
 const repos=meta.clips.repos.indexOf(i),pixels=repos<0?brutVote(tintedCell(i,hot),brutTaille,brutAncre(i),i,palettes[+hot]):new Uint32Array(80*56)
 if(repos>=0){
  // Point d'ancrage unique : pied à la ligne 47, colonne fixe. La lévitation est
  // ajoutée au moment du dessin, elle n'est jamais cuite dans l'image.
  const bas=46,{gauche,temps}=B().repos[brutTaille]
  if(!brutTeintes){
   const origine=colorsFor(1)
   brutTeintes=palettes.map(p=>new Map([...origine].map(([k,c])=>[c,p.get(k)])))
  }
  const lignes=temps[Math.floor(repos*4/meta.clips.repos.length)]
  lignes.forEach((l,y)=>[...l].forEach((a,x)=>{
   // En minuscules, les bras : e et c pour le proche, b pour celui du fond.
   const c=parseInt(B().couleurs[{e:BRUT_BRAS[brutBras][0],c:BRUT_BRAS[brutBras][1],b:BRUT_BRAS[brutBras][3]}[a]||a]?.slice(1),16)
   if(c>=0)pixels[(bas-lignes.length+1+y)*80+gauche+x]=(brutTeintes[+hot].get(c)??c)+16777216
  }))
 }
 const a=document.createElement('canvas');a.width=80;a.height=56
 const m=a.getContext('2d'),d=m.createImageData(80,56)
 pixels.forEach((c,k)=>{if(c)d.data.set([c>>16&255,c>>8&255,c&255,255],k*4)})
 m.putImageData(d,0,0)
 cache.set(cle,a)
 return a
}
// Préparer une pose prend quelques millisecondes. Course, saut et demi-tour sont prêts dès la première image, le reste
// dans les temps morts, pour ne rien saccader en jeu.
let brutAvance=0
function brutPreparer(){
 if(brutAvance)return
 brutAvance=1
 for(const i of [...meta.clips.course,...meta.clips.saut,...meta.clips.virage])brutFigure(i,false)
 if(!window.requestIdleCallback)return
 const suite=t=>{
  while(brutAvance<=SPIN_FIRST&&t.timeRemaining()>8)brutFigure(brutAvance++-1,false)
  if(brutAvance<=SPIN_FIRST)requestIdleCallback(suite)
 }
 requestIdleCallback(suite)
}
// ---- Lumières : disques pleins à trois tons, sans dégradé ----
function brutHalo(x,y,rx,ry,c,k){
 if(k>0&&brutVu(x,rx))valleePalier(x,y,rx,ry,c,k)
}
function brutClef(x,y,h,k){
 if(!k)return
 brutHalo(x,y,17,21,'#ffc46b',k*.8)
 const n=Math.round(h*k)
 for(let j=-n;j<=n;j++){
  const w=Math.round(3*(1-Math.abs(j)/h))
  brutRect(x-w,y+j,2*w+1,1,w?'#ffc46b':'#fff0b8')
  if(w>1)brutRect(x-w+2,y+j,2*w-3,1,'#fff0b8')
 }
}
function brutFoyers(){
 const {arche,tempe}=B().reperes
 brutCadre(B().plans.vestiges)
 brutClef(arche[0],arche[1],9,valleeCharge(259))
 brutClef(tempe[0],tempe[1],7,valleeCharge(1975,.32))
}
function brutMachines(){
 for(const [n,u,v,r] of [[1782,891,-124,2],[1975,987,-128,6],[2712,1356,-125,2]]){
  const k=valleeCharge(n),x=u,y=v
  if(!k||!brutVu(x,60))continue
  brutHalo(x,y,r*4+4,r*4+4,'#ea8b42',k*(.7+.1*Math.sin(vTemps*3)))
  for(let j=-r;j<=r;j++){
   const w=Math.round(Math.sqrt(r*r-j*j)*k)
   brutRect(x-w,y+j,2*w+1,1,'#ffedaa')
  }
 }
 // Vitres de la cabine : elles s'allument l'une après l'autre.
 for(let i=0;i<4;i++)if(valleeCharge(2712,.13*i)<.5)for(let j=0;j<4;j++)
  brutRect(1337+i*10,-152+j*5,7,5,['#17202f','#1d2a3f','#24344d','#2d405b'][j])
 brutHalo(1828,-196,40,48,'#fff0b8',valleeCharge(3656)*.6)
}
function brutSignaux(){
 for(const [u,v,grand] of B().plans.jeu.bornes){
  const x=u,y=v-(grand?11:1),n=grand?19:11
  if(!brutVu(x,40))continue
  const t=vTemps*6+u*2
  for(let i=1;i<n;i++){
   const k=i/n,b=Math.sin(i*.54-t)*1.2+Math.sin(i*.28-t*.52)*1.4
   brutRect(x+i,y+4+k*(b+2),1,(grand?4:3)*(1-k*.75),b<0?'#7d3532':'#bd5038')
  }
  brutHalo(x,y,6,6,'#ea8b42',.4+.14*Math.sin(t*.35))
  brutRect(x-1,y-1,3,3,'#bd5038')
  brutRect(x,y-1,1,1,'#ffedaa')
 }
}
function brutFeux(){
 for(const [u,v,i] of B().reperes.piles){
  const k=valleeCharge([905,1070,1217][i]),x=u,y=v
  if(!k)continue
  brutHalo(x,y+1,11,9,'#ea8b42',k*.6)
  for(let j=0;j<=i;j++)brutRect(x+2*j-i,y,1,3,'#fff0b8')
  for(let j=0;j<6;j++){
   const a=Math.sin(vTemps*2.7+j*7.7)
   if(a>-.5)brutRect(x-3+2*a,VDATA.lieu.eau/2+4+j*2,6+4*a-j*.6,1,j<3?'#fcc46a':'#ea8b42')
  }
 }
}
function brutOiseaux(){
 const depart=vEveils.get(259)
 for(const [i,[u,v]] of [[135,-71],[146,-71],[244,-83]].entries()){
  const t=depart===undefined?0:Math.max(0,vTemps-depart-.07-i*.19)
  if(t>4)continue
  const x=Math.round(u+t*76),y=Math.round(v-3-t*37-17*(1-Math.exp(-4*t))-2*Math.sin(13*t)),c='#0c1420'
  if(!brutVu(x,12))continue
  brutRect(x-2,y,5,2,c);brutRect(x+2,y-1,2,2,c);brutRect(x+4,y,1,1,'#5b6f8a')
  if(!t){brutRect(x-4,y+1,2,1,c);brutRect(x,y+2,1,1,c)}
  else{
   const a=Math.round(Math.sin(17*t+i))
   for(let j=1;j<5;j++){brutRect(x-j,y-1+j*a,2,1,c);brutRect(x+j,y-1+j*a,1,1,c)}
  }
 }
}
function brutCorneilles(){
 const [x,y]=brutOrigine(B().plans.vestiges),t=vTemps%48
 brutPoser(0,0)
 for(let i=0;i<5;i++){
  const u=Math.round(x-150+t*34-i*9),v=Math.round(y-104+i%3*5+4*Math.sin(i+t*.8)),b=Math.round(Math.sin(t*7+i))
  if(u<-4||u>324)continue
  brutRect(u,v,1,1,'#3f5069');brutRect(u-1,v+b,1,1,'#3f5069');brutRect(u+1,v+b,1,1,'#3f5069')
 }
}
// ---- Lagon ----
// Reflet de la scène ligne à ligne, voilé en trois paliers, rides pleines.
const brutMiroir=document.createElement('canvas')
function brutLagon(){
 brutCadre(B().plans.jeu)
 const K=brutK,eau=valleeEaux()[0],y=Math.round((VDATA.lieu.eau/2-22+brutY)*K),L=W.width,H=W.height
 const l=Math.max(0,Math.round((eau.l/2-20+brutX)*K)),r=Math.min(L,Math.round((eau.r/2+34+brutX)*K))
 if(r<=l||y>=H||y<=0)return
 if(brutMiroir.width!==L||brutMiroir.height!==H){brutMiroir.width=L;brutMiroir.height=H}
 const m=brutMiroir.getContext('2d')
 m.imageSmoothingEnabled=false;m.drawImage(W,0,0)
 // Ici, tout compte en points d'écran. Une bande fait K points, soit un gros pixel.
 g.setTransform(1,0,0,1,0,0)
 g.save();g.beginPath();g.rect(l,y,r-l,H);g.clip()
 for(let j=0;y+j*K<H;j++){
  const v=Math.max(0,y-(1+Math.floor(j*1.5))*K),q=j>>1
  const dx=K*Math.round((Math.sin(q*2.3+vTemps*1.6)+Math.sin(q*5.1+vTemps*2.3))*(.45+j*.018))
  g.drawImage(brutMiroir,0,v,L,K,dx,y+j*K,L,K)
  if(dx)g.drawImage(brutMiroir,dx>0?0:L-1,v,1,K,dx>0?0:L+dx,y+j*K,Math.abs(dx),K)
 }
 for(const [a,b,k] of [[0,9,.26],[9,24,.42],[24,180,.58]]){
  g.globalAlpha=k;g.fillStyle='#3f5069';g.fillRect(l,y+a*K,r-l,(b-a)*K)
 }
 g.globalAlpha=1
 for(let j=3;y+j*K<H;j+=4){
  const pas=97*K,s=((Math.imul(j+7,15731)%97)*K-Math.round(K*cam/2*(.56+.44*Math.min(1,j/29))))%pas
  const w=Math.round(5+j*.18+3*Math.sin(j+vTemps*1.7))
  for(let x=s;x<L;x+=pas){
   g.fillStyle='#a8bccd';g.fillRect(x,y+j*K,w*K,K)
   if(j%8===3){g.fillStyle='#7088a2';g.fillRect(x+(w+3)*K,y+(j+1)*K,(w>>1)*K,K)}
  }
 }
 g.fillStyle='#eaf2f5';g.fillRect(l,y,r-l,K)
 g.restore()
}
const brutOmbre=document.createElement('canvas');brutOmbre.width=80;brutOmbre.height=56
function brutReflet(){
 const e=valleeEaux().find(e=>px+40>e.l&&px-40<e.r)
 if(!e||py>VDATA.lieu.eau)return
 const m=brutOmbre.getContext('2d')
 m.globalCompositeOperation='source-over';m.clearRect(0,0,80,56)
 m.drawImage(brutFigure(pose,!!furyLeft),0,0)
 m.globalCompositeOperation='source-in';m.fillStyle=B().plans.jeu.miroir;m.fillRect(0,0,80,56)
 const s=VDATA.lieu.eau/2
 g.save();brutCadre(B().plans.jeu)
 g.beginPath();g.rect(e.l/2,s+1,(e.r-e.l)/2,180);g.clip()
 brutPoser(brutX+px/2,brutY+2*s-(py-brutFlotte())/2);g.scale(dir,1)
 for(let j=0;j<56;j++){
  const rang=47-j
  if((rang+Math.floor(vTemps*3))%3===0)continue
  g.drawImage(brutOmbre,0,j,80,1,-33+Math.round(.8*Math.sin(vTemps*2.1+rang*.9)),rang-1,80,1)
 }
 g.restore()
}
function brutEclaboussure(){
 const e=vEclabousse
 if(!e)return
 const k=e.t/.5,x=e.x/2,y=VDATA.lieu.eau/2
 for(let i=0;i<6;i++){
  const a=(i-2.5)*.5,r=2+k*10
  brutRect(x+Math.sin(a)*r,y-Math.cos(a)*r*(1-k)*.9,1,1,'#ffffff')
 }
 brutRect(x-2-k*5,y,4+k*10,1,'#eaf2f5')
}
function brutNeige(){
 brutPoser(0,0)
 const fin=v=>Math.round(v*brutK)/brutK
 const rafale=Math.sin(vTemps*.85)*7+Math.sin(vTemps*1.72)*1.5
 for(let i=1;i<=62;i++){
  const h1=(Math.imul(i,2654435761)>>>0)/4294967296,h2=(Math.imul(i*i,1597334677)>>>0)/4294967296
  const prof=i%5,vit=7+prof*3+h2*6,par=.37+prof*.21
  const x=((h1*350-cam/2*par+vTemps*vit*.58+rafale*par+Math.sin(vTemps*1.1+i)*3)%350+350)%350-15
  const y=((h2*205+vTemps*vit-base/2*par)%205+205)%205-12
  g.fillStyle=prof<2?'#c2d2de':prof<3?'#eaf2f5':'#ffffff'
  g.fillRect(fin(x),fin(y),prof===4&&i%3===0?2:1,1)
 }
}
// ---- Héroïne à l'écran ----
// Au repos, elle monte et descend lentement d'un pixel et demi, d'un seul tenant.
function brutFlotte(){return mode==='idle'&&pose>=63&&pose<=86?floatHeight(age):0}
function brutHeroine(){
 // Le dessin du moteur se fait en pixels entiers autour d'elle ; le reste, inférieur à
 // un pixel, passe dans le repère. Caméra centrée : elle est exactement immobile.
 const p=B().plans.jeu,[cx,cy]=brutOrigine(p)
 const x=cx+px/2,y=cy+(py-brutFlotte())/2,nx=Math.round(x),ny=Math.round(y)
 const u=2*nx-px,v=2*ny-py
 brutPreparer()
 const active=blocks.filter(b=>b.r+u>-40&&b.l+u<wide+40&&b.t+v<VIEW+40&&b.b+v>-40)
 // Ombre portée, posée sur le sol et non sur elle.
 const sols=vSols.filter(b=>px>=b.l&&px<=b.r&&b.t>=py-.01)
 if(ground&&px>=1660&&px<2080)sols.unshift({l:px-10,r:px+10,t:py})
 const sol=sols.sort((a,b)=>a.t-b.t)[0]
 if(sol){
  const h=sol.t-py+brutFlotte(),large=(mode==='slide'||mode==='low'?15:clamp(10-h*.06,3,10))*brutTaille/35
  brutPoser(x,cy+Math.floor(sol.t/2))
  const a=Math.max(Math.round((sol.l-px)/2),-Math.round(large)),b=Math.min(Math.round((sol.r-px)/2),Math.round(large))
  g.globalAlpha=clamp(.55-h*.003,.1,.55);brutRect(a,0,b-a,1,p.ombre);g.globalAlpha=1
 }
 const eaux=valleeEaux().map(e=>({l:e.l,r:e.r,t:VDATA.lieu.eau,b:VDATA.lieu.eau+400}))
 brutPoser(x-nx,y-ny)
 drawHeroine(u,v,[...active,...eaux],[],p.ombre)
 return active
}
function brutRender(){
 renderHud()
 g.globalAlpha=1;g.setTransform(brutK,0,0,brutK,0,0)
 if(!vallee.pret()){g.fillStyle='#8ca3ba';g.fillRect(0,0,320,180);return}
 const jeu=B().plans.jeu
 for(const n of ['ciel','loin','chaine','vestiges'])brutPlan(n)
 brutFoyers();brutCorneilles()
 brutPlan('coteau')
 brutLagon()
 brutReflet()
 brutPlan('jeu')
 brutOiseaux();brutMachines();brutSignaux()
 const active=brutHeroine()
 brutCadre(jeu);brutEclaboussure()
 brutPlan('avant')
 for(const b of active)if(b.m==='pierre'&&px>=b.l&&px<b.r&&py<=b.t){
  const w=clamp(17-(b.t-py)*.12,3,17),l=Math.max(b.l,px-w)/2,r=Math.min(b.r,px+w)/2
  brutRect(l,Math.floor(b.t/2),r-l,1,jeu.ombre)
 }
 brutFeux()
 brutPlan('lisiere')
 brutNeige()
 g.setTransform(brutK,0,0,brutK,0,0)
 if(vSortie){
  g.globalAlpha=clamp(Math.ceil((1-Math.abs(vSortie-.32)/.32)*5)/5,0,1)
  g.fillStyle='#8ca3ba';g.fillRect(0,0,320,180);g.globalAlpha=1
 }
 g.setTransform(1,0,0,1,0,0)
 renderHints()
}
