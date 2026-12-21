// SYMBIOSE — AffutageGeste.cs (sprint MINI-JEUX DE L'ATELIER ②, D185 §5)
// La MESURE du geste d'affûtage, sans dessin ni souris : on lui donne, image par image, où est la main le long du
// fil (x ∈ [0, 1]), l'angle tenu et si l'on appuie ; elle en tire le fil éclairé et la qualité q.
//   • un passage MORD si l'angle est dans la fenêtre (cible de l'outil ± demi-fenêtre) ET la vitesse aussi :
//     trop lent ne mord pas, trop vite dérape ;
//   • à la MEULE, tenir le clic lance la roue ; elle ne mord qu'une fois lancée, et un coup trop vif la freine
//     jusqu'à la caler ;
//   • chaque case du fil s'éclaire PAR PASSAGES (3 à la pierre, 2 à la meule), jamais au-delà de la justesse du
//     passage : 1 au cœur de la fenêtre d'angle, 0,5 à son bord ;
//   • la séance finit quand tout le fil brille, ou quand la main a glissé `_course` longueurs de fil.
//
//   q = éclat moyen du fil × régularité
//     éclat      = couverture × justesse en une seule mesure : une case jamais touchée vaut 0, une case mal touchée peu ;
//     régularité = part du chemin parcourue à la bonne vitesse, 80 % suffisant à avoir 1.
// La TOLÉRANCE de la main (pont, 1 → 2,5) élargit les fenêtres, jamais q. Toutes les constantes : placeholders F5.
//
// 📖 Pédagogie : la vitesse d'une souris est bruitée, comme un capteur ; on la lisse par un filtre du premier
// ordre (un RC numérique, τ = 60 ms). Compter en DISTANCE et non en temps rend le résultat indépendant des
// images par seconde. La vitesse se compare en échelle log : « deux fois trop vite » vaut « deux fois trop lent ».

using System;

namespace Symbiose
{
	internal sealed class AffutageGeste
	{
		public const int N = 50;               // cases du fil
		private const double DemiAngle = 5.0;  // degrés, main neuve
		private const double VitesseMid = 0.9, FacteurVitesse = 2.0;   // longueurs de fil par seconde ; ×/÷ 2, main neuve
		private const double TauS = 0.06, RegulariteSuffit = 0.8, Brille = 0.9;
		private const double RegimeMord = 0.5, LanceS = 0.8, ArretS = 1.0, Freinage = 4.0;

		public readonly double[] Fil = new double[N];   // éclat de chaque case, 0 = terne
		public readonly bool Meule;
		private readonly double _cible, _demi, _vMin, _vMax, _course;
		private readonly int _passages;
		private double _x, _parcours, _bon;
		private bool _contact;

		public double Angle { get; private set; }
		public double Vitesse { get; private set; }
		/// <summary>Vitesse de la roue, 0 à 1 (à la pierre : toujours 1).</summary>
		public double Regime { get; private set; }
		/// <summary>La lame est posée et la surface accroche.</summary>
		public bool Contact => _contact;
		/// <summary>Le dernier pas a mordu (étincelles, limaille).</summary>
		public bool Mord { get; private set; }
		/// <summary>Le dernier pas a dérapé (trop vite).</summary>
		public bool Derape => _contact && Vitesse > _vMax;
		/// <summary>Part de la séance déjà faite, 0 à 1 (la pierre sèche).</summary>
		public double Usure => Math.Min(1.0, _parcours / _course);

		public AffutageGeste(double cibleDeg, double tolerance, bool meule)
		{
			_cible = cibleDeg;
			_demi = DemiAngle * tolerance;
			double f = Math.Pow(FacteurVitesse, tolerance);
			_vMin = VitesseMid / f; _vMax = VitesseMid * f;
			Meule = meule;
			_course = meule ? 6.0 : 8.0;
			_passages = meule ? 2 : 3;
			Regime = meule ? 0.0 : 1.0;
		}

		/// <summary>Un pas de `dt` secondes. Vrai = la séance est finie.</summary>
		public bool Avancer(double dt, double x, double angle, bool appui)
		{
			x = Math.Clamp(x, 0.0, 1.0);
			Angle = angle;
			Mord = false;
			if (dt <= 0.0) return false;
			if (Meule) Regime = Math.Clamp(Regime + (appui ? dt / LanceS : -dt / ArretS), 0.0, 1.0);
			bool pose = appui && Regime >= RegimeMord;
			if (!pose || !_contact) { _contact = pose; _x = x; Vitesse = 0.0; return false; }

			double d = Math.Abs(x - _x), v = d / dt;
			Vitesse = Vitesse <= 0.0 ? v : Vitesse + (v - Vitesse) * (1.0 - Math.Exp(-dt / TauS));
			bool allure = Vitesse >= _vMin && Vitesse <= _vMax;
			_parcours += d;
			if (allure) _bon += d;
			if (Meule && Derape) Regime = Math.Max(0.0, Regime - dt * Freinage);
			double j = Justesse(angle);
			Mord = allure && j > 0.0;   // vrai aussi entre deux événements souris (d = 0) : sinon les étincelles clignotent
			if (Mord && d > 0.0)
			{
				// Les cases FRANCHIES depuis le dernier pas ; celle du départ l'était déjà, sauf si l'on revient d'un bout.
				int de = Case(_x), a = Case(x), sens = x > _x ? 1 : -1;
				if (_x > 0.0 && _x < 1.0) de += sens;
				for (int i = de; (a - i) * sens >= 0; i += sens)
					if (Fil[i] < j) Fil[i] = Math.Min(j, Fil[i] + j / _passages);
			}
			_x = x;
			return _parcours >= _course || Array.TrueForAll(Fil, c => c >= Brille);
		}

		private static int Case(double x) => Math.Min(N - 1, (int)(x * N));

		// 1 jusqu'à mi-fenêtre, 0,5 au bord, 0 au-delà.
		private double Justesse(double angle)
		{
			double m = Math.Abs(angle - _cible) / _demi;
			return m > 1.0 ? 0.0 : Math.Min(1.0, 1.5 - m);
		}

		public double Q
		{
			get
			{
				if (_parcours <= 0.0) return 0.0;
				double somme = 0.0;
				foreach (double c in Fil) somme += c;
				return somme / N * Math.Min(1.0, _bon / _parcours / RegulariteSuffit);
			}
		}
	}
}
