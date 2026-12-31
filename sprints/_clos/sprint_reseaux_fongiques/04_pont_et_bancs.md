# 04 — Le pont et les bancs (golden INCHANGÉ)
**But** : tout ce qu'observent EX-20, EX-23 à EX-31 et EX-45 existe dans le pont.
## À faire (pont `0.6.55` → `0.6.56`, avec sa note dans `tools/simserver/version.py`)
- `fields` : `reseau_racines`, `reseau_bois`, `reseau_humus`, `reseau_parasite` (0 à 1, par parcelle de tuile). Un fichier neuf `tools/simserver/reseaux_pont.py`, sur le modèle de `mineraux_pont.py`, branché dans `cmd_fields` (`commands.py` 481-566, comme
  `CHAMPS_MINERAUX`). `reseau_bois` est `mycelium` ; la clé `mycelium` reste, la vue la lit.
- `carpophores` : un 9ᵉ champ, la clé du réseau, dans `champignon_route.carpophores_compacts`. Les huit premiers ne bougent pas : la vue les lit par rang et accepte une liste plus longue (`CarpophoreLayer.cs` 140-142).
- Résultat de `becher` : `reseau_coupe` (0 à 1), ajouté au dict de `bilan` (`actions.py` 338) avec la part lue avant le geste (03). Sur un refus : 0.
- **`init` n'a pas d'option de variante** : quatre bancs, `moutarde_ble`, `moutarde_ble_couvert`, `souches`, `souches_arbres`. Le testeur a besoin de ces noms : les écrire dans `00_etat.md`. À inscrire dans `bancs/__init__.py` : `BANCS`,
  `BANC_POST_INIT` (pas de levées sauvages, `feral_off`), `BANC_WARMUP` à 0, `BANC_WEEK_DEPART` à 24 pour le couvert. Briques communes : `bancs/racines.py`.
- **`moutarde_ble`** : deux carrés, moutarde et blé la première année, puis plantain des deux côtés l'année suivante ; terre pauvre en phosphore, la même des deux côtés. **Aucun banc n'agit en cours de partie** : l'arrachage et le plantain se jouent
  par gestes (déraciner, planter), écrits avec leurs semaines dans l'« Usage » du banc, comme pour `arrosages` ; le banc fournit les graines de plantain. Le couvert : moutarde semée en septembre contre terre nue.
  Modèle : `epic_sous_sol/mesures/uc6_moutarde.py`.
- **`souches`** : deux souches égales (`eco.deposer_litiere(r, c, "bois", …)`, comme `sim/bois_initial.py`), l'une déjà prise par les champignons du bois, le parasite au bord des deux. **Risque pour EX-24** : `tick_mycelium` colonise seul tout bois
  mort, donc aussi la souche libre ; en 104 semaines l'écart peut s'effacer. Le mesurer tôt.
- **`souches_arbres`** : quatre pommiers du même âge, sain ou affaibli, avec ou sans parasite, trop loin pour se gêner. Affaibli = réserves × 0,1, comme `epic_sous_sol/mesures/parasite_morsure.py`.
- Au banc `deux_terres`, les trois graines donnent la même courbe d'eau : une seule mesure (tri du sprint 2). Dire ce que la graine change dans `moutarde_ble` et `souches` (EX-24, EX-28 à EX-30, EX-45) ; si c'est rien, écrire `[une seule mesure]`.
- **EX-29, le pourpre ne doit pas être partout** (tri de la nourriture, 2026-12-25). Le test compte les plantains qui PORTENT le signe, semaines 4 à 26 de l'an 2, et en veut plus après la moutarde. Or au banc `phosphore`, la terre pauvre
  (0,08 de phosphore en haut) les garde tous pourpres, 9 sur 9 en semaine 20, à 0,23 de phosphore reçu [graines 42, 7, 2026] : les deux carrés seraient à égalité. Choisir une terre où le plantain passe au-dessus de 0,6 avec le réseau et reste
  dessous sans lui, et compter à part les premières semaines, où le froid rougit les deux côtés.
- **EX-30** : `n_milieu` et `n_fond` sont déjà dans le pont (0.6.55). Poser les tuiles à mi-hauteur (`ALT_BASE`, comme `bancs/racines.py`) : un creux reçoit plus d'averse et se fait laver davantage.
- **EX-28 à EX-30, la place compte** : jouer aussi les carrés échangés. Au jardin, une seule plantation a donné la mauvaise lignée gagnante (EX-19).
- `tools/simserver/serialize.py` est à 385 lignes de code sur 400 : n'y mettre que l'appel, le reste dans un fichier à part, comme `mineraux_pont.py`.
- Le réseau ne vit que dans le haut : il avantage la lignée à racines courtes, et EX-19 a peu de marge. La rejouer dès que le banc tourne.
## Preuve
Golden inchangé, `test_sim_server` vert, un test par banc. Le pont ne change pas le jardin : mêmes snapshots qu'avant, clés neuves mises à part. Jouer les exigences du sprint par le pont, chiffres dans `00_etat.md`. Rejouer EX-5 à EX-8, EX-10, EX-19 et EX-22.

## Ajout du 2026-12-25 (relevé du 02)
- **EX-29** : terre à 0,5 de l'équilibre en phosphore. À 0,35 les deux carrés restent pourpres jusqu'au bout, à 1 aucun ne l'est [graine 42].
- **EX-23 et EX-25** (corrigé après le 03) : bêcher en mars, c'est ouvrir `full` avec `week: 1`. Par défaut le jeu ouvre semaine 10, fin mai. Bêché semaine 1, le réseau revient sur 47 essais sur 48 ; semaine 11, sur 37, et jamais sur S [40 semaines, graines 42, 7, 2026, deux moitiés par tuile].
- Lire dans `00_etat.md` « Ce que le 03 a posé » : `part_coupee` se lit AVANT `becher` ; le réseau d'un champignon est `REGISTRE_FONGIQUE[espèce].reseau`.
