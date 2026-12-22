# ① Réserve du sol, drainage gravitaire, nappe et rivière (moteur)

**Lire** : `CLAUDE.md`, `00_etat.md`, `docs/champs/eau/conception_eau_du_sol.md` §3.

**Objectif** : un sol garde l'eau jusqu'à sa capacité au champ et évacue vite l'excès, sauf sous une
nappe ; une rivière en creux ne prend que l'excès.

**Fichiers** (chemins vérifiés le 2026-12-23) :
- `data/code/fields/ecofields/constants.py` : `CAPACITE_CHAMP`, `CAPACITE_HUMUS`, `CAPACITE_EPAISSEUR`,
  `DRAINAGE_GRAVITAIRE` (valeurs §3), commentées.
- `fields/ecofields/hydrologie.py` (`HydrologieMixin`) : `capacite_champ(r, c)`, test « sous nappe »,
  drainage de l'excès. Si le fichier dépasse la bande de taille, créer un mixin `reserve_sol.py`.
- `fields/ecofields/bordure.py` (`tick_berge`) : `ligne_eau < 0` → prélèvement borné à `h − cap` ;
  `ligne_eau > 0` → retenir les plots poussés cette semaine.
- `fields/ecofields/container.py` : champ d'état pour ces plots de nappe (défaut vide).

**Points vérifiés au code** :
- Ordre du tick (`sim/engine/boucle.py`) : `tick_berge` → `tick_source` → `tick_erosion` → `tick_hydrology`
  → `tick_ruissellement` → `tick_marais`. L'hydrologie lit donc la nappe du tick ; `tick_berge` la vide
  en tête, à chaque appel (même sans ceinture).
- `eco.soil_type` est posé par `init_eco` ; `tick_hydrology` reçoit aussi `soil_type` : utiliser
  l'argument dans l'hydrologie, `self.soil_type` dans la berge. Type inconnu → terre.
- Les pots appellent `tick_hydrology(drainage_override=…)` (`world/container.py`) : dans ce cas garder
  EXACTEMENT l'ancien calcul, rétentions comprises.
- `perte` (lente + gravitaire) va dans `pertes` ET `drainage_last` (lu par `tick_decomposition`).
- Lire `om_stable` et `epaisseur_sol` du tick précédent (même décalage que l'existant).

**Référence** : `mesures/prototype.diff`, version qui a produit la validation (brouillon sans commentaires :
à réécrire proprement, pas à coller). Il couvre ①, ② et ③ : ne prendre que ce qui concerne ①.

**Golden : RE-FIGÉ, ANNONCÉ.** Raison : l'humidité de toutes les tuiles change (rétentions retirées, excès
drainé). Vérifier que la dérive part de l'humidité, consigner l'ancien et le nouveau hash.

**Tests** : nouveau `tests/test_reserve_sol.py` : excès évacué par texture (sable > terre > argile) ; sous la
capacité, seul le suintement lent agit ; l'humus agrandit la réserve sans créer d'eau (bilan : sans pluie,
l'humidité ne monte jamais) ; pas de drainage sur source, marais, flaque, berge haute ; berge basse qui
s'arrête à la capacité ; pot bit-identique à avant.
Tests existants dont l'attendu change légitimement, à réécrire (pas à supprimer) :
- `test_substrat` « override=DRAINAGE ≡ défaut » : pot et tuile n'ont plus le même calcul ;
- `test_peripherie` (`tests/peripherie/flux.py`, berge) « ligne d'eau BASSE ⇒ le bord s'assèche » et
  `test_peripherie_eau_roche` « dériver ⇒ le bord s'assèche » : partir d'un sol au-dessus de la
  capacité, attendre un retour à la capacité ;
- `test_eau` [5] (asphyxie soutenue) et `test_banc_stress_au_bilan` (pommier de la tuile RACINES) :
  leur sol ne reste plus gorgé tout seul → entretenir l'engorgement par une nappe (`eco.sources`).
`test_peripherie` avait DÉJÀ un échec avant ce sprint (« toutes les autres guildes restent à 0.0 ») :
ne pas le traiter ici, le signaler. Les marécages émergents (`test_marais`, `test_mare_vivante`,
`test_ruissellement`, berge haute) doivent rester VERTS.

**À ne pas faire** : toucher à l'absorption (②), aux espèces (③), au pont (④).
**Perf** : ≤ +10 % sur `tick_hydrology` + `tick_berge` rapporté au tick entier ; mesurer machine au calme.
