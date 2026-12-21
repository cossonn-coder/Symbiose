// SYMBIOSE — MiniJeuPanier.cs (sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// TRESSER : le fond du panier vu de dessus, ses montants en étoile, le brin d'osier sous la main ; la mesure est dans
// world/TressageGeste.cs. Trois tours sont déjà faits : ils MONTRENT le motif, à prolonger à l'envers du tour d'avant.
// Tout se LIT sur l'osier : levé, le brin est clair et jette son ombre sur les montants ; baissé, il file dessous ; une
// maille fausse reste LÂCHE, elle bâille hors du rang et le tour suivant ne la rattrape pas.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuPanier : MiniJeu
	{
		private const int ToursFaits = 3;
		private const float R0 = 20f, PasTour = 7f, RMontant = 72f, AxeMort = 10f, Baille = 6f;
		private static readonly Vector2 Centre = new(120f, 80f);
		private static readonly Color Ombre = new("2c2224");
		private static readonly Color[] Osier = ToileInterieure.Rampe(new Color("b08850")), Montant = ToileInterieure.Rampe(new Color("7c4a30"));

		private readonly TressageGeste _geste;
		private int _image;   // compteur d'images, pour animer sans hasard vivant

		public MiniJeuPanier(double tolerance) { _geste = new TressageGeste(tolerance); }

		public MiniJeuPanier() : this(1.0) { }   // Godot exige un constructeur sans paramètre

		internal TressageGeste Geste => _geste;
		internal override double Q => _geste.Q;
		protected override Vector2I Taille => new(240, 160);
		protected override string Aide =>
			"prendre le bout du brin et tourner  ·  tenir le clic : il passe dessus, relâcher : dessous  ·  Échap : reposer";

		/// <summary>BANC : où mettre la souris (pixels d'art) pour mener le brin à cette place.</summary>
		internal static Vector2 PointBrin(double place) => Centre + Vector2.FromAngle(Angle(place)) * 66f;

		// Le premier montant est à un demi-pas du haut de l'étoile.
		private static float Angle(double place) => (float)place * Mathf.Tau / TressageGeste.Montants - Mathf.Pi / 2f;

		private static float Rang(double place) => R0 + PasTour * ((float)place / TressageGeste.Montants + ToursFaits);

		protected override bool Avancer(double dt)
		{
			Vector2 d = Souris - Centre;
			return _geste.Avancer(d.Length() < AxeMort ? double.NaN : (d.Angle() + Mathf.Pi / 2f) * TressageGeste.Montants / Mathf.Tau, Appui);
		}

		private protected override void Dessiner(ToileMiniJeu t)
		{
			_image++;
			t.Etabli(Centre);
			t.Disque(Centre + new Vector2(2f, 4f), Rang(_geste.Place) - 2f, Ombre);
			for (int m = 0; m < TressageGeste.Montants; m++) Baguette(t, m + 0.5, 4f, RMontant);
			if (!Fini && !Appui) Bout(t);   // baissé : il passe sous les montants, repeints par-dessus
			if (!Fini && !Appui) for (int m = 0; m < TressageGeste.Montants; m++) Baguette(t, m + 0.5, Rang(_geste.Place) + 4f, RMontant);
			Rangs(t);
			t.Disque(Centre, 11f, Osier[1]); t.Disque(Centre, 9f, Osier[2]); t.Disque(Centre + new Vector2(-2f, -2f), 4f, Osier[3]);   // le cœur, ligaturé
			for (int k = 0; k < 6; k++) t.Trait(Centre + Vector2.FromAngle(k * 1.05f) * 5f, Centre + Vector2.FromAngle(k * 1.05f + 0.5f) * 10f, Osier[0]);
			if (!Fini && Appui) Bout(t);
		}

		private static void Baguette(ToileMiniJeu t, double place, float r0, float r1)
		{
			Vector2 u = Vector2.FromAngle(Angle(place)), n = u.Orthogonal();
			for (float e = -2.5f; e <= 2.5f; e += 0.5f)
			{
				float jour = -(n.X + n.Y) * e;   // lumière du haut à gauche : le ton vient du côté, pas du numéro
				t.Trait(Centre + u * r0 + n * e, Centre + u * r1 + n * e, Montant[Mathf.Abs(e) >= 2f ? 0 : jour > 0.4f ? 3 : jour < -0.4f ? 1 : 2]);
			}
		}

		// Les rangs d'osier, du cœur vers le bord ; un montant passe devant quand le brin est dessous.
		private void Rangs(ToileMiniJeu t)
		{
			double fin = _geste.Place;
			for (double p = -ToursFaits * TressageGeste.Montants; p < fin; p += 0.35 / Rang(p))
			{
				int i = Mathf.FloorToInt((float)p);
				double creux = System.Math.Cos((p - i - 0.5) * System.Math.PI);   // 1 sur le montant, 0 entre deux
				bool dessus = Dessus(i, out bool lache);
				float r = Rang(p) + (lache ? Baille * (float)(creux * creux) : 0f);
				Vector2 u = Vector2.FromAngle(Angle(p));
				for (int e = -3; e <= 3; e++)
				{
					int ton = Mathf.Abs(e) == 3 ? 0 : e == 2 ? 1 : e <= -1 ? 3 : 2;
					if (dessus && creux > 0.5 && ton is 2 or 3) ton++;
					else if (!dessus && creux > 0.3 && ton > 0) ton--;
					Vector2 q = Centre + u * (r + e);
					t.Point(Mathf.RoundToInt(q.X), Mathf.RoundToInt(q.Y), Osier[Mathf.Min(4, ton)]);
				}
				// Dessous : le montant repasse devant, une fois le brin entièrement glissé derrière lui.
				double derriere = 0.5 + 4.0 * TressageGeste.Montants / (Mathf.Tau * r);
				if (!dessus && p - i >= derriere && p - i < derriere + 0.35 / Rang(p)) Baguette(t, i + 0.5, r - 4f, r + 4f);
			}
		}

		// De quel côté passe la maille i, et bâille-t-elle ? Pas encore jugée : le côté où la main tient le brin.
		private bool Dessus(int i, out bool lache)
		{
			bool attendu = TressageGeste.DessusAttendu(i);
			lache = false;
			if (i < 0) return attendu;
			if (!_geste.Faite(i)) return Appui;
			lache = !_geste.Juste(i);
			return attendu != lache;
		}

		// Le bout libre du brin : tendu vers la main qui le tient, sinon il pend et luit pour qu'on le prenne.
		private void Bout(ToileMiniJeu t)
		{
			Vector2 u = Vector2.FromAngle(Angle(_geste.Place)), a = Centre + u * Rang(_geste.Place);
			Vector2 suite = u.Orthogonal() * -1f;   // le sens du tour
			if (suite.Dot(Vector2.FromAngle(Angle(_geste.Place + 0.5)) - u) < 0f) suite = -suite;
			Vector2 b = _geste.Tenu ? Souris : a + suite * 26f + u * 14f, c = a + suite * (_geste.Tenu ? 6f : 14f);
			if (Appui) Brin(t, a + new Vector2(3f, 5f), c + new Vector2(3f, 5f), b + new Vector2(3f, 5f), true);
			Brin(t, a, c, b, false);
			if (!_geste.Tenu && _image / 12 % 2 == 0) t.Disque(b, 3f, Osier[4]);
		}

		// Une courbe douce de a à b, attirée par c.
		private static void Brin(ToileMiniJeu t, Vector2 a, Vector2 c, Vector2 b, bool ombre)
		{
			const int n = 24;
			for (int k = 0; k < n; k++)
			{
				Vector2 p = Point(k), q = Point(k + 1), nn = (q - p).Normalized().Orthogonal();
				for (int e = -2; e <= 2; e++) t.Trait(p + nn * e, q + nn * e, ombre ? Ombre : Osier[Mathf.Abs(e) == 2 ? 1 : e == 0 ? 4 : 3]);
			}
			Vector2 Point(int k) { float s = (float)k / n; return a.Lerp(c, s).Lerp(c.Lerp(b, s), s); }
		}
	}
}
