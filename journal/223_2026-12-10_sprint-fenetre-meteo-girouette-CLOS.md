# 2026-12-10 — Sprint FENÊTRE MÉTÉO & GIROUETTE CLOS côté code (①→⑥)

`/sprint-auto sprint_fenetre_meteo_rose` (conception : `docs/joueur/interface/conception_fenetre_meteo_rose.md`,
état : `sprints/joueur/interface/sprint_fenetre_meteo_rose/00_etat.md`). Sources D146 (q)(x), D54 (a).
Golden **`bce813af…` intact à tous les tronçons**, build C# vert, pas de DeepSeek.

## Tronçons
- ① `27173f53` — banc du vent `capture_vm.sh -u R` : sauts aux marches de force 29-33 % des plantes,
  41,7 % figées 1,93 s à la recuisson calme→vent [×4, VM chargée, n=1]. Les deux portes du ② ouvertes.
  Le cadrage ×8 du kickoff est abrité (abri 0,17) et masque l'effet : ajout d'un cadrage exposé ×4.
- ② `31d32170` — lissage de la force (~3 s, `LissageTauSec` 1 s) + recuisson anticipée sur la force à venir.
  ×4 : sauts 29-37 % → 0-4,2 %, figées 41,7 % → 12,5 % [VM, n=1] ; ×8 : 2,5-5 % → 0 %. Phase de l'onde
  désormais intégrée (sinon emballement quand la force glisse), shader du décor aligné.
- ③ `e0840007` — palier 1 `météo` au survol (A : pluie puis après ; B : plante assoiffée redressée),
  lettres de Gaston à action (`lettre_action`), girouette à l'Atelier (35 Vigueur), fiches encyclopédie,
  pont **0.6.28** (`fenetre_meteo`/`girouette`/`anemometre`), banc chaîne. Snapshot identique hors clés neuves.
- ④ `710cc1f5` — splats : ciel (cumulus, banc, lambeau, brume, astre, halo), coq 16 lacets × 4 vues,
  anémomètre 4 poses ; option `soleilFixe` dans `cuire.js` ; ~0,39 Mo.
- ⑤ `c0878f50` — encart du ciel en splats, languette réductible, masqué tant que `fenetre_meteo` est faux.
- ⑥ `6032869f` — girouette sur la cheminée, anémomètre devant le mur sud (1,7 m de la porte), liens des
  lettres, achat Atelier immédiat, Maj+P debug, banc `-i` ; §F5 27 points ; DETTE/BACKLOG.

## À trancher par Nico
- **Palier 1 `météo` automatique** : le concept est découvert dès la première stagnation `froid` du journal
  (semaine 28 sur la seed testée [n=1]) — tout joueur reçoit la lettre du ciel au premier automne, même
  sans regarder. Les voies A/B ne font que l'avancer (semaine 17 par A). Critère non changé.
- **Palier 2** atteignable seulement en agissant (geste sur une plante en stagnation froid qui repart en
  4 semaines) : semaine 38 au plus tôt dans le cas le plus favorable [n=1 seed] ; joueur passif = jamais.

## Reste
F5 Nico (27 points, `00_etat.md` §F5). Refactor auto-léger : aucun dépassement > 400 LDC
(`SimBridge.cs` 353, vigilance).
