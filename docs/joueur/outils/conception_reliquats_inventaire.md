# Conception — Reliquats de l'inventaire (D172)

Figée le 2026-12-18 (Nico). Source : F5 partiel du 2026-12-17 de `sprint_finitions_inventaire`
(`sprints/_clos/sprint_finitions_inventaire/00_etat.md` §Verdict F5). Sprint :
`sprints/joueur/outils/sprint_reliquats_inventaire/`. **Pure vue C#**, golden `bce813af…` intact.

## Les quatre reliquats et leur sort

| Reliquat F5 | Diagnostic au code | Décision |
|---|---|---|
| (a) tenir le sécateur ne montre pas le sécateur au curseur | le curseur-outil n'apparaît que si un geste est ARMÉ ; ramasser un outil au jardin ou cliquer sa case ne l'arme pas | **R1** : ramasser = armer |
| (b) un outil posé près d'une plante est ramassé en taillant | `ClicSurOutil` ne cède au geste que si le clic touche le corps STRICT de la plante ; le geste, lui, vise large → un clic « près » de la plante ramasse l'outil (rayon 15 cm) | **R2** : outil en main = jamais de ramassage |
| (c) la hache abat toute la forêt | pas un bug : `abattre` est un geste de paysage au SECTEUR (D-1 du sprint PÉRIPHÉRIE) ; les arbres de lisière sont de la vue pure | **laissé tel quel** ; lisière en individus → dette **D173** |
| (d) le broyeur tombe dans le panier | la capacité ne compte que des cases | **attendre D164** (contenants ↔ contenus) |

## Règles d'interaction arrêtées

**R1 — Ramasser, c'est prendre en main.** Ramasser un outil au jardin, ou cliquer (clic gauche)
sa case d'inventaire, **arme son geste principal** (même règle que « Prendre » à l'onglet Atelier :
premier geste de l'outil ouvert). Le curseur devient l'outil, dans son état d'usure.

**R2 — Outil en main : le clic est un coup d'outil.** Quand un geste est armé, le clic gauche
applique **toujours** le geste là où l'on clique — même sur un outil posé au sol. Un coup de sécateur
dans un râteau n'a aucun sens en jardinage, mais rien de cosmique ne l'interdit : le geste part, il
n'a simplement aucune cible jardin, et **l'outil au sol n'est pas ramassé**. Pour ramasser :
**clic droit** (déséquiper, retour à la main gantée) **puis clic gauche** sur l'objet.

**R3 — Ce qui est cliquable s'allume.** Mains libres (aucun geste armé), tout objet cliquable du
jardin sous la souris est **surligné**, dans le même langage que la surbrillance d'un plot ou d'une
branche : le joueur voit que l'action est possible avant de cliquer. Un seul objet surligné à la
fois ; c'est lui que le clic touchera. La zone de prise d'un outil est **son dessin** (sa silhouette
au palier courant), plus un rayon autour.

**R4 — Pas de place : l'objet retombe.** Cliquer un objet ramassable alors que l'inventaire est plein
joue une courte **animation** : l'objet se soulève et **retombe à sa place**. Le moteur reste juge
(refus « les mains pleines », `sim/outils_objets.py`) ; la vue traduit le refus en geste visible au
lieu d'un message seul. Pas de chiffre (philo #5).

## Ce qui part ailleurs

- **D164** (encombrement) s'élargit : logique **contenants ↔ contenus**. Le panier est un contenant
  parmi d'autres ; l'**arrosoir** est un contenant de liquide au choix (eau, eau savonnée,
  vinaigre…) déversé là où l'on clique. Garde-fou philo #2 : le liquide agit sur le **milieu**
  (population de pucerons, pH du plot), jamais en bonus direct sur la plante.
- **D173** (neuve) : **la lisière en individus** — la hache abat UN arbre ; les arbres et plantes de
  la lisière deviennent des individus distinguables dans la vérité Python (modèle léger : espèce,
  position, taille, vivant/mort), la densité du secteur devenant leur agrégat (ombre, abri,
  repousse). Golden re-figé attendu, perf à chiffrer. Liens D161 (la bêche gagne la lisière), D166.

## Découpage

1. ① **Interaction** (vue C#) : R1 + R2 + R3 + R4.
2. ② **Banc + §F5** : banc d'inventaire étendu, PNG lus, checklist F5.
