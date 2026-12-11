# ② Vue — encart muet, lecture tirée de l'état peint (sprint ENCART MUET, D151)

À lire avant : `CLAUDE.md`, `00_etat.md` de ce dossier (① fait : `ciel.lisible` au pont 0.6.29),
`docs/joueur/interface/conception_encart_muet.md` (E1-E6). C# uniquement ; filet = `dotnet build
Symbiose.csproj` ; F5 = Nico. Pas de DeepSeek.

## Objectif
1. Sous l'encart, **aucun texte** tant que `ciel.lisible` est faux (ni lecture du fond, ni libellé du composé).
   Clé absente → faux (muet). Le liseré rouge et le plomb restent pour tous (inchangés).
2. Quand `lisible` est vrai : la ligne de lecture (fond) se déduit de **l'état que la vignette vient de
   peindre**, avec les mêmes seuils que le dessin. Le libellé du composé (médian de `signe_compose`) garde
   la priorité comme aujourd'hui. La ligne du nom (`nom_compose`) ne change pas.

## Fichiers
- `world/SkyVignette.cs` : exposer la lecture de l'état peint (ex. propriété ou méthode publique qui rend
  le nom à partir des crans de la DERNIÈRE image peinte, `_cranPeint` ; vide avant la 1ʳᵉ image). Fonction
  pure des crans (neb, conv normalisée), avec les seuils de `Peindre` :
  - charge = neb + ½·conv < `BeauTempsSeuil` → « grand ciel bleu »
  - neb < `BeauTempsSeuil` (charge ≥ seuil) → « beau, quelques nuages »
  - neb < 0,45 → « ciel voilé » ; neb < 0,72 → « ciel couvert » ; sinon « ciel bas et lourd ».
  Les bornes 0,72 (fin du halo) et 0,45 deviennent des **constantes nommées partagées** entre `Peindre` et
  la lecture (pas de nombre recopié deux fois). Comportement de `Peindre` inchangé à l'octet.
- `world/SkyPanel.cs` : lire `lisible` dans `SetSky` ; `_readLabel` vide si faux. Supprimer `SkyRead(nebul)`
  (devenu orphelin : il lisait la valeur brute). Comme la vignette peint en différé (lissage), la ligne de
  lecture doit suivre le cran PEINT : la mettre à jour quand la vignette repeint (événement/callback de
  la vignette, ou relecture au `_Process` du panneau seulement si la chaîne change — pas de recalcul inutile
  à chaque image). Repliage de la languette : comportement inchangé. Mettre à jour l'en-tête pédagogique
  (masque de maîtrise : muet < 3, lecture ≥ 3, nom ≥ 4).
- `world/WorldView.BancCiel.cs` : sous chaque vignette du banc `-Z ciel`, afficher AUSSI la lecture que la
  vignette produit (en plus du nom d'état type), pour vérifier l'alignement texte ↔ dessin. Ajouter un état
  type si besoin pour couvrir les 5 noms (« beau mais ça converge » couvre déjà « beau, quelques nuages »).
  Planche : `tools/capture_vm.sh -Z ciel` → copier sous `planche/encart_muet.png` de ce dossier, la LIRE.

## Vérifier
- Build vert. Banc : chaque vignette porte le nom qui décrit ce qu'elle montre (ciel nu = « grand ciel bleu »,
  nuages + soleil plein = « beau, quelques nuages », halo = « ciel voilé »…). Le banc force l'affichage du
  texte de lecture de la vignette (ce n'est pas le gate du jeu).
- Le golden n'est pas concerné (C# seul) ; le lancer quand même une fois : `bce813af…`.
- LDC (`tools/compte_ldc.py`) des fichiers touchés : signaler tout > 300.

## Ne PAS faire
Toucher au moteur, au pont, au liseré, au plomb, au repliage ou aux pièces splat. Ajouter du texte ailleurs.

## Clôture du sprint (ce tronçon est le dernier)
- `00_etat.md` : ligne ②, §Mesures, **§F5** (checklist : partie neuve après la lettre du ciel → aucun texte
  sous l'encart, même composé ; liseré et plomb toujours là ; **P** (debug palier 3) → la ligne de lecture
  apparaît, nommant ce que montre l'image ; passage d'un ciel à l'autre : le texte change en même temps que
  l'image, pas avant ; ciel nu ≠ ciel avec nuages ; onglet replié → texte masqué ; palier 4 → nom du composé),
  §REPRISE « sprint CLOS côté code, F5 attendu ».
- `DETTE.md` D151 → « conçu + implémenté côté code (`sprint_encart_muet`), F5 attendu » ; `BACKLOG.md`
  (chaîne de la file) ; entrée `journal/` + pointeur dans `journal.md`.
