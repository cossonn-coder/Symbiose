// SYMBIOSE — WorldView.BancCiel.cs (partial de WorldView, retours F5 splats ⑥)
// BANC VM de l'encart « état du ciel » (D146 q) : six vignettes côte à côte, une par
// état type du ciel (dégagé, voilé avec halo, couvert, bas et lourd, plomb, composé
// imminent), sous l'encart réel. « Yeux » de l'agent avant le F5, pas un livrable
// joueur ; inactif sans l'argument `--capture-portraits=ciel` (`-Z ciel`).
//
// 📖 Une SkyVignette peint au coin haut-droit du viewport : on la décale par sa
// `Position` (Node2D) pour en poser plusieurs ; même code que l'encart du jeu.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly (string Nom, float Neb, float Conv, bool Compose)[] EtatsCiel =
		{
			("dégagé", 0.05f, 0f, false), ("voilé (halo)", 0.40f, 0f, false),
			("couvert", 0.60f, 0f, false), ("bas et lourd", 0.92f, 0f, false),
			("plomb", 0.55f, 1.2f, false), ("composé imminent", 0.80f, 1.8f, true),
		};

		private void BancCiel()
		{
			var calque = new CanvasLayer { Layer = 100 };
			AddChild(calque);
			for (int i = 0; i < EtatsCiel.Length; i++)
			{
				var e = EtatsCiel[i];
				var pos = new Vector2(-(2 - i % 3) * 270f, 260f + i / 3 * 230f);
				var v = new SkyVignette { Position = pos };
				calque.AddChild(v);
				v.SetSky(e.Neb, e.Conv, "", e.Compose);
				float x = GetViewport().GetVisibleRect().Size.X - SkyVignette.MarginPx - SkyVignette.PanelW;
				var l = new Label { Text = e.Nom, Position = pos + new Vector2(x, SkyVignette.TopPx + SkyVignette.PanelH + 6f) };
				l.AddThemeColorOverride("font_outline_color", Colors.Black);
				l.AddThemeConstantOverride("outline_size", 6);
				calque.AddChild(l);
			}
			GD.Print("[Capture] planche du ciel : 6 états.");
		}
	}
}
