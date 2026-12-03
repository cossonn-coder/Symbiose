# 2026-12-03 — Sprint icônes en splats (famille (f)) : essai NON RETENU, retour aux grilles faites main

`/sprint-auto sprint_icones_splats`. ① atelier de cuisson + chargeur C# + 4 témoins
(`d38a4d99`) ; ② outils, main gantée, botte — 26 verbes (`00a69fc3`) ; ③ objets et
pastilles **arrêté en cours** à la demande implicite du retour de Nico, travail
partiel conservé sur la branche `essai/icones-splats-troncon3` (non compilé, non vérifié).
④ animations et ⑤ clôture **non lancés**.

## Verdict de Nico (à la lecture des icônes cuites)
« La nouvelle main n'est pas belle, il faudra remettre l'ancienne qui était très bien.
De manière générale les nouvelles icônes essaient trop d'en faire et l'ancien style était
plus sympa. » Semelle de la botte trop ronde ; toutes les icônes avec une main sont peu
claires ; panier, pot et pomme étaient mieux avant. « En voulant faire des icônes plus
réalistes elles ont été faites moins belles qu'avant. Je soupçonne que la plupart des
graphismes splats sont de cet ordre mais là ça se voit beaucoup plus. »

## Décisions
- **Retour aux grilles C# faites main** : `IconesSplats.Retenu = false` débranche les
  icônes cuites ; rien n'est supprimé (cuisson, recettes, chargeur, manifeste en place).
  Build vert, golden `bce813af…` jamais touché.
- **Leçon → D145** : à 16 px, une icône dessinée (aplats, peu de lettres, forme lisible)
  bat une réduction d'objet 3D ; le « réalisme » coûte la lisibilité. Hypothèse de Nico à
  vérifier : même travers, moins visible, sur les autres familles splats.
- **Vérification outillée → D147** : planche de comparaison ancien ↔ splats, famille par
  famille, aux mêmes zooms, avant la `/conception` de D145.

## Leçon de méthode
La conception (I1) avait renoncé à une porte de lisibilité ; un seul regard de Nico sur
les planches a suffi à invalider la direction après 2 tronçons. Une porte « avant/après
côte à côte, jugée par Nico » après le tronçon témoin (①) aurait coûté ② en moins.
