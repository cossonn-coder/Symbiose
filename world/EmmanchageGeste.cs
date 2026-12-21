// SYMBIOSE — EmmanchageGeste.cs (sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// EMMANCHER en quatre temps, sans dessin ni souris : ce fichier ENCHAÎNE les temps et pèse leur qualité ; chacun est
// mesuré dans son fichier :
//   0. SERRER l'étau            world/SerrageGeste.cs
//   1. APPOINTER à la plane     world/PlaneGeste.cs
//   2. ENFONCER au maillet      world/MailletGeste.cs
//   3. CHEVILLER                world/ChevilleGeste.cs
//
//   q = 0,20 × serrage + 0,35 × plane + 0,30 × maillet + 0,15 × cheville      (placeholders F5)
//
// Une moyenne et non un produit : rater un temps se voit au manche sans effacer le soin des trois autres.
// La TOLÉRANCE de la main (pont, 1 → 2,5) élargit chaque fenêtre, jamais q.
// Entre deux temps, on laisse voir le travail fait ; le clic doit être RELÂCHÉ puis repris : le dernier coup de plane
// ne lève pas le maillet, et un coup de maillet de trop ne plante pas la cheville.
//
// 📖 Pédagogie : c'est une machine à états, comme en embarqué : un numéro d'état (`Temps`), une temporisation à la
// transition, et une détection de front (`_relache`) qui sert d'anti-rebond au bouton.

using System;

namespace Symbiose
{
	internal sealed class EmmanchageGeste
	{
		/// <summary>Ce que la main fait à cette image. `AngleEtau` (radians) : autour de la poignée, NaN si trop près de
		/// son axe pour en avoir un ; `XPlane` ∈ [0, 1] le long du bout ; `EcartCheville` : au trou, en pixels d'art.</summary>
		public readonly record struct Main(double AngleEtau, double XPlane, double EcartCheville, bool Appui);

		private const double PauseS = 0.7;

		public readonly SerrageGeste Etau;
		public readonly PlaneGeste Plane;
		public readonly MailletGeste Maillet;
		public readonly ChevilleGeste Cheville;

		/// <summary>Le temps en cours, 0 à 3.</summary>
		public int Temps { get; private set; }
		/// <summary>Le temps en cours est fini, on le laisse voir.</summary>
		public bool EnPause { get; private set; }
		private double _pause;
		private bool _relache = true;

		public EmmanchageGeste(double tolerance)
		{
			Etau = new SerrageGeste(tolerance);
			Plane = new PlaneGeste(tolerance);
			Maillet = new MailletGeste(tolerance);
			Cheville = new ChevilleGeste(tolerance);
		}

		public double Q => 0.20 * Etau.Q + 0.35 * Plane.Q + 0.30 * Maillet.Q + 0.15 * Cheville.Q;

		/// <summary>Un pas de `dt` secondes. Vrai = la cheville est posée, l'outil est emmanché.</summary>
		public bool Avancer(double dt, Main m)
		{
			if (EnPause)
			{
				if ((_pause += dt) < PauseS) return false;
				EnPause = _relache = false;
				Temps++;
			}
			_relache |= !m.Appui;
			bool appui = m.Appui && _relache;
			bool fini = Temps switch
			{
				0 => Etau.Avancer(dt, m.AngleEtau, appui),
				1 => Plane.Avancer(dt, m.XPlane, appui),
				2 => Maillet.Avancer(dt, appui),
				_ => Cheville.Avancer(m.EcartCheville, appui),
			};
			if (!fini) return false;
			if (Temps == 3) return true;
			EnPause = true;
			_pause = 0.0;
			return false;
		}

		/// <summary>Justesse d'un écart compté en demi-fenêtres : 1 jusqu'à la moitié, 0,5 au bord, puis 0 à une fois et
		/// demie. Continue : le bord n'est pas une falaise.</summary>
		public static double Juste(double m) => Math.Clamp(1.5 - Math.Abs(m), 0.0, 1.0);
	}
}
