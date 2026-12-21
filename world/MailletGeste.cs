// SYMBIOSE — MailletGeste.cs (sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// Emmancher, 3ᵉ temps : ENFONCER le manche dans la douille. Tenir le clic LÈVE le maillet, le relâcher frappe : la
// force est la hauteur de levée.
//   • coup juste : le manche descend ; coup trop fort : il REBONDIT et remonte un peu ; trop mou : il bouge à peine ;
//   • RYTHME : chaque intervalle entre deux coups se compare au précédent ; à contretemps, le coup porte moins ;
//     toute cadence convient, pourvu qu'elle soit tenue.
// Fini quand le manche est au fond, ou après `CoupsMax` coups.
//   valeur d'un coup = justesse de la force × (0,4 + 0,6 × régularité) ; `CoupsJustes` coups parfaits vont au fond
//   q = enfoncement × min(1, valeur moyenne des coups / 0,8). Placeholders F5.
//
// 📖 Pédagogie : deux durées se comparent par leur RAPPORT, donc par la différence de leurs logarithmes : « deux fois
// plus long » et « deux fois plus court » sont alors deux fautes égales.

using System;

namespace Symbiose
{
	internal sealed class MailletGeste
	{
		public const int CoupsMax = 12;
		private const double LeveeS = 0.8, LeveeCible = 0.5, DemiLevee = 0.22, DemiRythme = 0.35;
		private const double CoupsJustes = 6.0, Rebond = 0.05, MoyenneSuffit = 0.8;
		private readonly double _demiLevee, _demiRythme;
		private double _intervalle, _somme;

		public MailletGeste(double tolerance) { _demiLevee = DemiLevee * tolerance; _demiRythme = DemiRythme * tolerance; }

		/// <summary>Hauteur du maillet, 0 à 1.</summary>
		public double Levee { get; private set; }
		/// <summary>Descente du manche dans la douille, 0 à 1.</summary>
		public double Enfonce { get; private set; }
		public int Coups { get; private set; }
		/// <summary>Secondes depuis le dernier coup.</summary>
		public double DepuisCoup { get; private set; }
		/// <summary>Le dernier coup, trop fort, a fait rebondir le manche.</summary>
		public bool ARebondi { get; private set; }
		/// <summary>Valeur du dernier coup, 0 à 1.</summary>
		public double Valeur { get; private set; }

		public bool Avancer(double dt, bool appui)
		{
			DepuisCoup += dt;
			if (appui) { Levee = Math.Min(1.0, Levee + dt / LeveeS); return false; }
			if (Levee <= 0.0) return false;
			Frapper();
			return Enfonce >= 0.999 || Coups >= CoupsMax;
		}

		private void Frapper()
		{
			double rythme = 1.0;   // les deux premiers coups donnent la cadence
			if (Coups >= 2) rythme = EmmanchageGeste.Juste(Math.Log(DepuisCoup / _intervalle) / _demiRythme);
			if (Coups >= 1) _intervalle = DepuisCoup;
			double m = (Levee - LeveeCible) / _demiLevee;
			Valeur = EmmanchageGeste.Juste(m) * (0.4 + 0.6 * rythme);
			ARebondi = m > 1.0;
			Enfonce = Math.Clamp(Enfonce + Valeur / CoupsJustes - (ARebondi ? Rebond : 0.0), 0.0, 1.0);
			_somme += Valeur;
			Coups++;
			Levee = 0.0;
			DepuisCoup = 0.0;
		}

		public double Q => Coups == 0 ? 0.0 : Enfonce * Math.Min(1.0, _somme / Coups / MoyenneSuffit);
	}
}
