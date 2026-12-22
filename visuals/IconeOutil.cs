// SYMBIOSE — IconeOutil.cs (sprint OUTILS INCARNÉS ⑥ — icônes d'outils à variantes)
// L'ICÔNE D'UN OUTIL DANS SON ÉTAT : la grille faite main de l'outil neuf (`icones/IconesOutils.cs`)
// transformée selon les états LUS par le pont (`player.outils[*].etat`, sim/outils_usure.py
// `etat_lisible` : neuf, emousse, rouille, manche_use, manche_casse, sans_manche — plusieurs à la fois) :
//
//   emousse      → le FIL clair de la lame (masque `t`, lettre W) redevient métal sombre (M) ;
//   manche_casse → le manche au-delà de la cassure (masque `m`) s'efface ; le bord du moignon (`c`
//                  voisin d'un `m`) devient une ligne DENTELÉE (un pixel sur deux contour, un sur deux vide) ;
//   sans_manche  → manche ET moignon (`m` + `c`) s'effacent : il reste la tête, l'œil vide ;
//   rouille      → le métal (S clair, M sombre) prend des TACHES de rouille (O, B) en motif fixe —
//                  une teinte appliquée par code, aucune grille de plus (D12) ;
//   eau_*        → l'intérieur du col de l'arrosoir (vide, bas, à moitié, plein : IconesOutils.Eau.cs), que
//                  la rouille ne tache pas ;
//   manche_use   → rien à l'icône (D8 : seuls entier / cassé / absent se voient) ; `neuf` → la grille.
//
// Les lettres restent celles de l'alphabet unique (`IconeGeste`) : la variante est une GRILLE, cuite
// par `IconeGeste.Cuire` comme toutes les icônes. Cache par (outil, états, échelle).
//
// 📖 Pédagogie C# : un `string` est IMMUABLE en C# — on ne peut pas changer une lettre en place. On
// copie donc chaque ligne en `char[]` (tableau modifiable), on le transforme, puis `new string(ligne)`
// refait une chaîne. Le motif de rouille `(x + 2y) % 3` est déterministe : la même icône rouillée a
// toujours les mêmes taches (aucun hasard dans la vue non plus).

using System.Collections.Generic;
using System.Linq;
using Godot;

namespace Symbiose
{
	internal static class IconeOutil
	{
		private static readonly Dictionary<string, ImageTexture> _cache = new();

		// FINITIONS INVENTAIRE ① (D2) : point chaud de l'outil quand il DEVIENT le curseur — le
		// pixel qui agit (bec, tranchant, pointe, pomme), lu sur les grilles d'IconesOutils. Il
		// coïncide avec celui du geste dessiné du même outil (tailler, abattre, becher…), donc
		// le point cliqué ne saute pas entre l'outil au repos et l'animation du geste.
		private static readonly Dictionary<string, (int X, int Y)> PointsChauds = new()
		{
			["secateur"] = (1, 1),    // pointe du bec
			["coupe_branches"] = (1, 1),   // pointe du bec (LAMES BORNÉES ③)
			["scie"] = (0, 2),        // pointe de la lame (= icône du geste `couper`)
			["greffoir"] = (1, 1),    // pointe de la lame
			["serpe"] = (12, 5),      // pointe du crochet
			["hache"] = (1, 5),       // tranchant du fer
			["pioche"] = (0, 4),      // pointe du fer
			["beche"] = (7, 15),      // tranchant de la lame
			["grelinette"] = (6, 15), // pointe d'une dent
			["arrosoir"] = (0, 5),    // la pomme
			["broyeur"] = (3, 2),     // la trémie
		};

		/// <summary>Pixel actif (grille 16×16) de l'outil-curseur ; faux si l'outil n'en a pas.</summary>
		public static bool PointChaud(string outil, out (int X, int Y) p)
		{
			p = default;
			return outil != null && PointsChauds.TryGetValue(outil, out p);
		}

		public static bool Existe(string outil) => outil != null && IconesOutils.Outils.ContainsKey(outil);

		/// <summary>Grille 16×16 de l'outil dans ses `etats` (mots du pont), ou null si l'outil n'a
		/// pas d'icône (objets de pose : pots, voile, tuteurs, composteur, girouette).</summary>
		public static string[] Grille(string outil, IEnumerable<string> etats)
		{
			if (!Existe(outil)) return null;
			var (grille, masque) = IconesOutils.Outils[outil];
			var e = new HashSet<string>(etats ?? Enumerable.Empty<string>());
			bool sans = e.Contains("sans_manche"), casse = !sans && e.Contains("manche_casse");
			char[][] g = grille.Select(l => l.ToCharArray()).ToArray();
			int n = IconeGeste.Cote;
			for (int y = 0; y < n; y++)
				for (int x = 0; x < n; x++)
				{
					char r = masque[y][x];
					if (r == 'm' && (casse || sans)) g[y][x] = '.';
					else if (r == 'c' && sans) g[y][x] = '.';
					else if (r == 't' && e.Contains("emousse")) g[y][x] = 'M';
				}
			if (casse)
				for (int y = 0; y < n; y++)
					for (int x = 0; x < n; x++)
						if (masque[y][x] == 'c' && g[y][x] != '.' && VoisinM(masque, x, y))
							g[y][x] = (x + y) % 2 == 0 ? 'K' : '.';
			if (e.Contains("rouille"))
				for (int y = 0; y < n; y++)
					for (int x = 0; x < n; x++)
					{
						if (g[y][x] == 'S' && (x + 2 * y) % 3 != 0) g[y][x] = 'O';
						else if (g[y][x] == 'M' && (2 * x + y) % 3 != 0) g[y][x] = 'B';
					}
			foreach (string mot in e)
				if (IconesOutils.NiveauxEau.TryGetValue(mot, out string[] col))
					for (int y = 0; y < col.Length; y++)
						for (int x = 0; x < col[y].Length; x++)
							if (col[y][x] != '.') g[IconesOutils.ColArrosoir.Y + y][IconesOutils.ColArrosoir.X + x] = col[y][x];
			return g.Select(l => new string(l)).ToArray();
		}

		// Un pixel du masque a-t-il un voisin (4-connexité) `m` — le bord de la cassure ?
		private static bool VoisinM(string[] m, int x, int y)
		{
			int n = IconeGeste.Cote;
			return (x > 0 && m[y][x - 1] == 'm') || (x < n - 1 && m[y][x + 1] == 'm')
				|| (y > 0 && m[y - 1][x] == 'm') || (y < n - 1 && m[y + 1][x] == 'm');
		}

		/// <summary>Texture (en cache) de l'outil dans ses états, à `echelle` px par pixel logique.</summary>
		public static ImageTexture Texture(string outil, IEnumerable<string> etats, int echelle)
		{
			var liste = (etats ?? Enumerable.Empty<string>()).Distinct().OrderBy(s => s, System.StringComparer.Ordinal).ToList();
			string cle = $"{outil}|{string.Join(",", liste)}|{echelle}";
			if (_cache.TryGetValue(cle, out ImageTexture tex)) return tex;
			string[] g = Grille(outil, liste);
			if (g == null) return null;
			return _cache[cle] = IconeGeste.Cuire(g, echelle);
		}

		/// <summary>Les états LISIBLES d'un outil, pour la planche : neuf, puis chaque état que ses
		/// pièces permettent, puis le pire cumul (émoussé + rouillé + manche cassé).</summary>
		public static List<string[]> Variantes(string outil)
		{
			var (_, masque) = IconesOutils.Outils[outil];
			bool lame = masque.Any(l => l.Contains('t')), manche = masque.Any(l => l.Contains('m'));
			var v = new List<string[]> { new[] { "neuf" } };
			if (lame) v.Add(new[] { "emousse" });
			v.Add(new[] { "rouille" });
			if (outil == "arrosoir") foreach (string eau in IconesOutils.NiveauxEau.Keys) v.Add(new[] { eau });
			if (manche) { v.Add(new[] { "manche_casse" }); v.Add(new[] { "sans_manche" }); }
			var pire = new List<string> { "rouille" };
			if (lame) pire.Add("emousse");
			if (manche) pire.Add("manche_casse");
			if (pire.Count > 1) v.Add(pire.ToArray());
			return v;
		}

		/// <summary>VÉRIFICATION (debug) : grilles et masques 16×16, lettres du masque connues, fil `t`
		/// posé sur un W, manche `m`/`c` posé sur un pixel peint.</summary>
		public static List<string> Defauts()
		{
			var d = new List<string>();
			foreach (var (outil, (g, m)) in IconesOutils.Outils)
			{
				if (!IconeGeste.Valide(g)) { d.Add($"outil {outil} : grille invalide"); continue; }
				if (m.Length != IconeGeste.Cote || m.Any(l => l.Length != IconeGeste.Cote)) { d.Add($"outil {outil} : masque pas 16×16"); continue; }
				for (int y = 0; y < IconeGeste.Cote; y++)
					for (int x = 0; x < IconeGeste.Cote; x++)
					{
						char r = m[y][x];
						if (r != '.' && r != 'm' && r != 'c' && r != 't') d.Add($"outil {outil} : lettre de masque '{r}'");
						else if (r == 't' && g[y][x] != 'W') d.Add($"outil {outil} : fil ({x}, {y}) hors d'un W");
						else if ((r == 'm' || r == 'c') && g[y][x] == '.') d.Add($"outil {outil} : manche ({x}, {y}) sur du vide");
					}
			}
			return d;
		}

		public static void Liberer()
		{
			foreach (ImageTexture tex in _cache.Values) tex.Dispose();
			_cache.Clear();
		}
	}
}
