// SYMBIOSE — SerrageGeste.cs (sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// Emmancher, 1ᵉʳ temps : SERRER l'étau. La main tourne autour de la poignée, clic tenu ; on compte les TOURS :
//   • 0 à `Contact` : le mors avance dans le vide ;
//   • au-delà : il presse. `Cible` tours = le manche tient ; plus loin, le bois s'écrase ; tourner à l'envers desserre.
// Fini quand la main a lâché la poignée un moment, le mors au contact (reprendre la poignée entre-temps est permis).
//   q = justesse de la pression. Placeholders F5.
//
// 📖 Pédagogie : un angle revient à zéro à chaque tour. On ne lit donc pas l'angle mais son PAS depuis l'image
// d'avant, ramené entre −½ et +½ tour, et on additionne : c'est le comptage d'un codeur rotatif.

using System;

namespace Symbiose
{
	internal sealed class SerrageGeste
	{
		public const double Contact = 1.5, Cible = 2.0, Max = 3.0;   // tours
		private const double DemiTours = 0.25, LacheS = 0.6;
		private readonly double _demi;
		private double _angle = double.NaN, _lache;

		public SerrageGeste(double tolerance) { _demi = DemiTours * tolerance; }

		public double Tours { get; private set; }
		/// <summary>Jeu restant du manche : 1 = il ballotte, 0 = il tient.</summary>
		public double Jeu => Math.Clamp((Cible - _demi / 2 - Tours) / (Cible - _demi / 2 - Contact + 0.25), 0.0, 1.0);
		/// <summary>Bois écrasé, 0 à 1.</summary>
		public double Ecrase => Math.Clamp((Tours - Cible - _demi / 2) / (Max - Cible - _demi / 2), 0.0, 1.0);
		public double Q => EmmanchageGeste.Juste((Tours - Cible) / _demi);

		public bool Avancer(double dt, double angle, bool appui)
		{
			if (!appui)
			{
				_angle = double.NaN;
				_lache += dt;
				return Tours > Contact && _lache >= LacheS;
			}
			_lache = 0.0;
			if (double.IsNaN(angle)) return false;   // la main passe sur l'axe : on attend qu'elle en ressorte
			if (!double.IsNaN(_angle))
			{
				double pas = (angle - _angle) / Math.Tau;
				Tours = Math.Clamp(Tours + pas - Math.Round(pas), 0.0, Max);
			}
			_angle = angle;
			return false;
		}
	}
}
