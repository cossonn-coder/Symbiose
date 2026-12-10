# ③ Moteur + pont : palier 1 météo, lettres de Gaston, girouette, banc de la chaîne — kickoff

Lire d'abord : `CLAUDE.md`, `00_etat.md`, `docs/joueur/interface/conception_fenetre_meteo_rose.md` (§1, §3.1-§3.4).
Code (lecture avant d'écrire) : `data/code/sim/quetes.py` (Quete, `evaluer_declencheurs`, `_enseigner`,
`remettre_recompenses`, `etat_courrier`), `sim/quetes_corpus.py` (lettres de « Le vieux Gaston »),
`sim/maitrise.py` (`decouvrir`, `enregistrer_preuve`, `palier`), `sim/maitrise_detection.py`
(`CONCEPT_PAR_STAGNATION`), `sim/weather.py` (pluie ordinaire D111 + aléas), `sim/outils.py` (`OUTILS`,
`offre_outils`, `acquerir_outil`, `_possede`), `sim/outil_corpus.py`, `sim/actions/deblocage.py`
(`marquer_evenement`), `tools/simserver/maitrise_cmds.py` (`cmd_observer`), `tools/simserver/courrier.py`,
`tools/simserver/voix.py` (`cmd_atelier`), `tools/simserver/serialize.py` (bloc joueur), `tools/simserver/debug_pont.py`,
`tools/simserver/version.py`, `bancs/courrier.py` (modèle de banc), `tests/test_courrier_enseigne.py`,
`tests/test_acquisition_outils.py`.
Golden attendu : **`bce813af…` INTACT** — tout est opt-in joueur / hors tick (le golden tourne sans joueur,
sans serveur, sans quête). Le vérifier : `python3 -m tests.test_golden` depuis `data/code/`.

## A. Détection du palier 1 `météo` (conception §3.1)
Module neuf côté `sim` (ex. `sim/observation_pluie.py`, nom libre) appelé depuis `cmd_observer` (hors tick).
- « Semaine pluvieuse » : trouver au code la fonction pure qui dit s'il a plu une semaine donnée (pluie
  ordinaire + `Pluie prolongée`/`Orage`) ; ne pas en inventer une parallèle. Si elle n'existe pas sous forme
  pure, l'écrire à côté de `weather.py` en réutilisant ses tirages (même seed, aucun RNG neuf).
- (A) survol pendant une semaine pluvieuse `w`, puis survol dans `w+1…w+3` → `maitrise.decouvrir(gs, p, "météo")`.
- (B) survol avec `signe == "secheresse"` à un lieu, puis une semaine pluvieuse, puis survol du **même lieu**
  sans ce signe → idem. Le lieu = la zone déjà résolue par `cmd_observer` (`_zone`).
- État borné (garder la dernière occurrence utile, pas un historique), sous une clé joueur opt-in ; idempotent
  si `palier(météo) ≥ 1`. Semaine courante = la convention de `cmd_observer` (`gs["week"] - 1`) — vérifier.
- Une découverte par une autre voie (stagnation `froid` levée) est valable aussi : ne rien bloquer.

## B. Lettres « sans désir » à action (conception §3.2)
- Étendre le modèle de quête **minimalement** : une lettre peut porter une **action** (identifiant + libellé
  affiché, ex. `("regarder_ciel", "regarder le ciel")`) au lieu d'une condition à combler. Choisir la forme
  la moins invasive au code (champ optionnel de `Quete` ou tag de condition dédié) — vérifier que
  `etat_courrier`, le plafond des lettres actives, l'atteignabilité (F3) et la sauvegarde la tolèrent.
- Action déclenchée → `marquer_evenement(gs, p, marqueur)`, lettre close (semaine de fin), réévaluation des
  portes — **tout de suite**, dans la commande (pas au driver `step_week`). Idempotent (2ᵉ clic = no-op).
- Deux lettres de « Le vieux Gaston » dans `quetes_corpus.py`, même voix que ses lettres existantes (bon sens
  pratique de vieux paysan, tutoiement de voisin, signature « — Le vieux Gaston ») :
  - `lettre_ciel_gaston` : déclencheur `("palier", "météo", 1)` ; l'invite à lever les yeux, à lire le ciel
    comme une page avant de semer ; action « regarder le ciel » → marqueur `fenetre_meteo`.
  - `lettre_anemometre_gaston` : déclencheur `("palier", "météo", 2)` ; un vieil anémomètre retrouvé au grenier ;
    action « dresser l'anémomètre » → marqueur `anemometre`.
  Pas de chiffre, pas d'ordre (philo #5/#6).

## C. Girouette à l'Atelier (conception §3.3)
- `OUTILS["girouette"]` : marqueur `posseder_girouette`, `cout_vigueur` placeholder modéré (ex. 35), `offre` vrai
  **et** une porte d'offre générique neuve (ex. clé `requiert`: marqueur d'événement `fenetre_meteo`) respectée
  par `offre_outils` ET re-vérifiée par `acquerir_outil`. Les outils existants (sans `requiert`) inchangés.
- Vérifier que `evaluer_deblocages` tolère un marqueur qui n'ouvre aucun geste.
- Fiche dans `sim/outil_corpus.py` (voix encyclopédie, mêmes niveaux que les autres outils ; le test
  d'alignement du corpus doit rester vert). Idem pour l'anémomètre s'il doit avoir une fiche (il n'est pas un
  `OUTILS` : décider selon ce que le corpus exige, l'écrire dans `00_etat.md`).

## D. Pont (lecture seule + 2 commandes)
- Bloc joueur du snapshot : `fenetre_meteo`, `girouette`, `anemometre` (booléens, lecture pure des marqueurs).
- `etat_courrier` / `cmd_courrier` : l'action d'une lettre (id + libellé) apparaît pour que la vue affiche le lien.
- Commande `lettre_action {id}` (nom libre) → B ; réponse = nouveaux booléens.
- Op debug (dans `debug_pont.py`, même forme que les ops existantes) : pose `fenetre_meteo`, `posseder_girouette`,
  `anemometre` d'un coup (F5 sans attendre la pluie).
- `version.py` : incrémenter la version mineure du pont (0.6.27 → 0.6.28), entrée commentée.

## E. Banc de la chaîne complète (D10) + tests
- `tests/test_fenetre_meteo.py` (nom libre) : voie A seule → palier 1 ; voie B seule → palier 1 ; sans pluie →
  rien ; idempotence ; arrivée de `lettre_ciel_gaston` au palier 1 (via `evaluer_declencheurs`) ; action →
  marqueur `fenetre_meteo` + lettre close, sans `step_week` ; girouette absente de l'offre avant, présente
  après, achat → `posseder_girouette` ; palier 2 (deux preuves `météo`) → `lettre_anemometre_gaston` →
  action → `anemometre` ; snapshot expose les 3 booléens.
- Banc de bout en bout côté pont : un monde (banc existant ou `bancs/fenetre_meteo.py` sur le modèle de
  `bancs/courrier.py`) déroulé par `step_week` avec des survols simulés aux semaines de pluie réelles de la
  seed, qui imprime la chronologie (semaine de pluie, survols, palier, arrivée de lettre, action, offre).
  **Mesurer et écrire dans `00_etat.md` en combien de semaines le palier 1 arrive en jeu normal, et si le
  palier 2 `météo` est atteignable** (stagnations `froid` levées) : s'il est presque inatteignable, le
  SIGNALER (ne pas changer le critère — décision de Nico).
- Toutes les suites existantes vertes (au moins quêtes, courrier, outils, encyclopédie/corpus, golden).

## Ne PAS faire
- Toucher le tick / `engine` / `fields` / `plants`. Lancer `test_epaisseur_500ans`.
- Ajouter un RNG. Écrire du C# (④-⑥).

## Fin de tronçon
`00_etat.md` : ligne du tableau, formes choisies (B, `requiert`, noms de commandes et de clés du pont),
chronologie du banc. Golden intact. Commit.
