# ① Moteur — les objets d'établi et la qualité du geste (sprint INTÉRIEUR ATELIER, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/outils/conception_abri_etabli.md` §4-§5,
`sprints/joueur/outils/sprint_abri_jardin/00_etat.md` §① (lieu abri, pierre). Python + pont. Golden **INCHANGÉ**.

## À faire
1. **Registre** (`sim/outils.py`) : `meule`, `etau`, `brosse`, `huile_lin`, `enclumette`, `lime` — objets de POSE
   (comme pots/composteur : relire le drapeau `en_main` et la ligne ~216), provenance `catalogue`, coût Vigueur
   placeholder ; livrés à l'**atelier** à la prise du colis (`sim/catalogue.prendre_colis` : « les objets de pose vont
   à l'Atelier » — vérifier). Offerts seulement si l'Atelier est bâti (condition existante `requiert` si elle convient).
   Voix : `outil_corpus` pour chacun (mots seulement).
2. **Qualité `q`** (paramètre optionnel, défaut 1.0 ⇒ résultats identiques à aujourd'hui) :
   - `affuter(game_state, player, outil, avec="pierre", q=1.0)` : `avec` ∈ {pierre, meule}, l'objet doit être au même
     lieu que l'outil (meule : atelier seulement) ; **juste emploi** : table par outil `fin`/`gros` (greffoir,
     sécateur = fin ; hache, bêche, pioche = gros ; serpe, coupe-branches, scie : trancher, le noter) ; lame → 
     `min(1, f(q) × g(juste emploi))` (placeholders : bon emploi g = 1, mauvais g ≈ 0,7) ; meule = coût Vigueur réduit
     (placeholder ×0,5). Jamais de baisse de la lame (pas de dégât).
   - **Angle cible par outil** (table de données, en degrés, conception §5) exposée au pont pour la vue ; le moteur ne
     l'utilise pas (c'est la vue qui mesure l'angle et en déduit `q`).
   - Emmancher (`sim/atelier_construire._manche`) : **étau requis** à l'atelier (refus en mots sinon) ; manche neuf →
     `f(q)` (placeholder 0,6 + 0,4 q).
   - Panier / tuteurs : `q` acceptée et **stockée** (qualité dite par le pont en mots : « serré », « lâche »…), aucun
     effet mécanique (→ ouvrir une dette « effet de la qualité du panier / des tuteurs »).
3. **Dérouiller** (nouvelle action, `sim/outils_usure.py` ou voisin si > 300 LDC) : outil rangé à l'atelier + brosse
   présente ; `metal += q × part × (1 − metal)` (part placeholder 0,5) ; refus si `metal < catalogue.SEUIL_RACHAT`
   (« trop rongé, il faudrait le racheter ») ; coût Vigueur faible.
4. **Huiler** : outil à manche rangé à l'atelier + huile présente → `obj["huile"] = q` ; la pourriture hebdo dehors
   (`P_POURRI`) est multipliée par `(1 − k × huile)` (k placeholder 0,6) ; `huile` décroît chaque semaine passée
   dehors (placeholder −0,1/sem). Opt-in : clé absente = comportement d'avant.
5. **Pont** : commandes `affuter {outil, avec?, q?}`, `construire {…, q?}`, `derouiller {outil, q?}`,
   `huiler {outil, q?}` ; bloc joueur : objets d'établi possédés + lieu ; table des angles cibles ; état « huilé »
   en mots. Bump patch.
6. **Tests** : `tests/test_etabli.py` (q=1 ⇒ identique à avant ; juste emploi ; étau requis ; brosse plafonnée ;
   huile qui ralentit puis s'use ; refus avant dépense) ; suites outils + atelier vertes.
7. `00_etat.md` §① ; ouvrir la dette « qualité panier/tuteurs » et la dette « faux + battage à l'enclumette » dans
   `DETTE.md` (numéros suivants libres).

## Ne PAS faire
Pas de mini-jeu (sprint suivant) ; pas de C# hors adaptation qui casserait la compilation ; aucun effet sur une plante.

## Vérifier
Golden `bce813af…` ; suites vertes ; `dotnet build` vert.
