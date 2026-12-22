// SYMBIOSE — DecorLayer.Riviere.cs (sprint RIVIÈRE & CHEMIN EN SPLATS ③)
// Partial de DecorLayer : la RIVIÈRE de lisière quand les splats sont allumés. Elle cesse
// d'être 7 bandes d'aplats (DecorLayer.Eau.cs, CONSERVÉ derrière Maj+F11 /
// SYMBIOSE_SPLATS=0) et devient trois couches empilées :
//   1. le TAPIS de prairie du kit (DrawTapis), dont le semis ÉVITE le lit (patron SurChemin) ;
//   2. le LIT + l'EAU : un ruban codé (axe sinueux AxeLit, demi-largeur pilotée par la
//      ligne d'eau du pont, FacteurLit) dessiné par un nœud enfant au shader
//      `eau_riviere.gdshader` (RiviereEau.cs) — gravier, vase, eau, courant, glace ;
//   3. les BERGES (galets, roseaux, herbe de DrawBerges, inchangées ici) dans un lot
//      « rives » dessiné par un 2ᵉ enfant APRÈS l'eau — sinon l'eau les mangerait ;
//      bord côté caméra : la couche « devant » comme avant (EnHaut).
// Les deux mailles (eau, rives) naissent avec la maille du palier (DecorLayer.Mailles.cs) :
// mêmes tranches, mêmes invalidations (profil, rotation D35, bascule Maj+F11).
//
// 📖 Pédagogie — le ruban CODÉ : un quad par pas de 40 cm le long du bord, de rive à rive.
// Ses sommets ne portent pas une couleur mais des PARAMÈTRES (contrat dans l'en-tête du
// shader) : « travers » vaut 0 sur une rive, 1 sur l'autre. Le GPU interpole ce nombre ;
// le shader en déduit, pixel par pixel, s'il est dans l'eau, sur le gravier ou dans la vase.
// La projection étant AFFINE, l'interpolation linéaire à l'écran est exacte au monde.
// Déterministe (hash du secteur), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class DecorLayer : Node2D
	{
		private RiviereEau _rivEau;      // couche 2 : lit + eau (shader dédié)
		private Node2D _rivRives;        // couche 3 : berges (matériau du décor)
		private Maille _rivMaille;       // maille dont l'eau et les rives sont affichées
		private Texture2D _rivTex;       // atlas avec lequel les rives ont été dessinées

		// Lots de la tranche en cours (null hors tranche : ancien redessin DessinerToutLot).
		private LotTriangles _lotEau, _lotRives;
		private readonly LotTriangles _lotEauImm = new(), _lotRivesImm = new();
		private readonly LotTriangles _lotEauFond = new(), _lotRivesFond = new();

		// Le semis du tapis saute |d − axe| < _litDemi (cm) ; < 0 = rien à éviter.
		private float _litDemi = -1f;
		private const float PartEvitee = 0.85f;   // au-delà, les touffes passent sous le fondu du lit

		private static bool RiviereSplats => PlantRenderer.SplatsActifs;

		/// <summary>Crée les deux couches de la rivière (appelé depuis _Ready).</summary>
		private void CreerRiviere()
		{
			_rivEau = new RiviereEau { Name = "RiviereEau" };
			AddChild(_rivEau);
			_rivRives = new Node2D { Name = "RiviereRives", Material = MateriauDecor };
			_rivRives.Draw += () =>
			{
				if (_rivMaille?.MeshRives != null) _rivRives.DrawMesh(_rivMaille.MeshRives, _rivTex ?? KitTexture);
			};
			AddChild(_rivRives);
		}

		/// <summary>Bloc `weather` : la glace de bord lit `t_air` (au snapshot, jamais par image).</summary>
		public void SetAir(Godot.Collections.Dictionary weather) => _rivEau?.SetAir(weather);

		/// <summary>Publie l'eau et les rives de la maille affichée (appelé par PublierEau,
		/// donc après TextureDecor : `_texAffichee` est celle de cette image).</summary>
		private void PublierRiviere(Maille m)
		{
			_rivEau?.Afficher(m?.MeshEau);
			if (_rivRives == null || (m == _rivMaille && _texAffichee == _rivTex)) return;
			_rivMaille = m;
			_rivTex = _texAffichee;
			_rivRives.QueueRedraw();
		}

		// La rivière en splats (dispatch depuis DrawRiviere).
		private void DrawRiviereSplats(Secteur s)
		{
			float half = DemiEauRiviere(s);   // demi-largeur d'eau (comme les aplats)
			const float berge = BergeRiviereCm;
			float demiLit = half + berge;
			_litDemi = demiLit * PartEvitee;
			DrawTapis(s, Tapis.Prairie);
			_litDemi = -1f;
			DrawCheminRiviere(s, half, demiLit);   // ⑤ : le chemin jusqu'aux deux berges, AVANT le lit (Franchissements)
			if (_lotEau != null) { RubanLit(s, half, demiLit); DrawEmbouchures(s); DrawRigole(s); }   // ④ : rigole APRÈS le lit ; RETOUCHES ④ : bouches des affluents APRÈS le lit (Confluence)
			SurEau(s, () => DrawBerges(s, half, berge, dense: true));   // ④ : berges densifiées (RETOUCHES ④ : jusqu'au fond des coins)
		}

		/// <summary>Le point MONDE (cm) est-il sur l'EAU d'une rivière (entre ses deux rives, berge exclue) ? Même axe,
		/// même largeur et même étendue que RubanLit ; un affluent compte jusqu'à l'axe de sa principale.
		/// EAU DE L'ARROSOIR ② : le clic de `remplir riviere`.</summary>
		public bool EauRiviereA(Vector2 m)
		{
			if (_profile.Secteurs == null) return false;
			const float W = WorldView.WorldCm;
			foreach (Secteur s in _profile.Secteurs)
			{
				if (s.Motif != Motif.Riviere) continue;
				(float u, float d) = s.Cote switch   // inverse d'EdgeMonde
				{
					0 => (m.X, -m.Y), 1 => (m.Y, m.X - W), 2 => (m.X, m.Y - W), _ => (m.Y, -m.X),
				};
				if (d <= 0f || Mathf.Abs(d - AxeLit(s, u)) >= DemiEauRiviere(s)) continue;
				(float de, float a) = EtendueLit(s);
				if (_confBas[s.Cote] >= 0) de = -FinSurAxe(s, _profile.Secteurs[_confBas[s.Cote]], false, 0f);
				if (_confHaut[s.Cote] >= 0) a = W + FinSurAxe(s, _profile.Secteurs[_confHaut[s.Cote]], true, 0f);
				if (u >= de && u <= a) return true;
			}
			return false;
		}

		/// <summary>Une pose du tapis en (u, d) tombe-t-elle dans le lit à éviter ?</summary>
		private bool EviteLit(Secteur s, float u, float d) =>
			_litDemi > 0f && Mathf.Abs(d - AxeLit(s, u)) < _litDemi;

		// Pièces posées AU-DESSUS de l'eau : lot « rives », ou « devant » si le bord est
		// côté caméra (EnHaut), ou le lot courant hors tranche.
		private void SurEau(Secteur s, System.Action peindre)
		{
			if (_lotRives == null || (_lotHaut != null && CoteCamera(s.Cote))) { EnHaut(s, peindre); return; }
			LotTriangles avant = _lot;
			_lot = _lotRives;
			peindre();
			_lot = avant;
		}

		// Ruban du lit, de rive à rive, codé pour eau_riviere.gdshader (contrat : en-tête).
		// RETOUCHES ④ (D157) : il file dans les carrés de coin jusqu'à FondCm, sauf au bout d'un
		// affluent (EtendueLit, DecorLayer.Confluence.cs). Pas calé sur u = 0 (W = 50 pas, FondCm = 90)
		// → le ruban dans [0, W] garde ses sommets d'avant.
		private void RubanLit(Secteur s, float demiEau, float demiLit)
		{
			float e = Mathf.Clamp(demiEau / demiLit, 0f, 1f);
			// Aval : sens le long du bord tiré du hash du secteur (déterministe, philo #3/#7) — forcé
			// vers la confluence pour un affluent —, projeté à l'écran → angle codé sur [0, 1[.
			float ang = AngleAval(s);
			Color cg = new(0f, e, ang, 1f), cd = new(1f, e, ang, 1f);
			(float de, float a) = EtendueLit(s);
			Vector2 g0 = default, d0 = default;
			int i0 = Mathf.FloorToInt(de / StepCm), n = Mathf.CeilToInt(a / StepCm);
			for (int i = i0; i <= n; i++)
			{
				float u = Mathf.Clamp(i * StepCm, de, a), ax = AxeLit(s, u);
				Vector2 g1 = EdgePoint(s.Cote, u, ax - demiLit), d1 = EdgePoint(s.Cote, u, ax + demiLit);
				if (i > i0)
				{
					Sommet(g0, cg); Sommet(d0, cd); Sommet(d1, cd);
					Sommet(g0, cg); Sommet(d1, cd); Sommet(g1, cg);
				}
				g0 = g1; d0 = d1;
			}
		}

		// UV = position MONDE (pavage du lit) retrouvée par l'inverse exact de la projection.
		private void Sommet(Vector2 p, Color c) => _lotEau.SommetCode(p, WorldView.ScreenToWorld(p), c);
	}
}
