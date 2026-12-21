// SYMBIOSE — MiniJeuAffuter.cs (sprint MINI-JEUX DE L'ATELIER ②, D185 §5)
// AFFÛTER, à la pierre ou à la meule : le dessin et la souris ; la mesure est dans world/AffutageGeste.cs.
// Deux vues de la même lame dans le médaillon :
//   • en haut, EN COUPE : son biseau contre la pierre. Souris haute = lame dressée, basse = couchée. Au bon angle le
//     biseau plaque : plus de jour dessous. Trop couchée, la lame porte sur son talon et le fil décolle ; trop
//     dressée, elle ne touche que du fil. L'angle se LIT donc sur la matière, sans chiffre ;
//   • en bas, DE PROFIL : le fil, ébréché et terne, qui s'éclaire là où un passage a mordu ; la pierre (ou la roue)
//     passe dessous à la place de la main.
// Autres signes : l'eau sèche sur la pierre à mesure des coups (la séance avance) ; limaille ou étincelles quand
// ça mord ; la lame sursaute quand elle dérape ; la manivelle tourne à l'allure de la roue.
//
// 📖 Pédagogie : la coupe est dessinée dans le repère de la LAME (u le long, v en travers) puis tournée ; il suffit
// ensuite de la remonter pour que son point le plus bas touche la pierre — la géométrie donne le retour toute seule.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuAffuter : MiniJeu
	{
		private const int FilX = 45, PasCase = 3, FilY = 142, PierreY = 92, Bas = 110;
		private const float LongueurLame = 95f, RayonRoue = 80f, AngleMax = 45f, HautY = 14f, BasY = 146f;
		private static readonly Vector2 Contact = new(78f, PierreY), Manivelle = new(212f, 84f);
		private static readonly Color Bord = new("6a4c30"), Fond = new("4c4450"), Lueur = new("94796a"), Noir = new("241e26");
		private static readonly Color Terne = new("5c5650"), Brillant = new("fff6d0"), Etincelle = new("ffc850"), Eau = new("7c9cac");
		private static readonly Color[] Acier = ToileInterieure.Rampe(new Color("8e969e")), Pierre = ToileInterieure.Rampe(new Color("8a8c90")),
			Bois = ToileInterieure.Rampe(new Color("6a4c30"));

		private readonly AffutageGeste _geste;
		private readonly float _cible;
		private float _roue;     // angle de la roue, radians
		private int _image;      // compteur d'images, pour animer les éclats

		public MiniJeuAffuter(double cibleDeg, double tolerance, bool meule)
		{
			_geste = new AffutageGeste(cibleDeg, tolerance, meule);
			_cible = Mathf.DegToRad((float)cibleDeg);
		}

		public MiniJeuAffuter() : this(22.5, 1.0, false) { }   // Godot exige un constructeur sans paramètre

		internal AffutageGeste Geste => _geste;
		internal override double Q => _geste.Q;
		protected override Vector2I Taille => new(240, 160);
		protected override string Aide => (_geste.Meule ? "tenir le clic pour lancer la roue, puis glisser le long du fil"
			: "tenir le clic et glisser le long du fil") + "  ·  monter ou descendre pour dresser ou coucher la lame  ·  Échap : reposer";

		private float X => (Souris.X - FilX) / (AffutageGeste.N * PasCase);
		private float Angle => Mathf.Clamp((BasY - Souris.Y) / (BasY - HautY), 0f, 1f) * AngleMax;

		/// <summary>BANC : où mettre la souris (pixels d'art) pour ce point du fil et cet angle.</summary>
		internal static Vector2 PointPour(double x, double angleDeg) =>
			new((float)x * AffutageGeste.N * PasCase + FilX, BasY - (float)angleDeg / AngleMax * (BasY - HautY));

		protected override bool Avancer(double dt)
		{
			_roue -= (float)(dt * _geste.Regime * 7.0);
			return _geste.Avancer(dt, X, Angle, Appui);
		}

		private protected override void Dessiner(ToileMiniJeu t)
		{
			_image++;
			t.Rect(3, 0, t.W - 6, t.H, Bord); t.Rect(0, 3, t.W, t.H - 6, Bord);   // cadre aux coins coupés
			t.Rect(3, 3, t.W - 6, t.H - 6, Fond);
			for (int y = 4; y < Bas; y++)   // la lampe derrière la lame : le jour sous le biseau se voit
				for (int x = 4; x < t.W - 4; x++)
				{
					float d = Contact.DistanceTo(new Vector2(x, y));
					if (d < 46f || d < 58f && (x + y) % 2 == 0) t.Point(x, y, Lueur);   // bord tramé, comme la pièce
				}
			if (_geste.Meule) Roue(t); else PierrePlate(t);
			Coupe(t);
			Profil(t);
		}

		private void PierrePlate(ToileMiniJeu t)
		{
			t.Rect(18, PierreY, 204, 12, Pierre[1]);
			t.Rect(18, PierreY, 204, 3, Pierre[2]);
			int mouille = (int)(204 * (1.0 - _geste.Usure));   // l'eau recule vers le milieu
			t.Rect(18 + (204 - mouille) / 2, PierreY, mouille, 2, Eau);
			t.Rect(10, PierreY + 12, 220, 6, Bois[2]);
			t.Rect(10, PierreY + 12, 220, 1, Bois[3]);
		}

		private void Roue(ToileMiniJeu t)
		{
			Vector2 o = Contact + new Vector2(0f, RayonRoue);
			t.Disque(o, RayonRoue, Pierre[2], Bas);
			t.Disque(o, RayonRoue - 3f, Pierre[1], Bas);
			for (int i = 0; i < 72; i++)   // grains de la roue : ils montrent qu'elle tourne
			{
				Vector2 g = o + Vector2.FromAngle(_roue + i * Mathf.Tau / 72f) * (RayonRoue - 5f - i * 7 % 11);
				if (g.Y < Bas - 1) { t.Point((int)g.X, (int)g.Y, Pierre[0]); t.Point((int)g.X + 1, (int)g.Y, Pierre[3]); }
			}
			t.Rect(10, Bas, 220, 4, Bois[2]);
			t.Disque(Manivelle, 14f, Noir); t.Disque(Manivelle, 12f, Pierre[0]);
			Vector2 bras = Manivelle + Vector2.FromAngle(_roue) * 11f;
			t.Trait(Manivelle, bras, Acier[3]); t.Trait(Manivelle + Vector2.Down, bras + Vector2.Down, Acier[1]);
			t.Disque(bras, 2.5f, Bois[4]);
		}

		// La lame en coupe : dos droit, biseau à l'angle propre de l'outil, tournée de l'angle tenu.
		private void Coupe(ToileMiniJeu t)
		{
			float a = Mathf.DegToRad(Angle), e = 6f + Mathf.RadToDeg(_cible) * 0.22f, b = e / Mathf.Tan(_cible);
			Vector2 u = new(Mathf.Cos(a), -Mathf.Sin(a)), v = new(Mathf.Sin(a), Mathf.Cos(a));
			Vector2 talon = u * b + v * e;
			Vector2 p = Contact - new Vector2(0f, Mathf.Max(0f, talon.Y));   // le point le plus bas touche la pierre
			if (!_geste.Contact || Fini) p.Y -= 9f;                          // levée
			else if (_geste.Derape) p.Y -= 3f + _image % 2 * 2;              // elle sursaute
			Vector2 fin = u * LongueurLame;
			t.Polygone(Acier[1], p, p + talon, p + fin + v * e, p + fin);
			t.Polygone(Acier[2], p, p + u * b + v * e * 0.5f, p + fin + v * e * 0.5f, p + fin);
			t.Trait(p, p + fin, Acier[4]);
			t.Trait(p, p + talon, Acier[3]);                                 // le biseau
			if (_geste.Mord && !Fini) Eclats(t, p);
		}

		// Étincelles (roue) ou limaille (pierre) : positions tirées du compteur d'images, sans hasard vivant.
		private void Eclats(ToileMiniJeu t, Vector2 p)
		{
			for (int i = 0; i < (_geste.Meule ? 14 : 5); i++)
			{
				int h = (_image * 31 + i * 41) % 64;
				if (_geste.Meule)
				{
					Vector2 s = p + new Vector2(-4f - h * 0.8f, -h * 0.35f + i % 7 * 3f);
					t.Trait(s, s + new Vector2(-3f, 1f), h < 30 ? Brillant : Etincelle);
				}
				else t.Point((int)p.X - 2 - h % 14, PierreY - 1 - i % 2, Noir);
			}
		}

		private void Profil(ToileMiniJeu t)
		{
			int l = AffutageGeste.N * PasCase;
			t.Rect(FilX - 8, FilY - 22, l + 16, 16, Acier[1]);
			t.Rect(FilX - 8, FilY - 22, l + 16, 2, Acier[3]);
			t.Rect(FilX - 8, FilY - 6, l + 16, 1, Acier[3]);
			for (int i = 0; i < AffutageGeste.N; i++)
			{
				float c = (float)_geste.Fil[i];
				int breche = c > 0f ? 0 : i * 7 % 5 == 0 ? 2 : i * 11 % 3 == 0 ? 1 : 0;   // le fil ébréché, avant le passage
				t.Rect(FilX + i * PasCase, FilY - 5, PasCase, 5 - breche, c > 0f ? Acier[2].Lerp(Brillant, c * c) : Terne);
			}
			int x = FilX + Mathf.RoundToInt(Mathf.Clamp(X, 0f, 1f) * l), y = FilY + (_geste.Contact && !Fini ? 1 : 4);
			t.Rect(x - 7, y, 15, 5, Pierre[2]);
			t.Rect(x - 7, y, 15, 1, _geste.Mord ? Brillant : Pierre[4]);
		}
	}
}
