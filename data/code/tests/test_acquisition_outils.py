"""
SYMBIOSE — tests/test_acquisition_outils.py
Suite ciblée du tronçon ② « acquisition des moyens d'agir » : l'ATELIER et le
registre `OUTILS` (`sim/outils.py`) — CŒUR de la dette D82. On vérifie que
`acquerir_outil` POSE le marqueur `posseder_secateur` que RIEN ne posait, et que
la chaîne taille (`couper`→`tailler`) s'en trouve DÉVERROUILLÉE.
Spec : `docs/joueur/outils/conception_acquisition_outils.md` §B + kickoff
`sprints/joueur/outils/sprint_acquisition_outils/02_atelier_secateur.md`.

Propriétés exigées (« Tests ciblés » du kickoff) :
  A. ÉTAT INITIAL — `couper`/`tailler` VERROUILLÉS (chaîne morte, D82).
  B. OFFRE — l'Atelier présente `["secateur"]` (Vigueur seule, aucune maîtrise).
  C. ACQUISITION VALIDE — marqueur posé, `couper` ouvert, Vigueur débitée du
     `cout_vigueur` ; puis, une fois `couper` RÉALISÉ (voie action de la chaîne),
     `tailler` s'ouvre à son tour (`tailler` gate `("action", "couper")`, pas la
     seule ouverture — la coupe doit être PRATIQUÉE, `GESTE_UNLOCK`).
  D. FONDS INSUFFISANTS — refus, marqueur NON posé, chaîne toujours morte.
  E. IDEMPOTENCE — ré-acquérir un outil possédé ne re-débite pas.
  F. HORS OFFRE — outil inconnu → refus sans effet.

OUTILS INCARNÉS ④ (D149) : l'Atelier ne vend plus. `offre` = « au catalogue » ; le
sécateur est TROUVÉ au jardin (marqueur posé au ramassage) et les tuteurs CONSTRUITS
à l'Atelier (marqueur posé par `construire`) — ils sortent de l'offre. `acquerir_outil`
reste comme achat à livraison immédiate (obsolète) : C/D/E passent à la serpe, la
chaîne `couper`→`tailler` part du marqueur de ramassage, la vitrine H est vide.

Event-driven HORS TICK → déterminisme total, aucun RNG. La Vigueur est posée
directement (raccourci de test, comme test_magazine).

Usage (depuis data/code/) :
  python3 -m tests.test_acquisition_outils
"""
from sim import outils, vigueur
from sim.actions import deblocage

_results = []


def check(name, cond, detail=""):
    _results.append((name, bool(cond)))
    flag = "✅" if cond else "❌"
    print(f"  {flag} {name}" + (f" — {detail}" if detail else ""))


P = "joueur_test"
COUT = outils.OUTILS["serpe"]["cout_vigueur"]   # ④ : la serpe remplace le sécateur


def _gs(vig: float):
    """game_state jouet minimal : une tranche Vigueur amorcée, pas de tick."""
    gs = {}
    st = vigueur.ensure_player(gs, P)
    st["courante"] = vig
    return gs


# ---------------------------------------------------------------------------
# A. État initial : couper/tailler verrouillés (chaîne morte, D82)
# ---------------------------------------------------------------------------

def test_etat_initial_verrouille():
    print("\n[②A] état initial — chaîne taille MORTE (D82)")
    gs = _gs(100.0)
    check("couper verrouillé au départ",
          not deblocage.est_debloque(gs, P, "couper"))
    check("tailler verrouillé au départ",
          not deblocage.est_debloque(gs, P, "tailler"))
    ouverts = deblocage.gestes_debloques(gs, P)
    check("couper/tailler absents de la palette ouverte",
          "couper" not in ouverts and "tailler" not in ouverts, f"{ouverts}")


# ---------------------------------------------------------------------------
# B. Offre : l'Atelier présente le sécateur (Vigueur seule)
# ---------------------------------------------------------------------------

def test_offre():
    print("\n[②B] offre de l'Atelier — sécateur, aucune maîtrise requise")
    gs = _gs(0.0)   # même sans Vigueur, l'offre est présentée (le paiement échoue après)
    offre = outils.offre_outils(gs, P)
    # Le registre GRANDIT avec les sprints (PÉRIPHÉRIE ④ y a ajouté serpe/hache/pioche)
    # → on n'assertion plus une liste figée, mais l'invariant : le sécateur y est, et
    # l'offre est exactement l'ensemble des outils marqués `offre` (ordre du registre).
    check("le sécateur n'est plus offert (trouvé au jardin, ④)",
          "secateur" not in offre and "serpe" in offre, f"{offre}")
    # FENÊTRE MÉTÉO ③ : un outil à porte `requiert` (la girouette) n'est présenté
    # qu'une fois sa condition remplie — absent ici, joueur vierge.
    check("offre = les outils marqués `offre` sans porte `requiert`, ordre du registre",
          offre == [o for o, spec in outils.OUTILS.items()
                    if spec.get("offre") and "requiert" not in spec])


# ---------------------------------------------------------------------------
# C. Acquisition valide : marqueur posé, chaîne ouverte, Vigueur débitée
# ---------------------------------------------------------------------------

def test_acquisition_valide():
    print("\n[②C] acquisition valide — serpe → receper ; sécateur trouvé → couper → tailler")
    gs = _gs(100.0)
    ok = outils.acquerir_outil(gs, P, "serpe")
    check("acquisition réussie (Vigueur suffisante)", ok)
    check("Vigueur débitée du cout_vigueur",
          vigueur.ensure_player(gs, P)["courante"] == 100.0 - COUT,
          f"courante={vigueur.ensure_player(gs, P)['courante']} (coût {COUT})")
    check("receper DÉVERROUILLÉ par l'acquisition", deblocage.est_debloque(gs, P, "receper"))
    # ④ : le sécateur se TROUVE ; son ramassage pose le marqueur (`outils_objets.saisir`).
    deblocage.marquer_action(gs, P, "posseder_secateur")
    deblocage.evaluer_deblocages(gs, P)
    check("couper DÉVERROUILLÉ par le sécateur ramassé", deblocage.est_debloque(gs, P, "couper"))
    check("tailler ENCORE fermé (attend une coupe PRATIQUÉE)",
          not deblocage.est_debloque(gs, P, "tailler"))
    # Voie action de la chaîne : PRATIQUER `couper` ouvre `tailler`
    # (`GESTE_UNLOCK["tailler"] = [("action", "couper")]`). C'est le pont qui
    # marque l'action après un `couper` réussi ; on le simule ici.
    deblocage.marquer_action(gs, P, "couper")
    deblocage.evaluer_deblocages(gs, P)
    check("tailler DÉVERROUILLÉ après une coupe pratiquée",
          deblocage.est_debloque(gs, P, "tailler"))


# ---------------------------------------------------------------------------
# D. Fonds insuffisants : refus, marqueur NON posé, chaîne morte
# ---------------------------------------------------------------------------

def test_fonds_insuffisants():
    print("\n[②D] Vigueur insuffisante — refus, chaîne toujours morte")
    gs = _gs(COUT - 1.0)   # juste en-dessous du coût
    ok = outils.acquerir_outil(gs, P, "serpe")
    check("acquisition REFUSÉE (fonds insuffisants)", not ok)
    check("receper toujours verrouillé",
          not deblocage.est_debloque(gs, P, "receper"))


# ---------------------------------------------------------------------------
# E. Idempotence : ré-acquérir un outil possédé ne re-débite pas
# ---------------------------------------------------------------------------

def test_idempotence():
    print("\n[②E] idempotence — pas de seconde dépense")
    gs = _gs(100.0)
    outils.acquerir_outil(gs, P, "serpe")
    apres_1 = vigueur.ensure_player(gs, P)["courante"]
    ok2 = outils.acquerir_outil(gs, P, "serpe")
    apres_2 = vigueur.ensure_player(gs, P)["courante"]
    check("2e acquisition refusée (déjà possédé)", not ok2)
    check("aucune seconde dépense", apres_2 == apres_1,
          f"{apres_1} → {apres_2}")


# ---------------------------------------------------------------------------
# F. Hors offre : outil inconnu → refus sans effet
# ---------------------------------------------------------------------------

def test_hors_offre():
    print("\n[②F] outil inconnu — refus sans effet")
    gs = _gs(100.0)
    # (Le greffoir servait d'exemple d'outil absent ; il est vendu depuis le sprint
    # ACCÈS AUX GESTES ② → on prend un nom qui n'entrera pas au registre.)
    ok = outils.acquerir_outil(gs, P, "tondeuse")   # pas au registre
    check("acquisition d'un outil inconnu refusée", not ok)
    check("aucune Vigueur débitée",
          vigueur.ensure_player(gs, P)["courante"] == 100.0)


# ---------------------------------------------------------------------------
# G. Outils des PORTES de technique (sprint ACCÈS AUX GESTES ②)
# ---------------------------------------------------------------------------

def test_outils_des_portes():
    print("\n[②G] outils des portes — l'achat découvre la technique et ouvre ses gestes")
    from sim import maitrise as M
    for outil in ("broyeur", "pots", "greffoir", "voile"):
        check(f"{outil} est offert, payable sur la Vigueur de base",
              outil in outils.offre_outils({}, P)
              and outils.OUTILS[outil]["cout_vigueur"] <= vigueur.MAX_BASE)
    # Chaîne complète du palissage — la fermeture de D133 (`poser_perchoir` ne
    # s'ouvrait jamais) : tuteurs → poser_tuteur → (pose) → palisser + poser_perchoir.
    check("les tuteurs ne sont plus offerts (construits à l'Atelier, ④)",
          "tuteurs" not in outils.offre_outils({}, P))
    gs = _gs(100.0)
    # ④ : `construire tuteurs` pose ce marqueur puis réévalue (sim/atelier_construire).
    deblocage.marquer_action(gs, P, "posseder_tuteurs")
    deblocage.evaluer_deblocages(gs, P)
    check("la technique palissage est découverte", M.palier(gs, P, "palissage") == 1)
    check("poser_tuteur, poser_treillis, poser_pergola ouverts",
          all(deblocage.est_debloque(gs, P, v)
              for v in ("poser_tuteur", "poser_treillis", "poser_pergola")))
    check("palisser et poser_perchoir encore fermés (aucun tuteur posé)",
          not deblocage.est_debloque(gs, P, "palisser")
          and not deblocage.est_debloque(gs, P, "poser_perchoir"))
    deblocage.marquer_action(gs, P, "poser_tuteur")      # le pont marque la pose réussie
    nouveaux = deblocage.evaluer_deblocages(gs, P)
    check("après la pose : palisser et poser_perchoir s'ouvrent (D133)",
          nouveaux == ["palisser", "poser_perchoir"], f"{nouveaux}")
    # Les autres portes d'Atelier.
    gs = _gs(100.0)
    outils.acquerir_outil(gs, P, "broyeur")
    check("broyeur → broyer", deblocage.est_debloque(gs, P, "broyer"))
    gs = _gs(100.0)
    outils.acquerir_outil(gs, P, "pots")
    check("pots → poser_pot et poser_bac_culture",
          deblocage.est_debloque(gs, P, "poser_pot")
          and deblocage.est_debloque(gs, P, "poser_bac_culture"))
    gs = _gs(100.0)
    outils.acquerir_outil(gs, P, "voile")
    check("voile → les trois couvertures",
          all(deblocage.est_debloque(gs, P, v)
              for v in ("poser_voile", "poser_cloche", "poser_ombriere")))
    gs = _gs(100.0)
    outils.acquerir_outil(gs, P, "greffoir")
    check("greffoir SEUL → greffer reste fermé (il manque la lettre)",
          not deblocage.est_debloque(gs, P, "greffer"))


def test_possession_vitrine():
    print("\n[②H] vitrine de l'Atelier — vide depuis outils incarnés ④")
    from tools.simserver.voix import VoixMixin

    class _Moteur:
        game_state = None

    srv = VoixMixin()
    srv.engine = _Moteur()
    gs = _gs(100.0)
    gs["current_player"] = P
    srv.engine.game_state = gs
    check("l'Atelier ne vend plus rien (on commande au catalogue)",
          srv.cmd_atelier({}) == {"ok": True, "outils": [], "materiaux": []})


if __name__ == "__main__":
    print("=" * 60)
    print("SYMBIOSE — Acquisition des outils (Atelier, D82 ②)")
    print("=" * 60)
    test_etat_initial_verrouille()
    test_offre()
    test_acquisition_valide()
    test_fonds_insuffisants()
    test_idempotence()
    test_hors_offre()
    test_outils_des_portes()
    test_possession_vitrine()

    print("\n" + "=" * 60)
    passed = sum(1 for _, ok in _results if ok)
    total = len(_results)
    print(f"RÉSULTAT : {passed}/{total} vérifications passées")
    print("=" * 60)
    raise SystemExit(0 if passed == total else 1)
