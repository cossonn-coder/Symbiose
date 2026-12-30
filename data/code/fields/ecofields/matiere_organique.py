"""
SYMBIOSE — fields/ecofields/matiere_organique.py
Responsabilité : le cycle de la MATIÈRE ORGANIQUE d'une tuile — litière fraîche
(parcelles typées, remplace om_fresh), décomposition biogéochimique (cascade
fresh → active → stable → minéralisation N/P/K), maturation des structures
(bac/pile), et dépôt de nécromasse.

Mixin de comportement de `EcoFields` (scission refactor 2026-06-30, container
déjà dense). N'a aucun état propre : opère sur `self` (l'instance EcoFields).
Comportement bit-identique à l'ancien `container.py`.
"""

from __future__ import annotations

from fields.sous_sol.mineraux import deposer, revenir   # N, P, K du milieu et du fond
from .constants import *          # constantes de calibration écologique
from .litiere import *            # Parcelle, Structure, TISSU, MATUR_*, COLONISATION_*…
from .litiere import _fusion_parcelle, _lisser_ages   # helpers privés (hors import *)
from .litiere import BOIS_DIAM_DEFAUT, facteur_grosseur   # grosseur du bois (⑦bis)
from .nutriments import (cec_norm_at, leach_factor, dispo,   # chimie N/P/K pure
                         equilibre_roche, recharge)
from .thermique import microbe_clim_factor as _microbe_clim_factor      # cloche T × humidité (météo→champs ④)


class MatiereOrganiqueMixin:
    """Litière, décomposition, structures de compostage et nécromasse."""

    # --- Litière (couche fraîche : parcelles, remplace om_fresh) ---

    def om_fresh_at(self, r: int, c: int) -> float:
        """Σ des masses de parcelles du plot = ancien `om_fresh.at_plot(r,c)`."""
        return sum([p.masse for p in self.litiere[r][c]])

    # Celui de toutes les parcelles, `[r][c]`, relevé une fois par semaine (`tick_mycelium`).
    bois_semaine = None

    def bois_fresh_at(self, r: int, c: int) -> float:
        """Σ des masses de litière C-riche fraîche d'un plot (tissus `FAIM_N_TISSUS`
        = `bois`/BRF + `substrat` usé de champignons) — pilote la faim d'azote (⑦,
        §2.7). `substrat` reste INERTE tant qu'aucun acteur champignon ne le dépose
        (jamais dans le smoke) → cet accesseur ne voit que le `bois` aujourd'hui."""
        return sum([p.masse for p in self.litiere[r][c] if p.tissu in FAIM_N_TISSUS])

    def om_fresh_average(self) -> float:
        """Moyenne par plot de la litière fraîche = ancien `om_fresh.average()`."""
        n = self.rows * self.cols
        if not n:
            return 0.0
        total = sum(p.masse
                    for row in self.litiere for cell in row for p in cell)
        return total / n

    def deposer_litiere(self, r: int, c: int, tissu: str, masse: float,
                        diam_cm: float = BOIS_DIAM_DEFAUT, lenteur: float = 1.0) -> None:
        """Point d'entrée UNIQUE pour tout écrivain de matière fraîche.

        Fusion par tissu (`_fusion_parcelle`, §1.1) : masse cumulée, `age_sem`
        moyenné par la masse (le dépôt neuf, d'âge 0, rajeunit le tas). `diam_cm`
        (⑦bis) = grosseur du bois déposé, moyennée de même ; ignorée hors `bois`.
        `lenteur` (D139 ③) = coriacité de la feuille déposée, moyennée de même :
        le taux du tissu est ÷ lenteur dans la décompo. Défaut 1.0 = inchangé.
        No-op si `masse ≤ 0`.
        """
        if masse <= 0.0:
            return
        _fusion_parcelle(self.litiere[r][c], tissu, masse, diam_cm, lenteur)

    def retirer_litiere(self, r: int, c: int, tissu: str, masse: float) -> float:
        """Retire (au plus) `masse` de litière du `tissu` donné d'un plot — miroir
        de `deposer_litiere`, utilisé par le transport éolien (⑦, §5.6) qui DÉPLACE
        la litière d'un plot à l'autre. Cherche la parcelle du tissu, en soustrait
        `min(masse, parcelle.masse)`, supprime la parcelle si vidée (sauf `diffus`,
        permanente comme dans la décompo). No-op si `masse ≤ 0` ou tissu absent.
        Renvoie la masse RÉELLEMENT retirée (conservation : l'appelant la redépose)."""
        if masse <= 0.0:
            return 0.0
        cell = self.litiere[r][c]
        for p in cell:
            if p.tissu == tissu:
                pris = min(masse, p.masse)
                p.masse -= pris
                if p.masse <= 1e-9 and p.tissu != "diffus":
                    cell.remove(p)
                return pris
        return 0.0

    def deposer_dans_structure(self, struct: "Structure",
                               tissu: str, masse: float) -> None:
        """Ajoute de la matière au `contenu` d'une structure (miroir de
        `deposer_litiere`, même fusion par tissu). No-op si `masse ≤ 0` ou si le
        tissu est REFUSÉ par la structure (garde-fou §5 ; le geste pré-filtre)."""
        if masse <= 0.0 or not struct.accepte(tissu):
            return
        _fusion_parcelle(struct.contenu, tissu, masse)

    def decomp_speed(self, r: int, c: int) -> float:
        """Vitesse locale de décomposition (microbiome + bioturbation des vers) —
        facteur de la fragmentation des squelettes (`engine._tick_skeletons`, ②B) :
        un bois de squelette se fragmente au rythme du sol vivant local.

        NB : depuis le ④, `tick_decomposition` (inline) module EN PLUS la part
        biologique par la cloche pH `dispo(ph,"micro")` ET la cloche climatique
        `microbe_clim_factor(T_sol, humidité)` (météo→champs ④) ; pas ici — la
        fragmentation mécanique/fongique du bois mort est moins sensible au pH/climat
        que la minéralisation bactérienne (divergence assumée, calibrage post-test)."""
        micro = min(1.0, self.microbiome.at_plot(r, c) / MICROBE_RHYTHM_REF)
        speed = 0.5 + micro * 0.5
        worms = self.populations["lombric"] if self.populations else None
        if worms is not None:
            speed += WORM_DECOMP_BONUS * worms.at_plot(r, c)
        # ANAÉROBIE DU MARÉCAGE (③) : le bois mort d'un plot gorgé se fragmente aussi
        # moins vite (même flux ralenti que la minéralisation ci-dessus). marais=0 ⇒
        # ×1.0 ⇒ fragmentation des squelettes strictement INCHANGÉE au repos (golden).
        speed *= (1.0 - MARAIS_DECOMP_MALUS * self.marais_memory.at_plot(r, c))
        return speed

    def tick_decomposition(self, recharge_roche: bool = True) -> None:
        """
        Cycle biogéochimique hebdomadaire — cascade OM v4 (fresh → active → stable).

        Chaque compartiment se décompose à son propre rythme, modulé par le
        microbiome (sol vivant = recyclage rapide). La masse décomposée se
        répartit en trois : humification (compartiment suivant), minéralisation
        (→ N/P/K SPLITTÉE par tissu, §2.2), respiration (CO₂, perte nette).
        Aucune création de matière.

          fresh  ──décompose──┬─ humifie → active
                              ├─ minéralise → split_miner(tissu) → n/p/k
                              └─ respire (perdu)
          active ──décompose──┬─ humifie → stable
                              ├─ minéralise → split_miner("humus") → n/p/k
                              └─ respire (perdu)
          stable ──décompose──┬─ minéralise → split_miner("humus") → n/p/k
                              └─ respire (perdu)

        La litière feuillue nourrit surtout l'azote, le fruit la potasse, le bois
        peu (immobilisation). Puis lessivage DIFFÉRENCIÉ par nutriment, modulé par
        la CEC dérivée (texture + humus) : N≫K>P (§2.4/§2.5), PONDÉRÉ par l'eau
        drainée (D120 ① : sans drainage, rien ne part). Ce qui part arrive au milieu
        (20-60 cm), sauf dans un pot, qui n'en a pas. Enfin RECHARGE lente vers
        l'équilibre de la roche-mère (D120 ①), aux trois étages, si `recharge_roche` —
        False pour un mini-sol de conteneur, qui n'a pas de roche sous lui.
        """
        eq_n, eq_p, eq_k = equilibre_roche(self.soil_type)
        humus_n, humus_p, humus_k = (NPK_RELEASE["humus"][nut] for nut in "NPK")
        haut_n, haut_p, haut_k = self.n.max_val, self.p.max_val, self.k.max_val
        worms = self.populations["lombric"] if self.populations else None
        for r in range(self.rows):
            # Rangs lus en direct : ces champs ont tous la forme de la tuile.
            vie, ph, hum, t_sol = (self.microbiome.data[r], self.ph.data[r],
                                   self.humidite.data[r], self.temperature_sol.data[r])
            marais, drainage = self.marais_memory.data[r], self.drainage_last.data[r]
            rang_n, rang_p, rang_k = self.n.data[r], self.p.data[r], self.k.data[r]
            for c in range(self.cols):
                micro = min(1.0, vie[c] / MICROBE_RHYTHM_REF)
                # ④ LOCKOUT pH : l'activité bactérienne suit une cloche autour du
                # neutre (ph → microbiome → minéralisation, couplage indirect sans
                # champ neuf). Module la part BIOLOGIQUE de la vitesse uniquement —
                # pas le socle abiotique (0.5) ni la bioturbation mécanique du ver.
                micro *= dispo(ph[c], "micro")
                # MICROBIOME CLIMATIQUE (sprint météo→champs ④, §5) : l'activité suit
                # une CLOCHE de température et chute au SEC comme au gel. Terme
                # MULTIPLICATIF (pas de champ neuf), posé sur la MÊME part biologique
                # `micro` (se COMBINE avec pH/famine, ne les remplace pas, §Pièges).
                # f_clim=1 (sol doux et frais) ⇒ décompo strictement INCHANGÉE. Lit la
                # T_sol et l'humidité DÉJÀ calculées ce tick (thermique 2b, hydro 3
                # AVANT la décompo 4). Émergent : litière qui s'accumule l'hiver/en
                # sécheresse, recyclage qui repart au réchauffement/à la pluie.
                hum_norm = min(1.0, hum[c] / 3.0)
                micro *= _microbe_clim_factor(t_sol[c], hum_norm)
                speed = 0.5 + micro * 0.5   # sol vivant décompose jusqu'à 2× plus vite
                # Bioturbation du LOMBRIC (④d : le ver, pas le cloporte, brasse l'humus
                # du sol) : accélère « un poil » la décompo locale (D31.2, option sobre ;
                # structure/aération = D30 différé). Cloporte = litière (dette si littéral).
                if worms is not None:
                    speed += WORM_DECOMP_BONUS * worms.data[r][c]
                # ANAÉROBIE DU MARÉCAGE (sprint hydrologie & marécages ③) : un plot
                # gorgé en permanence (`marais_memory` → 1) manque d'oxygène → la
                # décompo se BLOQUE (`× (1 − MARAIS_DECOMP_MALUS · marais_memory)`).
                # La litière s'accumule sans se minéraliser → l'épaisseur monte via
                # `tick_epaisseur` = TOURBE émergente (aucun code neuf, couple D40).
                # marais_memory=0 (repos) ⇒ ×1.0 ⇒ décompo strictement INCHANGÉE.
                speed *= (1.0 - MARAIS_DECOMP_MALUS * marais[c])

                # Lectures AVANT toute mutation (ordre historique : d_active se
                # calcule sur l'active d'AVANT l'humification du frais → équivalence).
                fresh  = self.om_fresh_at(r, c)   # Σ parcelles, avant décompo (famine)
                active = self.om_active.data[r][c]
                stable = self.om_stable.data[r][c]

                # 1. Couche fraîche = parcelles de litière (§1.3). Chaque parcelle
                #    décompose à la cinétique de son tissu ; on accumule les flux
                #    humif/miner pour les appliquer en UN add (comme l'ancien fresh).
                cell = self.litiere[r][c]
                if len(cell) > 1:
                    cell.sort(key=lambda p: TISSU_ORDER.index(p.tissu))
                fresh_humif = 0.0
                fresh_n = fresh_p = fresh_k = 0.0   # minéral splitté PAR tissu (§2.2)
                survivors = []
                for p in cell:
                    decay, humif, miner = TISSU[p.tissu]
                    d = p.masse * decay * speed
                    # Terme SAPROPHYTE (mycélium ②) : le champignon lignivore
                    # accélère la décompo du SEUL `bois` là où le réseau est
                    # installé (`×(1+ALPHA_SAPRO·mycelium)`). mycelium=0 ⇒ ×1.0
                    # ⇒ bois non colonisé strictement INCHANGÉ ; aucun autre tissu
                    # touché (spécialiste du ligneux). Flux → décompo, jamais la
                    # plante (philo #2). at_plot ∈ [0,1], zéro RNG (philo #3).
                    if p.tissu == "bois":
                        d *= 1.0 + ALPHA_SAPRO * self.mycelium.at_plot(r, c)
                        # GROSSEUR (⑦bis) : gros bois lent, brindille rapide. Le
                        # diamètre par défaut garde le taux historique EXACT.
                        if p.diam_cm != BOIS_DIAM_DEFAUT:
                            d *= facteur_grosseur(p.diam_cm)
                    # Coriacité (D139 caractères vivants ③) : une feuille épaisse et
                    # cireuse résiste aux microbes. Lue sur la PARCELLE (posée au
                    # dépôt), jamais sur la plante : O(1), défaut 1.0 ⇒ taux exact.
                    if p.lenteur != 1.0:
                        d /= p.lenteur
                    p.masse  -= d
                    p.age_sem += 1.0
                    fresh_humif += d * humif
                    parts, d = NPK_RELEASE.get(p.tissu) or NPK_RELEASE["humus"], d * miner
                    fresh_n += d * parts["N"]     # `split_miner`, sans l'appel
                    fresh_p += d * parts["P"]
                    fresh_k += d * parts["K"]
                    # (le reste est respiré — perte nette)
                    if p.tissu == "diffus" or p.masse > 1e-9:
                        survivors.append(p)   # `diffus` permanente même à masse 0
                self.litiere[r][c] = survivors

                # 2. Active   3. Stable
                d_active = active * OM_ACTIVE_DECAY * speed
                d_stable = stable * OM_STABLE_DECAY * speed

                self.om_active.add(r, c, -d_active + fresh_humif)
                self.om_stable.add(r, c, -d_stable + d_active * OM_ACTIVE_HUMIF)

                # Minéral issu des compartiments humifiés (sans tissu propre) :
                # ratio NPK « humus » moyen (§2.2). Bilan : frais splitté par tissu
                # + humus splitté → n/p/k (le reste respiré a déjà été ôté).
                humus_miner = d_active * OM_ACTIVE_MINER + d_stable * OM_STABLE_MINER
                # n0, p0, k0 : ce que le plot contient alors (rien que des apports, donc une
                # butée en haut seulement), écrit une fois, après lessivage et recharge.
                n0 = rang_n[c] + (fresh_n + humus_miner * humus_n)
                p0 = rang_p[c] + (fresh_p + humus_miner * humus_p)
                k0 = rang_k[c] + (fresh_k + humus_miner * humus_k)
                n0 = haut_n if n0 > haut_n else n0
                p0 = haut_p if p0 > haut_p else p0
                k0 = haut_k if k0 > haut_k else k0

                # Puits microbien : sans carbone frais, les microbes meurent.
                # famine ∈ [0,1] : nulle si litière abondante, maximale si épuisée.
                famine = 1.0 - min(1.0, fresh / MICROBE_FOOD_REF)
                if famine > 0.0:
                    self.microbiome.data[r][c] *= (1.0 - MICROBE_DECAY_MAX * famine)

                # Lessivage DIFFÉRENCIÉ (§2.4) modulé par la CEC dérivée (§2.5) :
                # texture (CEC_PAR_SOL) + humus stable normalisé /5.0 (même échelle
                # que vitalité). N très mobile, P quasi nul, K moyen.
                om_n = min(1.0, self.om_stable.data[r][c] / 5.0)
                cn = cec_norm_at(self.soil_type, om_n)
                # AMPLIFICATION PAR LA PLUIE (sprint météo→champs ③, §4) : on ne RECRÉE
                # pas le lessivage, on l'amplifie ∝ l'eau qui a DRAINÉ ce tick (lue dans
                # `drainage_last`, écrite par `tick_hydrology` AVANT nous, ordre §Pièges).
                # `facteur_pluie ≥ 1` : à 1 → leach_factor inchangé (= comportement ①) ;
                # > 1 → rétention^p < rétention → on lessive PLUS. Capé (anti-vidage).
                drainage_norm = min(1.0, drainage[c] / DRAINAGE_PERTE_REF)
                facteur_pluie = 1.0 + LESSIVAGE_PLUIE_K * drainage_norm
                if facteur_pluie > FACTEUR_PLUIE_CAP:
                    facteur_pluie = FACTEUR_PLUIE_CAP
                # Hiérarchie de mobilité N≫K>P : N pleine amplification, K atténué, P
                # ÉPARGNÉ (puissance 1 — le phosphore est quasi immobile, §2.4).
                facteur_k = 1.0 + (facteur_pluie - 1.0) * LESSIVAGE_K_ATTENUATION
                # LESSIVAGE LIÉ À L'EAU (D120 ①) : la fraction passive est pondérée par
                # `drainage_norm` → un sol qui ne draine pas (sec, été) ne perd rien.
                n1, p1, k1 = n0, p0, k0
                if drainage_norm > 0.0:          # sinon les trois facteurs valent 1
                    n1 *= leach_factor("N", cn, drainage_norm) ** facteur_pluie
                    p1 *= leach_factor("P", cn, drainage_norm)
                    k1 *= leach_factor("K", cn, drainage_norm) ** facteur_k
                # Ce que l'eau vient d'emporter descend d'un étage. Mesuré, pas recalculé :
                # la part perdue par le haut est, au bit près, celle que le milieu reçoit.
                # Le fond d'un pot est percé : l'eau et ses minéraux en sortent.
                if drainage_norm > 0.0 and not self.en_pot:
                    deposer(self.mineraux, r, c, (n0 - n1, p0 - p1, k0 - k1))

                # RECHARGE vers l'équilibre de la ROCHE (D120 ①) — APRÈS lessivage, et
                # avant l'uptake (étape 8 de la boucle) : la plante lit le sol rechargé
                # du tick, rien ne l'annule entre-temps. Équilibre = `soil_type` (roche),
                # jamais la valeur initiale du plot. Un sol au-dessus n'est pas rabattu.
                if recharge_roche:
                    n1 = recharge(n1, eq_n, RECHARGE["N"])
                    p1 = recharge(p1, eq_p, RECHARGE["P"])
                    k1 = recharge(k1, eq_k, RECHARGE["K"])
                rang_n[c], rang_p[c], rang_k[c] = n1, p1, k1
        if recharge_roche:
            revenir(self.mineraux, self.soil_type)     # le milieu et le fond, plus lentement

    # --- Épaisseur de sol visible (D57, ①a) ---

    def _cible_epaisseur(self, r: int, c: int) -> float:
        """Cible bulk-density de l'épaisseur d'un plot (cm), dérivée des `om_*`.

        La litière FRAÎCHE foisonne d'autant plus qu'elle est JEUNE : chaque
        parcelle pèse `masse · 1/(1 + K_TASSE·age_sem)` (matelas aéré neuf →
        plaqué en vieillissant). L'humus active/stable est ajouté à densité
        décroissante (E_FRESH > E_ACTIVE > E_STABLE). Fonction PURE des champs MO
        (aucune mutation) → l'épaisseur SUIT la MO, elle ne la consomme pas
        (anti-double-comptage). Zéro RNG (philo #3)."""
        foisonnement_fresh = sum(
            [p.masse / (1.0 + K_TASSE * p.age_sem) for p in self.litiere[r][c]]
        )
        return (E_FRESH  * foisonnement_fresh
                + E_ACTIVE * self.om_active.data[r][c]
                + E_STABLE * self.om_stable.data[r][c])

    def tick_epaisseur(self) -> None:
        """Relaxation hebdomadaire de `epaisseur_sol` vers sa cible bulk-density.

        Un seul balayage O(plots × parcelles). Inertie ASYMÉTRIQUE : le sol monte
        vite sous un apport foisonnant (`TAUX_MONTEE`), descend lentement quand la
        MO se minéralise/se tasse (`TAUX_DESCENTE`) — un sol se construit plus vite
        qu'il ne s'érode sous couvert. Rognage naturel `EPAISSEUR_EROSION` chaque
        semaine (pluie, tassement de fond), plancher minéral 0 assuré par le
        GridField. AUCUN champ n'est lu en retour ce tronçon (eau/NPK = ①b) → golden
        NEUTRE (le champ n'entre dans aucune grandeur du digest). Déterministe."""
        for r in range(self.rows):
            for c in range(self.cols):
                cible = self._cible_epaisseur(r, c)
                actuel = self.epaisseur_sol.data[r][c]
                taux = TAUX_MONTEE if cible > actuel else TAUX_DESCENTE
                nouveau = actuel + (cible - actuel) * taux - EPAISSEUR_EROSION
                self.epaisseur_sol.set(r, c, nouveau)   # borné [0, EPAISSEUR_MAX]

    def tick_structures(self) -> None:
        """Maturation hebdomadaire du contenu des structures (⑤ phase B, §5.2)
        + COLONISATION FONGIQUE du tas (mycélium ⑤, §3.3/§3.4).

        Décompo CONFINÉE, miroir de `tick_decomposition` : chaque parcelle du
        contenu mûrit à la cinétique de son tissu (`TISSU[tissu]`), la fraction
        humifiée+minéralisée s'accumule dans `compost_mur` (compost mûr, jauge
        mesurée §5.3 — épandable en phase C), le reste est respiré (perte nette)
        et vieillit (`age_sem++`). Le bac mûrit vite (tendres), la pile très
        lentement (`bois`). `retourner` (drapeau `retourne_restant`) MULTIPLIE la
        vitesse et LISSE les âges du contenu pendant `RETOURNE_DUREE` semaines.

        COLONISATION (⑤, §3.3) : un tas qui contient de la matière à digérer se fait
        coloniser par le réseau (`struct.colonisation → 1`, knob `COLONISATION_K`) ;
        elle DÉCLINE à vide (tas épuisé/épandu). La colonisation MODULE la vitesse de
        maturation (`mult ×= 1 + COLONISATION_MATUR·colonisation` — voie fongique : la
        pile à bois mûrit SURTOUT par le champignon) et ENSEMENCE le champ `mycelium`
        au plot d'ancrage (`COLONISATION_SEED·colonisation`) → le tas vivant rayonne
        du réseau, et la faune fongivore ④ (`lombric` via `_mycelium_signal`) + les
        carpophores s'y installent (§3.4, le bac est ENFIN habité, par le MÊME patron
        qu'④, sans terme de faune neuf).

        Hors la colonisation, aucun champ du sol n'est touché (philo #2) : la
        maturation reste confinée à la structure ; c'est `epandre` (phase C) qui
        restitue au sol. **No-op STRICT si `structures == []`** (invariant golden ⑤ :
        boucle vide → zéro écriture, le smoke/population ne posent aucune structure).
        Déterministe : structures dans l'ordre d'insertion, contenu trié `TISSU_ORDER`,
        zéro RNG.
        """
        for struct in self.structures:
            # Colonisation fongique du tas (§3.3) : croît tant qu'il reste du contenu
            # à digérer (substrat humide riche en bois), décline à vide. Bornée [0,1].
            a_digerer = any(p.masse > 1e-9 for p in struct.contenu)
            if a_digerer:
                struct.colonisation += COLONISATION_K * (1.0 - struct.colonisation)
            else:
                struct.colonisation -= COLONISATION_K * struct.colonisation
            struct.colonisation = max(0.0, min(1.0, struct.colonisation))
            # Le tas colonisé ensemence le sol autour (plot d'ancrage) → faune ④ +
            # carpophores s'installent (§3.4). add borné [0,1] par le GridField.
            if struct.colonisation > 0.0:
                r0, c0 = struct.plot
                self.mycelium.add(r0, c0, COLONISATION_SEED * struct.colonisation)

            base = MATUR_BAC if struct.kind == "bac" else MATUR_PILE
            retourne = struct.retourne_restant > 0.0
            mult = MATUR_RETOURNE_MULT if retourne else 1.0
            mult *= 1.0 + COLONISATION_MATUR * struct.colonisation   # voie fongique (§3.3)
            struct.contenu.sort(key=lambda p: TISSU_ORDER.index(p.tissu))
            survivors = []
            for p in struct.contenu:
                decay, humif, miner = TISSU[p.tissu]
                d = p.masse * decay * base * mult
                p.masse  -= d
                p.age_sem += 1.0
                struct.compost_mur += d * (humif + miner)   # le reste est respiré
                if p.masse > 1e-9:
                    survivors.append(p)
            struct.contenu = survivors
            if retourne:
                _lisser_ages(struct.contenu)
                struct.retourne_restant -= 1.0

    def add_necromass(self, r: int, c: int,
                      biomass: float, harvested: bool = False,
                      tissu: str = "herbace") -> float:
        """
        Ajoute de la nécromasse au plot lors d'une mort ou récolte.
        harvested=True : une fraction est exportée (récolte) → moins de retour sol.
        Retourne la quantité effectivement déposée.

        `tissu` (décompo·compost ②, kickoff §A.2) : la couche fraîche est typée par
        constitution. Défaut `herbace` (tiges molles, résidus de récolte) → compat
        bit-identique avec ① ; les appelants raffinent (`feuille` pour les caducs
        via `sim.effects.tissu_mort`). Le `bois` du squelette mort se déposera
        lentement par fragmentation (phase B), PAS ici (la mort ne dépose que mou).
        """
        # Récolte exporte BIOMASS_EXPORT, mort laisse tout sur place.
        # La nécromasse fraîche entre par la litière (cascade ensuite).
        export_fraction = BIOMASS_EXPORT if harvested else 0.0
        deposited = biomass * (1.0 - export_fraction)
        self.deposer_litiere(r, c, tissu, deposited)
        return deposited
