// SYMBIOSE — DecorLayer.Mare.cs (sprint RIVIÈRE & CHEMIN EN SPLATS ④)
// Partial de DecorLayer : la MARE CREUSÉE EN LISIÈRE (geste `creuser` sur un secteur de ceinture,
// `creuser_secteur` côté Python). Un secteur NON rivière dont la ligne d'eau du pont est > 0
// porte une mare : avant ce tronçon la vue ne la dessinait pas du tout (FacteurLit ne sert qu'à
// la rivière) — le geste était invisible.
//   • eau : même shader que la rivière (eau_riviere.gdshader, ruban de `_lotEau`), mais EAU
//     DORMANTE (COLOR.a = 0 : pas de traits de courant) ; bord de vase tramé vers le sol voisin ;
//   • berges : galets, roseaux, herbe du kit (même règle que DrawBerges), lot « rives » ;
//   • taille ∝ ligne d'eau (chaque coup de bêche +20 cm, MARE_LIGNE_EAU_CM) ; position au
//     hash du secteur, HORS du chemin (SurChemin) et au-delà de la frontière sinueuse ;
//   • les arbres d'une forêt / friche n'y poussent pas (SurMare, patron SurChemin) — une mare
//     creusée en sous-bois s'ouvre en clairière.
//
// 📖 Pédagogie — un disque dans un shader « de rivière » : le shader ne connaît qu'un nombre,
// « travers » (0 rive → 0,5 axe → 1 rive). Un éventail de triangles dont le CENTRE vaut 0,5
// et tout le POURTOUR 0 fait varier ce nombre linéairement du centre au bord : chaque pixel
// sait donc à quelle fraction du rayon il est — exactement ce qu'il faut pour placer l'eau, la
// vase et le fondu. Même contrat de sommet, autre géométrie.
// Déterministe (hash du secteur), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class DecorLayer : Node2D
	{
		private const float MareBergeCm = 45f;      // couronne de vase/galets autour de l'eau
		private const int MareCotes = 32;           // pourtour (le disque se lit rond à ×8)

		private readonly record struct MareLisiere(float U, float D, float R);   // centre (u, d), rayon d'eau (cm)

		/// <summary>Mare du secteur (centre dans le repère local du bord, rayon d'eau en cm) ; false
		/// sans mare. Placeholders F5 : 60 cm + 2 × ligne d'eau (1 coup de bêche ≈ 1 m de rayon).</summary>
		private bool MareDe(Secteur s, out MareLisiere m)
		{
			m = default;
			if (!s.DuPont || s.Motif == Motif.Riviere || s.LigneEauCm <= 0f) return false;
			float r = 60f + 2f * s.LigneEauCm, rl = r + MareBergeCm, W = WorldView.WorldCm;
			float u = Mathf.Lerp(rl + 100f, W - rl - 100f, (Melange(s.SeedSecteur ^ 0x3a7eu) & 0xffff) / 65535f);
			if (s.Cote == _cheminCote)
			{
				// Hors du chemin : poussée du côté où elle tient dans le secteur.
				float ecart = CheminLargeCm / 2f + rl + 60f;
				if (Mathf.Abs(u - _cheminU) < ecart)
				{
					float a = _cheminU - ecart, b = _cheminU + ecart;
					u = a >= rl + 40f && (u < _cheminU || b > W - rl - 40f) ? a : b;
				}
			}
			m = new MareLisiere(u, AmplitudeCm + rl + 40f, r);
			return true;
		}

		/// <summary>Un arbre en (cote, u) pousserait-il dans la clairière de la mare ?</summary>
		private bool SurMare(Secteur s, float u) =>
			MareDe(s, out var m) && Mathf.Abs(u - m.U) < m.R + MareBergeCm + CheminMargeArbreCm;

		// Dispatch depuis DrawMotif (prairie, forêt, friche) : sur le tapis, sous les arbres.
		private void DrawMare(Secteur s)
		{
			if (!RiviereSplats || !MareDe(s, out var m)) return;
			if (_lotEau != null) RubanMare(s, m);
			SurEau(s, () => DrawBergesMare(s, m));
		}

		// Rayon du pourtour à l'angle a : un rond un peu bosselé (2 harmoniques au hash).
		private static float BordMare(Secteur s, float a)
		{
			uint h = Melange(s.SeedSecteur ^ 0x4d1u);
			return 1f + 0.06f * Mathf.Sin(2f * a + (h & 0xff) / 40f) + 0.04f * Mathf.Sin(3f * a + (h >> 8 & 0xff) / 40f);
		}

		// Éventail centre → pourtour, codé pour eau_riviere.gdshader (eau dormante : alpha 0).
		private void RubanMare(Secteur s, MareLisiere m)
		{
			float rl = m.R + MareBergeCm, e = m.R / rl;
			Color centre = new(0.5f, e, 0f, 0f), bord = new(0f, e, 0f, 0f);
			Vector2 c = EdgePoint(s.Cote, m.U, m.D), p0 = default;
			for (int k = 0; k <= MareCotes; k++)
			{
				float a = k * Mathf.Tau / MareCotes, r = rl * BordMare(s, a);
				Vector2 p = EdgePoint(s.Cote, m.U + Mathf.Cos(a) * r, m.D + Mathf.Sin(a) * r);
				if (k > 0) { Sommet(c, centre); Sommet(p0, bord); Sommet(p, bord); }
				p0 = p;
			}
		}

		// BERGES de la mare : même règle que DrawBerges (galets au ras de l'eau, massifs de
		// roseaux, herbe sur le haut), le long du pourtour.
		private void DrawBergesMare(Secteur s, MareLisiere m)
		{
			float z = ZoomConstr;
			float pas = Mathf.Max(PasTouffeMinCm, PasTouffePx / (z * WorldView.PxPerCmX));
			int n = Mathf.CeilToInt(Mathf.Tau * (m.R + MareBergeCm * 0.5f) / pas);
			_poses.Clear();
			for (int k = 0; k < n; k++)
			{
				uint h = HashCase(s.SeedSecteur, k, 0, 51u);
				float a = (k + ((h >> 8 & 0xff) / 255f - 0.5f) * 0.9f) * Mathf.Tau / n;
				float t = (h >> 16 & 0xff) / 255f;                   // 0 bord d'eau → 1 haut de rive
				bool massif = (HashCase(s.SeedSecteur, k / 4, 0, 53u) & 3u) == 0u;
				Piece f; Teinte te;
				if (massif && t < 0.55f) { f = Piece.Roseau; te = Teinte.Roseau; t *= 0.5f; }
				else if (t < 0.45f) { f = Piece.Galet; te = (h & 1u) == 0u ? Teinte.Roche : Teinte.RocheClaire; }
				else if ((h & 0xff) < 150u) { f = Piece.Herbe; te = Teinte.Prairie; }
				else continue;
				float r = (m.R + MareBergeCm * (t - 0.08f)) * BordMare(s, a);
				int decal = (h >> 4 & 3u) == 0u ? -1 : 0;
				_poses.Add(new Pose(EdgePoint(s.Cote, m.U + Mathf.Cos(a) * r, m.D + Mathf.Sin(a) * r),
					f, TailleZoom(f, decal), Melange(h), te, Colors.White));
			}
			PoserTriees(_poses);
		}
	}
}
