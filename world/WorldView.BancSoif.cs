// SYMBIOSE — WorldView.BancSoif.cs (partial de WorldView, DEC-68 — le port de soif par famille)
// BANC DE LA SOIF : les « yeux » de l'agent sur la VM, pas un livrable joueur. Lancé par
// `tools/capture_vm.sh -b planche_especes -w 0 -v 0 --soif` ; inactif sans l'argument. Chaque
// espèce du banc est photographiée saine, puis à chaque dose du signe `secheresse`, à ×2, ×4 et
// ×8, dans le MÊME cadre (pris sur la plante saine) : côte à côte, seule la soif diffère.
//
// 📖 Pédagogie : le signe est posé par ForcerEtatBanc, donc par la porte du jeu (SetSymptoms).
// Un banc qui dessinerait à part prouverait son propre dessin, pas celui que voit le joueur.
// Tout le jardin reçoit la dose d'un coup ; la file de cuisson refait ce que la caméra regarde.

using System.Collections.Generic;
using System.Globalization;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureSoif = ArgCapture("soif");
		private static readonly string CaptureSoifEspeces = ArgCapture("soif-especes");
		private static readonly string CaptureSoifCause = ArgCapture("soif-cause") ?? "secheresse";   // un autre signe, pour comparer
		private static readonly float[] SoifDoses = { 0f, 0.4f, 1f };
		private static readonly float[] SoifPaliers = { 2f, 4f, 8f };

		private async void LancerBancSoif()
		{
			if (CaptureSoif == null) return;
			var voulues = CaptureSoifEspeces == null ? null : new HashSet<string>(CaptureSoifEspeces.Split(','));
			var pieds = new Dictionary<string, PlantRenderer>();
			foreach (var p in _plantNodes.Values)
				if (p.Espece != null && (voulues == null || voulues.Contains(p.Espece))) pieds.TryAdd(p.Espece, p);
			Input.WarpMouse(new Vector2(4f, 1076f));   // pas d'info-bulle sur les images
			await Pause(4.0);
			foreach (float zoom in SoifPaliers)
			{
				var cadres = new Dictionary<string, Rect2>();
				foreach (float dose in SoifDoses)
				{
					foreach (var p in _plantNodes.Values) p.ForcerEtatBanc(CaptureSoifCause, dose);
					foreach (var (nom, p) in pieds)
					{
						if (dose == 0f) cadres[nom] = p.EmpriseCanvas.Grow(6f + 0.12f * p.EmpriseCanvas.Size.Y);
						PoserCamera(System.Array.IndexOf(ZoomSteps, zoom), cadres[nom].GetCenter());
						await Pause(0.7);
						await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
						var img = GetViewport().GetTexture().GetImage();
						Vector2 a = WorldToWindow(cadres[nom].Position), b = WorldToWindow(cadres[nom].End);
						var r = new Rect2I((Vector2I)a, (Vector2I)(b - a)).Intersection(new Rect2I(Vector2I.Zero, img.GetSize()));
						img.GetRegion(r).SavePng(string.Create(CultureInfo.InvariantCulture, $"{CaptureSoif}/{nom}_x{zoom}_i{dose:0.0}.png"));
					}
				}
			}
			GD.Print($"[BancSoif] FIN : {pieds.Count} espèces → {CaptureSoif}");
			GetTree().Quit();

			SignalAwaiter Pause(double s) => ToSignal(GetTree().CreateTimer(s), SceneTreeTimer.SignalName.Timeout);
		}
	}
}
