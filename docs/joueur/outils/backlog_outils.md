# Backlog — outils & conteneurs

> Fragment de [`BACKLOG.md`](../../../BACKLOG.md) — les entrées de sprint qui
> concernent ce thème, reprises **verbatim**. L'index global des thèmes et
> les kickoffs de dette dormante restent à la racine.

| Sprint | Fichier kickoff |
|---|---|
| **Sprint ACQUISITION DES MOYENS D'AGIR (sécateur + mulch) — ✅ TERMINÉ 2026-07-19** (`/sprint-auto`, ①→④ + refactor, golden `57c166d8…` INTACT, pont 0.5.34, journal 126 ; reste F5 Nico + calibrage `cout_vigueur=40.0`). Conçu & figé le même jour (`/conception`, spec `docs/joueur/outils/conception_acquisition_outils.md`). Lève **D82** (chaîne taille morte : `couper` gated sur `posseder_secateur` que rien ne pose) + l'impasse **`RAVITAILLEMENT_MANQUANT`** de `jardinier_auto` — même classe de bug (geste bloqué faute d'un moyen non provisionné). Gradient `pincer` (DOUX, main, BASE) < `arracher` (NET déchiré, `erode()`, BASE) < `couper`/`tailler` (NET propre, sécateur) : l'outil débloque la coupe SANS blessure (philo #1/#6). Sécateur acquis à l'**Atelier** (Vigueur seule tôt, miroir `acheter_au_magazine`, registre `OUTILS` data-driven). Mulch ravitaillé par 3 canaux (`glaner` litière→stock / graine paille au départ / import Atelier). **4 tronçons prêts `/sprint-auto`**, golden INTACT partout (opt-in hors tick). | `sprints/joueur/outils/sprint_acquisition_outils/00_etat.md` |
| **Série ATELIER & EAU (D153) — 🧭 CONÇUE le 2026-12-16** (`docs/joueur/outils/conception_atelier_eau.md`) : 9 petits sprints en séquence (inventaire, appentis visible, Atelier bâti, brouette, eau de l'arrosoir, tonne, pergola construite, vannerie, reliquats du frêne), golden intact partout. **① inventaire CLOS côté code 2026-12-16 ; ② appentis visible CLOS côté code 2026-12-17 ; ③ Atelier bâti CLOS côté code 2026-12-18 (pont 0.6.42, F5 attendu) ; ④ brouette CLOS côté code 2026-12-22 (pont 0.6.47, F5 attendu, reliquats D191).** | `sprints/joueur/outils/sprint_eau_arrosoir/` (prochain ; ordre au §9 de la conception) |
