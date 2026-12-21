// SYMBIOSE — HuilageGeste.cs (sprint MINI-JEUX DE L'ATELIER ④, D185 §5)
// HUILER un manche, la mesure sans dessin ni souris. Le pinceau rend de l'huile au TEMPS qu'il passe sur chaque pixel :
// une seule grandeur, la dose, dit tout.
//   • à la bonne allure, un passage donne une dose de 1 ;
//   • trop vif, il donne moins que `Plein` : le bois reste pâle, il faut y revenir ;
//   • trop lent, arrêté, ou revenu au même endroit : au-delà de `Limite` le bois ne boit plus, l'huile coule ;
//   • la séance finit quand tout le manche a bu, ou quand le godet est vide.
//
//   q = couverture × (1 − excès)
//     couverture = moyenne de min(1, dose / Plein), 96 % suffisant à avoir 1 ;
//     excès      = moyenne de ce qui dépasse Limite, 0,5 au plus : une coulure gâte un peu, elle ne ruine pas.
// La TOLÉRANCE de la main écarte Plein et Limite, jamais q. Constantes : placeholders F5.
//
// 📖 Pédagogie : dose = débit × temps de présence, donc débit × longueur du pinceau / vitesse. Aucune fenêtre de vitesse
// à écrire : « trop vite » et « trop lentement » sortent de l'intégrale.

using System;

namespace Symbiose
{
	internal sealed class HuilageGeste
	{
		public const int L = 200, H = 24, Demi = 5;   // le manche, et le demi-côté du pinceau, en pixels d'art
		private const double VitesseMid = 90.0, PleinNeuf = 0.6, CouvreSuffit = 0.96, ExcesMax = 0.5, Godet = 2.5, PasPx = 2.0;
		private const int Cote = 2 * Demi;
		private const double Debit = VitesseMid / Cote;   // doses par seconde

		public readonly double[] Dose = new double[L * H];
		public readonly double Plein, Limite;
		private double _x, _y, _verse;

		public bool Contact { get; private set; }
		/// <summary>Part du godet encore pleine, 1 à 0.</summary>
		public double Reste => Math.Max(0.0, 1.0 - _verse / (Godet * L * H));
		public double Couverture { get; private set; }
		public double Exces { get; private set; }
		public double Q => Math.Min(1.0, Couverture / CouvreSuffit) * (1.0 - Exces);

		public HuilageGeste(double tolerance)
		{
			Plein = Math.Pow(PleinNeuf, tolerance);
			Limite = 1.0 / Plein;
		}

		/// <summary>De combien ce pixel dépasse ce que le bois boit, 0 à 1.</summary>
		public double Trop(int i) => Math.Clamp((Dose[i] - Limite) / Limite, 0.0, 1.0);

		/// <summary>Un pas de `dt` secondes, pinceau centré en (x, y) dans le repère du manche. Vrai = fini.</summary>
		public bool Avancer(double dt, double x, double y, bool appui)
		{
			if (dt <= 0.0) return false;
			if (!appui || !Contact) { Contact = appui; _x = x; _y = y; return false; }
			double ux = x - _x, uy = y - _y;
			int n = Math.Max(1, (int)Math.Ceiling(Math.Sqrt(ux * ux + uy * uy) / PasPx));
			for (int k = 1; k <= n; k++) Deposer((int)Math.Round(_x + ux * k / n), (int)Math.Round(_y + uy * k / n), dt / n * Debit);
			_x = x; _y = y;
			double couvre = 0.0, trop = 0.0;
			for (int i = 0; i < Dose.Length; i++) { couvre += Math.Min(1.0, Dose[i] / Plein); trop += Trop(i); }
			Couverture = couvre / Dose.Length;
			Exces = Math.Min(ExcesMax, trop / Dose.Length);
			if (Couverture < CouvreSuffit) return Reste <= 0.0;
			for (int i = 0; i < Dose.Length; i++) Dose[i] = Math.Max(Dose[i], Plein);   // le bois finit de boire de proche en proche
			return true;
		}

		private void Deposer(int cx, int cy, double dose)
		{
			for (int y = Math.Max(0, cy - Demi); y < Math.Min(H, cy + Demi); y++)
				for (int x = Math.Max(0, cx - Demi); x < Math.Min(L, cx + Demi); x++) { Dose[y * L + x] += dose; _verse += dose; }
		}
	}
}
