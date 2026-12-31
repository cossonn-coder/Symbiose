// SYMBIOSE — WorldView.Controls.cs (partial de WorldView, SS⑥ refactor global)
// Les ENTRÉES clavier/souris (bindings provisoires — les vrais boutons = sprint
// UI) et les bascules d'état qu'elles déclenchent : phase (Espace), mode de
// simulation (M), étiquettes (F3), maison transparente (H), ombres (O), vie
// macro (I). Le zoom/rotation va à la caméra, les gestes 1..8 aux actions, la
// heatmap au HUD — _UnhandledInput ne fait qu'aiguiller (partial = même classe).

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private bool _houseGhost;             // maison transparente (H)
		// Overlay debug LOD des émetteurs d'ombre (D67, F9) : quand ON, les plantes
		// NON-émettrices (semis sous-seuil que le LOD écarte des boucles d'ombre) se
		// teintent — on VOIT qui le LOD retire. Statique : PlantRenderer.ApplyLodTint
		// le lit sans référence au nœud parent. OFF par défaut (« affichage technique »).
		public static bool LodDebugOn { get; private set; }
		private const int DebugSkipWeeks = 10; // touche T : semaines sautées d'un coup (debug)

		// -------------------------------------------------------------------
		// BOUCLE HYBRIDE — entrées (tranche 3)
		// -------------------------------------------------------------------

		public override void _UnhandledInput(InputEvent ev)
		{
			// Écran de sélection (⑤) : aucune commande monde tant que la sim n'est
			// pas lancée (le menu consomme ses propres clics via _gui_input).
			if (!_started) return;
			// La main (GESTES DE MAIN ③) : le RELÂCHER du clic gauche tranche pincer / tirer /
			// annulé (WorldView.Main.cs). Les autres relâchers ne servent à rien ici.
			if (ev is InputEventMouseButton rel && !rel.Pressed)
			{
				if (rel.ButtonIndex == MouseButton.Left) RelacherMain();
				return;
			}

			// Clavier provisoire (les vrais bindings/boutons = sprint UI) :
			// Espace = saison/pause ; PageUp/PageDown = pivoter la vue (touches
			// univoques en AZERTY).
			if (ev is InputEventKey k && k.Pressed && !k.Echo)
			{
				// SLOTS de la palette (T1) en PhysicalKeycode (POSITION de la touche, pas son
				// étiquette) : en AZERTY la rangée des chiffres non-shiftée émet
				// &é"'(-è_ comme Keycode — le code physique, lui, reste Key1..8
				// quel que soit le layout. 📖 C'est la différence scancode/keysym.
				if (k.PhysicalKeycode >= Key.Key1 && k.PhysicalKeycode <= Key.Key9)
				{
					SelectSlot((int)(k.PhysicalKeycode - Key.Key1));
					return;
				}
				if (k.PhysicalKeycode == Key.Key0) { SelectSlot(9); return; }
				// Échap (T2, item 5, D4) : retour à l'accueil, avec PRÉCÉDENCE. Si un
				// panneau de consultation (Carnet/Encyclopédie/… ou Automate) est
				// ouvert, Échap le ferme d'abord et s'arrête là ; sinon il recharge la
				// scène → _ExitTree ferme proprement le pont, re-_Ready reconstruit le
				// sélecteur (nouveau choix de monde). Le garde `_started` en tête de
				// méthode assure qu'on ne recharge pas pendant l'écran de sélection.
				if (k.Keycode == Key.Escape)
				{
					// Précédence : le panneau Paramètres en jeu (touche X) se ferme
					// d'abord. Puis (T3 s'insère AVANT la consultation) le dossier de
					// plante debug se ferme d'abord, puis un panneau de consultation,
					// et seulement sinon → retour à l'accueil.
					if (AnnulerMain())
					{ }   // un pincer/tirer en cours lâche d'abord, sans rien envoyer (GESTES DE MAIN ③)
					else if (AnnulerPoseAtelier())
					{ }   // la pose fantôme de l'Atelier s'annule (ATELIER BÂTI ③, WorldView.PoseAtelier.cs)
					else if (AnnulerPoseTonne())
					{ }   // la pose d'une tonne attendra (TONNE À EAU ②, WorldView.PoseTonne.cs)
					else if (LacherObjetEnMain())
					{ }   // un objet en main se repose d'abord (GESTES LISIBLES ④)
					else if (FermerTiroirSiOuvert())
					{ }   // le tiroir des gestes se ferme ensuite (WorldView.Tiroir.cs)
					else if (ParametresJeuOuvert)
						FermerParametresJeu();
					else if (_dossier != null && IsInstanceValid(_dossier))
						FermerDossier();
					else if (_consultation != null && IsInstanceValid(_consultation))
						_consultation.Fermer();
					else
					{
						GD.Print("[WorldView] Échap → retour à l'accueil (rechargement).");
						GetTree().ReloadCurrentScene();
					}
					return;
				}
				// Tab = slot suivant : UNE touche cycle les slots OCCUPÉS (retour
				// F5 Nico). Plus robuste que les chiffres pour atteindre les
				// derniers gestes ; le HUD montre toujours le geste courant.
				if (k.Keycode == Key.Tab) { CycleSlots(+1); return; }
				switch (k.Keycode)
				{
					case Key.Space:    TogglePhase();  break;
					// (Graine, substrat, paillis — ex-touches S, B, N — n'ont plus de touche :
					//  ces choix se cliquent dans la rangée de réglages, WorldView.Reglages.cs.)
					case Key.Q:        BasculerTiroir(); break; // tiroir des gestes (tous, par familles)
					// Monde anti-horaire = la CAMÉRA orbite vers la droite
					// (ressenti validé par Nico au 1er F5 t4).
					case Key.Pageup:   RotateView(+1); break;
					case Key.Pagedown: RotateView(-1); break;
					case Key.M:        CycleSimMode();    break;
					case Key.F1:       CycleHudText();    break;   // cycle texte HUD : Jeu → Nu → Aide (T4, item 6)
					case Key.F2:       ToggleInspectMode(); break; // dossier de plante debug (T3)
					case Key.F3:   // Maj+F3 = info-bulle technique (⑦, comme F6)
						if (k.ShiftPressed) ToggleInfoTechnique();
						else ToggleLabels();
						break;
					case Key.F4:
						if (k.ShiftPressed) CycleCouches();   // bascule de couches (Couches.cs)
						else TogglePerf();
						break;
					case Key.C:   // C = rapport perf ; Maj+C = la partie en deux pages (RapportPartie.cs)
						if (k.ShiftPressed) CopierPartie();
						else CopyPerfReport();
						break;
					case Key.Z:        CopierRapportZoom(); break; // à-coups de zoom (RapportPartie.cs)
					case Key.S:        PhotographierEcran(); break; // photo de l'écran, envoyée à Claude (PhotoEcran.cs)
					// E = banc d'étalonnage perf (PERF VUE ①) ; Maj+E = banc ACCÉLÉRÉ
					// (×8, continu 3 s/semaine — PLANTE ASSEMBLÉE ③). Re-E = abandon.
					case Key.E:        ToggleEtalonnage(k.ShiftPressed); break;
					case Key.H:   // Maj+H = arbres pâlis, pour voir dessous (D208)
						if (k.ShiftPressed) ToggleArbresPales();
						else ToggleHouseGhost();
						break;
					case Key.O:   // Maj+O = liseré du vivant avant/après (RETOURS F5 SPLATS ③)
						if (k.ShiftPressed) Lisere.Basculer();
						else ToggleShadows();
						break;
					case Key.X:        ToggleParametresJeu(); break;  // panneau Paramètres en jeu
					case Key.I:        ToggleMacroLife(); break;
					case Key.F6:
						if (k.ShiftPressed) CycleField();
						else ToggleFieldOverlay();
						break;
					case Key.F7:       ToggleSoilTemp();   break;
					case Key.F9:   // LOD émetteurs d'ombre (D67) ; Maj+F9 = arc de force de la main (debug, D165 ③)
						if (k.ShiftPressed) BasculerArcForce();
						else ToggleLodDebug();
						break;
					case Key.F10:   // banc décor (lisibilité décor T4) ; Maj+F10 = DEBUG lettre de Gaston / perches (ATELIER BÂTI ③)
						if (k.ShiftPressed) DebugGaston();
						else _decorLayer?.ToggleBanc();
						break;
					case Key.F11:   // Maj+F11 = pièces splat ×4→×32 avant/après (PRÉCUISSON SPLATS ④)
						if (k.ShiftPressed) { PlantRenderer.BasculerSplats(); DecorLayer.BasculerSplats(); BasculerTapis(); BasculerIcones(); }   // + lisière (LISIÈRE ①), sol (SOL EN SPLATS ③), icônes (ICÔNES EN SPLATS ①)
						else PaletteIndexee.Basculer();
						break;  // palette indexée avant/après (CASSÉ À L'ÉCRAN ③ ; ex-palette SNES)
					case Key.F12:      ToggleDefile();    break;  // défilé météo « jardin vivant » (T5)
					case Key.G:        ToggleGenesHover(); break;  // survol gènes debug (diversité fondatrice ③)
					case Key.L:        TogglePlanche();   break;  // planche des paliers ×0,5→×32 (D106 T7)
					// Macros de gestes (⑤, palette perso) : K enregistrait une séquence,
					// J armait son rejeu. DÉBRANCHÉ le 2026-11 (R8 de la refonte de la
					// palette : Nico ne s'en sert pas). Le code reste entier —
					// WorldView.Macros.cs et sim/actions/palette.py — il suffit de rétablir
					// ces deux lignes :
					//   case Key.K:        ToggleMacroRecord(); break;
					//   case Key.J:        ArmerMacro();        break;
					// --- Raccourcis DEBUG voix (pont 0.5.12) : forcer la maîtrise
					//     pour tester magazine/pages/carnet sans jouer. LETTRES libres
					//     (⚠️ F5=Run, F8=Stop sont réservés par l'éditeur Godot et
					//     ferment/relancent le jeu — retour F5 Nico). ---
					case Key.P:   // Palier 3 ; Maj+P = fenêtre + girouette + anémomètre (FENÊTRE MÉTÉO ⑥)
						DebugMaitrise(k.ShiftPressed ? "instruments_meteo" : "palier3");
						break;
					case Key.V:        DebugMaitrise("observer_tout"); break;  // Voir tout
					case Key.R:        DebugMaitrise("reset");         break;  // Reset maîtrise
					case Key.U:        DebugPsilocybe();               break;  // champignon psilocybe au plot visé (D112 ②)
					// T = « temps » : sauter DebugSkipWeeks semaines d'un coup (debug).
					case Key.T:        SkipWeeks(DebugSkipWeeks);     break;
					// A = jardinier automate F5 (⑥) : brancher/débrancher l'automate
					// (panneau journal/impasses + onglet objectifs). Maj+A = pousser
					// un objectif démo (récolter 5 tomate) pour valider l'onglet.
					case Key.A:
						if (k.ShiftPressed) InjecterObjectifDemo();
						else ToggleAutomate();
						break;
					// B = MODE TESTEUR (gestes lisibles ⑤) : déroule le plan de test du
					// banc monté, geste par geste, comme des clics (WorldView.Testeur.cs).
					case Key.B:        LancerTesteur();                break;
					// F = filtre du log automate (⑤) : cycle la catégorie focus ;
					// Maj+F la (dé)coche. Inerte tant que l'automate n'est pas branché.
					case Key.F:
						if (k.ShiftPressed) ToggleAutomateCat();
						else CycleAutomateCat();
						break;
				}
			}
			// Molette = paliers de zoom (décision Nico 2026-06-10 : molette,
			// pas de touches). Clic gauche = exécuter le geste courant (volet B).
			else if (ev is InputEventMouseButton mb && mb.Pressed)
			{
				// Planche L active : la molette garde la plante verrouillée au centre.
				// Ctrl+molette (palette & tiroir ③) : fait défiler le GESTE ACTIF parmi
				// les cases occupées de la barre, sans zoomer. Molette vers le bas =
				// case suivante (la barre est verticale : on « descend » dedans).
				if (mb.CtrlPressed && (mb.ButtonIndex == MouseButton.WheelUp
									   || mb.ButtonIndex == MouseButton.WheelDown))
				{
					CycleSlots(mb.ButtonIndex == MouseButton.WheelDown ? +1 : -1);
					return;
				}
				// Maj+molette pendant la pose de l'Atelier : tourner sa façade (WorldView.PoseAtelier.cs).
				if (mb.ShiftPressed && (mb.ButtonIndex == MouseButton.WheelUp || mb.ButtonIndex == MouseButton.WheelDown)
					&& TournerPoseAtelier(mb.ButtonIndex == MouseButton.WheelDown ? +1 : -1))
					return;
				if (mb.ButtonIndex == MouseButton.WheelUp)
				{ if (PlancheActive) PlancheMolette(+1); else StepZoom(+1); }
				if (mb.ButtonIndex == MouseButton.WheelDown)
				{ if (PlancheActive) PlancheMolette(-1); else StepZoom(-1); }
				// Clic droit : repose l'objet en main (GESTES LISIBLES ④), sinon rien.
				// Inventaire ② : il annule d'abord une pose d'outil en attente (WorldView.Inventaire.cs).
				// FINITIONS INVENTAIRE ① (D4) : sinon il DÉSARME (main gantée, l'outil reste porté).
				if (mb.ButtonIndex == MouseButton.Right && (AnnulerMain() || AnnulerPoseAtelier() || AnnulerPoseTonne() || AnnulerPoseOutil() || LacherObjetEnMain() || DesarmerGeste())) return;
				if (mb.ButtonIndex == MouseButton.Left)
				{
					// Tiroir ouvert : un clic AILLEURS (ceux du tiroir n'arrivent pas
					// ici) ne fait que le fermer — il n'agit pas sur le jardin.
					if (FermerTiroirSiOuvert()) return;
					TapCurseur();   // la main « tape » : signal du clic (jardin vivant T1)
					var canvas = WorldMouseCanvas();
					// Mode inspection (T3, touche F2) : le clic ouvre le dossier de la
					// plante pointée (ou referme) au lieu d'agir — priorité sur tout.
					if (InspecterAuClic(canvas))
						return;
					// Macro armée (⑤, touche J) : le clic capture le point et enfile
					// le rejeu — priorité sur tout le reste (ni hub, ni geste simple).
					if (LancerMacroSiArmee(canvas, mb.ShiftPressed))
						return;
					// Priorité de clic plante > maison : cliquer le corps visible d'une
					// plante exécute le geste, jamais le hub — même si la maison est
					// devant/derrière la plante. Le hub ne s'ouvre que sur un clic maison
					// SANS plante sous le curseur.
					// Idem pot > maison quand un geste de pot est armé (pot posé au pied
					// d'une façade ; les godets DANS la maison passent par l'onglet
					// « Semis intérieur » depuis D148 — WorldView.SemisInterieur.cs).
					// Outils incarnés ⑦ : la boîte aux lettres (colis + Courrier) et un outil
					// posé au jardin (le saisir) passent avant le geste (WorldView.Boite/.Outils.cs).
					// Inventaire ② : « Poser au sol » attend ce clic pour le point (avant tout).
					// Appentis visible ② : un clic sur l'appentis ouvre sa pièce (WorldView.Appentis.cs).
					// ABRI DE JARDIN ② : un clic sur l'abri à outils ouvre sa pièce (WorldView.Abri.cs).
					// RELIQUATS INVENTAIRE ① (R2) : un outil posé ne capte le clic que MAINS LIBRES ; boîte
					// et abri s'ouvrent même outil en main (Nico 2026-12-18, WorldView.ObjetsCliquables.cs).
					// ATELIER BÂTI ③ : la pose fantôme armée prend le clic ; sinon un clic sur le bâtiment ouvre sa pièce (chantier : l'onglet Atelier).
					// EAU DE L'ARROSOIR ② : puits et eau de la rivière remplissent l'arrosoir (WorldView.EauArrosoir.cs).
					// TONNE À EAU ② : la pose armée prend le clic ; sinon une tonne remplit ou ouvre son menu (WorldView.Tonne.cs).
					if (ClicPoseAtelier() || ClicPoseTonne(canvas) || ClicPoseOutil(canvas) || ClicSurBoite(canvas) || ClicSurOutil(canvas)
						|| ClicSurPuits(canvas) || ClicSurTonne(canvas) || ClicSurAppentis(canvas) || ClicSurAbri(canvas) || ClicSurAtelier(canvas) || ClicSurRiviere(canvas))
						return;
					if (!PointeUnePlante(canvas) && !PointeUnPot(canvas) && ClicSurMaison(canvas))
						OuvrirConsultation("Carnet");
					else if (!DebuterMain(canvas))   // la main armée : pincer / tirer au relâcher (Main.cs)
						TryAction(canvas, mb.ShiftPressed);
				}
			}
		}

		/// <summary>Une plante est-elle sous le curseur (corps visible) ? Sert la
		/// priorité de clic plante > maison. ~500 nœuds, balayage linéaire.</summary>
		private bool PointeUnePlante(Vector2 canvasMouse)
		{
			foreach (var node in _plantNodes.Values)
				if (IsInstanceValid(node) && node.Visible
					&& node.ContientCurseur(canvasMouse))
					return true;
			return false;
		}

		private void TogglePhase()
		{
			// Un print par appui : si RIEN n'apparaît en console en tapant
			// Espace, c'est que l'input ne parvient pas au jeu (focus).
			switch (_phase)
			{
				case Phase.Planification:
					_timeAccum = 0f;
					SetPhase(Phase.Saison);
					GD.Print("[WorldView] Espace → saison lancée.");
					break;
				case Phase.Saison:
					SetPhase(Phase.Pause);
					GD.Print("[WorldView] Espace → pause.");
					break;
				case Phase.Pause:
					SetPhase(Phase.Saison);
					GD.Print("[WorldView] Espace → reprise.");
					break;
			}
		}

		private void SetPhase(Phase phase)
		{
			_phase = phase;
			UpdateClock();
		}

		private void CycleSimMode()
		{
			_simMode = (SimMode)(((int)_simMode + 1) % 3);
			GD.Print($"[WorldView] M → mode simulation : {_simMode}.");
			UpdateClock();
		}

		private void ToggleLabels()
		{
			// Cycle Survol → Toutes → Aucune. L'affichage est entièrement géré
			// chaque frame par UpdatePlantLabels (WorldView.Etiquettes.cs) selon
			// ce mode — rien à basculer ici, juste l'état.
			_labelMode = (LabelMode)(((int)_labelMode + 1) % 3);
			GD.Print($"[WorldView] F3 → étiquettes : {_labelMode}.");
		}

		private void ToggleHouseGhost()
		{
			_houseGhost = !_houseGhost;
			ApplyHouseGhost();
			GD.Print($"[WorldView] H → maison {(_houseGhost ? "transparente" : "opaque")}.");
		}

		/// <summary>Les arbres sont pâlis (Maj+H) : lu par chaque PlantRenderer.</summary>
		public static bool ArbresPales { get; private set; }

		// Tous les arbres d'un coup ; un nouvel appui les remet (D208, Nico 2026-12-30).
		private void ToggleArbresPales()
		{
			ArbresPales = !ArbresPales;
			foreach (var node in _plantNodes.Values) node.ApplyLodTint();
			GD.Print($"[WorldView] Maj+H → arbres {(ArbresPales ? "pâlis" : "opaques")}.");
		}

		private void ToggleShadows()
		{
			ShadowsOn = !ShadowsOn;
			if (_houseShadow != null) _houseShadow.Visible = ShadowsOn;
			// Re-dessiner le lot d'ombres : OFF → _Draw vide l'efface ;
			// ON → repartir d'un soleil « sale » force le recalcul immédiat.
			_lastSunH = float.NaN;
			_soleilCuitPose = false;   // soleil fixe (⑤) : re-projeter la maison aussi
			PlantShadow.MarquerSale();
			GD.Print($"[WorldView] O → ombres {(ShadowsOn ? "ON" : "OFF")}.");
		}

		// Touche I (correctif t6·B2, demande Nico F5) : montre/cache la vie
		// macro. Visible=false court-circuite _Process ET le dessin (coût nul) ;
		// les données continuent de suivre les snapshots — rallumer est gratuit.
		private void ToggleMacroLife()
		{
			if (_macroLife == null) return;
			_macroLife.Visible = !_macroLife.Visible;
			GD.Print($"[WorldView] I → vie macro {(_macroLife.Visible ? "ON" : "OFF")}.");
		}

		// Touche F9 (LOD émetteurs d'ombre, D67) : teinte les plantes NON-émettrices
		// (semis sous-seuil écartés des boucles d'ombre par le LOD). On rebalaie tous
		// les nœuds pour (re)poser/retirer la teinte — coût trivial (~150 nœuds, un
		// SelfModulate chacun). « Affichage technique déconseillé en découverte »,
		// même esprit que les heatmaps F6/F7 (philo #5).
		private void ToggleLodDebug()
		{
			LodDebugOn = !LodDebugOn;
			foreach (var node in _plantNodes.Values) node.ApplyLodTint();
			GD.Print($"[WorldView] F9 → overlay LOD émetteurs {(LodDebugOn ? "ON" : "OFF")}.");
		}

		// Modulate = teinte × alpha appliquée au nœud ET ses enfants : un seul
		// réglage rend les 5 polygones de la maison fantomatiques. L'ombre
		// portée n'est PAS affectée (elle vit dans _ground) : une maison
		// transparente ombre toujours — c'est le moteur qui décide, pas la vue.
		// D112 ② (n) : la lisière CÔTÉ CAMÉRA (DecorDevant) masque elle aussi le
		// jardin → même opacité, même touche.
		private void ApplyHouseGhost()
		{
			float alpha = _houseGhost ? 0.15f : 1f;
			if (_house != null)
				_house.Modulate = new Color(1f, 1f, 1f, alpha);
			_decorLayer?.SetDevantAlpha(alpha);
		}

		// --- Raccourcis DEBUG (retour F5 voix, pont 0.5.12) --------------------

		// F8/F9/F10 : force la maîtrise via le pont (palier3 / observer_tout /
		// reset) pour tester magazine/pages/carnet sans jouer jusqu'au palier 3.
		// Les panneaux de voix se rafraîchissent à leur prochaine ouverture.
		private void DebugMaitrise(string op)
		{
			if (_bridge == null) return;
			var resp = _bridge.Debug(op);
			if (op == "instruments_meteo") AppliquerInstruments(resp);   // montrés sans attendre la semaine (⑥)
			// Reset : vider aussi la dédup de survol, sinon les espèces déjà
			// survolées ne se ré-observeraient plus (encyclopédie muette au survol).
			if (op == "reset") { _especesObservees.Clear(); _signesObserves.Clear(); _especesMacroObservees.Clear(); }
			RelireAppris();   // l'info-bulle nomme tout de suite ce qui vient d'être appris (⑦)
			GD.Print($"[WorldView] DEBUG maîtrise : {op}.");
		}

		// Touche T : avance N semaines d'un coup, SYNCHRONE (petit gel assumé ~N
		// ticks) — uniquement si le pipe est libre (pas de step/action en vol),
		// pour ne pas court-circuiter la boucle async. Applique le dernier snapshot.
		private void SkipWeeks(int n)
		{
			if (!PipeFree) { GD.Print("[WorldView] skip ignoré (pipe occupé)."); return; }
			GDict snap = null;
			for (int i = 0; i < n; i++)
			{
				snap = _bridge.StepWeek();
				if (snap == null) { GD.PrintErr("[WorldView] skip interrompu (step nul)."); break; }
			}
			if (snap != null)
			{
				ApplySnapshot(snap, fade: false);
				GD.Print($"[WorldView] DEBUG saut de {n} semaines.");
			}
		}
	}
}
