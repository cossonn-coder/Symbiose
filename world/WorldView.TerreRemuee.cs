// SYMBIOSE — WorldView.TerreRemuee.cs (partial de WorldView, PETITS CORRECTIFS ⑥)
// LE TROU ET LE TAS DE TERRE, visibles sans rien en main et à tous les paliers.
//  • TROU : une ouverture dans la parcelle, ses deux parois du fond, et un fond plus bas. La paroi est
//    haute de la profondeur encore ouverte : elle baisse à mesure que le trou se comble. Deux trous
//    voisins n'en font qu'un. Un trou gagné par la mare n'a pas de parois : c'est de la mare (PuddleLayer).
//  • TAS : une butte de terre en mottes, haute de ses centimètres, sur la parcelle d'avant.
// Tous deux sont à l'échelle vraie, alors que le reste du relief est aplati (ReliefExaggeration) : un
// coup de bêche fait 15 cm, et doit se lire à ×4. La butte dépasse donc un peu du relief ordinaire.
// Racines et fils restent à la bêche en main (WorldView.Trou.cs), dont le dessin couvre celui-ci.
//
// 📖 Pédagogie — pas de calque de plus : ces formes sont des triangles DANS le maillage du sol
// (WorldView.TapisSol.cs), émis au rang de leur parcelle. La terre haute de devant les couvre donc
// toute seule, l'eau et la neige du sol s'y posent, et rien ne se refait tant que le relief, le
// registre ou la vue ne changent pas. Un calque posé par-dessus aurait dû recalculer tout cela.
//
// 📖 Descendre de `d` cm sous terre revient, à l'écran, à avancer de `d` cm sur les deux axes du sol :
// `PxPerCmZ` = 2 × `PxPerCmY`. Tout le dessin du trou se fait donc à plat, dans le plan du jardin.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private const float BordTrouCm = 2.5f;   // la même ouverture que ParoisTrou
		private const float ParoiMaxCm = 30f;    // plus haute, la paroi cacherait le fond
		// Profil de la butte, du pied au sommet : part de la parcelle, part de la hauteur.
		private static readonly (float Part, float Haut)[] ProfilTas = { (1f, 0f), (0.8f, 0.6f), (0.5f, 1f) };

		// Parcelles remuées du dernier snapshot : cm de trou (négatif) ou de tas (positif).
		private readonly Dictionary<(string, int, int), float> _terreRemuee = new();
		private readonly HashSet<(string, int, int)> _trousDeMare = new();

		/// <summary>Lit `trous` et `tas_de_terre` (clé absente = aucun), avant le relief.</summary>
		private void LireTerreRemuee(GDict snap)
		{
			_terreRemuee.Clear();
			_trousDeMare.Clear();
			foreach (var (cle, signe) in new[] { ("trous", -1f), ("tas_de_terre", 1f) })
			{
				if (!snap.ContainsKey(cle)) continue;
				foreach (var (tuile, liste) in snap[cle].AsGodotDictionary())
					foreach (var v in liste.AsGodotArray())
					{
						var e = v.AsGodotArray();
						var ici = (tuile.AsString(), e[0].AsInt32(), e[1].AsInt32());
						if (signe < 0f && e.Count > 5 && e[5].AsBool()) _trousDeMare.Add(ici);
						else _terreRemuee[ici] = signe * e[2].AsSingle();
					}
			}
		}

		/// <summary>Terre remuée d'une parcelle : cm de trou en négatif, hauteur du tas (px) en positif,
		/// 0 ailleurs. L'ancien sol (Maj+F11) garde ses blocs unis.</summary>
		private float RemueeEn(string tuile, int r, int c, float rise)
		{
			if (!TapisSol.Actif || !_terreRemuee.TryGetValue((tuile, r, c), out float cm)) return 0f;
			return cm < 0f ? cm : Mathf.Min(rise, cm * PxPerCmZ);
		}

		// Ce que la butte ajoute au relief aplati pour être à l'échelle vraie (px).
		private float SurplusTas(string tuile, int r, int c) =>
			TapisSol.Actif && _terreRemuee.TryGetValue((tuile, r, c), out float cm) && cm > 0f
				? cm * PxPerCmZ * (1f - ReliefExaggeration) : 0f;

		// Couleur de sommet = consigne pour tapis_sol.gdshader. G = tons d'ombre, un quart chacun ;
		// B = 0,5 terre nue, 0 terre en mottes (ni herbe, ni litière, ni paillis, ni fentes) ; R et A =
		// ligne et colonne : une pente ou un fond glisse à l'écran, il garde l'eau de SA parcelle.
		private static Color Consigne(ReliefPlot p, bool mottes, int ombre) => new(p.R / 255f, 1f - 0.25f * ombre, mottes ? 0f : 0.5f, p.C / 255f);

		// --- Le tas ----------------------------------------------------------------------------

		/// <summary>Haut de la colonne d'une parcelle au-dessus du point (px), à la part `a` de sa
		/// demi-largeur : le bord arrière du dessus, ou la silhouette de la butte (WorldView.PointSol.cs).</summary>
		private static float SommetColonne(float rise, float tas, float a)
		{
			const float hh = TileHPx / 2f;
			if (tas <= 0f) return rise + hh * (1f - a);
			float pied = rise - tas, haut = pied + hh * (1f - a);
			for (int k = 1; k < ProfilTas.Length; k++)
			{
				var (p0, h0) = ProfilTas[k - 1];
				var (p1, h1) = ProfilTas[k];
				float h = a <= p1 ? tas * h1 + hh * (p1 - a) : a <= p0 ? tas * Mathf.Lerp(h1, h0, (a - p1) / (p0 - p1)) : 0f;
				haut = Mathf.Max(haut, pied + h);
			}
			return haut;
		}

		/// <summary>Hauteur (px) de la butte sous un point, `d` = 0 au milieu de la parcelle, 1 au bord :
		/// une plante y garde le pied dans la terre.</summary>
		private static float HauteurButte(float rise, float tas, float d)
		{
			for (int k = 1; k < ProfilTas.Length; k++)
			{
				var (p0, h0) = ProfilTas[k - 1];
				var (p1, h1) = ProfilTas[k];
				if (d >= p1) return rise - tas + tas * Mathf.Lerp(h1, h0, Mathf.Min(1f, (d - p1) / (p0 - p1)));
			}
			return rise;
		}

		// La butte : deux ceintures de pentes, celles du fond d'abord, puis le dessus.
		private static void EmettreTas(SolMaillage m, ReliefPlot p, Vector2 centre, float rise, float tas)
		{
			const float demi = PlotCm / 2f;
			var faces = new[] { new Vector2(0f, -1f), new Vector2(1f, 0f), new Vector2(0f, 1f), new Vector2(-1f, 0f) };
			System.Array.Sort(faces, (a, b) => WorldToScreenOffset(a.X, a.Y).Y.CompareTo(WorldToScreenOffset(b.X, b.Y).Y));
			for (int k = 1; k < ProfilTas.Length; k++)
				foreach (Vector2 f in faces)
				{
					Vector2 ecran = WorldToScreenOffset(f.X, f.Y), t = new(-f.Y, f.X);
					Color code = Consigne(p, true, ecran.Y < 0f ? 0 : ecran.X < 0f ? 1 : 2);
					Vector2 a = Coin(k - 1, f - t), b = Coin(k - 1, f + t), c = Coin(k, f + t), d = Coin(k, f - t);
					Poser(Leve(a, k - 1), Leve(b, k - 1), Leve(c, k), Leve(d, k), code);
				}
			int h = ProfilTas.Length - 1;
			Vector2 no = Coin(h, new(-1f, -1f)), ne = Coin(h, new(1f, -1f)), se = Coin(h, new(1f, 1f)), so = Coin(h, new(-1f, 1f));
			Poser(Leve(no, h), Leve(ne, h), Leve(se, h), Leve(so, h), Consigne(p, true, 0));

			// Le grain se lit là où le pixel tombe à l'écran, comme sur un sol plat : une pente ne l'étire pas.
			void Poser(Vector2 a, Vector2 b, Vector2 c, Vector2 d, Color code) =>
				m.AjouterQuad(a, b, c, d, ScreenToWorld(a), ScreenToWorld(b), ScreenToWorld(c), ScreenToWorld(d), code);

			Vector2 Coin(int k, Vector2 dir) => centre + dir * demi * ProfilTas[k].Part;
			Vector2 Leve(Vector2 w, int k) => WorldToScreen(w.X, w.Y) - new Vector2(0f, rise - tas + tas * ProfilTas[k].Haut);
		}

		// --- Le trou ---------------------------------------------------------------------------

		// Par-dessus le dessus de sa parcelle : deux parois, puis le fond. Tout se mesure depuis le coin
		// du fond à l'écran, (u, v) en cm vers nous, l'un le long des x, l'autre le long des y.
		private void EmettreTrou(SolMaillage m, SolTuile tuile, ReliefPlot p, float rise, float profondeurCm)
		{
			int sx = SensX, sy = SensY;
			float d = Mathf.Min(profondeurCm, ParoiMaxCm), h = d * PxPerCmZ;
			var (paroiU, paroiV, u0, v0, u1, v1, fu, fv) = Ouverture(p.Tile, p.R, p.C, d);
			// Paroi au fond de l'axe u : elle regarde vers la droite de l'écran si u y descend à droite.
			float g = -1f - 2f * (64 * p.R + p.C);
			bool uDroite = WorldToScreenOffset(sx, 0f).X > 0f;
			Vector2 haut = new(uDroite ? g - 1f : g, 0f), bas = new(uDroite ? g - 1f : g, h);
			if (paroiU) m.AjouterQuad(E(u0, v0), E(u0, v1), E(fu, v1), E(fu, fv), haut, haut, bas, bas, Consigne(p, false, uDroite ? 0 : 1));
			haut.X = bas.X = uDroite ? g : g - 1f;
			if (paroiV) m.AjouterQuad(E(u0, v0), E(u1, v0), E(u1, fv), E(fu, fv), haut, haut, bas, bas, Consigne(p, false, uDroite ? 1 : 0));
			// Le fond : la terre qu'on y voit est celle qui se trouve `d` plus bas.
			m.AjouterQuad(E(fu, fv), E(u1, fv), E(u1, v1), E(fu, v1), F(fu, fv), F(u1, fv), F(u1, v1), F(fu, v1), Consigne(p, false, 1));

			Vector2 Monde(float u, float v) => tuile.Origine + new Vector2(p.C * PlotCm + (sx > 0 ? u : PlotCm - u), p.R * PlotCm + (sy > 0 ? v : PlotCm - v));
			Vector2 E(float u, float v) { Vector2 w = Monde(u, v); return WorldToScreen(w.X, w.Y) - new Vector2(0f, rise); }
			Vector2 F(float u, float v) => Monde(u - d, v - d);
		}

		// L'ouverture d'un trou, en cm depuis le coin du fond de l'écran : u le long des colonnes, v le long des
		// lignes. (u0, v0) → (u1, v1) = le bord ; (fu, fv) = où commence le fond, au pied des parois.
		private (bool ParoiU, bool ParoiV, float U0, float V0, float U1, float V1, float Fu, float Fv) Ouverture(string tuile, int r, int c, float d)
		{
			int sx = SensX, sy = SensY;
			bool Trou(int dr, int dc) => _terreRemuee.TryGetValue((tuile, r + dr, c + dc), out float cm) && cm < 0f;
			// Côté d'un trou voisin : ni bord ni paroi, l'ouverture continue.
			bool paroiU = !Trou(0, -sx), paroiV = !Trou(-sy, 0);
			float u0 = paroiU ? BordTrouCm : 0f, v0 = paroiV ? BordTrouCm : 0f;
			float u1 = PlotCm - (Trou(0, sx) ? 0f : BordTrouCm), v1 = PlotCm - (Trou(sy, 0) ? 0f : BordTrouCm);
			return (paroiU, paroiV, u0, v0, u1, v1, u0 + (paroiU ? d : 0f), v0 + (paroiV ? d : 0f));
		}

		/// <summary>Le fond visible d'un trou, pour ce qui tombe dedans : son centre à l'écran et ses
		/// demi-côtés le long des colonnes et des lignes (cm). null = pas de trou. Dépend de la vue :
		/// à lire au moment de dessiner.</summary>
		private (Vector2 Centre, Vector2 DemiCm)? FondTrou(string tuile, int r, int c)
		{
			float rise = EpaisseurPxAt(tuile, r, c), cm = RemueeEn(tuile, r, c, rise);
			if (cm >= 0f) return null;
			var (_, _, _, _, u1, v1, fu, fv) = Ouverture(tuile, r, c, Mathf.Min(-cm, ParoiMaxCm));
			// La parcelle de devant, plus haute, cache le bas du trou : un point levé de n cm se dessine comme un
			// point du sol n cm plus loin, en u comme en v.
			float Cache(int rr, int cc)
			{
				float h = EpaisseurPxAt(tuile, rr, cc), tas = Mathf.Max(0f, RemueeEn(tuile, rr, cc, h)), max = 0f;
				foreach (var (part, haut) in ProfilTas)
					max = Mathf.Max(max, (h - tas + tas * haut - rise) / PxPerCmZ - (1f - part) * PlotCm / 2f);
				return max;
			}
			u1 = Mathf.Max(fu, Mathf.Min(u1, PlotCm - Cache(r, c + SensX)));
			v1 = Mathf.Max(fv, Mathf.Min(v1, PlotCm - Cache(r + SensY, c)));
			float u = (fu + u1) / 2f, v = (fv + v1) / 2f;
			Vector2 w = _origins[tuile] + new Vector2(c * PlotCm + (SensX > 0 ? u : PlotCm - u), r * PlotCm + (SensY > 0 ? v : PlotCm - v));
			return (WorldToScreen(w.X, w.Y) - new Vector2(0f, rise), new Vector2(u1 - fu, v1 - fv) / 2f);
		}

		// --- L'ordre de peinture ---------------------------------------------------------------

		// Sens (+1 / −1) où l'on parcourt colonnes et lignes pour aller du fond vers l'avant de l'écran.
		private static int SensX => WorldToScreenOffset(1f, 0f).Y > 0f ? 1 : -1;
		private static int SensY => WorldToScreenOffset(0f, 1f).Y > 0f ? 1 : -1;

		/// <summary>Rangs des parcelles d'une tuile, du fond vers l'avant dans la vue courante : une terre
		/// haute couvre ce qui est derrière elle. PointSol suit le même ordre.</summary>
		private static IEnumerable<int> OrdrePeinture(SolTuile t)
		{
			int sx = SensX, sy = SensY;
			for (int r = sy > 0 ? 0 : t.Rows - 1; r >= 0 && r < t.Rows; r += sy)
				for (int c = sx > 0 ? 0 : t.Cols - 1; c >= 0 && c < t.Cols; c += sx)
					yield return r * t.Cols + c;
		}
	}
}
