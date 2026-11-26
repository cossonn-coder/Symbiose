// SYMBIOSE — mesure du ① (sprint_sol_meteo_splats) : plancher de précision du rendu ink-studio.
// Usage : node sprints/rendu/splatting/sprint_sol_meteo_splats/mesures/plancher_rendu.js 16
// Bruit de fond du rendu : la MÊME scène, l’œil reculé (world.radius + 3) sans rien changer à
// l’image attendue → toute différence de propriétaire = précision float32 des profondeurs.
const R=require('path').resolve(__dirname,'../../../../../tools/splat')+'/';
const ink=require(R+'vendor/ink'), T=require(R+'cuire_tapis'), tore=require(R+'lib/tore'), iso=require(R+'lib/iso');
const rec=require(R+'recettes/tapis_terre_motteuse');
const L=ink.load(); const z=+process.argv[2]||16, P=10;
const {monde}=T.sculpter(L,rec,P,T.pasCm(z)*0.1,0);
const {w,h}=tore.cellule(z,100), M=Math.max(2,Math.round(h/8)), ss=iso.surEchantillon(z), k=iso.pxParUnite(z)*ss, W=(w+2*M)*ss, H=(h+2*M)*ss;
const t=(h/2)/(2*0.195*10*z), cible=[t,0,t], base=iso.baseEcran(Math.PI/4);
const vers=(x,y,zz)=>{const p=[x-cible[0],y-cible[1],zz-cible[2]];return [W/2+k*(p[0]*base.droite[0]+p[1]*base.droite[1]+p[2]*base.droite[2]),H/2-k*(p[0]*base.haut[0]+p[1]*base.haut[1]+p[2]*base.haut[2])];};

const r=tore.repliquer(monde,P,{k,vers},{w:W,h:H});
const rend=(m,c)=>ink.render(m,{w:W,h:H,px:1,ortho:true,transparent:true,yaw:Math.PI/4,pitch:Math.PI/6,target:c,dist:H/2/(k*Math.tan(19*Math.PI/180)),passes:['splatId']}).passes.splatId;
const a=rend(r.monde,cible);
const m2={...r.monde,radius:r.monde.radius+3};
const b=rend(m2,cible);
let n=0; for(let q=0;q<a.length;q++) if(a[q]!==b[q]) n++;
console.log(`×${z} : ${n} px de propriétaire différent sur ${a.length} (même scène, œil reculé de 6 unités : profondeurs float32 décalées)`);
