// SYMBIOSE — TressageGeste.cs (sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// TRESSER le fond d'un panier, la mesure sans dessin ni souris. Neuf montants en étoile ; le brin tourne autour, et passe
// DESSUS l'un, DESSOUS le suivant. On compte la place du brin en MONTANTS : la maille i est au milieu du pas, à i + 0,5.
//   • la main prend le bout du brin, puis le mène en tournant (sens des aiguilles d'une montre) : le brin la suit ;
//     revenir en arrière ne défait rien, s'éloigner d'un coup le lui fait lâcher ;
//   • clic tenu = brin levé, il passe dessus ; relâché = il passe dessous ;
//   • une maille est JUSTE si le brin était du bon côté en croisant le montant, à une petite fenêtre près (`Fenetre`) :
//     un clic un peu en avance ou en retard passe. Hésiter dans la fenêtre (plus d'un changement) ne passe pas : sinon
//     cliquer en rafale ferait un panier parfait.
//
//   q = mailles justes / total
//
// La TOLÉRANCE de la main (pont, 1 → 2,5) élargit la fenêtre, jamais q. Constantes : placeholders F5.
//
// 📖 Pédagogie : le nombre de montants est IMPAIR, comme chez les vrais vanniers. Après un tour, l'alternance tombe toute
// seule à l'envers du tour d'avant, et l'osier se serre ; avec un nombre pair, chaque tour répéterait le précédent.

using System;

namespace Symbiose
{
	internal sealed class TressageGeste
	{
		public const int Montants = 9, Tours = 2, Mailles = Montants * Tours;
		private const double DemiFenetre = 0.14, Prise = 0.5, Recul = 1.0, Avance = 2.25;   // en montants

		private readonly double _fenetre;
		private readonly bool[] _bonCote = new bool[Mailles];
		private readonly int[] _hesite = new int[Mailles];
		private bool _appui;

		public TressageGeste(double tolerance) { _fenetre = Math.Min(0.45, DemiFenetre * tolerance); }

		/// <summary>Où en est le bout du brin, en montants (0 → Mailles).</summary>
		public double Place { get; private set; }
		/// <summary>La main tient le bout du brin.</summary>
		public bool Tenu { get; private set; }

		/// <summary>De quel côté la maille i doit passer ; valable aussi pour les tours déjà faits (i négatif).</summary>
		public static bool DessusAttendu(int i) => (i & 1) == 0;
		/// <summary>Le montant i est franchi.</summary>
		public bool Faite(int i) => Place >= i + 0.5 + _fenetre;
		public bool Juste(int i) => _bonCote[i] && _hesite[i] <= 1;

		/// <summary>Une image. `angle` de la main autour du centre, en montants (NaN si trop près du centre). Vrai = fini.</summary>
		public bool Avancer(double angle, bool appui)
		{
			if (appui != _appui && Fenetre(Place) is int f and >= 0) _hesite[f]++;
			_appui = appui;
			double d = double.IsNaN(angle) ? double.NaN : angle - Place - Montants * Math.Round((angle - Place) / Montants);
			if (double.IsNaN(d)) Tenu = false;
			else if (!Tenu) Tenu = Math.Abs(d) <= Prise;
			else if (d < -Recul || d > Avance) Tenu = false;
			double avant = Place;
			if (Tenu && d > 0.0) Place = Math.Min(Mailles, Place + d);
			for (int i = Math.Max(0, (int)(avant - 1.0)); i < Mailles && i + 0.5 - _fenetre <= Place; i++)
				if (i + 0.5 + _fenetre >= avant && appui == DessusAttendu(i)) _bonCote[i] = true;
			return Place >= Mailles;
		}

		// La maille dont la fenêtre contient cette place, ou −1.
		private int Fenetre(double place)
		{
			int i = (int)place;
			return i < Mailles && Math.Abs(place - i - 0.5) <= _fenetre ? i : -1;
		}

		public double Q
		{
			get
			{
				int justes = 0;
				for (int i = 0; i < Mailles; i++) if (Faite(i) && Juste(i)) justes++;
				return (double)justes / Mailles;
			}
		}
	}
}
