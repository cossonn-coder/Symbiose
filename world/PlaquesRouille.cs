// SYMBIOSE — PlaquesRouille.cs (sprint MINI-JEUX DE L'ATELIER ④, D185 §5)
// OÙ est la rouille sur un outil : des plaques semées par le HASH de son nom (le même outil rouille aux mêmes places,
// aucun hasard vivant), d'autant plus étendues que son métal est rongé.
//   • bruit lisse (mailles de 11 px) + un grain fin : les plaques ont un cœur et des bords rongés ;
//   • on couvre la part `1 − metal` de la surface, en prenant les pixels au bruit le plus fort ;
//   • épaisseur de 0,4 au bord d'une plaque à 1 en son cœur : le cœur demande plus de coups de brosse.
//
// 📖 Pédagogie C# : `string.GetHashCode()` change à CHAQUE lancement (défense contre des attaques) ; pour un tirage qui
// se répète, on écrit le sien (ici FNV-1a, quelques lignes, comme un CRC du pauvre).

using System;

namespace Symbiose
{
	internal static class PlaquesRouille
	{
		private const int Maille = 11;
		private const double PartMin = 0.2, PartMax = 0.9;   // placeholders F5

		/// <summary>Épaisseur de rouille [0, 1] de chaque pixel ; 0 hors du métal.</summary>
		public static double[] Semer(string outil, double metal, bool[] masque, int l)
		{
			uint graine = 2166136261;
			foreach (char c in outil ?? "") graine = (graine ^ c) * 16777619;
			var bruit = new double[masque.Length];
			for (int i = 0; i < masque.Length; i++)
				if (masque[i]) bruit[i] = Lisse(graine, i % l, i / l) + 0.12 * Hash(graine + 1, i % l, i / l);
			var tri = Array.FindAll(bruit, b => b > 0.0);
			Array.Sort(tri);
			var r = new double[masque.Length];
			if (tri.Length == 0) return r;
			double seuil = tri[(int)((1.0 - Math.Clamp(1.0 - metal, PartMin, PartMax)) * (tri.Length - 1))], haut = tri[^1];
			for (int i = 0; i < r.Length; i++)
				if (masque[i] && bruit[i] >= seuil) r[i] = 0.4 + 0.6 * (bruit[i] - seuil) / Math.Max(1e-9, haut - seuil);
			return r;
		}

		private static double Lisse(uint g, int x, int y)
		{
			int i = x / Maille, j = y / Maille;
			double u = S(x % Maille / (double)Maille), v = S(y % Maille / (double)Maille);
			return (Hash(g, i, j) * (1 - u) + Hash(g, i + 1, j) * u) * (1 - v) + (Hash(g, i, j + 1) * (1 - u) + Hash(g, i + 1, j + 1) * u) * v;
		}

		private static double S(double t) => t * t * (3.0 - 2.0 * t);

		/// <summary>Un nombre de ]0, 1], toujours le même pour les mêmes entrées.</summary>
		public static double Hash(uint g, int x, int y)
		{
			uint h = g ^ (uint)x * 374761393u ^ (uint)y * 668265263u;
			h = (h ^ h >> 13) * 1274126177u;
			return ((h ^ h >> 16) % 65536 + 1) / 65536.0;
		}
	}
}
