# ② Vue Godot — l'abri au jardin (sprint ABRI DE JARDIN, D185)

Lire d'abord : `CLAUDE.md`, `00_etat.md` (§① : clés de pont réelles), `docs/joueur/outils/conception_abri_etabli.md` §1.
Vue C# + cuisson splats. Golden **INCHANGÉ**. Filet `dotnet build Symbiose.csproj`.

## Objectif
Voir l'abri au jardin, adossé au pignon opposé à l'appentis, et y entrer.

## À faire
1. **Cuisson** : l'abri en splats sur le patron de l'appentis (`tools/splat/recettes/appentis.js`, nœud
   `visuals/AppentisNode.cs`, `world/WorldView.Appentis.cs`) : abri bas en planches, porte (fermée), toit à un pan ;
   il doit se distinguer de l'appentis ouvert au premier regard. Pas de tas de bois. Porte de cuisson 30 min CPU [VM].
2. **Vue** : nœud de l'abri posé depuis `world.abri` ; le corps de la maison se raccourcit côté abri comme il l'a fait
   côté appentis (relire comment `sprint_appentis_visible` l'a fait — `journal/` + `WorldView.Appentis.cs`) ; ombres
   des plantes sur l'abri si le mécanisme des murs (`sprint_ombres_murs`) s'applique sans coût — sinon le noter.
3. **Accès** : clic sur l'abri → les outils rangés à l'abri. La pièce en perspective n'arrive qu'au sprint suivant :
   d'ici là, réutiliser l'onglet texte existant (`world/AppentisPanel.cs`, gardé) en lui faisant lister les outils
   `lieu == "abri"` sous le titre « Abri ». La pièce D166 de l'appentis continue d'afficher le stock. Noter le chemin
   retenu au §②.
4. Outils couchés sous l'appentis (`sprint_finitions_inventaire`) : ils suivent le lieu → sous l'abri.
5. **Banc** : `tools/capture_vm.sh -b full -X` (ou option dédiée) → `planche/abri_*.png` (maison des deux côtés,
   appentis + abri). LIRE les images.
6. **Clôture** : `00_etat.md` §② + **§F5** (abri visible côté opposé, clic, rangement), LDC (`tools/compte_ldc.py`),
   `DETTE.md` (D185 : sprint 1/4 clos côté code), `BACKLOG.md`, journal (nouvelle entrée `journal/` + ligne `journal.md`).

## Ne PAS faire
Pas de moteur ; pas de pièce en perspective (sprint suivant) ; ne pas supprimer `AppentisPanel`.

## Vérifier
Golden `bce813af…` ; build vert ; images lues.
