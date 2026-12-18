# ③ Vue Godot — scie, coupe-branches, refus qui clignote en rouge

Conception : `docs/joueur/outils/conception_bornes_outils.md` §1-§2. C# + recettes splats.
Golden **intact** (`bce813af…`), pont = celui de ② (lire `00_etat.md` pour la forme exacte).
Filet : `dotnet build Symbiose.csproj` (0 erreur). F5 visuel = Nico. Pas de DeepSeek.

## Contexte vérifié au code (2026-12-18)
- Outils au sol : `visuals/OutilNode.cs` (tableau `Outils` + recettes `outil_<nom>`, pièces
  manche/tête cuites en splats). Recettes : `tools/splat/recettes/outil_secateur.js`,
  `outil_formes.js`, icônes `icone_secateur.js` ; cuisson `tools/splat/cuire.js`,
  `cuire_icones.js`, contrôles `controle_outils.js` / `controle_icones.js`.
- Icônes de geste/outil C# : `visuals/IconeOutil.cs`, `visuals/icones/IconesOutils.cs`.
- Lecture `gestes_outil` : `world/WorldView.Outils.cs:70` ; armer à la prise :
  `ArmerOutilPris` (même fichier) ; curseur `world/WorldView.Curseur.cs`.
- Surbrillance de branche sous la souris : `WorldView.ActionPicking.cs` (~l.126).

## À faire (intention)
1. **Splats** : recettes `outil_scie`, `outil_coupe_branches` (+ icônes) dans la DA des autres
   outils ; cuire ; ajouter à `OutilNode.Outils`. Vérifier le rendu par le banc de capture.
2. **Protocole** : adapter la lecture de `gestes_outil` (liste) ; à la prise d'une lame, armer
   `couper` ; la palette ne propose plus `tailler`.
3. **Refus de borne** : sur `refus: "borne"`, l'icône du geste (curseur/palette) ET le segment
   ciblé **clignotent UNE fois en rouge**. Aucun chiffre, aucune barre (philo #5). Message court.
4. **Catalogue** : les deux outils neufs apparaissent avec leur icône.
5. **Banc F5** : un plan (banc existant d'inventaire/gestes, ou nouveau) qui met en main sécateur,
   coupe-branches, scie devant un pommier mûr ; captures PNG lues ; §F5 dans `00_etat.md`
   (quoi regarder : refus rouge du sécateur sur une grosse branche, coupe à la scie, message
   taillé/coupé, coût ressenti).
6. **Clôture du sprint** : DETTE.md (D165 → sprint A clos côté code, sprint B prêt), BACKLOG.md,
   entrée journal, `00_etat.md` final.

## Ne PAS faire
Toucher au moteur. Gestes de main (sprint B).
