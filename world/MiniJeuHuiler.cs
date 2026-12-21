// SYMBIOSE — MiniJeuHuiler.cs (sprint MINI-JEUX DE L'ATELIER ④, D185 §5)
// HUILER le manche : le manche en gros plan sur l'établi, le pinceau sous la main ; la mesure est dans world/HuilageGeste.cs.
// Tout se LIT sur le bois : sec il est pâle, il fonce là où il a bu, il LUIT là où il n'en boit plus, et l'huile coule
// alors sous le manche. Le godet, à droite, se vide à mesure.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuHuiler : MiniJeu
	{
		private const int X0 = 30, Y0 = 62, L = HuilageGeste.L, H = HuilageGeste.H;
		private static readonly Vector2 Godet = new(208f, 128f);
		private static readonly Color Noir = new("241e26"), Ombre = new("2c2224"), Huile = new("c88a2c"), Luisant = new("ffe6a0");
		// Deux rampes choisies à la main : le bois huilé doit rester plus sombre que le sec jusque dans son ombre et sa lumière.
		private static readonly Color[] Sec = { new("8e6e48"), new("ac8a5c"), new("c8a878"), new("d8bc8c"), new("e6cfa2") },
			Bu = { new("482614"), new("5c321a"), new("723e1e"), new("844e28"), new("986034") };
		private static readonly Color[] Acier = ToileInterieure.Rampe(new Color("8e969e")), Bois = ToileInterieure.Rampe(new Color("a57a4c"));

		private readonly HuilageGeste _geste;

		public MiniJeuHuiler(double tolerance) { _geste = new HuilageGeste(tolerance); }

		public MiniJeuHuiler() : this(1.0) { }   // Godot exige un constructeur sans paramètre

		internal HuilageGeste Geste => _geste;
		internal override double Q => _geste.Q;
		protected override Vector2I Taille => new(240, 160);
		protected override string Aide => "tenir le clic et passer le pinceau le long du manche  ·  ne pas repasser où le bois a bu  ·  Échap : reposer";

		/// <summary>BANC : où mettre la souris (pixels d'art) pour ce point du manche.</summary>
		internal static Vector2 PointManche(double x, double y) => new(X0 + (float)x, Y0 + (float)y);

		protected override bool Avancer(double dt) => _geste.Avancer(dt, Souris.X - X0, Souris.Y - Y0, Appui);

		private protected override void Dessiner(ToileMiniJeu t)
		{
			t.Etabli(new Vector2(124f, 74f));
			t.Rect(8, Y0 + 6, L + X0 - 4, H + 2, Ombre);
			t.Rect(6, Y0 - 4, X0 - 2, H + 8, Acier[2]);   // la douille de l'outil, à gauche
			t.Rect(6, Y0 - 4, X0 - 2, 2, Acier[4]); t.Rect(6, Y0 + H + 1, X0 - 2, 3, Acier[1]);
			for (int y = 0; y < H; y++)
				for (int x = 0; x < L; x++) t.Point(X0 + x, Y0 + y, Fibre(x, y));
			Coulures(t);
			PotDHuile(t);
			if (!Fini) Pinceau(t);
		}

		// Rond de bois (clair en haut, sombre en bas), son fil, sa teinte selon ce qu'il a bu.
		private Color Fibre(int x, int y)
		{
			int i = y * L + x, onde = y + (int)(1.6f * Mathf.Sin(x * 0.045f + y / 6));
			int ton = y < 2 ? 4 : y < 7 ? 3 : y < 17 ? 2 : y < 22 ? 1 : 0;
			if (onde % 6 == 2 && (x + y * 37) % 83 < 58) ton = Mathf.Max(0, ton - 1);
			float bu = (float)Mathf.Min(1.0, _geste.Dose[i] / _geste.Plein);
			double trop = _geste.Trop(i);
			if (trop > 0.25 && y is > 1 and < 9 && (x + y) % (trop > 0.6 ? 2 : 3) == 0) return Luisant;
			return Sec[ton].Lerp(Bu[ton], bu >= 1f ? 1f : bu * 0.55f);   // pas assez bu : la différence reste visible
		}

		// L'huile en trop d'une colonne pend sous le manche, une goutte au bout.
		private void Coulures(ToileMiniJeu t)
		{
			const int Pas = 11;
			for (int c = 0; c < L; c += Pas)
			{
				double trop = 0.0;
				for (int x = c; x < Mathf.Min(L, c + Pas); x++) for (int y = 0; y < H; y++) trop += _geste.Trop(y * L + x);
				int longueur = (int)(Mathf.Min(1.0, trop / (Pas * H) * 2.0) * (10 + 16 * PlaquesRouille.Hash(5, c, 0)));
				if (longueur < 2) continue;
				int px = X0 + c + (int)(8 * PlaquesRouille.Hash(6, c, 0));
				t.Rect(px, Y0 + H - 2, 2, longueur, Huile);
				t.Rect(px - 1, Y0 + H - 4 + longueur, 4, 3, Huile);
				t.Point(px, Y0 + H - 4 + longueur, Luisant);
			}
		}

		private void PotDHuile(ToileMiniJeu t)
		{
			t.Disque(Godet + new Vector2(2f, 3f), 17f, Ombre);
			t.Disque(Godet, 17f, Acier[1]); t.Disque(Godet, 15f, Acier[3]); t.Disque(Godet, 14f, Noir);
			float r = 14f * Mathf.Sqrt((float)_geste.Reste);
			if (r < 1f) return;
			t.Disque(Godet, r, Huile);
			if (r > 7f) t.Rect((int)Godet.X - 6, (int)(Godet.Y - r * 0.5f), 5, 1, Luisant);
		}

		private void Pinceau(ToileMiniJeu t)
		{
			var o = new Vector2(Mathf.Round(Souris.X), Mathf.Round(Souris.Y)) + (_geste.Contact ? Vector2.Zero : new Vector2(2f, -5f));
			const int d = HuilageGeste.Demi;
			for (int x = -d; x < d; x++) t.Rect((int)o.X + x, (int)o.Y - d - x % 2, 1, 2 * d + x % 2, x % 3 == 0 ? Huile : Noir);   // les soies
			Vector2 a = o + new Vector2(2f, -d), b = a + new Vector2(6f, -9f), c = b + new Vector2(16f, -26f), n = new(4f, 2f);
			t.Polygone(Acier[2], a - n, b - n, b + n, a + n);   // la virole
			t.Trait(a - n, b - n, Acier[4]);
			t.Polygone(Bois[3], b - n * 0.7f, c - n * 0.4f, c + n * 0.4f, b + n * 0.7f);
			t.Trait(b - n * 0.7f, c - n * 0.4f, Bois[4]);
		}
	}
}
