# 03 — Commander un jeune arbre (golden INCHANGÉ)
**But** : « commander un jeune arbre au magazine et le planter dans le jardin quand on le reçoit » (Nico). Les 13 arbres de `PERENNIAL_CATALOGUE`, dès le départ, 40 Vigueur, 2 ans, en pot, livrés la semaine suivante. Moteur et pont.
## À faire (`data/code/`)
1. **Module neuf** `sim/jeune_arbre.py`, patron `sim/tonne.py` : offre (mondes de jeu seulement, comme `tonne.offerte`), prix, réception. Article `{"objet": <clé d'espèce>, "type": "jeune_arbre"}`. On peut en commander plusieurs, de la même espèce aussi.
2. **`sim/catalogue.py`** : `offre_objets` ajoute les 13, `prendre_colis` reçoit. Vérifier qu'aucune clé d'arbre ne porte déjà le nom d'un outil.
3. **Réception** : un pot de terreau posé près de la boîte aux lettres (`boite_aux_lettres.geometrie`), à un endroit libre ; plusieurs arbres ne se superposent pas. Arbre construit par `make_container` + `planter_dans` + `pre_croitre(…, 2.0)`, `age_years = 2`, `origine = "magasin"`. Vérifier que `Container.tick` donne bien pluie et lumière hors d'une tuile ; sinon choisir une place dans une tuile.
4. **Mise en terre** : `repiquer`, déjà écrit, marche sur un arbre. Sa porte (`deblocage.py`) doit être ouverte dès la réception (patron `marquer_action` des godets).
5. **Pont** : `player.boite`, snapshot des conteneurs, magazine (`voix.py`, clé `objets`) ; monter `version.py`.
6. **Calibrer le pot et le repiquage.** Essai `mesures/jeune.py`, pot de 20 L, sans soin, plantés serrés surtout au nord : tous « chignon », 6 et 7 vivants sur 13 après un an [graines 7 et 42, une partie chacune]. Chercher de quoi ils meurent AVANT de régler. Critère : plantés espacés, à la lumière, arrosés l'été, au moins 11 sur 13 vivent un an sur chacune des graines 42, 7, 2026. Un arbre d'eau (aulne, saule) sur sable a le droit de mourir. Régler le volume du pot ou la saison conseillée, pas la biologie des espèces.
## Preuve
Test : commander → colis S+1 → prendre → pot avec un arbre vivant de 2 ans → repiquer → en pleine terre, `origine == "magasin"`. Vigueur insuffisante : rien ne part.
## Ne pas faire
Vendre ou récolter des graines d'arbres : epic Arbres.
