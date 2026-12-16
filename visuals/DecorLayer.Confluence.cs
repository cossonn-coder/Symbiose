// SYMBIOSE — DecorLayer.Confluence.cs (sprint RETOUCHES RIVIÈRE & CHEMIN ④, D157)
// Partial de DecorLayer : la rivière de lisière va d'un BORD DE CARTE À L'AUTRE. Avant, chaque
// secteur ne couvrait que u ∈ [0, W] et la rivière s'arrêtait net aux carrés de coin (aplats de
// fond, fin de DrawAssise). Elle est désormais prolongée dans les deux coins jusqu'à FondCm, à
// sa distance d'axe (parallèle au bord → jamais dans le jardin). Vue seule : les coins ne sont
// pas simulés, le moteur et le pont ne changent pas ; ouvrages, chemin et mare restent dans [0, W].
//
// CONFLUENCE : deux rivières sur des bords VOISINS se rencontrent dans leur coin commun. Rang au
// hash (`SeedSecteur`, le plus grand gagne) : la PRINCIPALE va jusqu'au bord du cadre ; l'autre
// est un AFFLUENT qui finit dans la principale, son courant forcé VERS la confluence. Rivières
// opposées = deux rivières complètes. Moins bien classée que ses deux voisines (3-4 rivières,
// ~2 %) : bras entre deux rivières, aval au hash (accepté au lot 1).
//
// 📖 Pédagogie — l'EMBOUCHURE : l'affluent s'arrête SUR L'AXE de la principale. Ce tronçon est
// dessiné APRÈS le ruban de la principale (dans SA tranche) : il recouvre son gravier → berge
// ouverte, pas de berge en travers. Dans l'eau de la principale, chaque sommet de l'affluent prend
// la PROFONDEUR de la principale en ce point (le shader lit la profondeur au travers codé) : il
// devient son eau, sans couture. Deux recettes essayées puis écartées en capture (graines 0/7/13) :
// s'arrêter juste après le bord d'eau en refermant le lit (comme la rigole) laissait une ligne de
// haut-fond droite et des éperons de gravier — la rigole est étroite, une rivière de 4 m non.
//
// 📖 Géométrie du coin : pour deux bords voisins, l'abscisse u de l'un est la profondeur de
// l'autre. Dans le coin, un point de l'affluent à t cm au-delà de son bout (u = 0 ou W) est à la
// profondeur t de la principale, et sa profondeur dA donne l'abscisse de la principale
// (−dA si le coin est au bout bas de celle-ci, W + dA au bout haut). Pas d'inverse général.
//
// Classement calculé UNE fois par profil (Build), jamais dans une boucle de dessin.
// Déterministe (hash du secteur, philo #3/#7) ; purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class DecorLayer : Node2D
	{
		// Par côté (0 N, 1 E, 2 S, 3 O) : la principale où l'affluent se jette au bout bas (u = 0)
		// / haut (u = W), ou −1 (la rivière file jusqu'à FondCm). Sens de l'aval forcé (±1) ou 0.
		private readonly int[] _confBas = { -1, -1, -1, -1 }, _confHaut = { -1, -1, -1, -1 };
		private readonly float[] _avalForce = new float[4];
		private const float PasBoucheCm = 10f;   // pas de recherche du point d'arrêt (puis dichotomie)

		// Voisins de coin, lus sur EdgeMonde : N et S ont O au bout bas et E au bout haut ; E et O
		// ont N au bout bas et S au bout haut.
		private static int VoisinBas(int c) => c % 2 == 0 ? 3 : 0;
		private static int VoisinHaut(int c) => c % 2 == 0 ? 1 : 2;

		private static bool Prime(Secteur a, Secteur b) =>
			a.SeedSecteur != b.SeedSecteur ? a.SeedSecteur > b.SeedSecteur : a.Cote < b.Cote;

		/// <summary>Classe les rivières voisines (appelé par Build, une fois par profil).</summary>
		private void ClasserConfluences()
		{
			for (int c = 0; c < 4; c++)
			{
				_confBas[c] = _confHaut[c] = -1;
				_avalForce[c] = 0f;
			}
			var ss = _profile.Secteurs;
			if (ss == null) return;
			for (int c = 0; c < 4; c++)
			{
				if (ss[c].Motif != Motif.Riviere) continue;
				int vb = VoisinBas(c), vh = VoisinHaut(c);
				if (ss[vb].Motif == Motif.Riviere && Prime(ss[vb], ss[c])) _confBas[c] = vb;
				if (ss[vh].Motif == Motif.Riviere && Prime(ss[vh], ss[c])) _confHaut[c] = vh;
				// Affluent d'un seul côté : il coule vers sa confluence. Bras (deux) : hash gardé.
				if ((_confBas[c] < 0) != (_confHaut[c] < 0)) _avalForce[c] = _confBas[c] >= 0 ? -1f : 1f;
			}
		}

		// Étendue du lit le long du bord : jusqu'au fond du cadre, sauf au bout d'un affluent
		// (le tronçon du coin est alors peint par la principale, DrawEmbouchures).
		private (float de, float a) EtendueLit(Secteur s) =>
			(_confBas[s.Cote] >= 0 ? 0f : -FondCm,
			 _confHaut[s.Cote] >= 0 ? WorldView.WorldCm : WorldView.WorldCm + FondCm);

		// Sens de l'aval du ruban (+1 = u croissant) : forcé pour un affluent, sinon le bit du hash.
		private float SensRuban(Secteur s) => _avalForce[s.Cote] != 0f ? _avalForce[s.Cote] : SensAval(s);

		// Bout de l'affluent `a` tourné vers le coin de la principale `p`.
		private bool BoutHaut(Secteur a, int p) => _confHaut[a.Cote] == p;

		// Point de l'affluent à t cm au-delà de son bout, profondeur dA → (abscisse, profondeur)
		// dans le repère de la principale (cf. en-tête).
		private static float UPrincipale(Secteur p, int a, float dA) =>
			VoisinBas(p.Cote) == a ? -dA : WorldView.WorldCm + dA;

		private static float UAffluent(bool haut, float t) => haut ? WorldView.WorldCm + t : -t;

		/// <summary>Distance t (cm au-delà du bout) où la rive `cote` (−1/+1) du lit de l'affluent
		/// atteint l'AXE de la principale : pas fixe puis dichotomie (l'axe ondule, pas d'inverse).</summary>
		private float FinSurAxe(Secteur a, Secteur p, bool haut, float cote)
		{
			float demiA = DemiEauRiviere(a) + BergeRiviereCm;
			float Ecart(float t) => t - AxeLit(p, UPrincipale(p, a.Cote, AxeLit(a, UAffluent(haut, t)) + cote * demiA));
			float lo = 0f, hi = PasBoucheCm;
			while (hi < FondCm && Ecart(hi) < 0f) { lo = hi; hi += PasBoucheCm; }
			for (int k = 0; k < 6; k++)
			{
				float m = 0.5f * (lo + hi);
				if (Ecart(m) < 0f) lo = m; else hi = m;
			}
			return hi;
		}

		/// <summary>Dans la tranche de la principale `p`, APRÈS son ruban : le tronçon de coin de
		/// chaque affluent qui s'y jette (contrat d'eau_riviere.gdshader, comme RubanLit).</summary>
		private void DrawEmbouchures(Secteur p)
		{
			for (int c = 0; c < 4; c++)
			{
				if (_confBas[c] != p.Cote && _confHaut[c] != p.Cote) continue;
				Secteur a = _profile.Secteurs[c];
				bool haut = BoutHaut(a, p.Cote);
				RubanEmbouchure(a, p, haut);
			}
		}

		// Chaque RIVE a sa propre longueur (elle s'arrête là où ELLE atteint l'axe de la principale,
		// qui ondule : un bout droit laisserait du gravier d'un côté) ; rangs de même indice, rives
		// au même rapport de leur longueur. Ruban coupé en deux moitiés à l'axe, une par rive.
		private void RubanEmbouchure(Secteur a, Secteur p, bool haut)
		{
			float finG = FinSurAxe(a, p, haut, -1f), finD = FinSurAxe(a, p, haut, 1f);
			int n = Mathf.Max(1, Mathf.CeilToInt(Mathf.Max(finG, finD) / StepCm));
			float ang = AngleAval(a), demiLit = DemiEauRiviere(a) + BergeRiviereCm, e = DemiEauRiviere(a) / demiLit;
			var prec = new Vector2[3];
			var cPrec = new Color[4];
			for (int i = 0; i <= n; i++)
			{
				float f = (float)i / n, tG = finG * f, tD = finD * f, tC = 0.5f * (tG + tD);
				float uG = UAffluent(haut, tG), uD = UAffluent(haut, tD), uC = UAffluent(haut, tC);
				float dG = AxeLit(a, uG) - demiLit, dC = AxeLit(a, uC), dD = AxeLit(a, uD) + demiLit;
				Vector2 g = EdgePoint(a.Cote, uG, dG), c = EdgePoint(a.Cote, uC, dC), d = EdgePoint(a.Cote, uD, dD);
				float w = Mathf.SmoothStep(0.6f, 1f, f);   // le chenal de l'affluent remonte sur les derniers rangs
				float aG = Travers(p, a.Cote, tG, dG, 1f, e, w), aC = Travers(p, a.Cote, tC, dC, 0f, e, w), aD = Travers(p, a.Cote, tD, dD, 1f, e, w);
				var col = new[] { new Color((1f - aG) * 0.5f, e, ang, 1f), new Color((1f - aC) * 0.5f, e, ang, 1f),
								  new Color((1f + aC) * 0.5f, e, ang, 1f), new Color((1f + aD) * 0.5f, e, ang, 1f) };
				if (i > 0)
				{
					Sommet(prec[0], cPrec[0]); Sommet(prec[1], cPrec[1]); Sommet(c, col[1]);
					Sommet(prec[0], cPrec[0]); Sommet(c, col[1]); Sommet(g, col[0]);
					Sommet(prec[1], cPrec[2]); Sommet(prec[2], cPrec[3]); Sommet(d, col[3]);
					Sommet(prec[1], cPrec[2]); Sommet(d, col[3]); Sommet(c, col[2]);
				}
				prec[0] = g; prec[1] = c; prec[2] = d;
				col.CopyTo(cPrec, 0);
			}
		}

		// |travers·2 − 1| d'un sommet de l'embouchure. `propre` : le sien (1 bord du lit, 0 axe).
		// Cible = la profondeur de la principale en ce point (aeP·e : le shader lit ae = a / e), à
		// atteindre au DERNIER rang (`w`) : l'affluent y DEVIENT l'eau de la principale, même profil,
		// pas de couture le long du bout. Une RIVE déjà dans l'eau de la principale y passe aussitôt
		// (8 % de sa demi-largeur), sinon son gravier traîne en flèche dans l'eau ; l'AXE, lui, reste
		// profond jusqu'aux derniers rangs (sinon le bout de son chenal se lit en haut-fond barré).
		private float Travers(Secteur p, int a, float t, float dA, float propre, float e, float w)
		{
			float aeP = Mathf.Abs(t - AxeLit(p, UPrincipale(p, a, dA))) / DemiEauRiviere(p);
			float s = propre > 0.5f ? Mathf.Clamp((1f - aeP) / 0.08f, 0f, 1f) : 0f;
			return Mathf.Lerp(propre, Mathf.Min(aeP, 1f) * e, Mathf.Max(s, w));
		}

		// Angle ÉCRAN de l'aval codé sur [0, 1[ (contrat du shader).
		private float AngleAval(Secteur s)
		{
			Vector2 dir = (EdgePoint(s.Cote, 1f, 0f) - EdgePoint(s.Cote, 0f, 0f)).Normalized() * SensRuban(s);
			return Mathf.PosMod(Mathf.Atan2(dir.Y, dir.X) / Mathf.Tau, 1f);
		}

		/// <summary>Une pièce de berge en (u, d) du secteur `s` est-elle de trop au coin ? Sur une
		/// principale : dans la bouche d'un affluent (côté jardin) ; sur un affluent : dans l'eau
		/// de sa principale.</summary>
		private bool BergeHorsCoin(Secteur s, float u, float d)
		{
			float W = WorldView.WorldCm;
			if (u >= 0f && u <= W) return false;
			bool haut = u > W;
			float t = haut ? u - W : -u;
			int p = haut ? _confHaut[s.Cote] : _confBas[s.Cote];
			if (p >= 0)   // affluent : rien dans l'eau de la principale
			{
				Secteur sp = _profile.Secteurs[p];
				return t > AxeLit(sp, UPrincipale(sp, s.Cote, d)) - DemiEauRiviere(sp);
			}
			int a = haut ? VoisinHaut(s.Cote) : VoisinBas(s.Cote);   // principale : bouche ouverte
			if (_confBas[a] != s.Cote && _confHaut[a] != s.Cote) return false;
			Secteur sa = _profile.Secteurs[a];
			float uA = UAffluent(BoutHaut(sa, s.Cote), d);   // la profondeur ici = t de l'affluent
			float dA = VoisinBas(s.Cote) == a ? -u : u - W;
			return d < AxeLit(s, u) && Mathf.Abs(dA - AxeLit(sa, uA)) < DemiEauRiviere(sa) + BergeRiviereCm;
		}
	}
}

