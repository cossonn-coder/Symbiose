// SYMBIOSE — WorldView.Main.cs (partial de WorldView, sprint GESTES DE MAIN ③, D165 sprint B)
// LA MAIN : une seule main, deux mouvements (conception_bornes_outils.md §3.1). Quand le geste
// armé est `pincer` ou `tirer` (pont 0.6.40), le clic gauche ne part PAS par TryAction :
//   • clic BREF sans glisser            → `pincer`, la pointe survolée sert de point d'aimant ;
//   • clic MAINTENU + GLISSER, relâché  → `tirer`, force F = durée du maintien (plafonnée à 1),
//                                         cible saisie À L'APPUI (la branche sous la souris, sinon
//                                         la plante = son collet) ;
//   • maintenu puis relâché SANS glisser → annulé, rien n'est envoyé ; Échap / clic droit aussi.
// À l'appui, la vue SONDE la cible (`params.sonder`, lecture pure, 0 Vigueur) : si la main n'en
// viendra jamais à bout (`refus: "borne"`), le rouge clignote dès que le geste devient un tirer,
// et le relâcher n'envoie rien. La sonde ne part que si le tube est libre ; sinon le refus
// arrive avec la réponse du `tirer` (même clignotement, WorldView.RefusLame.cs).
//
// Philo #5 : aucun chiffre ni barre en jeu. L'ARC de force autour du curseur est DEBUG
// (Maj+F9, comme F9 = LOD debug). Points d'accroche pour ④ (main 5 états + tension de la
// plante, en splats) : `EtatForceMain` (0-4, −1 = main au repos), `ForceMain`, `MainSaisie`,
// `MainSegment`. En attendant ④, le REPLI est une teinte qui chauffe sur la plante saisie.
//
// Déterminisme (philo #3) : la durée est mesurée à l'horloge murale, mais F part comme ENTRÉE
// joueur (comme la position du clic) — même F, même cible → même résultat au moteur.
//
// 📖 Pédagogie Godot/C# : `InputEventMouseButton` arrive deux fois par clic, `Pressed = true`
// à l'appui puis `false` au relâcher. On mémorise l'appui ici, on tranche au relâcher.

using Godot;
using System.Threading.Tasks;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		// --- Placeholders F5 (ressenti seul, constantes nommées) ----------------------------
		private const float ForceDureePleineS = 1.2f;   // maintien qui donne F = 1
		private const float ForceCourbe = 1.0f;         // F = (t / durée pleine)^courbe ; >1 = démarrage lent
		private const float ClicBrefMaxS = 0.25f;       // au-delà, ce n'est plus un pincement
		private const float SeuilGlisserPx = 6f;        // px écran : en deçà, la main n'a pas glissé
		private const float ArcRayonPx = 22f;           // arc debug autour du curseur

		// --- État de la main pendant un clic ------------------------------------------------
		private bool _mainActive;
		private int _mainAppui;                // numéro de l'appui (écarte une sonde d'un appui passé)
		private ulong _mainT0Ms;
		private Vector2 _mainDepartPx;
		private bool _mainGlisse;
		private GDict _mainCible;              // target de `tirer` (segment = branche, absent = collet)
		private int _mainApex = -1;            // pointe allumée = point d'aimant de `pincer`
		private Task<GDict> _pendingSonde;     // sonde en vol (comptée dans PipeFree)
		private int _sondeAppui;
		private GDict _sondeRefus;             // résultat de sonde si `refus: "borne"`, sinon null
		private bool _sondeMontree;
		private float _mainResistance = -1f;   // fraction de force_max (≥ 1 = hors portée), −1 = inconnue

		/// <summary>Accroches ④ : plante et segment saisis (−1 = collet), force F ∈ [0, 1] et état
		/// 0-4 de la main qui se crispe (−1 hors d'un tirer).</summary>
		internal PlantRenderer MainSaisie { get; private set; }
		internal int MainSegment { get; private set; } = -1;
		internal float ForceMain { get; private set; }
		internal int EtatForceMain { get; private set; } = -1;
		/// <summary>Arc de force autour du curseur (debug, Maj+F9).</summary>
		public static bool ArcForceDebugOn { get; private set; }
		private Node2D _arcForce;

		private bool GesteMainArme =>
			_gesteIndex >= 0 && Gestes[_gesteIndex].Verb is "pincer" or "tirer";

		/// <summary>Appui gauche sur le jardin, la main armée : saisit la cible et lance la sonde.
		/// Faux si le geste armé n'est pas la main (le clic suit alors TryAction).</summary>
		private bool DebuterMain(Vector2 canvas)
		{
			if (!GesteMainArme || _world == null || _lastSnap == null) return false;
			AnnulerMain();
			int seg;
			PlantRenderer node = FindSegmentGlobal(canvas, out seg);
			if (node == null)
			{
				seg = -1;
				node = FindPlant(ScreenToWorld(canvas), PickRadiusCm) ?? FindPortSous(canvas);
			}
			if (node == null)
			{
				_lastActionMsg = "la main : aucune plante sous le clic";
				UpdateActionHud(); FlashActionLabel();
				return true;
			}
			_mainActive = true;
			_mainAppui++;
			_mainT0Ms = Time.GetTicksMsec();
			_mainDepartPx = _sourisPx;
			_mainGlisse = false;
			MainSaisie = node;
			MainSegment = seg;
			_mainApex = node.ApexPres(canvas);
			_mainCible = new GDict
			{
				["tile"] = node.GetMeta("tile"),
				["x_cm"] = node.GetMeta("lx"),
				["y_cm"] = node.GetMeta("ly"),
			};
			if (seg >= 0) _mainCible["segment"] = seg;
			_sondeRefus = null;
			_sondeMontree = false;
			_mainResistance = -1f;
			if (PipeFree && _bridge != null)
			{
				var cible = _mainCible.Duplicate();
				_sondeAppui = _mainAppui;
				_pendingSonde = Task.Run(() => _bridge.Action("tirer", cible, new GDict { ["sonder"] = true }));
			}
			return true;
		}

		/// <summary>Relâcher gauche : tranche pincer / tirer / annulé. Faux si aucune main en cours.</summary>
		private bool RelacherMain()
		{
			if (!_mainActive) return false;
			SuivreMain();
			float dureeS = (Time.GetTicksMsec() - _mainT0Ms) / 1000f;
			PlantRenderer node = MainSaisie;
			GDict cible = _mainCible;
			bool glisse = _mainGlisse;
			float force = ForceDe(dureeS);
			GDict refus = _sondeRefus;
			int apex = _mainApex;
			FinirMain();
			if (node == null || !IsInstanceValid(node)) return true;
			if (glisse)
			{
				if (refus != null)   // la sonde a déjà dit « hors de portée » : rien à envoyer
				{
					_lastActionMsg = refus["message"].AsString();
					UpdateActionHud();
					return true;
				}
				EnvoyerGesteMain("tirer", cible, new GDict { ["force"] = force }, node);
			}
			else if (dureeS <= ClicBrefMaxS)
			{
				var t = cible.Duplicate();
				t.Remove("segment");
				if (apex >= 0) t["segment"] = apex;   // la pointe allumée = point d'aimant
				EnvoyerGesteMain("pincer", t, new GDict(), node);
			}
			else GD.Print("[WorldView] main : maintenue sans glisser → annulé.");
			return true;
		}

		/// <summary>Échap / clic droit : la main lâche sans rien envoyer. Faux si rien à annuler.</summary>
		private bool AnnulerMain()
		{
			if (!_mainActive) return false;
			FinirMain();
			GD.Print("[WorldView] main : annulé.");
			return true;
		}

		private void FinirMain()
		{
			if (MainSaisie != null && IsInstanceValid(MainSaisie))
			{
				MainSaisie.Modulate = Colors.White;
				MainSaisie.HighlightSegment = -1;
			}
			_survolVersion++;   // le survol se recalcule (la pointe se rallume sous la souris)
			_mainActive = false;
			MainSaisie = null;
			MainSegment = -1;
			ForceMain = 0f;
			EtatForceMain = -1;
			_mainCible = null;
			_sondeRefus = null;
			_arcForce?.QueueRedraw();
		}

		// Queue de TryAction (même file d'une intention si le tube est occupé).
		private void EnvoyerGesteMain(string verb, GDict target, GDict prms, PlantRenderer node)
		{
			_macroLife?.Signal(ScreenToWorld(node.Position));
			if (!PipeFree)
			{
				_queuedIntent = (verb, target, prms, node);
				GD.Print($"[WorldView] pipe occupé — intention {verb} mémorisée.");
				return;
			}
			LaunchAction(verb, target, prms, node);
		}

		/// <summary>Chaque frame (_Process) : consomme la sonde, suit le glisser, charge la force,
		/// pose les accroches ④ et le repli (teinte), redessine l'arc debug.</summary>
		private void MajMain()
		{
			ConsommerSonde();
			if (!_mainActive) return;
			if (MainSaisie == null || !IsInstanceValid(MainSaisie)) { AnnulerMain(); return; }
			// Relâcher avalé ailleurs (au-dessus d'un panneau) : le bouton n'est plus tenu → on tranche.
			if (!Input.IsMouseButtonPressed(MouseButton.Left)) { RelacherMain(); return; }
			SuivreMain();
			float t = (Time.GetTicksMsec() - _mainT0Ms) / 1000f;
			bool tire = _mainGlisse || t > ClicBrefMaxS;   // ce n'est plus un pincement
			ForceMain = ForceDe(t);
			EtatForceMain = tire ? Mathf.Min(4, (int)(ForceMain * 5f)) : -1;
			if (tire && _sondeRefus != null && !_sondeMontree)
			{
				_sondeMontree = true;
				_lastActionMsg = _sondeRefus["message"].AsString();
				UpdateActionHud();
				ClignoterRefusBorne(_sondeRefus, MainSaisie);
				if (MainSegment < 0) RougirPlante(MainSaisie);   // collet : pas de branche à rougir
			}
			// REPLI en attendant ④ : la plante saisie « chauffe » avec l'effort (ni chiffre ni barre).
			if (tire && !_sondeMontree)
				MainSaisie.Modulate = Colors.White.Lerp(new Color(1.25f, 1.08f, 0.85f), EtatForceMain / 4f);
			AllumerMain(tire ? MainSegment : _mainApex);   // la pointe, puis la branche saisie
			if (ArcForceDebugOn) DessinerArcForce();
		}

		private static float ForceDe(float t) =>
			Mathf.Min(1f, Mathf.Pow(Mathf.Max(0f, t) / ForceDureePleineS, ForceCourbe));

		// Surbrillance pendant l'appui, même si la souris ne bouge pas (le survol, lui, ne se
		// recalcule qu'au mouvement). Le setter de HighlightSegment ne redessine qu'au changement.
		private void AllumerMain(int seg)
		{
			if (_highlightNode != null && _highlightNode != MainSaisie && IsInstanceValid(_highlightNode))
				_highlightNode.HighlightSegment = -1;
			_highlightNode = MainSaisie;
			MainSaisie.HighlightSegment = seg;
		}

		private void SuivreMain()
		{
			if (!_mainGlisse && _sourisPx.DistanceTo(_mainDepartPx) > SeuilGlisserPx) _mainGlisse = true;
		}

		private void ConsommerSonde()
		{
			if (_pendingSonde == null || !_pendingSonde.IsCompleted) return;
			var s = _pendingSonde;
			_pendingSonde = null;
			if (s.IsFaulted || s.Result == null || !_mainActive || _sondeAppui != _mainAppui) return;
			// Le snapshot joint n'est pas appliqué : une sonde ne change rien (le delta du pont
			// est recollé côté SimBridge, la semaine suivante reste cohérente).
			var res = s.Result["result"].AsGodotDictionary();
			if (res.ContainsKey("resistance") && res["resistance"].VariantType is Variant.Type.Float or Variant.Type.Int)
				_mainResistance = (float)res["resistance"].AsDouble();
			if (EstRefusDeBorne(res)) _sondeRefus = res;
		}

		private static void RougirPlante(PlantRenderer p)
		{
			p.Modulate = Palette16.Maitre[30];
			p.CreateTween().TweenProperty(p, "modulate", Colors.White, RefusLameDureeS);
		}

		// --- Arc de force (DEBUG seulement, Maj+F9) ------------------------------------------

		private void BasculerArcForce()
		{
			ArcForceDebugOn = !ArcForceDebugOn;
			if (_arcForce == null)
			{
				var couche = new CanvasLayer { Name = "ArcForceDebug", Layer = 20 };
				AddChild(couche);
				_arcForce = new Node2D();
				_arcForce.Draw += () => TracerArcForce(_arcForce);
				couche.AddChild(_arcForce);
			}
			_arcForce.Visible = ArcForceDebugOn;
			GD.Print($"[WorldView] Maj+F9 → arc de force debug {(ArcForceDebugOn ? "ON" : "OFF")}.");
		}

		private void DessinerArcForce()
		{
			if (_arcForce == null) return;
			_arcForce.Position = _sourisPx;
			_arcForce.QueueRedraw();
		}

		// Arc plein = F (sens horaire depuis midi) ; trait radial = résistance sondée de la cible
		// (≥ 1 = hors de portée : arc rouge). Uniquement pendant un tirer.
		private void TracerArcForce(Node2D n)
		{
			if (!_mainActive || EtatForceMain < 0) return;
			const float debut = -Mathf.Pi / 2f;
			n.DrawArc(Vector2.Zero, ArcRayonPx, debut, debut + Mathf.Tau, 48, new Color(1f, 1f, 1f, 0.25f), 2f);
			Color c = _mainResistance >= 1f ? Palette16.Maitre[30] : Palette16.MaitreJaune;
			if (ForceMain > 0f)
				n.DrawArc(Vector2.Zero, ArcRayonPx, debut, debut + Mathf.Tau * ForceMain, 48, c, 3f);
			if (_mainResistance >= 0f && _mainResistance < 1f)
			{
				float a = debut + Mathf.Tau * _mainResistance;
				var u = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
				n.DrawLine(u * (ArcRayonPx - 6f), u * (ArcRayonPx + 6f), Palette16.MaitreBlanc, 2f);
			}
		}
	}
}
