// SYMBIOSE — PointeGeste.cs (sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// Tailler des tuteurs, 2ᵉ temps : APPOINTER la base à la serpe, en `Coups` coups obliques. Un coup = clic tenu, glisser
// vers le bout, relâcher. La branche tourne toute seule dans la main entre deux coups.
//   • seul compte l'ANGLE du coup avec la branche : trop couché, la pointe s'étire en éclisse ; trop droit, elle est
//     camuse et ne s'enfonce pas ;
//   • un coup vers la branche, à rebours, ne vaut rien ; un geste trop court ou loin du bois ne compte pas.
//   q = justesse moyenne des coups. Repère : origine au bout de la branche, sur son axe ; x < 0 sur le bois.
//
// 📖 Pédagogie : un coup se juge sur ses deux extrémités (appui, relâchement), pas sur sa vitesse : la mesure est la même
// à 5 ou à 60 images par seconde. Placeholders F5.

using System;
using System.Collections.Generic;

namespace Symbiose
{
	internal sealed class PointeGeste
	{
		public readonly record struct Coup(double AngleDeg, double Valeur);

		public const int Total = 6;
		public const double AngleCible = 25.0;
		private const double DemiAngle = 12.0, LongueurMin = 22.0;
		private const double AvantBout = 90.0, ApresBout = 40.0, AutourAxe = 45.0;   // où le milieu du coup doit passer

		public readonly List<Coup> Coups = new();
		private readonly double _demi;
		private double _x0, _y0, _x1, _y1;   // le coup en cours : départ, dernière place clic tenu

		public PointeGeste(double tolerance) { _demi = DemiAngle * tolerance; }

		/// <summary>La serpe est engagée dans un coup.</summary>
		public bool EnCoup { get; private set; }
		public double DepartX => _x0;
		public double DepartY => _y0;

		public bool Avancer(double x, double y, bool appui)
		{
			if (appui && !EnCoup) { EnCoup = true; _x0 = x; _y0 = y; }
			else if (!appui && EnCoup) { EnCoup = false; Juger(_x1 - _x0, _y1 - _y0, (_x1 + _x0) / 2, (_y1 + _y0) / 2); }
			_x1 = x; _y1 = y;   // au relâchement la main est peut-être déjà repartie : on juge la dernière place TENUE
			return Coups.Count >= Total;
		}

		private void Juger(double dx, double dy, double mx, double my)
		{
			if (Math.Sqrt(dx * dx + dy * dy) < LongueurMin || mx < -AvantBout || mx > ApresBout || Math.Abs(my) > AutourAxe) return;
			if (_y0 > 0.0) dy = -dy;   // parti d'en dessous : le même coup, en miroir
			double angle = Math.Atan2(dy, dx) * 180.0 / Math.PI;   // 0 = le long de la branche, positif = vers son axe
			Coups.Add(new Coup(angle, EmmanchageGeste.Juste((angle - AngleCible) / _demi)));
		}

		public double Q
		{
			get
			{
				double somme = 0.0;
				foreach (var c in Coups) somme += c.Valeur;
				return somme / Total;
			}
		}
	}
}
