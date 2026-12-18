// SYMBIOSE — WorldView.BancAtelier.cs (partial de WorldView, sprint ATELIER BÂTI ③, D153 §4)
// BANC VM de l'ATELIER BÂTI (les « yeux » de l'agent avant le F5, pas un livrable joueur) :
//  1. VRAIE POSE par le pont : `debug_atelier` ×2 (lettre, puis perches + permis), un site trouvé
//     par `sonder_atelier` (le moteur juge, tuiles du sud d'abord), `poser_atelier` façade sud ;
//     le fantôme est aussi montré au site (accepté) et au coin de la tuile (refusé : déborde) — `atelier_fantome_*.png` ;
//  2. le CHANTIER qui monte, semaine après semaine, puis le bâti : `atelier_reel_s{1..4}_x4.png` ;
//  3. heatmaps F6 `lumiere` et `humidite` autour du bâtiment (ombre au nord, égout du toit
//     devant la façade) quelques semaines après — `atelier_f6_{champ}.png` ;
//  4. aux 4 vues D35 : les 4 FAÇADES bâties (nœuds temporaires forcés côté vue, au même centre)
//     à ×4, la façade sud en chantier_1 / chantier_2 à ×4 et bâtie à ×8 — `atelier_o{vue}_*.png`.
// Dossier de `--capture-atelier` (`tools/capture_vm.sh -b full --atelier`). Le monde du banc est
// modifié par le pont (debug) : c'est un banc, jamais un chemin de jeu.

using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureAtelier = ArgCapture("atelier");
		private static readonly string[] FacesBanc = { "sud", "est", "nord", "ouest" };

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancAtelier()
		{
			if (CaptureAtelier == null || _camera == null || _bridge == null) return;
			try { await DeroulerBancAtelier(); }
			catch (System.Exception e) { GD.PrintErr($"[BancAtelier] échec : {e}"); }
			GD.Print($"[BancAtelier] FIN → {CaptureAtelier}");
			GetTree().Quit();
		}

		private async Task DeroulerBancAtelier()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			GD.Print("[BancAtelier] DEBUT");
			await PipeLibre();
			foreach (int i in new[] { 1, 2 })
				GD.Print($"[BancAtelier] debug {i} : {_bridge.DebugAtelier()?["result"].AsGodotDictionary()["message"]}");
			var site = SiteAtelier();
			if (site == null) { GD.Print("[BancAtelier] aucun site accepté par le moteur"); return; }
			var (tile, x, y) = site.Value;
			await BancFantome(tile, x, y);
			var rep = _bridge.PoserAtelier(tile, x, y, 0);
			GD.Print($"[BancAtelier] pose ({tile}, {x}, {y}) : {rep?["result"].AsGodotDictionary()["message"]}");
			if (rep != null) ApplySnapshot(rep["snapshot"].AsGodotDictionary(), fade: false);
			for (int s = 1; s <= 4; s++)
			{
				if (s > 1) { var snap = _bridge.StepWeek(); if (snap != null) ApplySnapshot(snap, fade: false); }
				await ClicheAtelier(System.Array.IndexOf(ZoomSteps, 4f), CentreAtelierEcran(), $"atelier_reel_s{s}_x4.png");
				GD.Print($"[BancAtelier] semaine {s} : pose {(IsInstanceValid(_atelierNode) ? _atelierNode.Pose : "aucune")}.");
			}
			for (int s = 0; s < 4; s++) { var snap = _bridge.StepWeek(); if (snap != null) ApplySnapshot(snap, fade: false); }
			await BancChamps();
			for (int o = 0; o < 4; o++)
			{
				if (o > 0)
				{
					RotateView(+1);
					await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
				}
				await BancFacades(o);
			}
		}

		private async Task PipeLibre()
		{
			while (!PipeFree) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
		}

		// Premier point accepté par le moteur, tuiles du sud (devant la maison en vue 0) d'abord.
		private (string, float, float)? SiteAtelier()
		{
			var tiles = _world["tiles"].AsGodotArray();
			var ordre = new System.Collections.Generic.List<GDict>();
			foreach (var tv in tiles) ordre.Add(tv.AsGodotDictionary());
			ordre.Sort((a, b) => b["origin_y_cm"].AsDouble().CompareTo(a["origin_y_cm"].AsDouble()));
			foreach (var t in ordre)
				for (float y = 150f; y < t["rows"].AsInt32() * PlotCm - 100f; y += 100f)
					for (float x = 175f; x < t["cols"].AsInt32() * PlotCm - 150f; x += 100f)
					{
						var s = _bridge.SonderAtelier(t["id"].AsString(), x, y, 0);
						if (s != null && s["possible"].AsBool()) return (t["id"].AsString(), x, y);
					}
			return null;
		}

		// Le fantôme : accepté au site, refusé au coin de la tuile (l'emprise déborde).
		private async Task BancFantome(string tile, float x, float y)
		{
			_poseAtelier = true;
			_poseOrientation = 0;
			Vector2 org = _origins[tile];
			foreach (var (nom, w) in new[] { ("site", org + new Vector2(x, y)), ("bord", org + new Vector2(30f, 30f)) })
			{
				_sondeCle = null;
				_bancSouris = w;
				SuivrePoseAtelier();
				GD.Print($"[BancAtelier] fantôme {nom} : {(_fantome?.Visible == true ? _fantome.Etat.ToString() : "caché")} — {_lastActionMsg}");
				await ClicheAtelier(System.Array.IndexOf(ZoomSteps, 4f), WorldToScreen(w.X, w.Y), $"atelier_fantome_{nom}.png");
			}
			AnnulerPoseAtelier();
			_bancSouris = null;
		}

		private Vector2 CentreAtelierEcran() => IsInstanceValid(_atelierNode)
			? _atelierNode.Position - new Vector2(0f, 90f * PxPerCmZ) : WorldToScreen(1000f, 1000f);

		// Heatmaps F6 lumière et humidité, cadrées sur le bâtiment (×2 : l'anneau autour se lit).
		private async Task BancChamps()
		{
			if (!_overlayOn) ToggleFieldOverlay();
			while (_fieldNames == null) await ToSignal(GetTree().CreateTimer(0.3), SceneTreeTimer.SignalName.Timeout);
			foreach (string champ in new[] { "lumiere", "humidite" })
			{
				int i = System.Array.IndexOf(_fieldNames, champ);
				if (i < 0) { GD.Print($"[BancAtelier] champ {champ} absent du registre"); continue; }
				_fieldIndex = i;
				_fieldsStale = true;
				while (_fieldsStale) await ToSignal(GetTree().CreateTimer(0.3), SceneTreeTimer.SignalName.Timeout);
				await ClicheAtelier(System.Array.IndexOf(ZoomSteps, 2f), CentreAtelierEcran(), $"atelier_f6_{champ}.png");
			}
			ToggleFieldOverlay();
		}

		// Une vue : 4 façades bâties ×4, façade sud en chantier ×4 et bâtie ×8 (nœuds temporaires).
		private async Task BancFacades(int o)
		{
			if (!IsInstanceValid(_atelierNode)) { GD.Print("[BancAtelier] pas d'atelier posé"); return; }
			_atelierNode.Visible = false;
			Vector2 c = _atelierNode.MondeCm;
			foreach (var (k, pose, z) in new[] { (0, "bati", 4f), (1, "bati", 4f), (2, "bati", 4f), (3, "bati", 4f),
				(0, "chantier_1", 4f), (0, "chantier_2", 4f), (0, "bati", 8f) })
			{
				var n = new AtelierNode { Name = "AtelierBanc", MondeCm = c, Sortant = SortantAtelier(k),
					Position = WorldToScreen(c.X, c.Y), ZIndex = _atelierNode.ZIndex };
				_objects.AddChild(n);
				n.PoserEtat(pose, OutilsBanc());
				await ClicheAtelier(System.Array.IndexOf(ZoomSteps, z), n.Position - new Vector2(0f, 90f * PxPerCmZ),
					$"atelier_o{o}_{FacesBanc[k]}_{pose}_x{z}.png");
				n.QueueFree();
			}
			_atelierNode.Visible = true;
		}

		// Cliché du monde (patron BancOutils.Cliche) dans le dossier de `--capture-atelier`.
		private async Task ClicheAtelier(int idx, Vector2 pos, string nom)
		{
			PoserCamera(idx, pos);
			await ToSignal(GetTree().CreateTimer(1.5), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = _worldVp.GetTexture().GetImage();
			GD.Print($"[BancAtelier] {nom} ({img.SavePng(CaptureAtelier.PathJoin(nom))})");
		}

		// Trois outils usés rangés sous l'avant-toit (forcés côté vue), pour voir la rangée.
		private static System.Collections.Generic.List<(string Id, string[] Etat)> OutilsBanc() =>
			new() { ("beche", new[] { "neuf" }), ("secateur", new[] { "emousse" }), ("serpe", new[] { "rouille" }) };
	}
}
