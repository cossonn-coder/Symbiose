> ⛔ **SUPPLANTÉ — NE PAS EXÉCUTER.** Ancien kickoff D166 (vue de face), remplacé par `01_moteur_etabli.md` et
> `02_cuisson_decor_atelier.md` (D185). Gardé pour mémoire ; `/sprint-auto` doit l'ignorer.

# ① Cuisson — décor de l'atelier (sprint INTÉRIEUR ATELIER, D166)

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/rendu/splatting/conception_interieurs_splats.md` §5-§6, et
`sprints/rendu/splatting/sprint_interieur_appentis/00_etat.md` §②③ (échelle retenue, famille de rangement, recettes de
face, temps de cuisson). Pure cuisson. Golden **INCHANGÉ**.

## À faire
1. Décor en PANNEAUX, même échelle et même famille que l'appentis, soleil fixe venu d'une **fenêtre** (côté gauche) :
   murs (dimensions = celles du bâtiment, lire `visuals/AtelierNode.cs` / `tools/splat/recettes/atelier.js` /
   `sim/atelier_batiment.py` — ce qui fait foi), sol de planches ou terre battue, fenêtre, **établi** + **étau**, planche à
   outils (réutiliser celle de l'appentis si elle convient), râtelier.
2. **Outils d'atelier en décor** : marteau, rabot, vilebrequin, maillet, équerre (une pièce chacun, de face).
3. Les outils de jardin vus de face existent déjà (appentis ②) : ne pas les recuire.
4. Porte ≤ 30 min CPU [VM] par pièce, sinon scinder (D178 (f)). Planche `planche/decor_atelier.png` (scène composée avec
   quelques outils de jardin à leur place) ; la LIRE. Poids `du -b`.

## Ne PAS faire
Pas de C#, pas de recette existante modifiée, pas de mécanique pour les outils d'atelier.

## Vérifier
Golden intact. `00_etat.md` §① : pièces, temps [VM, n=1], poids, écarts.
