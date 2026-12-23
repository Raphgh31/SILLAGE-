// Étude hors du jeu : d'autres capes pour la voyageuse du menu. capes.py les filme côte à côte.
// Un pan de tissu, colonne par colonne depuis l'épaule : u va de 0 (épaule) à 1 (bout).
// haut et bas : les deux bords, en lignes du dessin ; onde : ampleur ; pas : longueur d'onde ; plis : bandes d'ombre qui suivent l'onde.
const CAPES={
 propre:{n:17,haut:u=>11+1.5*u,bas:u=>18-1.5*u*u,onde:1.7,pas:.38},
 evasee:{n:17,haut:u=>11-1.2*u,bas:u=>17.5+3*u,onde:1.7,pas:.34},
 rectangle:{n:18,haut:u=>11+.4*u,bas:u=>18+.4*u,onde:1.9,pas:.36,bout:true},
 ample:{n:22,haut:u=>11-1.5*u,bas:u=>17.5+3.8*u,onde:2.4,pas:.29,plis:true},
 lourde:{n:15,haut:u=>10.6+5*u**1.3,bas:u=>18+7.4*u**.8,onde:1.3,pas:.36,plis:true}
}
function dessinerCape(nom,t,v,c,px){
 const {n,haut,bas,onde,pas,plis,bout}=CAPES[nom]
 for(let i=0;i<n;i++){
  const u=i/(n-1),a=u**.8*onde*(.55+.9*v),leve=(v-.5)*3*u,f=i*pas-t*4
  const coin=!bout&&i===n-1?1:0                                          // le bout s'arrondit d'un pixel
  const h=coin+Math.round(haut(u)+a*Math.sin(f)-leve),b=-coin+Math.round(bas(u)+a*Math.sin(f-.55)-leve),x=17-i
  c.fillStyle='#104059';px(x,h,1,b-h+1)
  if(plis&&i>2){                                                         // un pli penché suit l'onde, à peine plus sombre
   c.fillStyle='#0e384f'
   for(let y=h;y<=b;y++)if(Math.cos(f-.3+(y-h)*.13)>.7)px(x,y)
  }
  c.fillStyle='#16788b';px(x,h)
  if(bout&&i===n-1)px(x,h,1,b-h+1)
 }
}
