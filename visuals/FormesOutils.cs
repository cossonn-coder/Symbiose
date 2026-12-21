// SYMBIOSE — FormesOutils.cs (sprint MINI-JEUX DE L'ATELIER ④, D185 §5)
// La silhouette de chaque outil posé À PLAT sur l'établi, vu de dessus, en gros plan (pixels d'art d'un médaillon
// 240 × 160) : ses parties de métal, puis ce qui le tient (bois, poignée, caisse). Le métal sert deux fois : à dessiner
// l'outil, et à savoir où la rouille peut se mettre (world/PlaquesRouille.cs).
// Les pièces cuites de l'atelier (InterieurSplats) ne font que quelques pixels : agrandies, elles casseraient le grain.
//
// Purement visuel, aucun état : golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal static class FormesOutils
	{
		/// <summary>`Couche` = celle des outils cuits (`metal`, `bois`, `poignee`, `caisse`).</summary>
		public readonly record struct Partie(string Couche, Vector2[] Points);

		private static Partie P(string couche, params float[] xy)
		{
			var pts = new Vector2[xy.Length / 2];
			for (int i = 0; i < pts.Length; i++) pts[i] = new Vector2(xy[2 * i], xy[2 * i + 1]);
			return new Partie(couche, pts);
		}

		private static Partie Manche(float x, float y = 75) => P("bois", x, y - 6, 236, y - 6, 236, y + 6, x, y + 6);

		private static Partie[] Pince(string poignees) => new[]
		{
			P(poignees, 122, 66, 228, 38, 232, 51, 130, 82), P(poignees, 124, 84, 230, 99, 227, 112, 120, 101),
			P("metal", 130, 68, 102, 44, 66, 40, 34, 56, 64, 72, 108, 88), P("metal", 108, 80, 86, 92, 62, 84, 50, 90, 76, 110, 118, 104, 134, 86),
		};

		private static readonly Dictionary<string, Partie[]> _formes = new()
		{
			["secateur"] = Pince("poignee"),
			["coupe_branches"] = Pince("bois"),
			["scie"] = new[] { P("bois", 168, 44, 206, 40, 220, 60, 214, 100, 176, 106, 168, 96), P("metal", 26, 64, 172, 48, 172, 98, 26, 80) },
			["greffoir"] = new[] { P("bois", 142, 58, 214, 54, 226, 64, 224, 84, 142, 88), P("metal", 48, 76, 70, 62, 150, 58, 150, 88, 66, 88) },
			["serpe"] = new[] { Manche(156, 68), P("metal", 162, 56, 112, 42, 68, 48, 40, 74, 34, 110, 48, 128, 56, 104, 72, 86, 98, 78, 162, 80) },
			["hache"] = new[] { Manche(100, 60), P("metal", 98, 34, 126, 34, 126, 74, 152, 120, 138, 130, 86, 130, 72, 120, 98, 74) },
			["pioche"] = new[] { Manche(104), P("metal", 90, 14, 108, 26, 128, 56, 130, 94, 114, 122, 92, 138, 104, 110, 108, 90, 108, 60, 102, 38) },
			["beche"] = new[] { Manche(120), P("metal", 28, 75, 42, 44, 116, 48, 134, 66, 134, 84, 116, 102, 42, 106) },
			["grelinette"] = new[]
			{
				Manche(100, 34), Manche(100, 116), P("metal", 90, 22, 108, 22, 108, 128, 90, 128),
				P("metal", 24, 30, 92, 24, 92, 34), P("metal", 24, 53, 92, 47, 92, 57), P("metal", 24, 75, 92, 70, 92, 80),
				P("metal", 24, 97, 92, 93, 92, 103), P("metal", 24, 120, 92, 116, 92, 126),
			},
			["arrosoir"] = new[]
			{
				P("metal", 114, 52, 190, 46, 196, 122, 110, 122), P("metal", 114, 96, 58, 48, 48, 60, 112, 118), P("metal", 32, 58, 58, 34, 66, 42, 42, 68),
				P("metal", 126, 52, 132, 26, 172, 24, 182, 48, 172, 48, 166, 34, 140, 35, 136, 52),
			},
			["broyeur"] = new[] { P("caisse", 84, 86, 156, 86, 156, 130, 84, 130), P("metal", 70, 22, 170, 22, 144, 62, 144, 92, 96, 92, 96, 62) },
		};

		/// <summary>Les parties de l'outil, dans l'ordre où on les pose ; inconnu → une bêche, jamais de plantage.</summary>
		public static Partie[] De(string outil) => _formes.TryGetValue(outil ?? "", out var f) ? f : _formes["beche"];

		/// <summary>Pixels de métal de l'outil, sur `l` × `h` (ligne par ligne).</summary>
		public static bool[] Metal(string outil, int l, int h)
		{
			var m = new bool[l * h];
			foreach (var p in De(outil))
				if (p.Couche == "metal")
					for (int i = 0; i < m.Length; i++) m[i] |= Dedans(p.Points, i % l + 0.5f, i / l + 0.5f);
			return m;
		}

		// Dedans = un rayon horizontal coupe le contour un nombre IMPAIR de fois.
		private static bool Dedans(Vector2[] pts, float x, float y)
		{
			bool d = false;
			for (int i = 0, j = pts.Length - 1; i < pts.Length; j = i++)
				if (pts[i].Y > y != pts[j].Y > y && x < pts[i].X + (y - pts[i].Y) / (pts[j].Y - pts[i].Y) * (pts[j].X - pts[i].X)) d = !d;
			return d;
		}
	}
}
