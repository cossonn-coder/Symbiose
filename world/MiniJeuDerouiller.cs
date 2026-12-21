// SYMBIOSE — MiniJeuDerouiller.cs (sprint MINI-JEUX DE L'ATELIER ④, D185 §5)
// DÉROUILLER : l'outil à plat sur l'établi, vu de dessus, et la brosse sous la main. La mesure est dans
// world/BrossageGeste.cs, la place des plaques dans world/PlaquesRouille.cs, la forme de l'outil dans visuals/FormesOutils.cs.
// Tout se LIT sur la matière : la rouille pâlit puis laisse le métal clair ; elle vole en grains quand la brosse mord,
// rien ne vole quand elle caresse ou frotte sur place ; trop vive, elle saute. La poussière rousse qui s'amasse au bord
// de l'établi dit que la séance avance.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuDerouiller : MiniJeu
	{
		private const int L = 240, H = 160, PoussiereMax = 260;
		private static readonly Color Ombre = new("2c2224"), Noir = new("241e26");
		private static readonly Color[] Acier = ToileInterieure.Rampe(new Color("8e969e")), Rouille = ToileInterieure.Rampe(new Color("9a5028")),
			Bois = ToileInterieure.Rampe(new Color("a57a4c"));

		private readonly BrossageGeste _geste;
		private readonly bool[] _metal;
		private readonly FormesOutils.Partie[] _formes;
		private int _image;   // compteur d'images, pour animer les grains sans hasard vivant

		public MiniJeuDerouiller(string outil, double metal, double tolerance)
		{
			Outil = outil;
			_formes = FormesOutils.De(outil);
			_metal = FormesOutils.Metal(outil, L, H);
			_geste = new BrossageGeste(PlaquesRouille.Semer(outil, metal, _metal, L), _metal, L, tolerance);
		}

		public MiniJeuDerouiller() : this("beche", 0.5, 1.0) { }   // Godot exige un constructeur sans paramètre

		internal string Outil { get; }
		internal BrossageGeste Geste => _geste;
		internal override double Q => _geste.Q;
		protected override Vector2I Taille => new(L, H);
		protected override string Aide => "tenir le clic et brosser la rouille, d'un long va-et-vient  ·  Échap : reposer";

		protected override bool Avancer(double dt) => _geste.Avancer(dt, Souris.X, Souris.Y, Appui);

		private protected override void Dessiner(ToileMiniJeu t)
		{
			_image++;
			t.Etabli(new Vector2(110f, 74f));
			foreach (var p in _formes) t.Polygone(Ombre, System.Array.ConvertAll(p.Points, v => v + new Vector2(2f, 4f)));
			foreach (var p in _formes)
				if (p.Couche != "metal") Tenue(t, p);
			Metal(t);
			for (int i = 0; i < _geste.Usure * PoussiereMax; i++)   // plus dense vers le bord
			{
				double h = PlaquesRouille.Hash(7, i, 1);
				t.Point(8 + (int)(224 * PlaquesRouille.Hash(7, i, 0)), 155 - (int)(18 * h * h), Rouille[i % 3]);
			}
			if (!Fini) Brosse(t);
		}

		private static void Tenue(ToileMiniJeu t, FormesOutils.Partie p)
		{
			var r = ToileInterieure.Rampe(OutilNode.TeinteCouche(p.Couche, false));
			t.Polygone(r[2], p.Points);
			for (int i = 0; i < p.Points.Length; i++)   // arêtes : claires vers la lampe (en haut), sombres en bas
			{
				Vector2 a = p.Points[i], b = p.Points[(i + 1) % p.Points.Length];
				t.Trait(a, b, b.X >= a.X ? r[3] : r[1]);
			}
		}

		private void Metal(ToileMiniJeu t)
		{
			for (int y = 1; y < H - 1; y++)
				for (int x = 1; x < L - 1; x++)
				{
					int i = y * L + x;
					if (!_metal[i]) continue;
					bool haut = !_metal[i - L] || !_metal[i - 1], bas = !_metal[i + L] || !_metal[i + 1];
					double r = _geste.Rouille[i];
					int grain = PlaquesRouille.Hash(3, x, y) > 0.72 ? 1 : 0;
					if (r <= 0.02) t.Point(x, y, Acier[haut ? 4 : bas ? 1 : (x + 2 * y) % 23 == 0 ? 3 : 2]);
					else if (r < 0.2 && (x + y) % 2 == 0) t.Point(x, y, Acier[2]);   // presque partie : le métal perce
					else t.Point(x, y, Rouille[(r > 0.7 ? 0 : r > 0.35 ? 1 : 2) + grain]);
				}
		}

		// Les fils de la brosse là où elle use, son dos de bois décalé pour ne pas cacher le travail.
		private void Brosse(ToileMiniJeu t)
		{
			var o = new Vector2(Mathf.Round(Souris.X), Mathf.Round(Souris.Y));
			if (!_geste.Contact) o += new Vector2(2f, -5f);
			else if (_geste.Derape) o += new Vector2(0f, -2f - _image % 2 * 2);
			const int r = BrossageGeste.Rayon;
			for (int y = -r; y <= r; y++)
				for (int x = -r; x <= r; x++)
					if (x * x + y * y <= r * r && (x + 2 * y) % 4 == 0) t.Point((int)o.X + x, (int)o.Y + y, y % 3 == 0 ? Acier[4] : Noir);
			Vector2 a = o + new Vector2(3f, -4f), b = o + new Vector2(38f, -30f), n = new Vector2(3f, 4f);
			t.Polygone(Bois[1], a - n + Vector2.Down * 2f, b - n + Vector2.Down * 2f, b + n + Vector2.Down * 2f, a + n + Vector2.Down * 2f);
			t.Polygone(Bois[3], a - n, b - n, b + n, a + n);
			t.Trait(a - n, b - n, Bois[4]);
			if (_geste.Mord)
				for (int i = 0; i < 9; i++)
				{
					int h = (_image * 29 + i * 47) % 64;
					Vector2 g = o + Vector2.FromAngle(h * 0.61f + i) * (r + h % 9);
					t.Rect((int)g.X, (int)g.Y, 1 + i % 2, 1, Rouille[2 + i % 3]);
				}
		}
	}
}
