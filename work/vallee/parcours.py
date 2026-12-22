"""Un joueur simple qui traverse la Vallée, partagé par les contrôles."""

TRAVERSEE = r'''(sens)=>{
 vallee.geler(true)
 // Un joueur simple : course tenue, saut maintenu aux bords, direction réglée en vol.
 const plan=sens>0
  ?[[726,910],[952,1060],[1110,1205],[1222,1380],[1556,1650],[2290,2380],[2594,2690],[2750,2830],[3186,3280],[3390,3480]]
  :[[3466,3380],[3266,3180],[2822,2740],[2676,2590],[2364,2280],[1628,1540],[1352,1208],[1184,1070],[1024,910],[864,680],[206,110]]
 if(sens>0)vallee.placer(110,-210,1)
 else vallee.placer(3640,-334,-1)
 let t=0,i=0,cible=null,chutes=0
 axis=sens
 while(t<60*240){
  if(ground&&cible!==null&&mode!=='air'){cible=null;keys.delete('Space')}
  if(ground&&i<plan.length&&(sens>0?px>=plan[i][0]:px<=plan[i][0])){
   cible=plan[i++][1];keys.add('Space');jumpPress()
  }else if(ground&&cible===null&&blocks.some(b=>{
    const x=sens>0?b.l-px:px-b.r
    if(x<HALF-2||x>=HALF+10||b.t>=py-V_PAS||b.t<=py-70)return false
    // Sur une pente, mesurer la marche par rapport au tronçon adjacent.
    return !blocks.some(a=>(sens>0?a.r===b.l:a.l===b.r)&&Math.abs(b.t-a.t)<=V_PAS)})){
   // Une marche de neige trop haute pour la monter en marchant : on la saute.
   cible=px+sens*48;keys.add('Space');jumpPress()
  }
  if(cible!==null&&!ground)axis=Math.abs(cible-px)>10?Math.sign(cible-px):0
  else axis=sens
  const x0=px
  tick(1/240);t++
  if((px-x0)*sens<-40)chutes++
  if(sens>0&&px>VDATA.lieu.sortie+5)break
  if(sens<0&&px<150)break
 }
 axis=0;keys.clear()
 return {px,py,t:t/240,mode,chutes}
}'''
