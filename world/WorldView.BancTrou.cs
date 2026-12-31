// SYMBIOSE — WorldView.BancTrou.cs (partial de WorldView, LIRE SOUS TERRE ④)
// BANC DU TROU : les « yeux » de l'agent sur la VM, pas un livrable joueur. Lancé par
// `tools/capture_vm.sh -b <monde> --trou LISTE` (forme de LISTE : en tête du script) ; inactif
// sans l'argument. Chaque parcelle est creusée par un vrai clic, vue la bêche dessus à ×16 et ×8,
// puis sans la bêche ; la dernière est relue après une semaine. Le contenu de chaque coupe est
// écrit au journal, pour le comparer à l'image. Verdicts `[BancTrou]` (ÉCHEC → code 1).

using System.Linq;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureTrou = ArgCapture("trou");
		private static readonly string CaptureTrouListe = ArgCapture("trou-liste");

		private async void LancerBancTrou()
		{
			if (CaptureTrou == null) return;
			try
			{
				await AttenteTrou(5.0);
				await PipeLibre();
				if (_curseurTemoin == null) PoserTemoinCurseur();
				ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));   // rangée à l'abri
				foreach (string mot in CaptureTrouListe.Split(',')) await BancUnTrou(mot);
				await BancTrouForge();
				await BancTrouSemaine();
				await BancPelletee();
			}
			catch (System.Exception e) { GD.Print($"[BancTrou] ÉCHEC : {e}"); }
			GD.Print($"[BancTrou] FIN → {CaptureTrou}");
			GetTree().Quit();
		}

		private SignalAwaiter AttenteTrou(double s) => ToSignal(GetTree().CreateTimer(s), SceneTreeTimer.SignalName.Timeout);

		private async Task ClicheTrou(string nom)
		{
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng($"{CaptureTrou}/trou_{nom}.png");
		}

		private void Verdict(string quoi, bool ok) => GD.Print($"[BancTrou] {quoi} : {(ok ? "ok" : "ÉCHEC")}");

		// Moyenne sur 60 images, en ms.
		private async Task<double> TempsImage()
		{
			ulong t0 = Time.GetTicksUsec();
			await Images(60);
			return (Time.GetTicksUsec() - t0) / 60000.0;
		}

		private async Task BancUnTrou(string mot)
		{
			string[] m = mot.Replace("+eau", "").Split(':');
			var (r, c) = m.Length == 3 ? (m[1].ToInt(), m[2].ToInt()) : ParcelleDegagee(m[0]);
			string nom = mot.Replace(":", "_").Replace("+", "_");
			var cible = new GDict { ["tile"] = m[0], ["r"] = r, ["c"] = c };
			if (mot.EndsWith("+eau"))
			{
				_bridge.SaisirOutil("arrosoir");
				for (int k = 0; k < 3; k++) { _bridge.Remplir("puits"); _bridge.Action("arroser", cible); }
				ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));
			}
			SelectGeste(IndexDuVerbe("creuser"));
			Vector2 w = _origins[m[0]] + new Vector2(c + 0.5f, r + 0.5f) * PlotCm;
			Vector2 Ecran() => WorldToScreen(w.X, w.Y) - new Vector2(0f, ReliefRiseAtPlot(m[0], r, c));
			PoserCamera(System.Array.IndexOf(ZoomSteps, 16f), Ecran());
			await AttenteTrou(5.0);
			await ClicheTrou($"{nom}_0_avant");
			Input.WarpMouse(CanvasVersSouris(Ecran()));
			ResemerSouris();
			await Images(2);
			TryAction(Ecran(), false);
			while (_pendingAction != null || _queuedIntent != null) await Images(1);
			Verdict($"{nom} ({r},{c}) semaine {_lastSnap["week"].AsInt32()}, creusé et montré", _trouMontre == (m[0], r, c) && _parois.Visible);
			GD.Print($"[BancTrou] {Json.Stringify(_bridge.Coupe(m[0], r, c)["coupe"])}");
			foreach (float z in new[] { 16f, 8f })
			{
				PoserCamera(System.Array.IndexOf(ZoomSteps, z), Ecran());
				await Images(2);
				Input.WarpMouse(CanvasVersSouris(Ecran() + new Vector2(8f, -3f)));   // la bêche de côté ; plus bas, la terre haute de devant couvre
				ResemerSouris();
				await AttenteTrou(4.0);
				await ClicheTrou($"{nom}_1_x{z}");
				Verdict($"{nom} ×{z}, la bêche au-dessus (dessin {_parois.DernierDessinMs:F1} ms)", _parois.Visible);
			}
			double ouvert = await TempsImage();
			_gesteIndex = -1;
			ReponseOutilDepuisPanneau(_bridge.ReposerOutil());
			await AttenteTrou(1.0);
			await ClicheTrou($"{nom}_2_sans_beche");
			double ferme = await TempsImage();
			GD.Print($"[BancTrou] {nom} ×8, temps d'image : {ferme:F1} ms sans le trou, {ouvert:F1} ms avec ; dessin refait en {_parois.DernierDessinMs:F1} ms.");
			Verdict($"{nom}, sans la bêche : plus de racines", !_parois.Visible);
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("beche"));
			await AttenteTrou(1.0);
			Verdict($"{nom}, la bêche reprise : le trou se relit", _parois.Visible);
		}

		// Ce que le jardin d'ouverture montre rarement, forgé côté vue sur le dernier trou : terre
		// gorgée et parasite, puis des herbes seules dans un sable sec ; aux autres paliers et vues.
		private async Task BancTrouForge()
		{
			var (tuile, r, c) = _trouMontre.Value;
			Vector2 ici = new Vector2(c + 0.5f, r + 0.5f) * PlotCm;
			GDict Etage(string terre, float eau, bool gorge, bool bois, float d) => new()
			{
				["terre"] = terre, ["eau"] = eau, ["gorge"] = gorge,
				["racines"] = new Godot.Collections.Array(new[] { new Vector2(-60f, 5f), new Vector2(10f, -40f), new Vector2(45f, 20f) }
					.Select((v, i) => (Variant)new GDict { ["tile"] = tuile, ["species"] = "h" + i, ["x_cm"] = ici.X + v.X,
						["y_cm"] = ici.Y + v.Y, ["ligneux"] = bois && i == 0, ["densite"] = d * (1f - 0.2f * i) })),
			};
			GDict Coupe(float blancs, float parasite, params Variant[] etages) => new()
			{
				["tile"] = tuile, ["r"] = r, ["c"] = c, ["etages"] = new Godot.Collections.Array(etages),
				["reseaux"] = new GDict { ["racines"] = blancs, ["bois"] = 0f, ["humus"] = 0f, ["parasite"] = parasite },
			};
			var gorge = Coupe(0.2f, 0.8f, Etage("terre", 1f, true, true, 1.4f), Etage("argile", 1f, true, true, 0.8f), Etage("argile", 1f, true, true, 0.4f));
			var herbes = Coupe(0.5f, 0f, Etage("sable", 0.05f, false, false, 1.4f), Etage("terre", 0.3f, false, false, 0.5f), Etage("argile", 0.1f, false, false, 0.1f));
			var vue = _camera.Position;
			foreach (var (nom, coupe, z) in new[] { ("gorge", gorge, 16f), ("herbes", herbes, 16f), ("herbes", herbes, 8f),
				("herbes", herbes, 4f), ("herbes", herbes, 2f), ("herbes", herbes, 1f), ("herbes", herbes, 32f) })
			{
				PoserCamera(System.Array.IndexOf(ZoomSteps, z), vue);
				OuvrirTrou(coupe, _lastSnap);
				_trouFinMs = Time.GetTicksMsec() + 10000;
				await AttenteTrou(3.0);
				await ClicheTrou($"forge_{nom}_x{z}");
				GD.Print($"[BancTrou] forgé {nom} ×{z} : dessin {_parois.DernierDessinMs:F1} ms.");
			}
			RotateView(+1);
			Vector2 w = _origins[tuile] + ici;
			PoserCamera(System.Array.IndexOf(ZoomSteps, 16f), WorldToScreen(w.X, w.Y) - new Vector2(0f, ReliefRiseAtPlot(tuile, r, c)));
			OuvrirTrou(herbes, _lastSnap);
			_trouFinMs = Time.GetTicksMsec() + 10000;
			await AttenteTrou(4.0);
			await ClicheTrou("forge_herbes_vue1");
			RotateView(-1);
			PoserCamera(System.Array.IndexOf(ZoomSteps, 16f), vue);
			_coupeSnap = null;   // le vrai trou revient
			ResemerSouris();
			await AttenteTrou(3.0);
		}

		private async Task BancTrouSemaine()
		{
			GDict avant = _coupeSnap;
			ApplySnapshot(_bridge.StepWeek(), fade: false);
			await AttenteTrou(1.0);
			Verdict("une semaine plus tard, la coupe est redemandée", _coupeSnap != avant && ReferenceEquals(_coupeSnap, _lastSnap));
			Input.WarpMouse(new Vector2(200f, 200f));
			ResemerSouris();
			await AttenteTrou(1.0);
			Verdict("la souris ailleurs : plus de racines", !_parois.Visible);
		}

		// La parcelle de la tuile la plus loin de toute plante à l'écran, celles de devant comptant
		// double : elles cachent.
		private (int, int) ParcelleDegagee(string tuile)
		{
			GeometrieTuile(tuile, out Vector2 o, out int rows, out int cols);
			float Note(int r, int c)
			{
				Vector2 w = o + new Vector2(c + 0.5f, r + 0.5f) * PlotCm, s = WorldToScreen(w.X, w.Y);
				return _plantNodes.Values.Select(n => n.Position - s)
					.Select(e => e.Y > 0f ? e.Length() * 0.5f : e.Length()).DefaultIfEmpty(1e6f).Min();
			}
			return Enumerable.Range(1, rows - 2).SelectMany(r => Enumerable.Range(1, cols - 2).Select(c => (r, c)))
				.MaxBy(p => Note(p.r, p.c));
		}
	}
}
