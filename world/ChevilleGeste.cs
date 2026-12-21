// SYMBIOSE — ChevilleGeste.cs (sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// Emmancher, 4ᵉ temps : CHEVILLER. Un seul clic, au plus près du trou de la douille. Trop loin de lui (`Portee`), le
// clic ne compte pas : la main n'est pas encore sur la pièce.
//   q = justesse de l'écart au trou, en pixels d'art. Placeholders F5.

namespace Symbiose
{
	internal sealed class ChevilleGeste
	{
		private const double Portee = 20.0, DemiEcart = 4.0;
		private readonly double _demi;

		public ChevilleGeste(double tolerance) { _demi = DemiEcart * tolerance; }

		public bool Posee { get; private set; }
		private double _ecart;

		public bool Avancer(double ecart, bool appui)
		{
			if (!appui || ecart > Portee) return false;
			Posee = true;
			_ecart = ecart;
			return true;
		}

		public double Q => Posee ? EmmanchageGeste.Juste(_ecart / _demi) : 0.0;
	}
}
