// SYMBIOSE — HouseNode.Splats.cs (partial, sprint STRUCTURES & MAISON EN SPLATS ⑤, conception §3.2-3.3)
// La MAISON en splats : matériaux pavés et pièces cuits au ③ (chargeur : MaisonSplats.cs), lus en
// palette indexée par objets_sol.gdshader → la maison suit enfin le SOLEIL RÉEL (l'orientation cuite
// de chaque texel dit la normale de sa face ; WallLight ne sert plus qu'au repli). La géométrie est
// INCHANGÉE : coins, haut de mur et faîte viennent de WorldView.Maison (Setup), dimensions du moteur.
//
//  • MURS visibles : moellons pavés (variante tirée par case au hash, bords communs) + chaînage aux
//    deux arêtes ; mur ouest-monde : essentage sur sa moitié basse (règle de l'ancien dessin) ;
//    PIGNON (triangle vertical au-dessus d'un mur sans pan, ③) : essentage.
//  • TOIT : pan arrière puis pan avant en ardoise (cadres `pan_arriere` / `pan_avant`, pente-type
//    22/39 cuite : la pente géométrique 0,57 de WorldView.Maison est gardée, écart < 1°).
//  • PIÈCES : fenêtres et porte aux (u, v) de l'ancien DrawOpenings ; lucarne sur le pan sud ;
//    tronçons de faîtage tous les mètres, triés du fond vers l'avant, puis la souche de cheminée.
//
// 📖 LE REPÈRE DE FACE : un mur vu en iso est un parallélogramme ; dans le repère « cisaillé »
// (col = X − X₀, rangée = Y − Y₀ ∓ col/2, en texels du palier) il devient un RECTANGLE, et la
// texture cuite s'y pose sans déformation. On découpe donc dans ce repère (cases de moellons,
// bandes de chaînage, moitié basse) et on revient à l'écran par l'application inverse.
//
// Lots recalculés au Setup (rotation D35, snapshot) et au changement de palier seulement (_Process
// compare une signature) — jamais par image. Déterministe (hash), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class HouseNode
	{
		private const string RFenetre = "maison_fenetre", RPorte = "maison_porte", RLucarne = "maison_lucarne",
			RCheminee = "maison_cheminee", RFaitage = "maison_faitage";
		private const float CourseLucarne = 0.42f;   // pied de la lucarne : 42 % de la course du pan (ancien dessin)
		internal const float PosCheminee = 0.3f;     // souche à 30 % du faîte depuis apexA (ancien dessin ; girouette ⑥)

		private readonly Passes _passes = new();
		private int _signature = int.MinValue;

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		/// <summary>Repère de face : origine (texels, arrondie) + sens (+1 face gauche, −1 droite).</summary>
		private readonly struct Repere
		{
			private readonly Vector2 _a, _d;
			private readonly float _s, _z;

			public Repere(Vector2 origine, float sens, Vector2 decalage, float z)
			{
				_d = decalage; _z = z; _s = sens;
				_a = ((origine + decalage) * z).Round();
			}

			public Vector2 Face(Vector2 p)
			{
				Vector2 g = (p + _d) * _z - _a;
				return new Vector2(g.X, g.Y - _s * g.X / 2f);
			}

			public Vector2 Local(Vector2 f) => (new Vector2(f.X, f.Y + _s * f.X / 2f) + _a) / _z - _d;
		}

		/// <summary>Dessin en splats ; false = repli (ancien dessin, matériau coupé).</summary>
		private bool DessinerSplats()
		{
			float z = WorldView.ZoomDensite;
			if (!MaisonSplats.Charger(z)) { Material = null; return false; }
			Material = PiecesSol.Materiau;
			Vector2 d = Position + ((GetParent() as Node2D)?.Position ?? Vector2.Zero);
			int[] visibles = { (_front + 3) % 4, _front };   // droite puis gauche (ordre de l'ancien dessin)
			int panAvant = Pignon(visibles[0]) ? visibles[1] : visibles[0];

			Pan((panAvant + 2) % 4, false, d, z);
			for (int v = 0; v < MaisonSplats.Variantes(MaisonSplats.Moellons); v++)
				foreach (int w in visibles) Moellons(w, v, d, z);
			foreach (int w in visibles) Chainages(w, d, z);
			foreach (int w in visibles) Essentage(w, d, z);
			Pan(panAvant, true, d, z);
			Baies(visibles);
			Toiture(panAvant);
			_passes.Dessiner(this);
			return true;
		}

		// --- Géométrie (celle de l'ancien dessin) --------------------------------------------

		/// <summary>Sens écran d'un segment : +1 = « \ » (face gauche), −1 = « / » (face droite).</summary>
		private static float Sens(Vector2 dir) => dir.X * dir.Y > 0f ? 1f : -1f;

		private static string Cote(float sens) => sens > 0f ? "gauche" : "droite";

		/// <summary>Extrémités de faîte au-dessus des 2 coins hauts du mur `w` (ancien DrawRoofPane).</summary>
		private (Vector2 R0, Vector2 R1) Faite(int w)
		{
			Vector2 b0 = _corners[w] + _upWall, b1 = _corners[(w + 1) % 4] + _upWall;
			Vector2 r0 = b0.DistanceSquaredTo(_apexA) <= b0.DistanceSquaredTo(_apexB) ? _apexA : _apexB;
			Vector2 r1 = b1.DistanceSquaredTo(_apexA) <= b1.DistanceSquaredTo(_apexB) ? _apexA : _apexB;
			return (r0, r1);
		}

		/// <summary>Mur PIGNON : ses deux coins hauts montent au même bout de faîte (triangle vertical).</summary>
		private bool Pignon(int w)
		{
			var (r0, r1) = Faite(w);
			return r0 == r1;
		}

		/// <summary>Repère du mur `w` (origine = coin au sol le plus à gauche) et son polygone de face.</summary>
		private (Repere R, List<Vector2> F, float L, float H, float S) Mur(int w, Vector2 d, float z)
		{
			Vector2 b0 = _corners[w], b1 = _corners[(w + 1) % 4];
			Vector2 a = b0.X <= b1.X ? b0 : b1, b = b0.X <= b1.X ? b1 : b0;
			float s = Sens(b1 - b0);
			var r = new Repere(a, s, d, z);
			var f = new List<Vector2> { r.Face(a), r.Face(b), r.Face(b + _upWall), r.Face(a + _upWall) };
			return (r, f, f[1].X, f[3].Y, s);
		}

		// --- Murs ------------------------------------------------------------------------------

		/// <summary>Cases de moellons de la variante `v` : grille de cellules dans le repère de face.</summary>
		private void Moellons(int w, int v, Vector2 d, float z)
		{
			var (r, f, l, h, s) = Mur(w, d, z);
			var c = MaisonSplats.De(MaisonSplats.Moellons, "mur", Cote(s), v);
			int nv = MaisonSplats.Variantes(MaisonSplats.Moellons);
			float cw = c.Taille.X, ch = c.Taille.Y;
			for (int k = Mathf.FloorToInt(0f / cw); k * cw < l; k++)
				for (int m = Mathf.FloorToInt(h / ch); m * ch < 0f; m++)
				{
					if (Mathf.Min((int)(Hash01(4 + w, k, m) * nv), nv - 1) != v) continue;
					Paver(r, Couper(f, k * cw, (k + 1) * cw, m * ch, (m + 1) * ch), c, 0f);
				}
		}

		/// <summary>Chaînage harpé aux deux arêtes (bande non périodique en u, coin à son bord).</summary>
		private void Chainages(int w, Vector2 d, float z)
		{
			var (r, f, l, _, s) = Mur(w, d, z);
			var g = MaisonSplats.De(MaisonSplats.Chainage, "mur", Cote(s) + "_coin_g");
			var dr = MaisonSplats.De(MaisonSplats.Chainage, "mur", Cote(s) + "_coin_d");
			Paver(r, Couper(f, 0f, g.Taille.X, float.MinValue, float.MaxValue), g, 0f);
			Paver(r, Couper(f, l - dr.Taille.X, l, float.MinValue, float.MaxValue), dr, l - dr.Taille.X);
		}

		/// <summary>Essentage : moitié basse du mur ouest-monde (entre chaînages) + pignon visible.</summary>
		private void Essentage(int w, Vector2 d, float z)
		{
			var (r, f, l, h, s) = Mur(w, d, z);
			var e = MaisonSplats.De(MaisonSplats.Essentage, "mur", Cote(s));
			if (w == _westWall)
			{
				float bande = MaisonSplats.De(MaisonSplats.Chainage, "mur", Cote(s) + "_coin_g").Taille.X;
				Paver(r, Couper(f, bande, l - bande, h / 2f, 0f), e, 0f);
			}
			if (!Pignon(w)) return;
			Vector2 b0 = _corners[w] + _upWall, b1 = _corners[(w + 1) % 4] + _upWall;
			Paver(r, new List<Vector2> { r.Face(b0), r.Face(b1), r.Face(Faite(w).R0) }, e, 0f);
		}

		// --- Toit --------------------------------------------------------------------------------

		/// <summary>Pan d'ardoise au-dessus du mur `w` (repère ancré à l'égout, côté gauche).</summary>
		private void Pan(int w, bool avant, Vector2 d, float z)
		{
			Vector2 b0 = _corners[w] + _upWall, b1 = _corners[(w + 1) % 4] + _upWall;
			var (r0, r1) = Faite(w);
			float s = Sens(b1 - b0);
			var r = new Repere(b0.X <= b1.X ? b0 : b1, s, d, z);
			var c = MaisonSplats.De(MaisonSplats.Toit, avant ? "pan_avant" : "pan_arriere", Cote(s));
			Paver(r, new List<Vector2> { r.Face(b0), r.Face(b1), r.Face(r1), r.Face(r0) }, c, 0f);
		}

		// --- Pièces ------------------------------------------------------------------------------

		/// <summary>Fenêtres et porte aux positions (u, v) de l'ancien DrawOpenings (attache = centre
		/// de la baie) ; le mur ouest-monde n'en a pas (essentage).</summary>
		private void Baies(int[] visibles)
		{
			var fen = MaisonSplats.Piece(RFenetre);
			var porte = MaisonSplats.Piece(RPorte);
			foreach (int w in visibles)
			{
				if (w == _westWall) continue;
				string pose = Cote(Sens(_corners[(w + 1) % 4] - _corners[w]));
				var us = w == 2 ? new[] { 0.23f, 0.77f } : new[] { 0.29f, 0.71f };
				if (fen.J != null)
					foreach (float u in us)
						MaisonSplats.PoserPiece(_passes.Lot(fen.J.Tex), fen, RFenetre, pose, QuadPoint(w, u, w == 2 ? 0.47f : 0.48f));
				if (w == 2 && porte.J != null)
					MaisonSplats.PoserPiece(_passes.Lot(porte.J.Tex), porte, RPorte, pose, QuadPoint(w, 0.5f, 0.32f));
			}
		}

		/// <summary>Lucarne sur le pan sud (s'il est le pan avant), puis faîtage trié du fond (haut de
		/// l'écran) vers l'avant, puis la souche de cheminée par-dessus.</summary>
		private void Toiture(int panAvant)
		{
			if (panAvant == 2)
			{
				var luc = MaisonSplats.Piece(RLucarne);
				var (r0, r1) = Faite(2);
				Vector2 egout = (_corners[2] + _corners[3]) / 2f + _upWall;
				if (luc.J != null)
					MaisonSplats.PoserPiece(_passes.Lot(luc.J.Tex), luc, RLucarne,
						Cote(Sens(_corners[3] - _corners[2])), egout.Lerp((r0 + r1) / 2f, CourseLucarne));
			}
			string pose = Cote(Sens(_apexB - _apexA));
			float m = WorldView.WorldToScreenOffset(100f, 0f).Length();   // px écran d'un mètre le long d'un axe
			int n = Mathf.Max(1, Mathf.RoundToInt(_apexA.DistanceTo(_apexB) / m));
			// RETOURS F5 SPLATS ④ (D146 l) : la souche se pose APRÈS tout le faîtage. Triée avec lui,
			// le tronçon d'un mètre posé juste devant elle (Y plus grand) passait par-dessus son pied
			// — « le toit dépasse sur la cheminée » (vues 0 et 3). La souche est plus haute que le
			// faîte et le traverse : rien du faîtage ne doit la couvrir ; la seule erreur restante
			// (le chapeau de faîte devant son pied caché sur quelques px) ne se voit pas.
			var poses = new List<Vector2>();
			for (int i = 0; i < n; i++) poses.Add(_apexA.Lerp(_apexB, (i + 0.5f) / n));
			poses.Sort((a, b) => a.Y.CompareTo(b.Y));
			var fait = MaisonSplats.Piece(RFaitage);
			var chem = MaisonSplats.Piece(RCheminee);
			if (fait.J != null)
				foreach (var p in poses) MaisonSplats.PoserPiece(_passes.Lot(fait.J.Tex), fait, RFaitage, pose, p);
			if (chem.J != null)
				MaisonSplats.PoserPiece(_passes.Lot(chem.J.Tex), chem, RCheminee, pose, _apexA.Lerp(_apexB, PosCheminee));
		}

		// --- Pavage --------------------------------------------------------------------------------

		/// <summary>Polygone convexe `f` (repère de face) pavé par la cellule `c`, une fois par couche ;
		/// `decalCol` = colonne de face où commence la cellule (bande de chaînage côté droit).</summary>
		private void Paver(Repere r, List<Vector2> f, MaisonSplats.Cellule c, float decalCol)
		{
			if (f.Count < 3) return;
			var lot = _passes.Lot(c.Tex);
			Vector2 Uv(Vector2 p) => new((p.X - decalCol) / c.Taille.X, p.Y / c.Taille.Y);
			for (int k = 0; k < c.Couches.Length; k++)
			{
				Color code = MaisonSplats.CodeCouche(c.Couches[k], k);
				for (int i = 1; i + 1 < f.Count; i++)
					lot.TriangleUv(r.Local(f[0]), Uv(f[0]), r.Local(f[i]), Uv(f[i]), r.Local(f[i + 1]), Uv(f[i + 1]), code);
			}
		}

		/// <summary>Polygone convexe coupé par la boîte [c0, c1] × [r0, r1] (Sutherland-Hodgman).</summary>
		private static List<Vector2> Couper(List<Vector2> p, float c0, float c1, float r0, float r1)
		{
			p = DemiPlan(p, 0, c0, 1f);
			p = DemiPlan(p, 0, c1, -1f);
			p = DemiPlan(p, 1, r0, 1f);
			return DemiPlan(p, 1, r1, -1f);
		}

		private static List<Vector2> DemiPlan(List<Vector2> p, int axe, float lim, float sens)
		{
			var res = new List<Vector2>(p.Count + 2);
			for (int i = 0; i < p.Count; i++)
			{
				Vector2 a = p[i], b = p[(i + 1) % p.Count];
				float da = sens * (a[axe] - lim), db = sens * (b[axe] - lim);
				if (da >= 0f) res.Add(a);
				if ((da >= 0f) != (db >= 0f)) res.Add(a.Lerp(b, da / (da - db)));
			}
			return res;
		}
	}
}
