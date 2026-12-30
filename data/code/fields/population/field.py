"""
SYMBIOSE — fields/population/field.py
`PopulationField` — mécanisme générique de densité d'une guilde (sous-classe
`GridField`). Extrait de `population.py` (scission /refactor 2026-06-30).
"""
from fields.grids import GridField
from fields.population.constants import (
    POP_MAX, W_SOLSTICE_ETE,
    _smoothstep, _zero_grid, daylength,
)
from fields.population.lectures import chaleur, calme
from fields.population.spec import TrophicSpec

# Sous cette densité PARTOUT sur la tuile, aucune bête ne se voit : ni peinte (il en faut 0,06
# sur une parcelle, `perception.SEUIL_PRESENCE`), ni un seul butineur en vol (il en faut 0,042 en
# moyenne, `foragers.sample_foragers` : 12 agents au plus par tuile).
SEUIL_VUE = 0.04


class PopulationField(GridField):
    """
    Champ de densité d'une guilde macroscopique. Persistant (mémoire/inertie),
    à la différence du scalaire `herbivory_pressure` recalculé sans mémoire.

    Tick (relaxation vers une cible, patron `DisturbanceField`) :
        capacité = clamp(resource_w·ressource + habitat_w·habitat, 0, 1)
        survie   = chaleur · (1 − min(1, pred_w·prédation))
                           · (1 − min(1, disturb_w·perturbation))
        cible    = capacité · survie
        champ'   = clamp(champ·inertie + cible·(1−inertie), 0, MAX)

    Forme MULTIPLICATIVE : la cible ne dépend pas de la pop courante → la guilde
    colonise depuis zéro là où ressource+habitat existent. L'inertie introduit le
    DÉCALAGE temporel proie↔prédateur → cycles boom-bust visibles (§2.1). Le
    froid (chaleur→0 l'hiver) et la famine (pop>capacité) sont implicites.
    """

    def __init__(self, spec: TrophicSpec, rows: int, cols: int):
        super().__init__(rows, cols, initial=0.0, max_val=POP_MAX)
        self.spec = spec
        # Dernière grille de ressource — sert au scalaire `activite` (pur rendu).
        self.activite_grid: list[list[float]] = [
            [0.0] * cols for _ in range(rows)
        ]
        # FAIM (D120 ③, pur rendu, jamais relu par la dynamique) : grille servie au
        # scalaire `faim`, + mémoire du tick précédent (capacité, survie) et part du
        # déclin imputée au lieu — de quoi dire POURQUOI la guilde décline.
        self.faim_grid = [[0.0] * cols for _ in range(rows)]
        self._cap_prec = [[0.0] * cols for _ in range(rows)]
        self._surv_prec = [[0.0] * cols for _ in range(rows)]
        self._part_lieu = [[0.0] * cols for _ in range(rows)]

    def tick(self, eco, tile, plants, predator_fields: list["PopulationField"],
             week_in_year: int = W_SOLSTICE_ETE) -> None:
        """
        Intègre un tick de dynamique. Lit eco (température, perturbation), les
        plantes (via resource_fn/habitat_fn) et les champs prédateurs ; n'écrit
        QUE sur soi-même. Aucun log, aucune écriture sur les champs existants.

        `week_in_year` ∈ [1,52] pilote la PORTE saisonnière photopériodique
        (`phenology`, §3) — défaut = plein été (réveil maximal) pour que d'anciens
        appels de test sans saison restent neutres ; l'engine passe toujours la
        vraie semaine. `survie = phenology · warmth · (1−préd) · (1−perturb)` :
        phenology dit QUAND la guilde est active, warmth COMBIEN. Endormie et invisible,
        elle ne lit plus rien (`_dort_sans_temoin`, relève des vivaces ④).
        """
        spec = self.spec
        # Porte saisonnière : scalaire GLOBAL à la tuile (la photopériode ne varie
        # pas d'un plot à l'autre) → calculé UNE fois hors de la boucle r×c.
        phenology = self._eveil(week_in_year)
        if phenology <= 0.0 and self._dort_sans_temoin(week_in_year):
            self._dormir()
            return
        res = spec.resource_fn(eco, tile, plants)
        hab = spec.habitat_fn(eco, tile, plants)
        # Terme additif optionnel (attraction par le fruit tombé, ④). None → 0
        # partout → capacité strictement inchangée (golden neutre sans fruit).
        sig = spec.signal_fn(eco, tile, plants) if spec.signal_fn else None
        # Effet de LISIÈRE (périphérie ③) : champ DU MILIEU `eco.lisiere`, lu SEULEMENT
        # par les guildes qui l'ont déclaré (`lisiere_w > 0`). Absent (aucune ceinture)
        # ou poids nul → `lis is None` → terme non calculé → capacité BIT-IDENTIQUE.
        lis = eco.lisiere if spec.lisiere_w > 0.0 else None
        self.activite_grid = res   # mémorise la ressource pour `activite()`
        # Chaleur (rampe PAR GUILDE, D122 ③) et calme de la terre : les mêmes pour toutes
        # les bêtes qui ont les mêmes seuils, donc lus une fois (`lectures.py`).
        chaud = chaleur(eco, spec.t_cold_zero, spec.t_warm_full)
        tranquille = calme(eco, spec.disturb_w)
        resource_w, habitat_w, lisiere_w = spec.resource_w, spec.habitat_w, spec.lisiere_w
        pred_w = spec.pred_w
        # Boucle CHAUDE (23 guildes × 8 tuiles × ~150 plots par tick), rang par rang.
        # ORDRE des opérations flottantes inchangé → bit-identique (FLUIDITÉ AN 2 ②, puis
        # relève des vivaces ④, qui a remplacé les accès `[r][c]` par des `zip`).
        # Pour mémoire, la boucle d'avant, parcelle par parcelle et pour TOUTES les bêtes :
        #   for r in range(self.rows):
        #       for c in range(self.cols):
        #           warmth = _clamp01((temp_row[c] - t_cold_zero) / (t_warm_full - t_cold_zero))
        #           capacite = _clamp01(resource_w * res_row[c] + habitat_w * hab_row[c] + ...)
        #           survie = phenology * warmth * (1 - min(1, pred_w * predation))
        #                    * (1 - min(1, disturb_w * dist_row[c]))
        for r in range(self.rows):
            capacites = [resource_w * a + habitat_w * b for a, b in zip(res[r], hab[r])]
            if sig:
                capacites = [x + s for x, s in zip(capacites, sig[r])]
            if lis is not None:
                capacites = [x + lisiere_w * v for x, v in zip(capacites, lis.data[r])]
            capacites = [0.0 if x < 0.0 else 1.0 if x > 1.0 else x for x in capacites]
            if not predator_fields:
                survies = [phenology * w * t for w, t in zip(chaud[r], tranquille[r])]
            else:
                if len(predator_fields) == 1:
                    predation = predator_fields[0].data[r]
                elif len(predator_fields) == 2:      # `sum` de deux nombres = leur somme
                    a, b = predator_fields
                    predation = [x + y for x, y in zip(a.data[r], b.data[r])]
                else:   # `sum` : somme compensée (Python ≥ 3.12), départ entier 0
                    predation = [sum(x) for x in zip(*(pf.data[r] for pf in predator_fields))]
                survies = [phenology * w * (1.0 - (x if (x := pred_w * p) < 1.0 else 1.0)) * t
                           for w, p, t in zip(chaud[r], predation, tranquille[r])]
            self._vivre(r, capacites, survies)

    def _eveil(self, week_in_year: int) -> float:
        """La porte des saisons : 0 = la guilde dort, 1 = en pleine activité."""
        return _smoothstep(daylength(week_in_year), self.spec.daylen_min, self.spec.daylen_full)

    def _dort_sans_temoin(self, week_in_year: int) -> bool:
        """Une bête ENDORMIE ne mange pas, ne choisit pas d'abri : sa densité ne fait que
        fondre. Sa nourriture et son abri ne servent alors qu'à ceux qui la regardent
        (`activite` au pont, `faim` à sa voix). Personne ne regarde si elle est partout sous
        `SEUIL_VUE`. Deux semaines restent calculées en entier :
          - la DERNIÈRE du sommeil : au réveil, `faim` compare à la semaine d'avant ;
          - toutes, pour une bête qui naît aussi d'une larve (papillon, syrphe) : elle peut
            être nombreuse dès son réveil, sans avoir d'abord grandi.
        📖 Pour les autres, ce qui est sauté ne peut pas se voir : redevenir visible veut dire
        grandir, puis avoir faim veut dire que la nourriture ou la survie vient de baisser, et
        `_part_lieu` est récrite ce jour-là (`tests/test_faune_endormie.py`)."""
        return (not self.spec.nait_de_larve
                and self._eveil(week_in_year % 52 + 1) <= 0.0
                and all(max(ligne) < SEUIL_VUE for ligne in self.data))

    def _dormir(self) -> None:
        """Une semaine de sommeil : rien ne naît, le reste fond au rythme de la décrue."""
        decrue = self.spec.inertia_decay
        self.data = [[pop * decrue for pop in ligne] for ligne in self.data]
        self.activite_grid = self.faim_grid = _zero_grid(self.rows, self.cols)

    def _vivre(self, r: int, capacites: list, survies: list) -> None:
        """La semaine d'un rang de parcelles : la densité va vers `capacité × survie`.
        Les grilles de FAIM (D120 ③, pur rendu) ne font que LIRE ces valeurs."""
        inertia, inertia_decay = self.spec.inertia, self.spec.inertia_decay
        max_val = self.max_val
        pops, cibles = self.data[r], [x * s for x, s in zip(capacites, survies)]
        # FAIM = la part du DÉCLIN que le lieu explique. La guilde décline
        # quand sa cible tombe sous elle : (pop − cible)/pop. Cette cible
        # (capacité × survie) est tombée parce que l'un des deux facteurs a
        # BAISSÉ : le lieu (nourriture + habitat) ou la survie (froid,
        # photopériode, prédateurs, perturbation). On impute le déclin au
        # prorata des baisses relatives de ce tick (`dc`, `ds`) ; sans baisse nouvelle,
        # l'imputation précédente tient (la décrue d'une chute passée se
        # poursuit). Le déclin d'automne (survie) ou sous les crocs n'est
        # PAS de la faim ; une guilde stable, même rare, n'a pas faim.
        # Une grandeur à la fois sur tout le rang (relève des vivaces ⑦) ; avant, une boucle
        # sur les parcelles, qui ajoutait à trois listes.
        parts = [dc / (dc + ds) if (dc := (cp - x) / cp if x < cp else 0.0)
                 + (ds := (sp - s) / sp if s < sp else 0.0) > 0.0 else part
                 for x, s, cp, sp, part in zip(capacites, survies, self._cap_prec[r],
                                               self._surv_prec[r], self._part_lieu[r])]
        faims = [(pop - cible) / pop * part if cible < pop else 0.0
                 for pop, cible, part in zip(pops, cibles, parts)]
        # Inertie ASYMÉTRIQUE (§4) : décrue rapide / montée au rythme calibré.
        neuf, neuf_decrue = 1.0 - inertia, 1.0 - inertia_decay
        densites = [0.0 if (x := pop * inertia_decay + cible * neuf_decrue if cible < pop
                            else pop * inertia + cible * neuf) < 0.0
                    else max_val if x > max_val else x for pop, cible in zip(pops, cibles)]
        self.data[r], self.faim_grid[r], self._part_lieu[r] = densites, faims, parts
        self._cap_prec[r], self._surv_prec[r] = capacites, survies

    def activite(self, r: int, c: int) -> float:
        """
        Scalaire d'ACTIVITÉ [0,1] — la ressource locale disponible (« en nombre
        ET en activité » de l'intention). Pilote la vitesse d'animation / le
        rayon d'errance côté Godot. PUR rendu, zéro impact simulation.
        """
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return self.activite_grid[r][c]
        return 0.0

    def faim(self, r: int, c: int) -> float:
        """
        Scalaire de FAIM [0,1] (D120 ③) — écart relatif population → cible au
        dernier tick, imputé au lieu (nourriture + habitat) au prorata de sa
        baisse (0 = la guilde est stable ou croît, même rare ; ou décline de
        froid / de prédation).
        Lu par la voix des bêtes (`sim/voix_etres`). PUR rendu, zéro impact simulation.
        """
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return self.faim_grid[r][c]
        return 0.0
