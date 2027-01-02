// SYMBIOSE — WorldView.RapportPartie.cs (partial de WorldView, sprint RAPPORTS COURTS ③)
// Maj+C : la PARTIE en deux pages au presse-papier (résumé de la chronique, page « sous-sol »),
// le reste dans deux fichiers (core/FichiersPartie.cs). Les textes viennent de Python tels
// quels : la vue ne recalcule rien. Le rapport perf (touche C) vit dans WorldView.PerfReport.cs.
//
// 📖 Pédagogie — `await` : la demande au moteur et l'écriture partent sur un thread du pool, le
// jeu continue de dessiner, puis Godot reprend la méthode ici, sur le fil principal, le seul qui
// ait le droit de toucher au presse-papier et aux étiquettes.

using Godot;
using System.Threading.Tasks;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		// Dossier des données du jeu (sous Windows : %APPDATA%\Godot\app_userdata\Symbiose\parties).
		// Hors du dépôt : rien à ignorer dans git, rien que l'éditeur tente d'importer, et il
		// existe aussi dans le jeu empaqueté.
		private const string DossierParties = "user://parties";

		// Demande de rapport en vol (Maj+C ou Z), ou null. Comptée dans PipeFree.
		private Task _pendingRapport;

		// Trop de parties gardées (core/MenageParties.cs) : jusqu'à cette heure (ms), un second Maj+C
		// retire les plus vieilles au lieu de refaire un rapport. 0 = rien de proposé.
		private const ulong DelaiMenageMs = 10_000;
		private ulong _menageJusqua;
		private bool MenagePropose => Time.GetTicksMsec() < _menageJusqua;

		private async void CopierPartie()
		{
			if (_bridge == null || _pendingRapport != null) return;
			if (MenagePropose) { RetirerVieillesParties(); return; }
			var bridge = _bridge;
			string dossier = ProjectSettings.GlobalizePath(DossierParties);
			DireAction("rapport de la partie en préparation");
			string texte, message;
			double gardeesMo = 0.0;
			try
			{
				var vol = Task.Run(() =>
				{
					var partie = bridge.LirePartie();
					var (t, ecrit) = partie == null ? ("(partie illisible : le moteur ne répond pas)", false)
						: FichiersPartie.Ranger(partie, bridge.Version, dossier);
					return (t, ecrit, MenageParties.Peser(dossier).Mo);
				});
				_pendingRapport = vol;
				(texte, bool toutEcrit, gardeesMo) = await vol;
				message = toutEcrit ? "partie copiée (presse-papier), détail dans deux fichiers"
					: "partie copiée (presse-papier), MAIS un fichier manque : voir le texte";
			}
			catch (System.Exception e)   // moteur mort en route, réponse inattendue
			{
				texte = $"(partie illisible : {e.Message})";
				message = "partie illisible : voir le texte copié";
			}
			if (!IsInstanceValid(this)) return;   // retour au menu pendant l'attente
			_pendingRapport = null;
			if (gardeesMo > MenageParties.LimiteMo)
			{
				_menageJusqua = Time.GetTicksMsec() + DelaiMenageMs;
				message += $" · {gardeesMo:F0} Mo de parties gardées, Maj+C encore pour retirer les plus vieilles";
			}
			CopierRapport(texte, message);
		}

		// Second Maj+C : l'accord du joueur. Le presse-papier garde le rapport qu'on vient d'y mettre.
		private async void RetirerVieillesParties()
		{
			_menageJusqua = 0;
			string dossier = ProjectSettings.GlobalizePath(DossierParties), message;
			try
			{
				var vol = Task.Run(() => MenageParties.Retirer(dossier));
				_pendingRapport = vol;
				var (retirees, resteMo) = await vol;
				message = $"{retirees} vieille(s) partie(s) retirée(s), {resteMo:F0} Mo gardés";
			}
			catch (System.Exception e) { message = $"ménage des parties arrêté : {e.Message}"; }
			if (!IsInstanceValid(this)) return;
			_pendingRapport = null;
			GD.Print($"[WorldView] {message}.");
			DireAction(message);
		}

		/// <summary>Z : le journal des à-coups de zoom. La mémoire se demande au moteur hors du fil
		/// principal : l'attendre ici créerait l'à-coup que ce journal mesure.</summary>
		private async void CopierRapportZoom()
		{
			if (_bridge == null || _pendingRapport != null) return;
			var bridge = _bridge;
			GDict rep = null;
			try
			{
				var vol = Task.Run(bridge.PerfReport);
				_pendingRapport = vol;
				rep = await vol;
			}
			catch (System.Exception e) { GD.PrintErr($"[WorldView] mémoire illisible : {e.Message}"); }
			if (!IsInstanceValid(this)) return;
			_pendingRapport = null;
			CopierRapport(ConstruireRapportZoom(rep));
		}

		// Un mot sur la 2e ligne du HUD : accusé de réception d'une touche.
		private void DireAction(string message)
		{
			if (_actionLabel == null) return;
			_lastActionMsg = message;
			UpdateActionHud();
		}

		// Mémoire du moteur (pont ≥ 0.6.57) : le pic ne redescend jamais, la mémoire du moment dit
		// si elle monte encore ; à côté, le nombre d'éléments des listes qui grossissent.
		private static string LigneMemoire(GDict rep)
		{
			if (rep == null || !rep.ContainsKey("memoire")) return "[mémoire] — (moteur muet ou pont < 0.6.57)";
			var m = rep["memoire"].AsGodotDictionary();
			var l = m["listes"].AsGodotDictionary();
			return $"[mémoire] moteur : pic {Mo(m["pic_mo"])} · en ce moment {Mo(m["actuelle_mo"])} · éléments : "
				+ $"journal de l'automate {l["automate_journal"].AsInt32()}, carnet {l["journal"].AsInt32()}, "
				+ $"banque de graines {l["player_seed_bank"].AsInt32()}";
		}

		private static string Mo(Variant v) => v.VariantType == Variant.Type.Nil ? "—" : $"{v.AsDouble():F0} Mo";

		// --capture-touches-rapport=<s> (banc VM) : appuie sur Maj+C, C puis Z, <s> secondes entre
		// chaque, comme un vrai clavier, puis quitte. Maj+C deux fois si le premier propose le ménage. En capture, CopierRapport écrit au journal le
		// texte copié : Xvfb n'a pas de presse-papier.
		private static readonly float CaptureTouchesRapport = ParseFloat(ArgCapture("touches-rapport"));

		private async void LancerBancTouchesRapport()
		{
			if (float.IsNaN(CaptureTouchesRapport)) return;
			foreach (var (touche, maj) in new[] { (Key.C, true), (Key.C, false), (Key.Z, false) })
			{
				await ToSignal(GetTree().CreateTimer(CaptureTouchesRapport), SceneTreeTimer.SignalName.Timeout);
				ulong t0 = Time.GetTicksMsec();
				Input.ParseInputEvent(new InputEventKey { Keycode = touche, ShiftPressed = maj, Pressed = true });
				// Plus longue image pendant l'attente : c'est le gel que le joueur sentirait.
				ulong avant = t0, pire = 0;
				do
				{
					await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
					ulong ici = Time.GetTicksMsec();
					pire = System.Math.Max(pire, ici - avant);
					avant = ici;
				} while (_pendingRapport != null || Time.GetTicksMsec() - t0 < 1000);
				GD.Print($"[BancTouches] {(maj ? "Maj+" : "")}{touche} : pire image {pire} ms.");
				if (maj && MenagePropose)
				{
					CopierPartie();
					while (_pendingRapport != null) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
				}
			}
			GD.Print("[BancTouches] FIN");
			GetTree().Quit();
		}
	}
}
