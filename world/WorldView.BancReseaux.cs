// SYMBIOSE — WorldView.BancReseaux.cs (partial de WorldView, RÉSEAUX FONGIQUES ⑤)
// BANC DES RÉSEAUX DE CHAMPIGNONS : les « yeux » de l'agent sur la VM, pas un livrable joueur.
// Lancé par `tools/capture_vm.sh -b <monde> --reseaux[-densite D]` ; inactif sans l'argument.
//
//  - Monde `moutarde_ble` : 52 semaines, on arrache ce qui vit et on plante neuf plantains de
//    chaque côté (l'« Usage » du banc Python), puis les deux carrés aux semaines 59, 64 et 69.
//  - Tout autre monde : LA BÊCHE. La parcelle la plus dégagée parmi celles dont le réseau est le
//    plus proche de D (défaut : le plus dense) est bêchée par un vrai clic au palier -z, vue à
//    trois âges des fils puis après ; puis bêchée de nouveau, où rien ne doit sortir.
// Verdicts `[BancReseaux]` au journal (ÉCHEC → code de sortie 1).

using System.Linq;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureReseaux = ArgCapture("reseaux");
		private static readonly float CaptureReseauxDensite = ParseFloat(ArgCapture("reseaux-densite"));

		private async void LancerBancReseaux()
		{
			if (CaptureReseaux == null) return;
			try
			{
				await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
				await PipeLibre();
				if (CaptureBanc == "moutarde_ble") await BancMoutardeBle();
				else await BancFilsBlancs();
			}
			catch (System.Exception e) { GD.Print($"[BancReseaux] ÉCHEC : {e}"); }
			GD.Print($"[BancReseaux] FIN → {CaptureReseaux}");
			GetTree().Quit();
		}

		private async Task ClicheReseaux(string nom)
		{
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng($"{CaptureReseaux}/{nom}.png");
		}

		// --- 1. La bêche ------------------------------------------------------------------

		private async Task BancFilsBlancs()
		{
			var (tuile, r, c, densite) = ParcelleDuBanc();
			Vector2 w = _origins[tuile] + new Vector2(c + 0.5f, r + 0.5f) * PlotCm;
			Vector2 canvas = WorldToScreen(w.X, w.Y) - new Vector2(0f, ReliefRiseAtPlot(tuile, r, c));
			GD.Print($"[BancReseaux] parcelle {tuile} ({r},{c}), réseau {densite:F2}, semaine {_lastSnap["week"].AsInt32()}.");
			PoserCamera(System.Array.IndexOf(ZoomSteps, CurrentZoom), canvas);
			if (_curseurTemoin == null) PoserTemoinCurseur();
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));   // elle attend au jardin
			SelectGeste(IndexDuVerbe("becher"));
			await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
			await ClicheReseaux("beche_0_avant");
			await Becher(canvas);
			bool attendu = densite >= 0.02f;
			GD.Print($"[BancReseaux] premier coup : {(IsInstanceValid(_derniersFils) == attendu ? "ok" : "ÉCHEC")} — « {_lastActionMsg} »");
			if (!attendu) return;
			foreach (float age in new[] { 0.4f, 1.0f, 1.6f })
			{
				while (IsInstanceValid(_derniersFils) && _derniersFils.Age < age) await Images(1);
				float vu = IsInstanceValid(_derniersFils) ? _derniersFils.Age : -1f;
				await ClicheReseaux($"beche_1_{age * 1000f:F0}ms");
				GD.Print($"[BancReseaux] cliché visé {age:F1} s, pris à {vu:F2} s.");
			}
			while (IsInstanceValid(_derniersFils)) await Images(1);
			await Images(2);
			await ClicheReseaux("beche_2_apres");
			_derniersFils = null;
			await Becher(canvas);
			GD.Print($"[BancReseaux] second coup, terre déjà bêchée : {(_derniersFils == null ? "ok" : "ÉCHEC")} — « {_lastActionMsg} »");
			await ToSignal(GetTree().CreateTimer(0.4), SceneTreeTimer.SignalName.Timeout);
			await ClicheReseaux("beche_3_deja_bechee");
		}

		private async Task Becher(Vector2 canvas)
		{
			Input.WarpMouse(CanvasVersSouris(canvas));
			ResemerSouris();
			await Images(2);
			TryAction(canvas, false);
			while (_pendingAction != null || _queuedIntent != null) await Images(1);
		}

		// Parmi les parcelles dont le réseau est le plus proche de la densité voulue (à 0,03
		// près) et que la maison ne cache pas (à l'est ou au sud d'elle, vue nord en haut), la plus
		// loin de toute plante : on regarde la terre, pas le feuillage ni le toit.
		private (string, int, int, float) ParcelleDuBanc()
		{
			var champs = new[] { "reseau_racines", "reseau_bois", "reseau_humus" }
				.Select(f => _bridge.Fields(f)["tiles"].AsGodotDictionary()).ToArray();
			float but = float.IsNaN(CaptureReseauxDensite) ? 1f : CaptureReseauxDensite;
			var parcelles = champs[0].SelectMany(kv =>
			{
				string t = kv.Key.AsString();
				int cols = kv.Value.AsGodotDictionary()["cols"].AsInt32();
				var v = champs.Select(ch => ch[t].AsGodotDictionary()["values"].AsGodotArray()).ToArray();
				return Enumerable.Range(0, v[0].Count).Select(i => (T: t, R: i / cols, C: i % cols,
					D: v.Max(x => (float)x[i].AsDouble())));
			}).Where(p => _origins[p.T].X + p.C * PlotCm >= _hx1 || _origins[p.T].Y + p.R * PlotCm >= _hy1).ToList();
			float pres = parcelles.Min(p => Mathf.Abs(p.D - but));
			float Ecart((string T, int R, int C, float D) p)
			{
				Vector2 w = _origins[p.T] + new Vector2(p.C + 0.5f, p.R + 0.5f) * PlotCm;
				Vector2 s = WorldToScreen(w.X, w.Y);
				return _plantNodes.Values.Select(n => n.Position.DistanceTo(s)).DefaultIfEmpty(1e6f).Min();
			}
			var m = parcelles.Where(p => Mathf.Abs(p.D - but) <= pres + 0.03f).MaxBy(Ecart);
			return (m.T, m.R, m.C, m.D);
		}

		// --- 2. Moutarde ou blé, puis plantain ----------------------------------------------

		private async Task BancMoutardeBle()
		{
			GDict snap = null;
			int semaine = 0;
			void Avancer(int jusqua) { for (; semaine < jusqua; semaine++) snap = _bridge.StepWeek(); }
			Avancer(52);
			int refus = 0;
			void Geste(string verbe, string tuile, double x, double y, GDict prms = null)
			{
				var rep = _bridge.Action(verbe, new GDict { ["tile"] = tuile, ["x_cm"] = x, ["y_cm"] = y }, prms);
				if (rep == null || !rep["result"].AsGodotDictionary()["applied"].AsBool()) refus++;
			}
			foreach (var v in snap["plants"].AsGodotArray())
			{
				var p = v.AsGodotDictionary();
				if (!p["dead"].AsBool()) Geste("deraciner", p["tile"].AsString(), p["x_cm"].AsDouble(), p["y_cm"].AsDouble());
			}
			foreach (string t in new[] { "MOUTARDE", "BLE" })
				for (int i = 0; i < 9; i++)
					Geste("planter", t, (1 + 2 * (i % 3)) * 50.0 + 25.0, (1 + 2 * (i / 3)) * 50.0 + 25.0,
						new GDict { ["species"] = "plantain" });
			GD.Print($"[BancReseaux] dix-huit plantains : {(refus == 0 ? "ok" : "ÉCHEC")} — {refus} refus.");
			foreach (int s in new[] { 59, 64, 69 })
			{
				Avancer(s);
				ApplySnapshot(snap, fade: false);
				foreach (string t in new[] { "MOUTARDE", "BLE" })
				{
					var siens = snap["plants"].AsGodotArray().Select(v => v.AsGodotDictionary())
						.Where(p => p["tile"].AsString() == t && !p["dead"].AsBool()).ToList();
					int pourpres = siens.Count(p => p["leaf_symptoms"].AsGodotArray()
						.Any(x => x.AsGodotDictionary()["cause"].AsString() == "pourpre"));
					GD.Print($"[BancReseaux] semaine {s}, {t} : {pourpres} pourpres sur {siens.Count}.");
				}
				Vector2 M(string t) => _origins[t] + new Vector2(3.5f, 3.5f) * PlotCm;
				foreach (var (nom, zoom, centre) in new[] { ("deux", 2f, (M("MOUTARDE") + M("BLE")) / 2f),
					("moutarde", 4f, M("MOUTARDE")), ("ble", 4f, M("BLE")) })
				{
					PoserCamera(System.Array.IndexOf(ZoomSteps, zoom), WorldToScreen(centre.X, centre.Y));
					await ToSignal(GetTree().CreateTimer(6.0), SceneTreeTimer.SignalName.Timeout);
					await ClicheReseaux($"moutarde_ble_s{s}_{nom}");
				}
			}
		}
	}
}
