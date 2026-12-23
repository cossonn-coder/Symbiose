# Sprint TONNE À EAU — état partagé

Série ATELIER & EAU (D153), sprint **⑥/9**. Conception FIGÉE le 2026-12-16 :
`docs/joueur/outils/conception_atelier_eau.md` §7. Golden **intact** attendu. Pas de DeepSeek.

## Décisions (Nico, 2026-12-16)
- Idée de Nico : une **tonne** récupère l'eau du toit et sert à **remplir les arrosoirs**.
- Commandée au catalogue, posée contre un bâtiment (maison, appentis, Atelier) ; plusieurs possibles.
- Remplie par la pluie × surface du toit ; vide en sécheresse. **Ouverte = gîte à moustiques** (couvercle
  construit à l'Atelier). **Gel** d'une tonne pleine (> 80 %) → cerclage sauté, fuit jusqu'à réparation.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_pont.md` — objet tonne, pose, remplissage, moustiques, gel, vider, remplir l'arrosoir, pont | **FAIT** (2026-12-23) |
| ② | `02_vue.md` — tonne en splats (niveau, couvercle, cerclage sauté), clic remplir/vider, banc, §F5 | **FAIT** (2026-12-23) |

## §① — fait (2026-12-23)
- `sim/tonne.py` (neuf) : état, pluie, évaporation, gel, vider, puiser, gîte. `sim/tonne_murs.py` (neuf) : murs à gouttière,
  places, plot voisin. `fields/population/gites.py` (neuf) : ressource du moustique. `tools/simserver/tonne_pont.py` (neuf).
- Branchements : catalogue (type d'article `a_poser`), boucle hebdo (après le chantier), `eau_arrosoir.remplir`, recettes
  `couvercle` et `cerclage` (`atelier_construire`), démontage de l'Atelier, `EcoFields.eau_tonnes`.
- Tests : `tests/test_tonne.py` 49/49. Golden `bce813af…` inchangé. Pont **0.6.49**. Aucun C# touché.
- Suites voisines vertes (25/26) ; `test_population` rouge sur son hash figé, à l'identique sur HEAD (pas touché).
- Snapshot HEAD vs après (`full` et `smoke`, seed 42, 5 semaines) : identique hors version, `perf`, `player.tonnes`,
  `player.appentis.bois_couvercle` et `bois_cerclage`.

### Contrat de pont (pour ②)
- `player.tonnes` (null hors `full`/`propre`) = `{a_poser, posees, murs}` :
  - `a_poser` : nombre de tonnes reçues, pas encore posées ;
  - `posees[]` : `{id, batiment, facade, x_cm, y_cm, rayon_cm, niveau, couvercle, cerclage}`, point MONDE (centre), `niveau` =
    `vide` | `basse` | `à moitié` | `pleine`, `couvercle` booléen, `cerclage` = `bon` | `sauté` ;
  - `murs[]` (vide si rien à poser) : `{batiment, facade, possible, message, x_cm, y_cm}`, avec la place qu'elle prendrait
    (null si refus) : de quoi dessiner la pose fantôme.
- Façades : `maison` `nord`/`sud` ; `appentis` son `cote` (`est`/`ouest`) ; `atelier` bâti, la façade de l'avant-toit.
- Commandes, toutes avec la réponse de `saisir_outil` (`result.applied`, `message`) ; `tonne` = un `id`, facultatif :
  `commander_objet {objet: "tonne"}` · `prendre_colis` · `poser_tonne {batiment, facade}` · `vider_tonne {tonne?}` ·
  `remplir {source: "tonne", tonne?}` · `construire {recette: "couvercle"|"cerclage", tonne?}`.
- `player.appentis.bois_couvercle` / `bois_cerclage` : le bois y est-il. L'Atelier bâti reste exigé.
- Glace en surface : pas de clé ; `weather.t_air` < 0, comme le moteur.
- Le bouton du catalogue s'affiche déjà (« Commander : tonne »), sans icône ni « à eau » (`WorldView.NomObjet`).

### Écarts au kickoff et choix
- **Moustiques** : `fields` ne peut pas importer `sim`. `sim/tonne.py` écrit donc `eco.eau_tonnes` (None sans tonne ouverte),
  lu par un décorateur de la ressource (patron des nichoirs). `_eau_stagnante_grid` n'est pas modifiée.
- **La maison n'a de gouttière qu'au nord et au sud** : est et ouest sont des pignons.
- **Une tonne fait 50 cm** : elle tient dans l'allée au pied de la maison et de l'appentis ; « son plot » est le plus proche.
  À l'Atelier elle est sur un plot non masqué : une plante peut encore y lever.
- **Toit partagé** : les tonnes d'un même mur se partagent son eau, la première déborde dans la suivante. Quatre places par
  façade de la maison, deux ailleurs.
- **Vide = moins d'une dose** : ni arrosoir ni moustiques. `pleine` = au-dessus de 80 %, le seuil du gel.
- **Remplissage partiel** de l'arrosoir si la tonne n'a pas assez.
- **Cerclage en bois** : brins droits et fins, fendus (le moteur n'a pas de fer). Couvercle : tout bois sauf l'osier. Pas de
  mini-jeu, comme la brouette.
- **Atelier démonté** : ses tonnes sont vidées au pied et redeviennent à poser. Non prévu au kickoff.
- **Non traité** : l'égout du toit de l'Atelier (`atelier_milieu.egout`) arrose toujours son pied en entier, tonne ou pas : cette
  eau est comptée deux fois. Le corriger touche l'hydrologie, exclue ici. Vider 200 L sur un plot en perd l'essentiel (pores
  pleins). Pas de geste pour déplacer une tonne posée, pas de fiche d'encyclopédie.

### Mesures
Banc `python3 -m tests.bancs.tonne_eau` (`full`, 52 semaines, rien n'est puisé) :
- **Remplissage** : une semaine de pluie apporte 140 L au pied de la maison, 20 L à l'appentis ; une semaine sèche 6 L et 1 L ;
  une sécheresse rien. 200 L en 12 semaines à la maison [n=1 seed], en 43 à l'appentis (couverte) [n=1 seed].
- **Moustiques** au plot : ouverte, densité 0,47 au plus fort de l'été ; couverte, 0,00 [n=1 seed]. Sur tout le jardin, trois
  tonnes ouvertes : +30 % de moustiques et +11 % de libellules cumulés sur l'an [n=1 seed] ; couvertes, comme sans tonne.
- **Gel** : les deux tonnes de la maison, pleines, cassent à la semaine 42 ; celle de l'appentis, à moitié, tient [n=1 seed].

Moteur de la tonne seul, sans jardin [50 seeds × 10 ans] :
- Tonne de maison jamais vidée : 0,64 casse par an. Semaines d'été où elle sert un arrosoir plein (40 L) : 63 %, et 53 % des
  semaines de sécheresse. À deux arrosoirs par semaine : 30 % et 22 %. À l'appentis, un arrosoir : 29 % et 18 %.

## §② — fait (2026-12-23)
- **Tonne en splats** (`tools/splat/recettes/tonne.js`, `visuals/TonneNode.cs`) : neuf poses (quatre niveaux, couvercle, et les
  mêmes cerclage sauté, sauf pleine), quatre vues, ×0,5 → ×8. La glace est la même eau, teintée.
- **Descente de gouttière** (`tools/splat/recettes/tonne_descente.js`) : coude, segments et cuvette empilés jusqu'à l'égout.
- **Pose** (`world/WorldView.PoseTonne.cs`, `visuals/TonneFantome.cs`) : elle s'arme à l'arrivée du colis ; murs en vert ou en
  rouge selon le moteur, tonne en transparence au mur visé, clic pour poser. Échap ou clic droit : plus tard, au Courrier.
- **Clic** (`world/WorldView.Tonne.cs`) : « arroser » armé, l'arrosoir se remplit ; mains libres, un menu (remplir, vider,
  couvercle, cerclage). Un autre geste armé garde son clic.
- **Catalogue** : « tonne à eau », avec son icône.
- **Moustiques** : rien d'ajouté, `MacroLife` les peint au pied de la tonne, à peine visibles (D194 i).
- **Banc** : `tools/capture_vm.sh -b full -w 2 --tonne`, vrais clics au vrai pont, puis les états forgés aux 4 vues.

### Écarts au kickoff et choix
- **Moteur corrigé** (`sim/tonne_murs.py`) : les places partaient des angles de l'emprise de la maison, que l'appentis et l'abri
  occupent sur 1,5 m de chaque côté. La tonne était à plus de 2 m du mur visible. Elles partent maintenant des angles du mur
  réel. Test ajouté, `tests/test_tonne.py` 50/50. Le contrat de pont ne change pas.
- **Menu plutôt qu'un clic direct** (le puits, lui, remplit tout de suite) : une tonne a plusieurs actions.
- **L'eau « basse » est dessinée à 21 cm du bord** : plus bas, les douelles de devant la cachent. Le menu dit le niveau en mots.
- **Façades est et ouest de la maison** : pas de gouttière (moteur), donc pas de repère.

## §F5 — checklist (Nico)
1. [ ] Catalogue : « tonne à eau » et son icône.
2. [ ] Prendre le colis, fermer le Courrier : la pose s'arme toute seule. Est-ce clair ?
3. [ ] Les murs verts et la tonne en transparence se comprennent ; cliquer la façade pose la tonne.
4. [ ] Échap ou clic droit remet à plus tard ; la tonne attend en tête du Courrier.
5. [ ] Taille de la tonne (1 m de haut, 50 cm de large) [placeholders] à côté de la porte et des fenêtres.
6. [ ] Les quatre niveaux d'eau se distinguent en ×4 et en ×8.
7. [ ] La descente rejoint bien l'égout : maison, appentis, Atelier.
8. [ ] Couvercle : il se lit d'un coup d'œil.
9. [ ] Cerclage sauté : le cercle qui pend, les coulures et la flaque disent « elle fuit ».
10. [ ] Semaine de gel : l'eau blanchit. Assez pour prévenir ?
11. [ ] Vues tournées : elle passe bien devant et derrière la maison, l'appentis, l'Atelier et les plantes.
12. [ ] Mains libres, clic : le menu ; « arroser » armé, clic : l'arrosoir se remplit.
13. [ ] L'été, tonne ouverte : des moustiques au pied, très discrets. Assez pour comprendre ? Avec le couvercle, plus rien.
14. [ ] Rythme : une tonne de la maison se remplit en 12 semaines [n=1 seed]. Trop lent ?
15. [ ] Façade nord : cachée par la maison dans la vue de départ. Gênant ?

## §REPRISE
**Sprint CLOS côté code le 2026-12-23** (①②), F5 attendu. Reliquats : [D194](../../../../DETTE.md).
Placeholders à juger au F5 : commande 30, vider 1, remplir 1, `K_TONNE` 30, évaporation 3 L, 10 L par dose, 200 L.
Prochain de la série : `sprint_pergola_construite` → `/sprint-auto sprint_pergola_construite`.
