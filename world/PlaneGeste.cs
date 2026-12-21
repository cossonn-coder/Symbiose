// SYMBIOSE — PlaneGeste.cs (sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// Emmancher, 2ᵉ temps : APPOINTER le manche à la plane. Le bout = N cases ; x ∈ [0, 1] va vers la POINTE, c'est le sens
// du fil :
//   • un coup glissé vers la pointe, à bonne allure, lève un copeau : chaque case franchie se façonne d'un tiers ;
//   • trop lent, la plane frotte ; trop vite, elle saute ; à rebours du fil, elle arrache des éclats ;
//   • revenir clic RELÂCHÉ ne compte pas : c'est le retour du geste.
// Fini quand tout le bout est façonné, ou après `Course` longueurs de coups.
//   q = façonnage moyen × régularité (part du chemin faite dans le fil et à bonne allure, 80 % suffisant). Placeholders F5.
//
// 📖 Pédagogie : même mesure que l'affûtage (world/AffutageGeste.cs : vitesse lissée, compte en distance), mais le
// SENS y compte et l'angle non. On a recopié dix lignes plutôt que de fondre deux gestes qui se régleront à part.

using System;

namespace Symbiose
{
	internal sealed class PlaneGeste
	{
		public const int N = 25;
		private const double VitesseMid = 1.2, FacteurVitesse = 2.0;   // longueurs de bout par seconde ; ×/÷ 2, main neuve
		private const double TauS = 0.06, RegulariteSuffit = 0.8, Faconne = 0.9, Course = 8.0;
		private const int Passages = 3;

		public readonly double[] Bout = new double[N];   // 0 = brut, 1 = façonné
		private readonly double _vMin, _vMax;
		private double _x, _vitesse, _parcours, _bon;
		private bool _pose;   // la plane vient d'être posée : sa case de départ n'est pas encore comptée

		public PlaneGeste(double tolerance)
		{
			double f = Math.Pow(FacteurVitesse, tolerance);
			_vMin = VitesseMid / f; _vMax = VitesseMid * f;
		}

		/// <summary>La plane est posée sur le bois.</summary>
		public bool Contact { get; private set; }
		/// <summary>Elle lève un copeau.</summary>
		public bool Mord { get; private set; }
		/// <summary>Elle va à rebours du fil.</summary>
		public bool Rebours { get; private set; }
		/// <summary>Elle saute (trop vite).</summary>
		public bool Saute => Contact && _vitesse > _vMax;
		/// <summary>Part de la séance déjà faite, 0 à 1.</summary>
		public double Usure => Math.Min(1.0, _parcours / Course);

		public bool Avancer(double dt, double x, bool appui)
		{
			x = Math.Clamp(x, 0.0, 1.0);
			if (dt <= 0.0) return false;
			if (!appui || !Contact) { Contact = _pose = appui; Mord = Rebours = false; _x = x; _vitesse = 0.0; return false; }
			double d = Math.Abs(x - _x), v = d / dt;
			_vitesse = _vitesse <= 0.0 ? v : _vitesse + (v - _vitesse) * (1.0 - Math.Exp(-dt / TauS));
			if (d > 0.0) Rebours = x < _x;   // immobile une image : on garde le dernier sens
			Mord = !Rebours && _vitesse >= _vMin && _vitesse <= _vMax;
			_parcours += d;
			if (Mord && d > 0.0)
			{
				_bon += d;
				// Les cases franchies depuis le dernier pas ; celle du départ l'était déjà, sauf au début du coup.
				for (int i = Case(_x) + (_pose ? 0 : 1); i <= Case(x); i++) Bout[i] = Math.Min(1.0, Bout[i] + 1.0 / Passages);
				_pose = false;
			}
			_x = x;
			return _parcours >= Course || Array.TrueForAll(Bout, c => c >= Faconne);
		}

		private static int Case(double x) => Math.Min(N - 1, (int)(x * N));

		public double Q
		{
			get
			{
				if (_parcours <= 0.0) return 0.0;
				double somme = 0.0;
				foreach (double c in Bout) somme += c;
				return somme / N * Math.Min(1.0, _bon / _parcours / RegulariteSuffit);
			}
		}
	}
}
