# Sprint INTÉRIEUR ATELIER (D185, 3ᵉ des 4 sprints — réécrit) — état partagé

Conception FIGÉE le 2026-12-20 : `docs/joueur/outils/conception_abri_etabli.md` (§3, §4, §5 effets de `q`).
Les kickoffs D166 (vue de face) sont gardés sous `supplante/`, sauf `01_cuisson_atelier.md` (racine, bandeau ⛔ : à ignorer). **Préalable : `sprint_perspective_interieurs` CLOS**
(caméra en perspective, ancres, tables de places). Suite : `sprints/joueur/gestes/sprint_minijeux_atelier/`.
Golden `bce813af…` **intact à tous les tronçons**. Absorbe D178 (b). Pas de DeepSeek. Jamais `test_epaisseur_500ans`.

## Décisions clés
- Atelier = construire / entretenir / réparer. **Un seul établi complet, à GAUCHE** (mur le plus visible),
  une place par objet, vide tant qu'il n'est pas possédé (pas de silhouette : on ne révèle pas le catalogue).
- Objets d'établi : pierre (kit de départ, à l'abri — se range aussi à l'atelier), **meule, étau, brosse, huile de
  lin** (petite mécanique), enclumette, lime (bulle) — commandés au catalogue du Magazine.
- Les actions reçoivent une **qualité `q ∈ [0,1]`** (défaut 1.0 = comportement d'avant) ; les mini-jeux qui la
  produisent sont le sprint suivant. Ici la vue envoie `q = 1`.

## Tronçons
| # | Kickoff | État |
|---|---|---|
| ① | `01_moteur_etabli.md` — objets d'établi, meule/étau/brosse/huile, paramètre `q`, pont | **FAIT** (2026-12-21, non commité) |
| ② | `02_cuisson_decor_atelier.md` — décor de l'atelier + établi à gauche, places | à faire |
| ③ | `03_cuisson_objets_etabli.md` — objets d'établi et outils à leur place | à faire |
| ④ | `04_vue_atelier.md` — pièce de l'atelier, menus, banc, §F5 | à faire |

## §① — fait (2026-12-21)
**Pour ④, clés de pont réelles (0.6.45)** ; toutes les commandes répondent comme `saisir_outil` (`result.applied/message/vigueur`, `snapshot`) :
- `affuter {outil, avec?: "pierre"|"meule", q?}` · `construire {recette, lot?, outil?, q?}` · `derouiller {outil, q?}` ·
  `huiler {outil, q?}`. `q` absente = 1 ; hors [0, 1] = bornée ; non numérique ou `null` = `ok: false`.
- `player.etabli` = `{objets: {id: lieu}, angles_deg: {outil: degrés}, emploi: {outil: "fin"|"gros"}}`. Ids possibles d'`objets` :
  `pierre, meule, etau, brosse, huile_lin, enclumette, lime` (seuls les possédés ; dessiner ceux dont le lieu est `atelier`).
- `player.outils` les liste AUSSI (sans geste, `pieces` {}) ; `player.outils[*].huile` = « huilé » | « l'huile s'en va » | null,
  séparé de `etat` (dont les mots n'ont pas changé).
- `player.appentis.paniers_qualite` = [« serré » | « un peu lâche » | « lâche »] (paniers tressés, dans l'ordre) ;
  `tuteurs_qualite` = « nets et bien appointés » | « à peu près droits » | « mal ébranchés » | null.

**Moteur** : `sim/etabli.py` (neuf : `derouiller`, `huiler`, `ANGLES_DEG`) ; `outils_usure.py` (`affuter(avec, q)`, `EMPLOI`, `effet_q`,
huile dans `tick_usure_outils`) ; `atelier_construire.py` (étau, `q`) ; `outils.py` (6 objets, clé neuve `rangement`) ;
`catalogue.py` (offre et livraison à l'Atelier) ; 6 fiches dans `outil_corpus`. Pont : `tools/simserver/etabli_pont.py` (neuf).
**Placeholders F5** : `effet_q` = 0,6 + 0,4 q (lame et manche) ; mauvais emploi × 0,7 ; meule = moitié de la Vigueur ; brossage = moitié du
métal perdu ; huile : pourriture − 60 %, − 0,1 de couche par semaine dehors.

**Vérifié** : golden `bce813af…` INCHANGÉ ; `tests/test_etabli.py` (neuf) 52/52 ; suites outils, atelier, catalogue, encyclopédie, quêtes
vertes ; `test_sim_server` 414/414 ; `dotnet build` vert. Adaptés : `test_atelier_batiment` (étau), `test_acquisition_outils` (`rangement`), versions.

### Décisions / écarts au kickoff
- **« q = 1 ⇒ identique à avant » ne vaut que pour le juste emploi** : hache et bêche à la pierre plafonnent à 0,7 (au-dessus du
  seuil « émoussé » 0,6), le message le dit. Monde sans abri (bancs) : inchangé.
- Serpe, coupe-branches, scie = `fin` (pierre) : fil mince, et la fiche de la pierre nommait déjà la serpe.
- **Pioche absente** des tables d'angle et d'emploi : elle n'a pas de pièce `lame` au registre, rien à affûter.
- Angle = UNE cible par outil, milieu des fourchettes de la conception (15 ; 22,5 ; 30) ; la tolérance est au sprint des mini-jeux.
- **`requiert` ne convenait pas** (sa grammaire lit des marqueurs définitifs, l'Atelier se démonte) → clé `rangement: "atelier"`, qui
  dit à la fois « offert si l'Atelier est bâti » et « livré là ». Démonté pendant le trajet → à l'abri.
- Le kickoff supposait les objets de pose livrés à l'Atelier : pots, voile et composteur vont en fait à l'**abri** (inchangé).
- **Étau exigé en monde de jeu seulement** (même porte que « à l'atelier »). Un manche refait repart sans huile.
- Huiler ne fait jamais baisser la couche (« jamais de dégât ») ; refus sans dépense : métal intact, manche cassé.
- LDC : `serialize.py` 362 (🟡, +2, pré-existant) ; tout le reste ≤ 265.

### À savoir pour ④
- Noms à ajouter à `WorldView.NomObjet` : `etau` → étau, `brosse` → brosse métallique, `huile_lin` → huile de lin. D'ici là le magazine
  affiche « etau » et « huile lin » (pas de C# touché ici).
- L'`AtelierPanel` actuel n'offre Affûter et Emmancher qu'aux outils rangés à l'abri ou à l'appentis : or le moteur n'emmanche qu'à
  l'Atelier (déjà vrai avant ce tronçon). **Emmancher depuis la vue attend donc ④.**
- Toujours non tranchés (D185) : place du broyeur ; hache rangée à l'appentis, où elle ne s'affûte pas (il faut la porter à l'abri).
- `tests/bancs/test_acces_gestes` : 64/65, échec PRÉ-EXISTANT (la pierre est offerte au catalogue dans un monde sans outils-objets).

## REPRISE
① fait. Lancer ② `02_cuisson_decor_atelier.md` (`/sprint-auto sprint_interieur_atelier`).
