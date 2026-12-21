// SYMBIOSE — TuteurGeste.cs (sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// TAILLER un tuteur en deux temps, sans dessin ni souris : ce fichier les ENCHAÎNE et pèse leur qualité.
//   0. ÉBRANCHER au ras           world/EbranchageGeste.cs
//   1. APPOINTER la base          world/PointeGeste.cs
//
//   q = 0,60 × ébranchage + 0,40 × pointe      (placeholders F5)
//
// Entre les deux, on laisse voir la branche nue, et le clic doit être relâché : la dernière coupe n'est pas un coup de serpe.
// La branche est droite et de bonne grosseur : le moteur ne propose que ces fagots-là, la vue n'y ajoute aucun plafond de q.

namespace Symbiose
{
	internal sealed class TuteurGeste
	{
		/// <summary>Ce que la main fait à cette image. Ébrancher : place le long de la branche, hauteur au-dessus de l'écorce,
		/// côté. Appointer : place de la serpe, comptée du bout de la branche.</summary>
		public readonly record struct Main(double X, double Hauteur, bool Haut, double PointeX, double PointeY, bool Appui);

		private const double PauseS = 0.7;

		public readonly EbranchageGeste Ebranchage;
		public readonly PointeGeste Pointe;
		/// <summary>0 = ébrancher, 1 = appointer.</summary>
		public int Temps { get; private set; }
		public bool EnPause { get; private set; }
		private double _pause;
		private bool _relache = true;   // front du clic : une coupe par appui

		public TuteurGeste(int fagot, double tolerance) { Ebranchage = new EbranchageGeste(fagot, tolerance); Pointe = new PointeGeste(tolerance); }

		public double Q => 0.60 * Ebranchage.Q + 0.40 * Pointe.Q;

		/// <summary>Un pas de `dt` secondes. Vrai = le tuteur est taillé.</summary>
		public bool Avancer(double dt, Main m)
		{
			if (EnPause)
			{
				if ((_pause += dt) < PauseS) return false;
				EnPause = _relache = false;
				Temps = 1;
			}
			bool front = m.Appui && _relache;
			_relache |= !m.Appui;
			if (Temps == 1) return Pointe.Avancer(m.PointeX, m.PointeY, m.Appui && _relache);
			if (!front) return false;
			_relache = false;
			EnPause = Ebranchage.Couper(m.X, m.Hauteur, m.Haut);
			return false;
		}
	}
}
