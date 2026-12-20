# ① Moteur — la main qui apprend (sprint MINI-JEUX DE L'ATELIER, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, conception §5, `sprints/rendu/splatting/sprint_interieur_atelier/00_etat.md` §①
(actions et `q`). Python + pont. Golden **INCHANGÉ**.

## À faire
1. **Main par action** : état par avatar (ex. `game_state["mains"][player][action]` = nombre de gestes faits ;
   actions : affuter_pierre, affuter_meule, emmancher, derouiller, huiler, panier, tuteur). Incrémenté par chaque
   action réussie. **Tolérance** = fonction croissante bornée du compte (placeholder : 1 + 1,5 × (1 − e^(−n/8))),
   exposée au pont (valeur interne pour la vue, jamais affichée).
2. **Geste sûr** : à la maîtrise haute d'un objet de maîtrise lié à l'action, l'action accepte `sur=True` → `q = 1`
   sans mini-jeu. Vérifier au code ce qui existe (`sim/maitrise.py` : objets de maîtrise ; `vannerie` est déjà
   découvert par le panier) ; si aucun objet ne convient pour l'affûtage/l'entretien, en ouvrir un (ex. `entretien`)
   et le faire progresser par les actions — documenter le choix et le seuil (palier placeholder 3). Le geste sûr est
   aussi accordé quand la main est très exercée (placeholder n ≥ 40), si cela s'insère simplement — sinon le noter.
3. **Pont** : bloc joueur `mains` {action: {tolerance, sur_possible}} ; commandes existantes acceptent `sur?`. Bump patch.
4. **Tests** `tests/test_mains.py` (monotonie, plafond, geste sûr gaté, opt-in : clé absente = rien). Suites vertes.

## Ne PAS faire
Pas de C# (hors compilation) ; pas d'effet sur une plante.

## Vérifier
Golden `bce813af…` ; suites vertes ; build vert.
