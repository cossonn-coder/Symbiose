// SYMBIOSE — MiniJeuEmmancher.Dessin.cs (partial de MiniJeuEmmancher, sprint MINI-JEUX DE L'ATELIER ③, D185 §5)
// Les quatre scènes de l'emmanchement, une par temps. Tout se LIT sur la matière, sans jauge :
//   0. étau     : à gauche le manche vu en bout entre les mors ; lâche, il ballotte ; serré, il est droit ; trop
//                 serré, il s'aplatit et se fend. À droite la poignée de la vis, de face ;
//   1. plane    : le bout, d'écorce rugueuse, s'affine et s'éclaircit case par case ; copeau, éclats à rebours ;
//   2. maillet  : le manche descend dans la douille jusqu'au trait de crayon ; trop fort, il ressaute ;
//   3. cheville : la douille de près, le trou, la cheville sous la main.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuEmmancher
	{
		private const int TableY = 126, MancheY = 82;
		private static readonly Color Noir = new("241e26"), Brillant = new("fff6d0"), Ecorce = new("5a4836");
		private static readonly Color[] Fer = ToileInterieure.Rampe(new Color("4a4e54")), Acier = ToileInterieure.Rampe(new Color("8e969e")),
			Clair = ToileInterieure.Rampe(new Color("c8a878")), Bois = ToileInterieure.Rampe(new Color("6a4c30"));

		private protected override void Dessiner(ToileMiniJeu t)
		{
			_image++;
			t.Medaillon(_geste.Temps switch { 0 => new(70f, 70f), 1 => new(150f, 80f), 2 => new(104f, 76f), _ => Trou }, TableY);
			t.Rect(3, TableY, t.W - 6, t.H - 3 - TableY, Bois[1]);
			t.Rect(3, TableY, t.W - 6, 9, Bois[2]);
			t.Rect(3, TableY, t.W - 6, 1, Bois[4]);
			switch (_geste.Temps)
			{
				case 0: SceneEtau(t); break;
				case 1: ScenePlane(t); break;
				case 2: SceneMaillet(t); break;
				default: SceneCheville(t); break;
			}
		}

		// Bloc de métal ou de bois : clair en haut à gauche, sombre en bas à droite.
		private static void Bloc(ToileMiniJeu t, int x, int y, int l, int h, Color[] r)
		{
			t.Rect(x, y, l, h, r[2]);
			t.Rect(x, y, l, 1, r[4]); t.Rect(x, y, 1, h, r[3]);
			t.Rect(x, y + h - 2, l, 2, r[1]); t.Rect(x + l - 2, y, 2, h, r[1]);
		}

		// --- 0. L'étau ---------------------------------------------------------------

		private void SceneEtau(ToileMiniJeu t)
		{
			const int mors = 54, r = 14;
			var e = _geste.Etau;
			float vide = (float)Mathf.Max(0.0, 1.0 - e.Tours / SerrageGeste.Contact), ecrase = (float)e.Ecrase, jeu = (float)e.Jeu;
			float rx = r - 5f * ecrase, ry = r + 4f * ecrase;
			int mobile = Mathf.RoundToInt(mors + 2 * rx + 18f * vide);
			Bloc(t, 26, 108, 104, 18, Fer);                               // le corps
			t.Rect(mobile + 14, 69, (int)Poignee.X - mobile - 14, 6, Acier[1]);   // la vis
			for (int x = mobile + 15 + (int)(e.Tours * 12) % 4; x < Poignee.X - 6; x += 4) t.Rect(x, 69, 1, 6, Acier[3]);
			float ballotte = jeu * (_saisie ? 2.5f * Mathf.Sin(_image * 0.7f) : 0f);
			var o = new Vector2(mors + rx + ballotte * 0.5f + vide * 4f, 70f + jeu * 22f - Mathf.Abs(ballotte));
			ManchedeBout(t, o, rx, ry, ecrase);
			Bloc(t, mors - 16, 44, 16, 66, Fer);                          // mors fixe, puis mobile
			Bloc(t, mobile, 44, 16, 66, Fer);
			for (int y = 50; y < 100; y += 4) { t.Rect(mors - 2, y, 2, 2, Acier[3]); t.Rect(mobile, y, 2, 2, Acier[3]); }   // stries
			Vector2 bras = Vector2.FromAngle(_barre) * BrasPoignee, large = Vector2.FromAngle(_barre + Mathf.Pi / 2f) * 2f;
			t.Polygone(Acier[2], Poignee - bras - large, Poignee + bras - large, Poignee + bras + large, Poignee - bras + large);
			t.Trait(Poignee - bras - large, Poignee + bras - large, Acier[4]);
			t.Disque(Poignee + bras, 5f, Acier[1]); t.Disque(Poignee + bras, 3f, Acier[3]);
			t.Disque(Poignee - bras, 5f, Acier[1]); t.Disque(Poignee - bras, 3f, Acier[3]);
			t.Disque(Poignee, 9f, Fer[1]); t.Disque(Poignee, 6f, Fer[3]);
		}

		// Le manche vu en bout : cernes ; écrasé, il s'aplatit et se fend.
		private static void ManchedeBout(ToileMiniJeu t, Vector2 o, float rx, float ry, float ecrase)
		{
			for (int k = 0; k < 5; k++)
			{
				float f = 1f - k * 0.2f;
				Color c = k == 0 ? Ecorce : Clair[k % 2 == 0 ? 2 : 3];
				for (int y = Mathf.CeilToInt(-ry * f); y <= ry * f; y++)
				{
					int l = Mathf.RoundToInt(rx * f * Mathf.Sqrt(Mathf.Max(0f, 1f - y * y / (ry * ry * f * f))));
					t.Rect(Mathf.RoundToInt(o.X) - l, Mathf.RoundToInt(o.Y) + y, 2 * l, 1, c);
				}
			}
			int fente = (int)(ecrase * 16f);
			for (int i = 0; i < fente; i++) t.Rect((int)o.X - 1 + i * 3 % 5 / 2, (int)o.Y - fente / 2 + i, ecrase > 0.5f ? 2 : 1, 1, Noir);
		}

		// --- 1. La plane -------------------------------------------------------------

		private void ScenePlane(ToileMiniJeu t)
		{
			var p = _geste.Plane;
			const int pas = 4;
			t.Rect(40, MancheY - 9, 60, 18, Clair[2]);
			for (int i = 0; i < PlaneGeste.N; i++)
			{
				float f = (float)p.Bout[i];
				int bosse = f > 0f ? 0 : i * 7 % 5 == 0 ? 2 : i % 3 == 0 ? 1 : 0;   // l'écorce, avant le premier copeau
				int h = Demi(i) + bosse, x = (int)BoutX + i * pas;
				t.Rect(x, MancheY - h, pas, 2 * h, f > 0f ? Clair[2].Lerp(Clair[4], f) : Clair[1]);
				if (f <= 0f) { t.Rect(x, MancheY - h, pas, 3, Ecorce); t.Rect(x, MancheY + h - 3, pas, 3, Ecorce); }
				else t.Rect(x, MancheY + h - 2, pas, 2, Clair[1]);
			}
			t.Rect(40, MancheY - 9, 60, 2, Clair[3]); t.Rect(40, MancheY + 7, 60, 2, Clair[1]);
			for (int x = 60; x < 180; x += 22) t.Trait(new(x, MancheY - 3), new(x + 13, MancheY - 2), Clair[1]);   // le fil du bois
			Bloc(t, 22, 58, 36, 68, Fer);
			Bloc(t, 18, 54, 44, 8, Acier);
			for (int i = 0; i < p.Usure * 60; i++)   // les copeaux tombés : la séance avance
			{
				int cx = 104 + i * 37 % 92, cy = TableY - 1 - i * 13 % (2 + i / 14);
				t.Rect(cx, cy, 3, 1, Clair[i % 2 == 0 ? 4 : 3]);
			}
			Plane(t, p);
		}

		// Demi-hauteur du manche à la case `i` : pleine tant qu'elle est brute, en pointe une fois façonnée.
		private int Demi(int i) =>
			Mathf.RoundToInt(9f - 5f * (i + 1) / PlaneGeste.N * (float)_geste.Plane.Bout[i]);

		private void Plane(ToileMiniJeu t, PlaneGeste p)
		{
			float x = Mathf.Clamp(Souris.X, BoutX, BoutX + BoutL);
			int i = Mathf.Min(PlaneGeste.N - 1, (int)((x - BoutX) / 4f));
			bool pose = p.Contact && !_geste.EnPause;
			float y = MancheY - Demi(i) - (pose ? 0f : 10f) - (p.Saute || p.Contact && p.Rebours ? _image % 2 * 4 : 0);
			var q = new Vector2(x, y);
			t.Polygone(Acier[2], q, q + new Vector2(-14f, -8f), q + new Vector2(-11f, -11f), q + new Vector2(2f, -2f));
			t.Trait(q, q + new Vector2(-13f, -8f), Acier[4]);
			t.Disque(q + new Vector2(-15f, -12f), 5f, Bois[1]);   // la poignée, vue en bout
			t.Disque(q + new Vector2(-16f, -13f), 3f, Bois[4]);
			if (!pose) return;
			if (p.Mord)   // le copeau s'enroule devant la lame
				for (int k = 0; k < 26; k++)
				{
					Vector2 c = q + new Vector2(5f, -7f) + Vector2.FromAngle(2.2f + k * 0.34f + _image * 0.5f) * (6.5f - k * 0.2f);
					t.Rect((int)c.X, (int)c.Y, 2, 1, k < 13 ? Clair[4] : Clair[2]);
				}
			else if (p.Rebours)   // des éclats, arrachés à contre-fil
				for (int k = 0; k < 8; k++)
				{
					int h = (_image * 23 + k * 29) % 19;
					t.Trait(q + new Vector2(-6 - h, -2 - k % 4 * 3), q + new Vector2(-10 - h, -4 - k % 4 * 3), Ecorce);
				}
		}

		// --- 2. Le maillet -----------------------------------------------------------

		private void SceneMaillet(ToileMiniJeu t)
		{
			const int ax = 104, bord = 96, fond = 20;
			var m = _geste.Maillet;
			float choc = m.Coups > 0 ? Mathf.Max(0f, 1f - (float)m.DepuisCoup / 0.25f) : 0f;   // 1 à l'instant du coup
			int bas = bord + Mathf.RoundToInt((float)m.Enfonce * fond - (m.ARebondi ? 5f * choc : 0f)), haut = bas - 50;
			t.Rect(ax - 7, haut, 14, 50, Clair[2]);
			t.Rect(ax - 7, haut, 3, 50, Clair[3]); t.Rect(ax + 5, haut, 2, 50, Clair[1]);
			t.Rect(ax - 7, haut, 14, 1, Clair[4]);
			t.Rect(ax - 7, bas - fond, 14, 1, Noir);                    // le trait de crayon : il doit arriver au bord
			t.Polygone(Acier[1], new(ax - 12, bord), new(ax + 12, bord), new(ax + 10, bord + 22), new(ax - 10, bord + 22));
			t.Polygone(Acier[2], new(ax - 12, bord), new(ax + 2, bord), new(ax + 1, bord + 22), new(ax - 10, bord + 22));
			t.Rect(ax - 13, bord, 26, 2, Acier[4]);
			t.Rect(ax - 26, bord + 22, 52, 8, Acier[1]); t.Rect(ax - 26, bord + 22, 52, 1, Acier[3]);
			// La tête du maillet : posée sur le manche, levée avec le clic ; après un coup trop fort elle repart en l'air.
			int tete = haut - 18 - Mathf.RoundToInt(Mathf.Max((float)m.Levee * 26f, m.ARebondi ? choc * 12f : m.Coups > 0 ? 0f : 4f));
			t.Rect(ax + 18, tete + 6, 76, 6, Bois[2]); t.Rect(ax + 18, tete + 6, 76, 1, Bois[4]);
			Bloc(t, ax - 20, tete, 40, 18, Bois);
			if (choc > 0f)   // le coup porte : traits clairs au bord ; il rebondit : éclats sombres
				for (int k = 0; k < 6; k++)
				{
					Vector2 d = Vector2.FromAngle(Mathf.Pi * (k < 3 ? 0.85f + k * 0.12f : -0.09f + (k - 3) * 0.12f));
					var o = new Vector2(ax, bord) + d * (16f + 10f * (1f - choc));
					if (m.ARebondi || m.Valeur > 0.4) t.Trait(o, o + d * (m.ARebondi ? 3f : 3f + 7f * (float)m.Valeur), m.ARebondi ? Noir : Brillant);
				}
		}

		// --- 3. La cheville ----------------------------------------------------------

		private void SceneCheville(ToileMiniJeu t)
		{
			int cy = (int)Trou.Y;
			t.Rect(4, cy - 20, 96, 40, Clair[2]);
			t.Rect(4, cy - 20, 96, 5, Clair[3]); t.Rect(4, cy + 14, 96, 6, Clair[1]);
			for (int x = 10; x < 80; x += 26) t.Trait(new(x, cy - 5 + x % 4 * 3), new(x + 18, cy - 4 + x % 4 * 3), Clair[1]);
			t.Rect(92, cy - 25, 106, 50, Acier[2]);
			t.Rect(92, cy - 25, 106, 7, Acier[3]); t.Rect(92, cy + 15, 106, 10, Acier[1]);
			t.Rect(92, cy - 25, 4, 50, Acier[4]);
			t.Polygone(Acier[1], new(198, cy - 25), new(236, cy - 40), new(236, cy + 40), new(198, cy + 25));
			t.Disque(Trou, 6f, Acier[4]); t.Disque(Trou, 5f, Noir); t.Disque(Trou + Vector2.Down, 3f, Clair[1]);
			Vector2 c = _geste.Cheville.Posee ? _plantee : Souris;
			if (_geste.Cheville.Posee)
			{
				t.Disque(c, 5f, Clair[1]); t.Disque(c, 4f, Clair[4]); t.Disque(c, 1.5f, Clair[3]);   // affleurante
				return;
			}
			t.Polygone(Clair[1], c + new Vector2(-4f, 0f), c + new Vector2(3f, 5f), c + new Vector2(18f, -16f), c + new Vector2(11f, -21f));
			t.Polygone(Clair[3], c + new Vector2(-4f, 0f), c + new Vector2(0f, 3f), c + new Vector2(15f, -18f), c + new Vector2(11f, -21f));
			t.Disque(c, 3.5f, Clair[4]);
		}
	}
}
