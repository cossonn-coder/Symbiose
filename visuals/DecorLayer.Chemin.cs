// SYMBIOSE — DecorLayer.Chemin.cs (partial de DecorLayer, sprint OUTILS INCARNÉS ⑦, D17)
// LE CHEMIN DE TERRE qui mène à la boîte aux lettres TRAVERSE LA LISIÈRE (conception §5) :
// une bande de terre battue, deux ornières et une bande d'herbe au milieu, peinte du bord
// du jardin jusqu'au fond de la ceinture, dans l'axe de la polyligne du pont
// (`world.boite_aux_lettres.chemin`, WorldView.Boite.cs → `PoserChemin`). Aucun arbre ni
// sous-bois n'y pousse (DrawForet, DrawSousBois sautent la bande).
//
// NON SIMULÉ (comme les allées de pierre) : rien ne change pour la lumière, le vent ni la
// périphérie du moteur — on retire des arbres DESSINÉS, pas des arbres du moteur.
// Dans le jardin, le chemin n'est PAS peint : il passerait sur une tuile simulée (le sol
// y est vivant, les plantes y poussent) — la vue mentirait.
//
// RIVIÈRE & CHEMIN EN SPLATS ⑤ (R2) : splats allumés, la bande devient un SOL DE LISIÈRE en
// matériaux de tapis — un ruban codé du lot `_lotEau`, peint par eau_riviere.gdshader (branche
// « chemin », chemin_lisiere.gdshaderinc) : terre battue, ornières en creux (où les flaques se
// logent), herbe rase au milieu, bords qui ondulent et s'effilochent, herbe haute du kit qui
// déborde. Il part SOUS les tuiles (le sol simulé, dessiné au-dessus, le recouvre : jamais peint
// sur une tuile) et s'ÉVASE à l'approche du jardin jusqu'au bord des tuiles ou au gravier des
// allées. Franchissements (passerelle, marches) : DecorLayer.Franchissements.cs. Les aplats
// d'avant restent splats éteints (Maj+F11 / SYMBIOSE_SPLATS=0).
//
// D157 ③ : PISTE FORESTIÈRE TRÈS PEU UTILISÉE — le colis arrive encore par là, mais l'herbe rase
// a tout repris sauf deux traces de roues faibles et intermittentes (chemin_lisiere.gdshaderinc).
// Ruban plus étroit (`PisteLargeCm` 180) et évasement discret au jardin (30 cm/côté). Les aplats,
// le dégagement des arbres et la mare gardent `CheminLargeCm` (220) : rendu en aplats inchangé.
//
// 📖 Pédagogie : la bande vit dans le repère local d'un bord (u le long du bord, depth vers
// l'extérieur, EdgePoint) — elle tourne donc avec la vue D35 comme toute la lisière.
// 📖 Pourquoi les arbres du secteur passent au lot « rives » : le ruban est peint par un nœud
// enfant APRÈS la maille du décor ; un arbre resté dans la maille serait recouvert par la terre.
// Dans le lot « rives » (dessiné après l'eau), il repasse devant — comme les berges (③).

using Godot;

namespace Symbiose
{
	public partial class DecorLayer
	{
		private const float CheminLargeCm = 220f;     // petit chemin carrosable (placeholder F5) — aplats, dégagements
		private const float PisteLargeCm = 180f;      // D157 ③ : ruban en splats, piste effacée (placeholder F5)
		private const float CheminMargeArbreCm = 90f; // houppier qui déborderait sur la bande
		private static readonly Color CheminTerre = new("7a5e44"), CheminOrniere = new("5a3f2c"),
			CheminHerbe = new("6f9350");
		// ⑤ (placeholders F5) : évasement de chaque côté au bord du jardin et sa longueur,
		// ondulation des bords, pas du ruban, départ SOUS les tuiles (frontière au plus creux).
		// D157 ③ : évasement 90 → 30 cm (il ne se lit plus en entonnoir), sur 150 cm (200 avant).
		private const float EvasementCm = 30f, EvasementLongCm = 150f, BordOndeCm = 14f, CheminPasCm = 30f;
		private const float CheminDebutCm = -AmplitudeCm - 10f;
		private const float CodeChemin = 0.5f;        // COLOR.a du ruban (contrat d'eau_riviere.gdshader)

		private int _cheminCote = -1;   // 0 nord, 1 est, 2 sud, 3 ouest ; −1 = pas de chemin
		private float _cheminU;

		/// <summary>Le chemin sort du jardin par le bord `cote` à l'abscisse `u` (cm le long du
		/// bord). À poser AVANT Build (les mailles se construisent avec).</summary>
		public void PoserChemin(int cote, float u)
		{
			_cheminCote = cote;
			_cheminU = u;
		}

		/// <summary>Un arbre en (cote, u) mordrait-il sur la bande du chemin ?</summary>
		private bool SurChemin(int cote, float u) =>
			cote == _cheminCote && Mathf.Abs(u - _cheminU) < CheminLargeCm / 2f + CheminMargeArbreCm;

		// ⑤ : le ruban en matériaux est-il construit (tranche de maille, splats allumés) ?
		private bool CheminSplats => RiviereSplats && _lotEau != null;

		/// <summary>⑤ : une touffe du tapis en u tomberait-elle sur la bande de roulement ?</summary>
		private bool SurRoulement(int cote, float u) =>
			CheminSplats && cote == _cheminCote && Mathf.Abs(u - _cheminU) < PisteLargeCm / 2f - 10f;

		/// <summary>⑤ : pièces HAUTES du secteur du chemin (arbres) au-dessus du ruban (lot
		/// « rives ») ; ailleurs, la règle commune (EnHaut).</summary>
		private void EnHautChemin(Secteur s, System.Action peindre)
		{
			if (s.Cote == _cheminCote && CheminSplats) SurEau(s, peindre);
			else EnHaut(s, peindre);
		}

		/// <summary>La bande du secteur qui porte le chemin (sur son tapis, sous ses arbres).</summary>
		private void DrawChemin(Secteur s)
		{
			if (s.Cote != _cheminCote) return;
			if (!CheminSplats) { DrawCheminAplats(s); return; }
			RubanChemin(s, CheminDebutCm, FondCm);
			SurEau(s, () => BordsHerbeChemin(s, 0f, BordFond(s, _cheminU), 71u));
		}

		// ⚠️ CONSERVÉ (splats éteints) : la bande unie d'avant ⑤.
		private void DrawCheminAplats(Secteur s)
		{
			float g = _cheminU - CheminLargeCm / 2f, d = _cheminU + CheminLargeCm / 2f;
			Bande(s.Cote, g, d, 0f, 0f, DepthCm, DepthCm, CheminTerre);
			// Deux ornières (les roues) et l'herbe qui pousse entre elles.
			const float orniere = 22f, entraxe = 140f;
			foreach (float c in new[] { _cheminU - entraxe / 2f, _cheminU + entraxe / 2f })
				Bande(s.Cote, c - orniere / 2f, c + orniere / 2f, 0f, 0f, DepthCm, DepthCm, CheminOrniere);
			Bande(s.Cote, _cheminU - 25f, _cheminU + 25f, 0f, 0f, DepthCm, DepthCm, CheminHerbe);
		}

		// Demi-largeurs côté u− et côté u+ à la profondeur d : nominales, plus l'évasement près
		// du jardin (carré : il s'ouvre vite au bord), plus une ondulation propre à chaque bord.
		private static (float G, float D) BordsChemin(Secteur s, float d)
		{
			float t = Mathf.Clamp(1f - d / EvasementLongCm, 0f, 1f);
			float h = PisteLargeCm / 2f + EvasementCm * t * t;
			return (h + BordOndeCm * Ondulation(s.SeedSecteur ^ 0xc4e1u, d / 70f),
					h + BordOndeCm * Ondulation(s.SeedSecteur ^ 0x2b9du, d / 70f));
		}

		/// <summary>Ruban du chemin de d0 à d1 dans `_lotEau`. Contrat (en-tête du shader) :
		/// r = travers (0 bord u−, 1 bord u+), g = demi-largeur nominale / demi-largeur locale
		/// (les ornières gardent leur place dans l'évasement), a = CodeChemin.</summary>
		private void RubanChemin(Secteur s, float d0, float d1)
		{
			if (d1 <= d0) return;
			int n = Mathf.CeilToInt((d1 - d0) / CheminPasCm);
			Vector2 g0 = default, r0 = default;
			Color cg0 = default, cr0 = default;
			for (int i = 0; i <= n; i++)
			{
				float d = Mathf.Lerp(d0, d1, i / (float)n);
				var (lg, ld) = BordsChemin(s, d);
				float e = PisteLargeCm / (lg + ld);
				Vector2 g1 = EdgePoint(s.Cote, _cheminU - lg, d), r1 = EdgePoint(s.Cote, _cheminU + ld, d);
				Color cg1 = new(0f, e, 0f, CodeChemin), cr1 = new(1f, e, 0f, CodeChemin);
				if (i > 0)
				{
					Sommet(g0, cg0); Sommet(r0, cr0); Sommet(r1, cr1);
					Sommet(g0, cg0); Sommet(r1, cr1); Sommet(g1, cg1);
				}
				g0 = g1; r0 = r1; cg0 = cg1; cr0 = cr1;
			}
		}

		// Herbe haute et touffes du kit qui DÉBORDENT sur les deux bords du chemin (lot courant :
		// l'appelant le place au-dessus du ruban). Pas du tapis, semis au hash.
		private void BordsHerbeChemin(Secteur s, float d0, float d1, uint canal)
		{
			float pas = Mathf.Max(PasTouffeMinCm, PasTouffePx / (ZoomConstr * WorldView.PxPerCmX));
			_poses.Clear();
			if (d1 <= d0) return;
			int n = Mathf.CeilToInt((d1 - d0) / pas);
			for (int i = 0; i < n; i++)
				for (int cote = -1; cote <= 1; cote += 2)
				{
					uint h = HashCase(s.SeedSecteur, i, cote, canal);
					if ((h & 0xff) < 70u) continue;
					float d = d0 + (i + (h >> 8 & 0xff) / 255f) * pas;
					var (lg, ld) = BordsChemin(s, d);
					float bord = cote < 0 ? lg : ld;
					float u = _cheminU + cote * (bord + ((h >> 16 & 0xff) / 255f - 0.6f) * 26f);
					bool haute = (h >> 24 & 3u) != 0u;
					Piece f = haute ? Piece.HerbeHaute : Piece.Herbe;
					Teinte t = haute && (h >> 26 & 1u) == 0u ? Teinte.Paille : Teinte.Prairie;
					_poses.Add(new Pose(EdgePoint(s.Cote, u, d), f, TailleZoom(f, (h >> 27 & 1u) == 0u ? -1 : 0),
						Melange(h), t, Colors.White));
				}
			PoserTriees(_poses);
		}
	}
}
