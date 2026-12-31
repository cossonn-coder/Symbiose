# 02 — L'encyclopédie raconte la terre (golden INCHANGÉ)
**But** : EX-42. Conception, points 2 et 3.
## À faire
1. Quatre fiches de réseau en trois niveaux. Elles rejoignent un des sept onglets : « champignon » ; pas de huitième onglet. Leurs clés viennent du registre des réseaux (`fields/sous_sol/fiches_reseaux.py`), pas d'une liste recopiée.
   Se découvrent avec le premier champignon visible du réseau ; celui des racines, au premier réseau cassé ou au premier cèpe.
2. Une fiche de concept « les profondeurs de la terre ».
3. Une phrase « racines » par espèce, dans la fiche de chaque plante, au niveau 2. Fabriquée depuis les trois parts, le trait des touffes qui courent et la famille : quelques tournures, pas une par espèce ; une espèce remarquable peut avoir la
   sienne. Une phrase que le calcul contredit doit faire échouer un test.
   Lire les parts de l'ESPÈCE (`racines_possibles`, `fields/sous_sol/racines_vivantes.py`), pas celles d'une plante (`etages_de`) : depuis le sprint de la nourriture, celles-ci bougent chaque semaine et selon la lignée.
4. Sources : celles des dossiers 04 et 05 de l'epic ; ne rien affirmer de plus.
5. EX-42 se lit dès l'ouverture : vérifier par quelle commande du pont le testeur voit toutes les fiches sans jouer (raccourci de débogage ou réglage « encyclopédie fournie ») et l'écrire dans `00_etat.md`.
   Relu le 2026-12-31 : « fournie » n'ouvre que les plantes, au niveau 1 ; `debug palier3` ouvre en plus la faune, les champignons du registre et les concepts de `_CONCEPTS` (`tools/simserver/debug_pont.py`), pas les fiches de réseau ni un concept neuf rangé seulement dans `CONCEPTS`. Les y ajouter.
   L'onglet « champignon » est l'ensemble `CHAMPIGNONS` (`sim/encyclopedie_types.py`), tiré des treize espèces de `REGISTRE_FONGIQUE` : y joindre les réseaux sans les mettre dans ce registre, que le moteur lit. Clés `reseau_<nom>`.
## Preuve
Golden inchangé. Toutes les espèces du catalogue ont leur phrase ; quatre fiches de réseau. `test_encyclopedie`, `test_champignon_voix`, `test_catalogue_objets` verts. Relire à voix haute dix phrases prises au hasard.

## Ajout du 2026-12-25 : arroser selon sa terre (DEC-47)
Une des fiches de la terre le dit : un gros arrosage rare fait descendre les racines, sauf sur un fond d'argile. L'eau n'y passe pas, elle prend la place de l'air, et les racines remontent. Sur l'argile, moins d'eau à la fois.

## Ajout du 2026-12-25 (relevé des réseaux 04, DEC-50)
- **La moutarde laisse deux traces, à ne pas confondre** (corrigé le même jour, correction 1). Elle laisse peu de paille : le blé en laisse trois à quatre fois plus, qui rend son azote tout l'automne, et la culture d'après y pousse mieux. Et elle laisse une terre sans champignons des racines, ce qui fait rougir la culture d'après faute de phosphore [banc, graines 42, 7, 2026, une partie chacune].
  Pas de troisième : les chenilles que la moutarde attirait ne pèsent plus sur la culture d'après, sans elles l'écart est le même [8 graines, une partie chacune, 2026-12-31]. Ne pas en parler.
  Ne pas écrire que l'absence de champignons lui fait perdre des sucres, ni que la moutarde a pris tout l'azote.
- **La même moutarde semée en septembre garde l'azote** que l'hiver laverait : 47 à 48 % de moins descendu au milieu [mêmes graines].
- **Cela vaut pour une moutarde semée en plein.** À neuf pieds par carré au lieu de quarante-neuf, l'écart de sucres tombait à 4, 15 et 8 % [mêmes graines, avant DEC-53].

## Ajout du 2026-12-25 (tri des champignons, EX-42)
- **Le réseau des racines ne donne que le phosphore qui manque** (DEC-53). En terre riche, la plante paie peu et ne reçoit rien ; affamée, elle reçoit beaucoup.
- **Après la bêche** (DEC-52) : le réseau revient en quelques mois depuis le bord intact, mais la parcelle ne montre plus de champignons pendant près de deux ans.
- **Une souche à moitié prise par les champignons du bois n'est qu'à moitié défendue** du parasite (DEC-51).
- **La fiche du parasite peut ne jamais s'ouvrir** : dans un jardin sans forêt, aucun armillaire en deux ans [graine 42, une partie]. Lui prévoir une seconde porte, par exemple le premier arbre attaqué, et dire laquelle dans `00_etat.md`.
- **Trois textes ne connaissent qu'un seul réseau**, qui lie la terre et relie les racines à la fois : `becher` (`sim/geste_corpus.py`), la bêche (`sim/outil_corpus.py`), le bêchage (`sim/technique_corpus.py`). Ils sont quatre maintenant : le phosphore vient de celui des racines, la terre se lie par celui du bois (`fields/ecofields/mycelium.py`). Les accorder aux fiches neuves.

## Ajout du 2026-12-31 (tri de la relève, EX-42)
- **« Racines courtes » ne veut pas dire « première à avoir soif »** (DEC-58) : au sec, achillée, fraisier et pissenlit flétrissent avant les arbres ; le thym presque jamais, la menthe et la violette à l'ombre tard ou jamais. La phrase dit où vont les racines, pas quand la plante a soif.
- **Les touffes qui courent** se lisent sur `vitesse_touffe_cm` (plus de 0), pas sur `clonal_mode` : achillée, ortie, thym, armoise, lierre, myrtille, sphaigne et rossolis courent avec un `clonal_mode` à « none ».
- **`racines_possibles(espece.racines_etages)`** rend un tuple rangé par nombre d'étages : lire l'indice 3, terre profonde ; l'indice 0 vaut `None`.
- **Le plantain d'après la moutarde** ne démarre pas moins bien : il prend du retard à partir de la dixième semaine. L'écrire ainsi.
