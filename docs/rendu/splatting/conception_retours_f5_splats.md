# Conception — Retours F5 des splats au nouveau style (D146 + D148)

> Conçue le 2026-12-09 (`/conception D146`). Suite de `conception_stylisation_pixelart.md` (D145, close au F5
> du 2026-12-09). Sprint : `sprints/rendu/splatting/sprint_retours_f5_splats/`. **Pure vue + outillage** :
> `data/code/` non touché, golden `bce813af…` intact à chaque tronçon.
>
> **Sprint CLOS côté code le 2026-12-09** (①→⑦, golden intact) — porte densité 8 OUVERTE et basculée (⑤).
> Écarts au plan et reliquats : `00_etat.md` du sprint (journal + §F5) ; dette restante D146 (r)(t)(u)(v)(w),
> D148 (déplacer un godet, « prêt » = vivant), D143 (`serrage`).

## 1. Point de départ

F5 du 2026-12-09 (PC HD 4600, pont 0.6.27) : ×8 = le plus beau palier, ×4 bien ; ×0,5 laid (agrégats), ×2
« hyper myope », ×16/×32 trop pixelisés ; image globalement peu contrastée (chaque élément se distingue mal),
ombres trop légères ; reliquats d'objets et d'interface. Liste complète : `DETTE.md` D146 (a)→(t), D148.

### Diagnostic (lu au code et aux planches, 2026-12-09)
- **Myopie de ×2** : `WorldView.Densite` (`world/WorldView.Camera.cs`) donne densité 1 à ×2 → ×2 montre la
  cuisson ×1 agrandie ×2.
- **Contraste** : le sol est le principal fautif. La terre nue est peinte avec la géométrie `terre_motteuse`
  (`visuals/TapisSol.cs`, `GeometrieSol`) — beige moyen moucheté, même valeur que les feuillages clairs ;
  c'est aussi la cause du « sol paillé partout » (D146 c). La maquette tomate a un sol brun sombre presque uni.
  Les ombres en silhouette sont à opacité 0,2 (`visuals/PlantShadow.cs`).
- **Précuisson qui monte avec le zoom (D146 t)** : ×4 62 Mo → ×16 123 Mo. La prémisse « à densité égale » est
  fausse (densité 2 → 4) mais l'anomalie tient : ×16 voit 1/16 de la surface de ×4, la précuisson devrait
  baisser. Suspects : plantes cuites entières même à demi visibles ; pages d'atlas partagées de 16 Mo non
  rendues tant que non vides + réserve de 2 pages ; planches de codes jamais évincées (`BudgetCuisson.cs`).

## 2. Décisions (Nico, 2026-12-09)

| # | Décision | Rationale |
|---|---|---|
| R1 | **Outillage d'abord** : rapport C = précuisson par famille À CHAQUE PALIER visité, « plantes » détaillé (pages partagées allouées/occupées, dédiées, réserve, planches) ; + mesure de la cuisson densité 8 sur une recette témoin = **porte de décision** de R3 | Règle « l'outillage prime » ; trancher (t) et chiffrer R3 avant d'y engager une nuit de cuisson |
| R2 | **Nouvelle table des paliers** : palier ×0,5 ×1 ×2 ×4 ×8 ×16 ×32 → densité 0,5 1 **2** 2 4 **8** **8** → pixel écran 2 2 **2** 4 4 **4** **8** | ×2 lit la planche ×2 (déjà sur disque) : fin de la myopie à coût nul ; ×16 = même grain que ×8 (le palier de référence) ; ×32 = densité 8 agrandie ×2 (densité 16 = 16× la mémoire de la densité 4 : écartée). Maquettes `paliers_x2|x16|x32.png` |
| R3 | **Densité 8 cuite** pour toutes les familles splats lues à ×16/×32 — **sous réserve de la porte R1**. Repli si la porte échoue : ×16/×32 restent agrandis de la densité 4, seul ×2 change | Nico : ×16/×32 « trop pixelisés » contredit l'agrandissement pur choisi sur maquette (S5 de la stylisation) |
| R4 | **×0,5 en aplats** : pièces ×0,5 recuites SANS tramage (ton par élément) | « Trop d'agrégats de pixels » : à 2 px écran le tramage devient du bruit |
| R5 | **Sol nu brun sombre et calme** : terre nue = `terre_fine` assombrie, grain discret ; matière fibreuse SEULEMENT où le moteur dit paillis/litière (philo #5) ; **allées en gravier/dalles** à la place du vert uni (D146 c, d) | Levier n° 1 du contraste (maquettes `contraste_x2|x4|x8.png`) ; le stash « pixelart④ partiel » en contient une première version |
| R6 | **Ombres en silhouette nettement plus visibles** : opacité 0,2 → ~0,45, valeur calée sur planche | D146 (o) |
| R7 | **Liseré sur le vivant** (plantes, faune, champignons) : 1 pixel de dessin, sur la SILHOUETTE assemblée, teinte = ton le plus sombre de sa propre palette (pas du noir) ; réglable par palier, jugé sur planche | Nico « j'aime bien le liseré ». Leçon de la passe pixel-art ③ : un contour cuit PAR PIÈCE était presque invisible à ×8 — le liseré se pose sur l'image entière de la plante, donc à l'affichage (shader), sans recuisson |
| R8 | **D148 dans ce sprint** : godets d'intérieur retirés de la façade, onglet « Semis intérieur » du `ConsultationPanel`, `repiquer` part de l'onglet ; **pas d'indice sur la maison en v1** (défaut agent, annoncé) | Règle aussi le pommier vu derrière la fenêtre (D146 b) ; un indice lumineux sera rouvert si le F5 montre qu'on oublie les semis |
| R9 | Butineurs : taille gardée ((h) fermé) ; arêtes de la maison au pixel interne : acceptées ((g) fermé) | F5 Nico |

## 3. Reliquats traités (D146)
- (a) porte de la maison : vérifier qu'elle existe au nouveau style (pièce `maison_porte` recuite au ④ de la
  stylisation) — fermer si oui.
- (e) pollen en attente dans les fleurs = losange → même traitement que le pollen porté par les butineurs.
- (l) toit qui dépasse sur la cheminée ; (p) fruits trop gros et trop pixelisés (taille nature, détail lisible).
- (q) vignette météo (`world/SkyPanel.cs`, `SkyVignette._Draw` vectoriel) au style pixel-art.
- (r)+(i) portraits : navigation flèches/molette entre fiches ; portraits recuits au soleil sud ; portraits
  d'arbres revus.
- (s) latence au passage à ×1 : mesurée au rapport ①, corrigée au ②.

Hors sprint (restent en dette) : soleil et ombres mobiles (nouveau PC), D128 houppiers, D119.

## 4. Tronçons (7, golden intact partout)
① outillage + porte · ② paliers côté vue (×2, latence ×1, table prête pour la densité 8) · ③ contraste et
netteté (sol, allées, ombres, liseré) · ④ objets (fruits, pollen, cheminée, porte) · ⑤ recuisson densité 8 +
×0,5 sans tramage, bascule ×16/×32 (ou repli si porte fermée) · ⑥ interface (D148, météo, portraits) ·
⑦ vue / clôture (planche jeu ↔ maquette, checklist F5).

Ordre : tout ce qui change une recette (sol ③, cheminée ④) passe AVANT la recuisson ⑤, pour ne cuire la
densité 8 qu'une fois.

## 5. Coût
- Disque : densité 8 ≈ +26 Mo de PNG [extrapolé à partir de la surface ×4, manifestes non comptés].
- Mémoire vidéo : ~4× par plante cadrée à ×16 [extrapolé] → à confronter au budget de 1 Go après ①.
- Cuisson densité 8 : **non mesurée** au nouveau style → ①.
- Liseré (shader, 4 lectures de voisin par pixel) et ombres : négligeables sur GPU ; à mesurer au banc VM.
