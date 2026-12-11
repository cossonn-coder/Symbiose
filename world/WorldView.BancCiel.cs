// SYMBIOSE — WorldView.BancCiel.cs (partial de WorldView, retours F5 splats ⑥)
// BANC VM de l'encart « état du ciel » (D146 q) : six vignettes côte à côte, une par
// état type du ciel (dégagé, voilé avec halo, couvert, bas et lourd, plomb, composé
// imminent), sous l'encart réel. « Yeux » de l'agent avant le F5, pas un livrable
// joueur ; inactif sans l'argument `--capture-portraits=ciel` (`-Z ciel`).
// FENÊTRE MÉTÉO ⑤ : vignettes en pièces splat ; un 7ᵉ exemplaire REPLIÉ en onglet (bas-droit) ;
// l'encart réel est forcé visible (sinon masqué tant que la fenêtre n'est pas débloquée).
// BEAU TEMPS ① : 7ᵉ état « beau mais ça converge », 3ᵉ rangée à gauche (l'onglet reste à droite).
// ENCART MUET ② : sous chaque nom d'état type, en ambre, la LECTURE que la vignette tire de
// l'image qu'elle a peinte (SkyVignette.Lecture) — vérifie l'alignement texte ↔ dessin. Le banc
// la force ; en jeu elle n'apparaît qu'au palier météo ≥ 3 (`ciel.lisible`). Les 7 états
// couvrent les 5 noms (grand ciel bleu, beau quelques nuages, voilé, couvert, bas et lourd).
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
			("beau mais ça converge", 0.08f, 0.5f, false),   // BEAU TEMPS ① : soleil plein + nuages revenus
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
				var lu = new Label { Position = l.Position + new Vector2(0f, 30f) };
				lu.AddThemeColorOverride("font_color", new Color(1f, 0.86f, 0.55f));
				lu.AddThemeColorOverride("font_outline_color", Colors.Black);
				lu.AddThemeConstantOverride("outline_size", 6);
				calque.AddChild(lu);
				v.Repeinte += () => lu.Text = "→ " + v.Lecture;   // suit l'image, cran lissé compris
			}
			_skyPanel?.ForcerAffichage(true);
			// Languette : l'état « couvert » replié contre le bord droit, sous les 6 vignettes.
			var onglet = new SkyVignette { Position = new Vector2(0f, 260f + 2 * 230f), Repliee = true };
			calque.AddChild(onglet);
			onglet.SetSky(0.60f, 0f, "", false);
			var lo = new Label { Text = "replié (onglet)", Position = new Vector2(
				GetViewport().GetVisibleRect().Size.X - 160f, 260f + 2 * 230f + SkyVignette.TopPx + SkyVignette.PanelH + 6f) };
			lo.AddThemeColorOverride("font_outline_color", Colors.Black);
			lo.AddThemeConstantOverride("outline_size", 6);
			calque.AddChild(lo);
			GD.Print("[Capture] planche du ciel : 7 états + 1 onglet.");
		}
	}
}
