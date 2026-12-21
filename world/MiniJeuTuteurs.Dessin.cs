// SYMBIOSE — MiniJeuTuteurs.Dessin.cs (partial de MiniJeuTuteurs, sprint MINI-JEUX DE L'ATELIER ⑤, D185 §5)
// Les deux scènes de la taille, sur l'établi vu de dessus. Tout se LIT sur le bois :
//   0. ébrancher : le tranchant est dessiné EXACTEMENT où il coupera ; au ras, un petit rond de bois clair affleure ;
//      trop loin, un chicot dépasse ; trop près, l'écorce est entamée et le bois mis à nu ;
//   1. appointer : la pointe a la forme de TES coups (leur angle moyen) : fine, camuse ou en éclisse ; les mauvais
//      coups y laissent des entailles.

using Godot;

namespace Symbiose
{
	public partial class MiniJeuTuteurs
	{
		private static readonly Color Ombre = new("2c2224"), Noir = new("241e26");
		private static readonly Color[] Ecorce = ToileInterieure.Rampe(new Color("7a6448")), Vif = ToileInterieure.Rampe(new Color("d8bc84")),
			Acier = ToileInterieure.Rampe(new Color("8e969e")), Manche = ToileInterieure.Rampe(new Color("a57a4c"));

		private protected override void Dessiner(ToileMiniJeu t)
		{
			_image++;
			t.Etabli(_geste.Temps == 0 ? new Vector2(120f, 80f) : new Vector2(BoutX - 20f, BoutY));
			if (_geste.Temps == 0) SceneBranche(t); else ScenePointe(t);
		}

		// --- 0. La branche et ses ramilles ---------------------------------------------

		private void SceneBranche(ToileMiniJeu t)
		{
			var e = _geste.Ebranchage;
			for (int i = 0; i < e.Ramilles.Length; i++) if (!e.Ramilles[i].Entiere) Tombee(t, i);
			foreach (var r in e.Ramilles) Tige(t, r, new Vector2(2f, 4f), Ombre);
			for (int x = 6; x < 234; x++)
			{
				int h = Mathf.RoundToInt(Demi(x)), y = (int)BrancheY;
				t.Rect(x, y - h + 4, 1, 2 * h, Ombre);
				Fut(t, x, y, h);
			}
			foreach (var r in e.Ramilles)
			{
				Tige(t, r, Vector2.Zero, Ecorce[2]);
				if (!r.Entiere) Coupe(t, r);
			}
			if (!_geste.EnPause) Serpette(t);
		}

		// Une colonne de branche : écorce ronde, éclairée d'en haut, et ses lenticelles.
		private static void Fut(ToileMiniJeu t, int x, int y, int h)
		{
			for (int j = -h; j < h; j++)
			{
				float f = (float)j / h;
				int ton = f < -0.75f ? 3 : f < -0.3f ? 4 : f < 0.3f ? 3 : f < 0.7f ? 2 : 1;
				if ((x * 7 + (j + h) * 31) % 97 < 5) ton = Mathf.Max(0, ton - 1);
				t.Point(x, y + j, Ecorce[ton]);
			}
		}

		// La ramille, entière ou réduite à son chicot.
		private void Tige(ToileMiniJeu t, EbranchageGeste.Ramille r, Vector2 decal, Color c)
		{
			double haut = r.Entiere ? r.Longueur : r.Coupe;
			for (double k = -2.0; k < haut; k += 0.5)
			{
				Vector2 p = Bois(r, k) + decal;
				int l = r.Entiere && k > r.Longueur * 0.6 ? 2 : 4;
				t.Rect(Mathf.RoundToInt(p.X) - l / 2, Mathf.RoundToInt(p.Y), l, 1, c);
				if (c != Ombre) t.Point(Mathf.RoundToInt(p.X) - l / 2, Mathf.RoundToInt(p.Y), Ecorce[4]);
			}
			if (!r.Entiere) return;
			Vector2 b = Bois(r, r.Longueur);
			t.Disque(b + decal, 2.5f, c);   // le bourgeon
			t.Disque(Bois(r, r.Longueur * 0.6) + new Vector2(3f, 0f) + decal, 1.5f, c);
		}

		// Un point de la ramille, à cette hauteur au-dessus de l'écorce.
		private Vector2 Bois(EbranchageGeste.Ramille r, double hauteur)
		{
			float x = BrancheX + (float)r.XA(hauteur), h = Demi(x) + (float)hauteur;
			return new Vector2(x, BrancheY + (r.Haut ? -h : h));
		}

		// La trace de la coupe : rond clair au bout du bois, ou plaie dans l'écorce.
		private void Coupe(ToileMiniJeu t, EbranchageGeste.Ramille r)
		{
			Vector2 p = Bois(r, r.Coupe);
			int x = Mathf.RoundToInt(p.X), y = Mathf.RoundToInt(p.Y), s = r.Haut ? 1 : -1;
			if (r.Coupe < -1.0)   // la lame a mordu : bois à nu, lèvres sombres
			{
				int creux = Mathf.RoundToInt((float)-r.Coupe), l = 5 + creux;
				for (int j = 0; j <= creux; j++)
				{
					int d = l - j;
					t.Rect(x - d - 2, y - s * (creux - j), 2 * d + 4, 1, j == 0 ? Noir : Vif[3]);
					t.Rect(x - d - 2, y - s * (creux - j), 2, 1, Noir); t.Rect(x + d, y - s * (creux - j), 2, 1, Noir);
				}
				t.Rect(x - l + 2, y + s, 2 * l - 4, 1, Vif[1]);
				return;
			}
			t.Rect(x - 3, y - (s > 0 ? 0 : 1), 6, 2, Vif[4]);
			t.Rect(x - 3, y + s, 6, 1, Vif[1]);
		}

		// Les ramilles coupées, tombées en bas de l'établi.
		private void Tombee(ToileMiniJeu t, int i)
		{
			var a = new Vector2(20f + i * 31f, 142f + i * 5 % 9);
			var b = a + new Vector2(22f, -3f + i * 3 % 7);
			t.Trait(a + Vector2.Down * 2f, b + Vector2.Down * 2f, Ombre);
			t.Trait(a, b, Ecorce[3]); t.Trait(a + Vector2.Down, b + Vector2.Down, Ecorce[1]);
			t.Point((int)a.X, (int)a.Y, Vif[4]);
		}

		// La lame parallèle à l'écorce, son tranchant à la hauteur de la main ; le corps du côté opposé à la branche.
		private void Serpette(ToileMiniJeu t)
		{
			var o = new Vector2(Mathf.Round(Souris.X), Mathf.Round(Souris.Y));
			float s = o.Y < BrancheY ? -1f : 1f;
			t.Polygone(Acier[2], o + new Vector2(-14f, 0f), o + new Vector2(12f, 0f), o + new Vector2(16f, s * 8f), o + new Vector2(-8f, s * 7f));
			t.Trait(o + new Vector2(-8f, s * 7f), o + new Vector2(16f, s * 8f), Acier[1]);
			t.Trait(o + new Vector2(-14f, 0f), o + new Vector2(12f, 0f), Acier[4]);
			Vector2 a = o + new Vector2(14f, s * 5f), b = a + new Vector2(30f, s * 14f);
			t.Polygone(Manche[2], a + new Vector2(0f, -3f), b + new Vector2(0f, -3f), b + new Vector2(0f, 4f), a + new Vector2(0f, 4f));
			t.Trait(a + new Vector2(0f, -3f), b + new Vector2(0f, -3f), Manche[4]);
		}

		// --- 1. La pointe ----------------------------------------------------------------

		private void ScenePointe(ToileMiniJeu t)
		{
			var p = _geste.Pointe;
			int r = Mathf.RoundToInt(_grosseur * 2.6f), n = p.Coups.Count;
			float somme = 0f;
			foreach (var c in p.Coups) somme += Mathf.Clamp((float)c.AngleDeg, 6f, 75f);
			float pente = n == 0 ? 0f : Mathf.Tan(Mathf.DegToRad(somme / n)), reste = r * (1f - (float)n / PointeGeste.Total);
			for (int x = 4; x <= (int)BoutX; x++)
			{
				int h = n == 0 ? r : Mathf.RoundToInt(Mathf.Min(r, reste + (BoutX - x) * pente));
				if (h < 1) continue;
				t.Rect(x, (int)BoutY - h + 6, 1, 2 * h, Ombre);
				if (h >= r) { Fut(t, x, (int)BoutY, r); continue; }
				for (int j = -h; j < h; j++)   // le bois à nu, en deux facettes et une arête
				{
					float f = (float)j / h;
					t.Point(x, (int)BoutY + j, Vif[f < -0.25f ? 4 : f < 0.15f ? 3 : f < 0.7f ? 2 : 1]);
				}
			}
			t.Rect((int)BoutX, (int)(BoutY - reste), 2, Mathf.RoundToInt(2 * reste), Vif[3]);   // le bout scié, tant qu'il en reste
			for (int i = 0; i < n; i++)
			{
				Copeau(t, i);
				if (p.Coups[i].Valeur < 0.5) Entaille(t, i, r, reste, pente);
			}
			if (!Fini) Serpe(t, p);
		}

		// Un mauvais coup laisse une entaille sombre au bord de la pointe, et une écharde.
		private static void Entaille(ToileMiniJeu t, int i, int r, float reste, float pente)
		{
			float x = BoutX - 3f - i * Mathf.Min(15f, r / pente / PointeGeste.Total), h = Mathf.Min(r, reste + (BoutX - x) * pente), s = i % 2 == 0 ? -1f : 1f;
			var o = new Vector2(x, BoutY + s * h);
			t.Trait(o, o + new Vector2(-5f, -s * 5f), Noir); t.Trait(o + Vector2.Right, o + new Vector2(-4f, -s * 5f), Noir);
			t.Trait(o, o + new Vector2(5f, s * 4f), Vif[2]);
		}

		private static void Copeau(ToileMiniJeu t, int i)
		{
			var o = new Vector2(118f + i * 37 % 92, 132f + i * 11 % 17);
			t.Trait(o + Vector2.Down * 2f, o + new Vector2(11f, 2f), Ombre);
			t.Trait(o, o + new Vector2(8f, -2f), Vif[3]); t.Trait(o + Vector2.Down, o + new Vector2(10f, 0f), Ecorce[2]);
		}

		// La serpe suit la pente du coup ; un trait clair montre le chemin déjà taillé.
		private void Serpe(ToileMiniJeu t, PointeGeste p)
		{
			Vector2 o = Souris, u = new Vector2(1f, 0f).Rotated(0.2f);
			if (p.EnCoup)
			{
				var a = PointSerpe(p.DepartX, p.DepartY);
				if (a.DistanceTo(o) > 5f) u = (o - a).Normalized();
				t.Trait(a, o, Vif[4]); t.Trait(a + Vector2.Up, o + Vector2.Up, Vif[4]);
			}
			Vector2 n = u.Orthogonal();
			if (n.Y > 0f) n = -n;   // le dos de la lame reste au-dessus, côté main
			t.Polygone(Acier[2], o + u * 6f, o + u * 10f + n * 7f, o + u * 2f + n * 11f, o - u * 30f + n * 10f, o - u * 30f);
			t.Trait(o + u * 6f, o - u * 30f, Acier[4]);   // le tranchant
			t.Trait(o + u * 2f + n * 11f, o - u * 30f + n * 10f, Acier[1]);
			Vector2 m = o - u * 30f + n * 5f, f = m - u * 34f;
			t.Polygone(Manche[2], m - n * 4f, f - n * 4f, f + n * 4f, m + n * 4f);
			t.Trait(m + n * 4f, f + n * 4f, Manche[4]);
		}
	}
}
