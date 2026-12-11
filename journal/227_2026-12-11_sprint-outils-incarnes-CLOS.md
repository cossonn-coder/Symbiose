# 2026-12-11 — Sprint OUTILS INCARNÉS & USURE (D149) CLOS côté code (①→⑦)

Sprint : `sprints/joueur/outils/sprint_outils_incarnes/` · conception `docs/joueur/outils/conception_outils_incarnes.md`.
Exécuté par `/sprint-auto`. Golden **`bce813af…` intact** aux 7 tronçons (le re-figeage annoncé au ⑤ n'a pas
eu lieu : le smoke ne sème jamais le frêne). Build C# vert. Pont 0.6.29 → **0.6.33**.

## Tronçons
- ① `185e7d49` — outils = objets à lieu (jardin/atelier/main/boîte) ; arrosoir, sécateur, bêche posés au jardin
  (seed) ; saisir/reposer/ranger ; geste à outil refusé sans Vigueur hors de la main ; `GESTES_BASE` = 9 gestes à
  mains nues. Outils-objets seulement en monde full ; gate à l'entrée du pont (l'automate ramasse ses outils).
- ② `c3a90b9b` — usure par pièce (`sim/outils_usure.py`) : lame émoussée au geste, manche qui fatigue/pourrit
  dehors humide, rouille hors abri ; coût Vigueur majoré (lame/manche lourd), manche cassé = refus, arrosoir
  rouillé livre ≤ 40 % de moins ; affûter à l'Atelier. Banc : sécateur émoussé ~S14, manche de bêche dehors cassé
  ~S77 [n=1 seed].
- ③ `37d173d7` — appentis : réglage `garder_bois` → fagots tracés (espèce, diamètre, longueur, droiture, vert→sec
  8 sem), glaner = bois mêlé ; Atelier construit manche/panier/tuteurs ; lettre de vannerie de Gaston.
- ④ `30070f82` — catalogue d'objets (Vigueur), colis S+1 à la boîte aux lettres en lisière, drapeau (état « lu »
  des lettres ajouté), l'Atelier ne vend plus, rachat si métal très rouillé ; `test_acces_gestes` girouette réparé.
- ⑤ `50e65ecd` — frêne (*Fraxinus excelsior*) + 5 voix (page P51), un frêne mûr au monde full.
- ⑥ `5dd482b7` — splats cuits par pièce (9 outils, boîte, colis), icônes à variantes d'usure, frêne au rendu.
- ⑦ `4b4ef3be` — vue Godot : outils au jardin, saisie au clic, icône au curseur, palette grisée « au jardin »,
  onglets Atelier/Appentis/catalogue, boîte + chemin peint en lisière, banc `capture_vm.sh -X`.

## Décisions prises en route (à confirmer au F5)
- Broyeur compté « en main » (poussé avec soi), dessiné debout au jardin.
- Chemin peint seulement dans la lisière (pas sur une tuile simulée, pas côté rivière/falaise).
- Panier = compteur à l'appentis, pas un outil-objet ; vannerie sans geste propre (lue via la lettre).
- Manche neuf en bois moyen : +5 % de coût même neuf.

## Reliquats
- Frêne : écorce/fleurs/samares (l'atlas d'écorces se recuit en entier), feuillaison tardive/chute précoce non
  modélisées par espèce.
- Coefficients d'usure et coûts = provisoires. Préexistant : `test_peripherie` 70/71.
- Hors sprint : D152 fenêtre de plantation, D153 Atelier bâtiment, D137 fruits à l'appentis.

## F5
Checklist 15 points au §F5 de `00_etat.md`. Vigueur infinie ON à repasser OFF avant packaging.
