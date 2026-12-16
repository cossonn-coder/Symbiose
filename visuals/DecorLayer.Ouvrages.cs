// SYMBIOSE — DecorLayer.Ouvrages.cs (sprint RIVIÈRE & CHEMIN EN SPLATS ④)
// Partial de DecorLayer : les gestes de paysage sur l'eau deviennent VISIBLES (R1, philo #5/#6 :
// action → conséquence qu'on voit). Lu dans le bloc `ceinture` du pont (DecorLayer.Pont.cs) :
//   • `ouvrage == "endiguer"` → SEUIL DE PIERRES en travers du lit, côté aval, fascines aux
//     deux extrémités (côté amont : elles tiennent la berge où l'eau monte) ;
//   • `ouvrage == "deriver"`  → RIGOLE : un bras d'eau étroit (même shader que la rivière, ruban
//     de `_lotEau`) qui quitte le lit vers l'extérieur de la ceinture en descendant vers l'aval,
//     bordé de fascines ;
//   • `ouvrage_rompu`         → RESTES (pierres éparses, pieux cassés) à l'emplacement de
//     l'ouvrage, de moins en moins nombreux avec `annees_depuis_rupture` — pas d'alpha : on
//     RETIRE des pièces (miroir de `RESTES_DUREE_ANS` = 3 ans, fields/peripherie.py).
// Les pièces vont au nœud OuvragesLisiere (couche à part) ; seule la rigole touche la maille.
//
// 📖 Pédagogie : la LARGEUR de l'eau reste celle du moteur (FacteurLit, uniforme sur le
// secteur) — le seuil ne fabrique pas une marche d'eau qu'aucune donnée ne porte ; il marque
// OÙ l'homme a posé la main. Position au hash du secteur : déterministe (philo #3), différente
// d'un terrain à l'autre (philo #7). Purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;
using PoseOuvrage = Symbiose.OuvragesLisiere.PoseOuvrage;

namespace Symbiose
{
	public partial class DecorLayer : Node2D
	{
		private const float BergeRiviereCm = DepthCm * 0.11f;   // haut de berge (comme les aplats)
		private const float RestesDureeAns = 3f;                 // miroir de RESTES_DUREE_ANS (Python)
		// Rigole (placeholders F5) : demi-largeurs d'eau / de lit, pente vers l'aval, pas du ruban.
		private const float RigoleEauCm = 30f, RigoleLitCm = 60f, RigolePente = 0.45f, RigolePasCm = 30f;
		private const float RigoleMinCm = 80f;                   // plus court : pas de place, pas de rigole
		// Départ DANS l'eau de la rivière, juste avant son bord : là l'eau est déjà peu profonde des
		// deux côtés, la couture ne se voit pas (plus loin dans le chenal, si — capture ④).
		private const float BoucheRigoleCm = 30f;
		private const float FonduBoucheCm = 50f;                 // longueur où la bouche passe de l'eau au lit

		private OuvragesLisiere _ouvrages;
		private readonly List<PoseOuvrage> _posesOuvrages = new();

		private void CreerOuvrages()
		{
			_ouvrages = new OuvragesLisiere { Name = "Ouvrages" };
			AddChild(_ouvrages);   // après RiviereEau / RiviereRives : devant l'eau
		}

		/// <summary>Demi-largeur d'eau de la rivière (cm), pilotée par la ligne d'eau du pont.</summary>
		private static float DemiEauRiviere(Secteur s) => DepthCm * 0.22f * FacteurLit(s);

		// Sens de l'aval le long du bord (+1 = u croissant) : même bit que RubanLit.
		private static float SensAval(Secteur s) => (s.SeedSecteur >> 7 & 1u) == 1u ? -1f : 1f;

		// Abscisse de l'ouvrage : dans la moitié AVAL du secteur, au hash.
		private static float UOuvrage(Secteur s)
		{
			uint h = Melange(s.SeedSecteur ^ 0x5e11u);
			return WorldView.WorldCm * (0.5f + SensAval(s) * (0.15f + 0.2f * (h & 0xff) / 255f));
		}

		// --- Rigole -----------------------------------------------------------------------

		// Départ (u, d) et longueur de la rigole : du chenal (dans l'eau, pour que les deux eaux
		// se rejoignent) jusqu'au fond de la ceinture.
		private static bool Rigole(Secteur s, out float u0, out float d0, out float longueur)
		{
			u0 = UOuvrage(s);
			d0 = AxeLit(s, u0) + DemiEauRiviere(s) - BoucheRigoleCm;
			longueur = DepthCm - 30f - d0;
			return s.DuPont && s.Ouvrage == "deriver" && longueur >= RigoleMinCm;
		}

		/// <summary>Une pièce de berge (rive extérieure) en u tomberait-elle dans la bouche de la rigole ?</summary>
		private static bool SurBoucheRigole(Secteur s, float u) =>
			Rigole(s, out float u0, out _, out _) && Mathf.Abs(u - u0) < RigoleLitCm + 30f;

		// Point (u, d) de l'axe de la rigole à la distance l du départ : elle file vers l'extérieur
		// en dérivant vers l'aval, avec un léger méandre.
		private static Vector2 AxeRigole(Secteur s, float u0, float d0, float l) =>
			new(u0 + SensAval(s) * RigolePente * l + 25f * Ondulation(s.SeedSecteur ^ 0x71u, l / 120f), d0 + l);

		// Normale unitaire (repère (u, d), isométrique au monde) de l'axe en l.
		private static Vector2 NormaleRigole(Secteur s, float u0, float d0, float l)
		{
			Vector2 t = (AxeRigole(s, u0, d0, l + 1f) - AxeRigole(s, u0, d0, l - 1f)).Normalized();
			return new Vector2(t.Y, -t.X);
		}

		/// <summary>Ruban de la rigole dans `_lotEau` (contrat d'eau_riviere.gdshader), APRÈS le
		/// lit : son eau coupe la berge de la rivière. Tant que le ruban est DANS l'eau de la rivière,
		/// il n'est que de l'eau (lit = eau, part d'eau 1) ; son lit (gravier, vase, fondu) s'ouvre
		/// sur FonduBoucheCm en franchissant la berge — pas de large arête droite sur le gravier (capture ④).</summary>
		private void DrawRigole(Secteur s)
		{
			if (!Rigole(s, out float u0, out float d0, out float lg)) return;
			float bord = AxeLit(s, u0) + DemiEauRiviere(s) - d0;   // distance au bord d'eau de la rivière
			Vector2 a = EdgePoint(s.Cote, u0, d0), b = EdgePoint(s.Cote, AxeRigole(s, u0, d0, lg).X, d0 + lg);
			float ang = Mathf.PosMod(Mathf.Atan2(b.Y - a.Y, b.X - a.X) / Mathf.Tau, 1f);
			int n = Mathf.CeilToInt(lg / RigolePasCm);
			Vector2 g0 = default, d0p = default;
			Color cg0 = default, cd0 = default;
			for (int i = 0; i <= n; i++)
			{
				float l = Mathf.Min(i * RigolePasCm, lg);
				// Largeur d'eau constante ; le LIT s'ouvre autour d'elle en franchissant la berge.
				float demi = Mathf.Lerp(RigoleEauCm, RigoleLitCm, Mathf.Clamp((l - bord + FonduBoucheCm * 0.4f) / FonduBoucheCm, 0f, 1f));
				Vector2 p = AxeRigole(s, u0, d0, l), nm = NormaleRigole(s, u0, d0, l) * demi;
				float e = RigoleEauCm / demi;
				Vector2 g1 = EdgePoint(s.Cote, p.X - nm.X, p.Y - nm.Y), d1 = EdgePoint(s.Cote, p.X + nm.X, p.Y + nm.Y);
				Color cg1 = new(0f, e, ang, 1f), cd1 = new(1f, e, ang, 1f);
				if (i > 0)
				{
					Sommet(g0, cg0); Sommet(d0p, cd0); Sommet(d1, cd1);
					Sommet(g0, cg0); Sommet(d1, cd1); Sommet(g1, cg1);
				}
				g0 = g1; d0p = d1; cg0 = cg1; cd0 = cd1;
			}
		}

		// --- Pièces (nœud OuvragesLisiere) ---------------------------------------------------

		/// <summary>Recalcule les pièces d'ouvrage du profil courant et les publie (Build, et
		/// chaque snapshot même quand la maille ne change pas : les restes vieillissent).</summary>
		private void PublierOuvrages()
		{
			if (_ouvrages == null) return;
			_posesOuvrages.Clear();
			_posesDevant.Clear();
			if (_profile.Secteurs != null)
				foreach (var s in _profile.Secteurs)
				{
					if (s.DuPont && s.Motif == Motif.Riviere) PosesOuvrage(s, _posesOuvrages);
					PosesFranchissement(s);   // ⑤ : passerelle, marches (DecorLayer.Franchissements.cs)
				}
			_ouvrages.Publier(_posesOuvrages);
			_ouvragesDevant?.Publier(_posesDevant);
		}

		private static void PosesOuvrage(Secteur s, List<PoseOuvrage> poses)
		{
			float u0 = UOuvrage(s), ax = AxeLit(s, u0), half = DemiEauRiviere(s);
			float travers = Angle(s, u0, 0f, u0, 1f), leLong = Angle(s, 0f, ax, 1f, ax);
			if (s.Ouvrage == "endiguer")
			{
				// Seuil : segments de 100 cm répétés d'une rive à l'autre (un peu dans la berge).
				foreach (var (d, k) in Repartir(ax - half - 30f, ax + half + 30f, 100f))
					poses.Add(new(OuvragesLisiere.RSeuil, (int)(Hk(s, k, 61u) % 3u), travers, Monde(s, u0, d)));
				float uf = u0 - SensAval(s) * 55f;   // côté amont du seuil
				for (int r = -1; r <= 1; r += 2)
					poses.Add(new(OuvragesLisiere.RFascine, (int)(Hk(s, r, 63u) & 1u), leLong,
						Monde(s, uf, ax + r * (half + BergeRiviereCm * 0.25f))));
			}
			if (Rigole(s, out float ru, out float rd, out float lg))
				for (float l = (ax + half - rd) + 110f; l < lg - 40f; l += 100f)
				{
					// Un seul segment par pas, rive au hash, un pas sur trois sans : des pieux
					// qui tiennent la rive par endroits, pas une palissade qui cache l'eau (capture ④).
					uint h = Hk(s, (int)l, 65u);
					if (h % 3u == 0u) continue;
					int r = (h >> 2 & 1u) == 0u ? -1 : 1;
					Vector2 p = AxeRigole(s, ru, rd, l), nm = NormaleRigole(s, ru, rd, l) * RigoleLitCm;
					Vector2 q = AxeRigole(s, ru, rd, l + 1f);
					poses.Add(new(OuvragesLisiere.RFascine, (int)(h >> 4 & 1u),
						Angle(s, p.X, p.Y, q.X, q.Y), Monde(s, p.X + r * nm.X, p.Y + r * nm.Y)));
				}
			if (s.OuvrageRompu != null) PosesRestes(s, poses, u0, ax, half, travers);
		}

		// RESTES : amas de 120 cm sur la ligne de l'ancien ouvrage, moins nombreux avec l'âge.
		private static void PosesRestes(Secteur s, List<PoseOuvrage> poses, float u0, float ax, float half, float travers)
		{
			var amas = new List<(uint H, Vector2 Monde, float Angle)>();
			if (s.OuvrageRompu == "endiguer")
				foreach (var (d, k) in Repartir(ax - half, ax + half, 120f))
					amas.Add((Hk(s, k, 67u), Monde(s, u0, d), travers));
			else
			{
				float d0 = ax + half - BoucheRigoleCm, l0 = BoucheRigoleCm + 20f;   // dès la berge
				for (int k = 0; k < 3; k++)
				{
					Vector2 p = AxeRigole(s, u0, d0, l0 + 120f * k), q = AxeRigole(s, u0, d0, l0 + 1f + 120f * k);
					amas.Add((Hk(s, k, 67u), Monde(s, p.X, p.Y), Angle(s, p.X, p.Y, q.X, q.Y)));
				}
			}
			float t = Mathf.Clamp(s.AnneesRupture / RestesDureeAns, 0f, 1f);
			int garder = Mathf.CeilToInt(amas.Count * (1f - t) - 0.001f);
			// Les amas qui restent : les plus « solides » au hash (même ordre à chaque snapshot).
			amas.Sort((a, b) => a.H.CompareTo(b.H));
			for (int i = 0; i < garder; i++)
				poses.Add(new(OuvragesLisiere.RRestes, (int)(amas[i].H >> 8 & 0xffu) % 3, amas[i].Angle, amas[i].Monde));
		}

		// Centres de segments de longueur ~`pas` couvrant [a, b], avec leur rang.
		private static IEnumerable<(float D, int K)> Repartir(float a, float b, float pas)
		{
			int n = Mathf.Max(1, Mathf.RoundToInt((b - a) / pas));
			for (int k = 0; k < n; k++) yield return (a + (k + 0.5f) * (b - a) / n, k);
		}

		private static uint Hk(Secteur s, int k, uint canal) => HashCase(s.SeedSecteur, k, 0, canal);

		// Point cm MONDE de (u, d) du repère local du bord.
		private static Vector2 Monde(Secteur s, float u, float d) => EdgeMonde(s.Cote, u, d);

		// Angle MONDE (rad) de la direction (u0, d0) → (u1, d1) du repère local du bord.
		private static float Angle(Secteur s, float u0, float d0, float u1, float d1)
		{
			Vector2 v = EdgeMonde(s.Cote, u1, d1) - EdgeMonde(s.Cote, u0, d0);
			return Mathf.Atan2(v.Y, v.X);
		}
	}
}
