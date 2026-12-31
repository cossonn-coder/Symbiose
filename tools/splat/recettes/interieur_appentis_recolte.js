// SYMBIOSE — tools/splat/recettes/interieur_appentis_recolte.js (sprint RÉCOLTE GARDÉE ⑤, D137 §3.4)
// Fabrique des RÉCOLTES de l'appentis, cuites sur place par la caméra commune. Ne se cuit pas seule :
//   recettes/interieur_appentis_recolte_<famille>.js = require('./interieur_appentis_recolte')('<famille>')
// POSES = `<etat>_<niveau>_z<zone>`, mots du pont 0.6.71 : états frais, avance, qui_seche, seche, gate ;
// niveaux peu, moyen, plein.
//
// ZONES : en perspective, un objet n'a son image exacte qu'à une place. Cuire les 19 places de chaque pose
// ferait six fois plus d'images ; on cuit donc trois places (gauche, milieu, droite), à mi-hauteur des deux tablettes, et la
// vue prend la zone la plus proche en x puis TRANSLATE (même règle que les niveaux de la pile de fagots). Les
// contenants sont peu profonds : le contour s'écarte d'un pixel au plus [5 formes pleines, 3 places extrêmes].
//
// La graine ne dépend ni de la zone, ni de l'état, ni du niveau : c'est le MÊME panier qui se vide ou se gâte.
//
// 📖 Pédagogie : c'est une table échantillonnée avec lecture au plus proche, comme un capteur étalonné en trois points.
'use strict';
const { recette } = require('../lib/organe');
const I = require('./interieur');
const { NIVEAUX } = require('./interieur_recolte_formes');
const { PLACES } = require('./interieur_appentis_etageres');
const FAMILLES = { ...require('./interieur_recolte_contenants'), ...require('./interieur_recolte_bottes') };

const GRAINE = 1137;
const ESPECES = {   // classe du moteur (`espece` du pont) → famille ; tout autre brin = botte
  cageot: ['AppleTree', 'Tomato', 'Fig', 'Pepper'], panier: ['Strawberry', 'Raspberry', 'CherryTree', 'Vaccinium'],
  caisse: ['Carrot', 'Zucchini', 'Bean'], sac_noix: ['WalnutTree', 'HazelTree', 'OakTree', 'BeechTree'],
  sac_grain: ['Wheat', 'Rye'], tresse: ['Garlic'], botte: ['*'],
};
const pendu = f => f === 'botte' || f === 'tresse';
const [Y_H, Y_B, Z] = [PLACES.tablette[0][1], PLACES.tablette[18][1], PLACES.tablette[0][2]];
const ZONES = f => (pendu(f) ? [-93, 0, 93].map(x => [x, ...PLACES.perche[0].slice(1)]) : [-105.5, 2, 94].map(x => [x, (Y_H + Y_B) / 2, Z]));

module.exports = function recolte(famille) {
  const { couches, etats, sculpter } = FAMILLES[famille], zones = ZONES(famille), poses = [];
  zones.forEach((place, z) => etats.forEach(etat => NIVEAUX.forEach(niveau => poses.push({ nom: `${etat}_${niveau}_z${z}`, place, etat, niveau }))));
  const [dy, rayon] = pendu(famille) ? [-14, 17] : [12, 17];     // cube photographié autour du contenant (cm)
  return recette({
    nom: 'interieur_appentis_recolte_' + famille, rayonCm: 30, variantes: poses.length,
    lacets: 1, inclinaisons: [0], paliers: [I.Z], couches, soleilFixe: I.SOLEIL,
    perspective: i => { const q = poses[i].place; return I.aSaPlace(q, [q[0], q[1] + dy, q[2]], rayon); },
    poses: Object.fromEntries(poses.map((p, i) => [p.nom, i])), vue: ['Interieur.appentis.recolte.' + famille],
    notes: { attache: pendu(famille) ? "axe de la perche" : 'pied (dessus de la tablette, milieu de la place)',
      places: pendu(famille) ? 'perche' : 'tablette', especes: ESPECES[famille], etats, niveaux: NIVEAUX,
      zones_x_px: zones.map(q => I.ancrePx(q)[0]),               // zone cuite = la plus proche de la place, en px
      ancre_px: Object.fromEntries(poses.map(p => [p.nom, I.ancrePx(p.place)])) },
    sculpter(ctx) {
      const { place, etat, niveau } = poses[ctx.variante], h = (i, j) => ctx.K.hash(GRAINE, i, j);
      sculpter({ ...ctx, S: I.deplacer(ctx.S, place) }, h, etat, niveau);
      return [];
    }
  });
};
