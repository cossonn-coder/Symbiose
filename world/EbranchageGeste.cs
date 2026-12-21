// SYMBIOSE — EbranchageGeste.cs (sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// Tailler des tuteurs, 1ᵉʳ temps : ÉBRANCHER. Une branche couchée, sa base à droite ; des ramilles en sortent, dont le
// nombre, la place, la longueur et la pente viennent du hash de l'id du FAGOT : la même branche a toujours les mêmes.
//   • un clic sur une ramille la coupe, lame parallèle à l'écorce, à la hauteur de la main ;
//   • trop loin de l'écorce, il reste un CHICOT ; trop près, l'écorce est BLESSÉE ;
//   • une ramille coupée ne se recoupe pas ; un clic dans le vide ne compte pas.
//   q = justesse moyenne des coupes (hauteur au-dessus de l'écorce, en pixels d'art). Constantes : placeholders F5.

using System;

namespace Symbiose
{
	internal sealed class EbranchageGeste
	{
		/// <summary>Une ramille : `X` = son pied le long de la branche, `Haut` = de quel côté, `Pente` = recul vers la cime
		/// par pixel de hauteur, `Coupe` = hauteur de la coupe (NaN tant qu'elle est entière).</summary>
		public sealed class Ramille
		{
			public double X, Longueur, Pente, Coupe = double.NaN;
			public bool Haut;
			public bool Entiere => double.IsNaN(Coupe);
			/// <summary>Où passe la ramille à cette hauteur.</summary>
			public double XA(double hauteur) => X - Pente * hauteur;
		}

		public const double Long = 200.0;   // longueur de branche où poussent les ramilles
		private const double Ras = 1.0, DemiHauteur = 4.0, Portee = 9.0, Dedans = 8.0;
		private const uint Sel = 11;

		public readonly Ramille[] Ramilles;
		private readonly double _demi;

		public EbranchageGeste(int fagot, double tolerance)
		{
			_demi = DemiHauteur * tolerance;
			double H(int i, int j) => PlaquesRouille.Hash(Sel + (uint)fagot * 2654435761u, i, j);
			Ramilles = new Ramille[5 + (int)(3 * H(0, 9))];   // 5 à 7
			double pas = Long / Ramilles.Length;
			bool cote = H(1, 9) < 0.5;
			for (int i = 0; i < Ramilles.Length; i++)
			{
				if (H(i, 0) < 0.8) cote = !cote;   // presque toujours alternes, comme sur un vrai rameau
				Ramilles[i] = new Ramille { X = pas * (i + 0.35 + 0.3 * H(i, 1)), Haut = cote, Longueur = 24 + 14 * H(i, 2), Pente = 0.25 + 0.5 * H(i, 3) };
			}
		}

		/// <summary>Un clic à la place `x` et à `hauteur` px de l'écorce, du côté `haut`. Vrai = tout est ébranché.</summary>
		public bool Couper(double x, double hauteur, bool haut)
		{
			Ramille proche = null;
			foreach (var r in Ramilles)
				if (r.Entiere && r.Haut == haut && hauteur >= -Dedans && hauteur <= r.Longueur && Loin(r) <= Portee && (proche == null || Loin(r) < Loin(proche)))
					proche = r;
			if (proche != null) proche.Coupe = hauteur;
			return Array.TrueForAll(Ramilles, r => !r.Entiere);
			double Loin(Ramille r) => Math.Abs(x - r.XA(hauteur));
		}

		public double Valeur(Ramille r) => r.Entiere ? 0.0 : EmmanchageGeste.Juste((r.Coupe - Ras) / _demi);

		public double Q
		{
			get
			{
				double somme = 0.0;
				foreach (var r in Ramilles) somme += Valeur(r);
				return somme / Ramilles.Length;
			}
		}
	}
}
