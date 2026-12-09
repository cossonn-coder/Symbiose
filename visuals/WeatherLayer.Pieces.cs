// SYMBIOSE — WeatherLayer.Pieces.cs (partial de WeatherSky, sprint SOL & MÉTÉO EN SPLATS ⑥)
// Les PRÉCIPITATIONS en PIÈCES SPLAT CUITES (conception §3.4, décision E2) : goutte-strie
// (3 inclinaisons sous le vent, retournée en miroir pour un vent inverse), flocon (4 poses
// qui tournoient), grêlon (bille + reflet), couronne d'éclaboussure (4 temps). Recettes :
// tools/splat/recettes/meteo.js ; atlas et pose : visuals/PiecesSol.cs.
//
//  • TAILLE RÉELLE AU PALIER, PLAFONNÉE À ×8 : la pièce du palier min(zoom, 8) est posée à
//    son grain (1 texel = PxVitreParTexel px écran, le grain du monde pixel-art) ; à ×16-×32
//    la goutte garde sa taille ×8 et ne masque pas le jardin. PLANCHER : sous le premier
//    palier où une pièce se LIT (≥ 3 texels : goutte, flocon ×2 ; grêlon ×4), on prend celui-là.
//  • RIEN NE CHANGE AU MOUVEMENT : positions, vitesses, nombre (borné) restent ceux de
//    WeatherLayer.cs — fonction du temps au hash. Seule la SOURCE graphique change.
//  • UN LOT : les pièces vont dans le lot d'un enfant (`PiecesVitre`) qui porte le matériau
//    indexé ; le voile, les stries de tempête et le flash restent dessinés par WeatherSky
//    (aplats : ils ne passent pas par la palette).
//  • INTERRUPTEUR Maj+F11 / SYMBIOSE_SPLATS=0, ou pièce absente → jeu null → ancien dessin.
//
// 📖 Pédagogie Godot : un nœud n'a qu'UN matériau ; le voile (un rectangle uni) et les
// pièces (des codes à décoder) en veulent deux → deux nœuds. L'enfant se dessine APRÈS son
// parent : les gouttes passent devant le voile, comme avant.
//
// Déterministe (hash, fichiers versionnés), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class WeatherSky
	{
		private const float PalierPlafond = 8f;        // E2 : au-delà, la taille ×8 sert
		private const string Goutte = "meteo_goutte", Flocon = "meteo_flocon",
			Grelon = "meteo_grelon", Couronne = "meteo_couronne";
		private static readonly string[] RecettesPluie = { Goutte, Couronne };
		private static readonly string[] RecettesNeige = { Flocon };
		private static readonly string[] RecettesGrele = { Grelon };
		private const float ToursFloconParS = 2.5f;    // poses du tournoiement par seconde
		private const float AlphaPluie = 0.6f, AlphaNeige = 0.9f, AlphaGrele = 0.9f;

		private PiecesVitre _pieces;
		private PiecesSol.Jeu _jeu;                     // jeu de l'image ; null = ancien dessin
		private float _texels;                          // texels de pièce par px écran
		private int _palEau, _palNeige, _palGlace, _palReflet;

		public override void _Ready()
		{
			_pieces = new PiecesVitre { Name = "Pieces", Sky = this, Material = PiecesSol.Materiau };
			AddChild(_pieces);
		}

		/// <summary>Choisit le jeu de pièces du mode courant ; false = ancien dessin.</summary>
		private bool PreparerPieces()
		{
			PiecesSol.Tic();   // soleil courant
			string nom; string[] recettes;
			switch (_mode)
			{
				case Precip.Rain: nom = "meteo_pluie"; recettes = RecettesPluie; break;
				case Precip.Snow: nom = "meteo_neige"; recettes = RecettesNeige; break;
				case Precip.Hail: nom = "meteo_grele"; recettes = RecettesGrele; break;
				default: _jeu = null; return false;   // tempête : stries de vent inchangées
			}
			float plancher = 0f;
			foreach (string r in recettes) plancher = Mathf.Max(plancher, PiecesSol.PalierLisible(r));
			if (float.IsInfinity(plancher)) { _jeu = null; return false; }
			float p = Mathf.Clamp(WorldView.ZoomDensite, plancher, PalierPlafond);
			_jeu = PiecesSol.JeuDe(nom, recettes, p);
			if (_jeu == null || !_jeu.A(recettes[0])) { _jeu = null; return false; }
			// STYLISATION ④ (S6) : grain de la vitre = celui du monde au palier de la pièce — 2 px écran
			// à ×0,5 / ×1, 4 px de ×2 à ×8 (agrandissement Nearest du palier, plafonné à ×8 comme la
			// taille E2 : à ×16-×32 la goutte garde son grain et sa taille ×8). Avant : 2 px à tout palier.
			_texels = 1f / (WorldView.PxVitreParTexel
				* WorldView.Agrandissement(Mathf.Min(WorldView.CurrentZoom, PalierPlafond)));
			_palEau = PaletteIndexee.Palette(new Color(RainColor.R, RainColor.G, RainColor.B));
			_palNeige = PaletteIndexee.PaletteNommee("lisiere_neige");
			_palGlace = PaletteIndexee.Palette(new Color(HailColor.R, HailColor.G, HailColor.B));
			_palReflet = PaletteIndexee.Palette(Colors.White);
			return true;
		}

		/// <summary>Appelé par l'enfant depuis SON _Draw : les précipitations du mode, en pièces.</summary>
		internal void PeindrePieces()
		{
			Vector2 sz = GetViewportRect().Size;
			float intNorm = _intensity / 3f;
			switch (_mode)
			{
				case Precip.Rain: DrawRain(sz.X, sz.Y, intNorm); DrawSplashes(sz.X, sz.Y); break;
				case Precip.Snow: DrawSnow(sz.X, sz.Y, intNorm); break;
				case Precip.Hail: DrawHail(sz.X, sz.Y, intNorm); break;
			}
		}

		internal PiecesSol.Jeu Jeu => _jeu;

		// --- Une particule : pièce si le jeu est là, ancien trait sinon ---------------------

		// Strie de pluie ou de grêle, du point bas `bas` à `haut` : la pièce se pose au milieu.
		private void Strie(Vector2 bas, Vector2 haut, Color col, float epaisseur, bool grele)
		{
			if (_jeu == null) { DrawLine(bas, haut, col, epaisseur); return; }
			Vector2 c = (bas + haut) * 0.5f;
			if (grele)
			{
				Poser(Grelon, 0, 0, c, PiecesSol.Code(_palGlace, AlphaGrele));
				Poser(Grelon, 1, 0, c, PiecesSol.Code(_palReflet, AlphaGrele));
				return;
			}
			// Inclinaison cuite la plus proche de la composante latérale du vent (|slant| / 16 px
			// = force latérale) ; vent vers la gauche → pièce retournée.
			float lat = Mathf.Abs(_slantPx) / SlantPerForce;
			int pose = lat < 0.3f ? 0 : lat < 0.7f ? 1 : 2;
			Poser(Goutte, 0, pose, c, PiecesSol.Code(_palEau, AlphaPluie), _slantPx < 0f);
		}

		// Le déphasage du tournoiement vient d'autres bits du hash que la hauteur : sinon les
		// flocons d'une même rangée tournaient ensemble (bande de flocons « de chant », vu ×8).
		private void UnFlocon(Vector2 c, float rayon, uint hsh)
		{
			if (_jeu == null) { DrawCircle(c, rayon, SnowColor); return; }
			float dephasage = Hash(hsh ^ 0x5bd1e995u) % 1024u / 256f;
			int pose = (int)Mathf.PosMod(Mathf.Floor(_t * ToursFloconParS + dephasage), 4f);
			Poser(Flocon, 0, pose, c, PiecesSol.Code(_palNeige, AlphaNeige));
		}

		// Couronne d'éclaboussure : u ∈ [0 ; 0,4[ = temps du site dans son cycle actif.
		private void UneCouronne(Vector2 c, float u)
		{
			int pose = u < 0.1f ? 0 : u < 0.2f ? 1 : u < 0.3f ? 2 : 3;
			Poser(Couronne, 0, pose, c, PiecesSol.Code(_palEau, 0.85f));
		}

		private void Poser(string recette, int couche, int pose, Vector2 c, Color code, bool miroir = false) =>
			PiecesSol.Poser(_pieces.Lot, _jeu, new PiecesSol.Cle(recette, 100, couche, 0, pose), c, code, _texels, miroir);
	}

	/// <summary>Le peintre des pièces de la vitre : un lot, le matériau indexé, l'atlas du jeu.</summary>
	public partial class PiecesVitre : Node2D
	{
		internal WeatherSky Sky;
		internal readonly LotTriangles Lot = new();

		public override void _Draw()
		{
			Lot.Vider();
			var jeu = Sky?.Jeu;
			if (jeu == null) return;
			Sky.PeindrePieces();
			Lot.Dessiner(this, jeu.Tex);
		}
	}
}
