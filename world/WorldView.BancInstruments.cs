// SYMBIOSE — WorldView.BancInstruments.cs (partial de WorldView, FENÊTRE MÉTÉO & GIROUETTE ⑥)
// BANC VM des instruments : girouette et anémomètre forcés visibles (op debug `instruments_meteo`,
// le chemin de Maj+P), vent imposé en 4 directions × 2 forces, aux 4 orientations de vue D35.
// Pour chaque état : la caméra vise le coq (on laisse l'inertie converger), puis l'anémomètre ;
// deux vignettes recadrées dans le SubViewport du monde, composées en UNE planche
// `instruments.png` (8 rangées orientation × force, 8 colonnes : coq O/N/E/S puis anémomètre O/N/E/S).
// Journal `[BancInstruments]` : lacet affiché du coq et lacet ATTENDU (nez au vent) par état.
// « Yeux » de l'agent avant le F5, pas un livrable joueur ; inactif sans `--capture-instruments=DIR`
// (`tools/capture_vm.sh -i`). Sans Movie Maker : temps réel, le jeu quitte seul.
//
// 📖 Convention du vent (sim/wind.py) : `dirFrom` = d'où il VIENT, le vent va vers (sin d, cos d)
// en (x est, y sud). Vent d'OUEST = va vers l'est → d = π/2 ; du nord → 0 ; d'est → −π/2 ; du sud → π.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureInstruments = ArgCapture("instruments");
		private static readonly (string Nom, float D)[] VentsBanc =
			{ ("ouest", Mathf.Pi / 2f), ("nord", 0f), ("est", -Mathf.Pi / 2f), ("sud", Mathf.Pi) };
		private static readonly float[] ForcesBanc = { 0.3f, 1.0f };
		private const int VignetteW = 232, VignetteH = 260, PasCol = 240, BandeauBanc = 32;
		private const float InstrumentsConvergeSec = 2.5f, InstrumentsAnemoSec = 0.8f;

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancInstruments()
		{
			if (CaptureInstruments == null || _camera == null || _bridge == null) return;
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			AppliquerInstruments(_bridge.Debug("instruments_meteo"));
			int idx = float.IsNaN(CaptureZoom) ? System.Array.IndexOf(ZoomSteps, 4f) : System.Array.IndexOf(ZoomSteps, CaptureZoom);
			int lignes = 4 * ForcesBanc.Length;
			var planche = Image.CreateEmpty(8 * PasCol, lignes * (BandeauBanc + VignetteH), false, Image.Format.Rgba8);
			planche.Fill(Colors.Black);
			GD.Print("[BancInstruments] DEBUT");
			for (int o = 0; o < 4; o++)
			{
				if (o > 0)
				{
					RotateView(+1);
					await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
				}
				for (int fi = 0; fi < ForcesBanc.Length; fi++)
				{
					int ligne = o * ForcesBanc.Length + fi, y = ligne * (BandeauBanc + VignetteH);
					var bandeau = await TexteBandeau($"vue {o} · force {ForcesBanc[fi]:0.0} · coq : vent d'ouest, nord, est, sud"
						+ "        ·        anémomètre : idem");
					planche.BlitRect(bandeau, new Rect2I(0, 0, Mathf.Min(bandeau.GetWidth(), planche.GetWidth()), BandeauBanc), new Vector2I(0, y));
					for (int di = 0; di < VentsBanc.Length; di++)
					{
						WindWave.SetCaptureOverride(ForcesBanc[fi], VentsBanc[di].D);
						var coq = await Vignette(_girouette, idx, InstrumentsConvergeSec, 30f);
						int lacet = IsInstanceValid(_girouette) ? _girouette.LacetAffiche : -1;
						var anemo = await Vignette(_anemometre, idx, InstrumentsAnemoSec, 110f);
						planche.BlitRect(coq, new Rect2I(Vector2I.Zero, coq.GetSize()), new Vector2I(di * PasCol, y + BandeauBanc));
						planche.BlitRect(anemo, new Rect2I(Vector2I.Zero, anemo.GetSize()), new Vector2I((4 + di) * PasCol, y + BandeauBanc));
						Vector2 v = WorldToScreenOffset(-WindWave.Downwind.X, -WindWave.Downwind.Y);
						GD.Print($"[BancInstruments] vue {o}, force {ForcesBanc[fi]:0.0}, vent {VentsBanc[di].Nom} : "
							+ $"lacet coq {lacet}° (attendu {PlantRenderer.LacetEcran(v, 16)}°, ±1 pose de frémissement), "
							+ $"pose coupelles {(IsInstanceValid(_anemometre) ? _anemometre.Pose : -1)}.");
					}
				}
			}
			string png = CaptureInstruments.PathJoin("instruments.png");
			var err = planche.SavePng(png);
			GD.Print($"[BancInstruments] FIN → {png} ({err})");
			GetTree().Quit();
		}

		// Caméra `hautCm` au-dessus du pied de l'instrument (palier `idx`), `sec` s de jeu, vignette
		// recadrée au centre du SubViewport du monde.
		private async System.Threading.Tasks.Task<Image> Vignette(Node2D cible, int idx, float sec, float hautCm)
		{
			if (IsInstanceValid(cible)) PoserCamera(idx, ToLocal(cible.GlobalPosition) + new Vector2(0f, -hautCm * PxPerCmZ));
			await ToSignal(GetTree().CreateTimer(sec), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = _worldVp.GetTexture().GetImage();
			img.Convert(Image.Format.Rgba8);
			var c = img.GetSize() / 2;
			return img.GetRegion(new Rect2I(c.X - VignetteW / 2, c.Y - VignetteH / 2, VignetteW, VignetteH));
		}
	}
}
