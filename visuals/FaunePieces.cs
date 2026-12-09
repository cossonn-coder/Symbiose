// SYMBIOSE — FaunePieces.cs (sprint FAUNE & CHAMPIGNONS EN SPLATS ⑤ — la faune en pièces)
// Atelier COMMUN aux trois peintres de bêtes (MacroLife, ForagerLayer, PlancheFaune) : les
// pièces splat cuites aux tronçons ①②③ (tools/splat/recettes/faune_<espece>.js), posées en
// palette indexée (soleil réel) par visuals/objets_sol.gdshader, comme les objets du sol.
//
//  • UN JEU PAR ESPÈCE (`faune_<espece>`, PiecesSol.JeuDe) au palier affiché, TOUTES ses
//    variantes gardées : chez la faune une variante est une POSE, donc un SIGNAL (repos,
//    alerte, vol A / vol B, posé) — jamais retirée, même à ×16-×32 (la réduction de
//    PiecesSol à une variante y est levée). Un jeu commun débordait : à ×32 le rapace seul
//    fait 2013 × 8173 px d'atlas [cuisson ③] ; la somme des 23 dépasse les 16 384 px d'une
//    texture GPU. Coût : un envoi GPU par espèce PRÉSENTE à l'écran (cf. 00_etat ⑤).
//  • UNE COUCHE PAR COULEUR DE PARTIE (décision C4) : la teinte d'une couche vient du
//    manifeste (`teintes[couche] = [indice de couleur, ton]`) lu dans la table de
//    FauneSilhouettes (source unique). Ton −1 = dôme → rampe dérivée de la couleur ; ton
//    fixe k → rampe dérivée du k-ième ton de cette rampe (taches, yeux, membranes : le
//    volume cuit les module encore un peu au soleil, sans quitter leur ton).
//  • Sous 3 px internes (FauneIcones.IconeMinPx) : le point de couleur d'avant, en APLAT
//    encodé dans le même lot (PiecesSol.EncoderAplat → texel plat de l'atlas).
//  • Interrupteur Maj+F11 / SYMBIOSE_SPLATS=0, ou un manifeste manque → `Actives` faux :
//    les couches gardent leurs icônes (FauneIcones), entières.
//
// 📖 Pédagogie : `LotsFaune` est un petit « multiplexeur » de lots — un lot de triangles par
// atlas (une texture par envoi GPU), rempli dans l'ordre d'apparition des espèces. Même
// recette qu'un pilote d'affichage qui regroupe les écritures par page de mémoire.
//
// Déterministe (cap au hash, fichiers versionnés), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	internal static class FaunePieces
	{
		private static readonly Dictionary<string, string[]> _recettes = new();
		private static readonly Dictionary<(string, int), int> _palettes = new();
		private static int _gen = -1;
		private static int _pret = -1;   // −1 : pas encore vérifié ; 0/1 : manifestes absents/présents

		/// <summary>Nom de la recette (et du manifeste) d'une espèce.</summary>
		internal static string Recette(string espece)
		{
			if (!_recettes.TryGetValue(espece, out var r)) _recettes[espece] = r = new[] { "faune_" + espece };
			return r[0];
		}

		/// <summary>Pièces splat de la faune en service : interrupteur ON et TOUS les manifestes
		/// des bêtes du jeu présents (vérifié une fois) ; sinon les icônes d'avant.</summary>
		internal static bool Actives
		{
			get
			{
				if (!PlantRenderer.SplatsActifs) return false;
				if (_pret < 0)
				{
					_pret = PiecesSol.Existe(Recette("pollen")) ? 1 : 0;
					foreach (string g in MacroLife.EspecesConnues) if (!PiecesSol.Existe(Recette(g))) _pret = 0;
					foreach (string g in ForagerLayer.GuildesConnues) if (!PiecesSol.Existe(Recette(g))) _pret = 0;
				}
				return _pret == 1;
			}
		}

		/// <summary>Jeu de l'espèce au palier `z` (toutes poses) ; `nom` distinct pour tenir
		/// plusieurs paliers à la fois (planche). null = atlas impossible → point de couleur.</summary>
		internal static PiecesSol.Jeu Jeu(string espece, float z, string nom = null)
		{
			string r = Recette(espece);
			return PiecesSol.JeuDe(nom ?? r, _recettes[espece], z, true);
		}

		/// <summary>N° de palette de la couche `couche` de l'espèce (mémoïsé ; la LUT vidée
		/// réattribue les n° → cache vidé avec elle).</summary>
		internal static int Palette(string espece, PiecesSol.Manifeste m, int couche)
		{
			if (_gen != PaletteIndexee.Generation) { _palettes.Clear(); _gen = PaletteIndexee.Generation; }
			if (_palettes.TryGetValue((espece, couche), out int id)) return id;
			var cols = FauneSilhouettes.De(espece).Couleurs;
			var (c, ton) = m.Teintes.TryGetValue(m.Couches[couche], out var t) ? t : (0, -1);
			Color col = cols[Mathf.Clamp(c, 0, cols.Length - 1)];
			id = ton < 0 ? PaletteIndexee.Palette(col) : PaletteIndexee.Palette(RampesDa.Deriver(col)[Mathf.Clamp(ton, 0, 4)]);
			_palettes[(espece, couche)] = id;
			return id;
		}
	}

	/// <summary>Un lot de triangles par espèce (= par atlas), peints dans l'ordre d'apparition.</summary>
	internal sealed class LotsFaune
	{
		// Lots réutilisés d'un remplissage à l'autre (capacité gardée) ; `_index` = jeu → rang
		// dans l'ordre du remplissage courant (clé = la référence du jeu : un jeu par atlas).
		private readonly List<LotTriangles> _reserve = new();
		private readonly List<PiecesSol.Jeu> _ordre = new();
		private readonly Dictionary<PiecesSol.Jeu, int> _index = new();

		/// <summary>Envois GPU du dernier remplissage (un par espèce présente) — banc de perf.</summary>
		internal int Envois => _ordre.Count;

		internal void Vider()
		{
			for (int i = 0; i < _ordre.Count; i++) _reserve[i].Vider();
			_ordre.Clear();
			_index.Clear();
		}

		// Le lot de ce jeu pour ce remplissage (encodeur d'aplats posé : points de couleur).
		// ⑥ : aussi pour CarpophoreLayer (un lot par espèce de champignon).
		internal LotTriangles Lot(PiecesSol.Jeu jeu)
		{
			if (_index.TryGetValue(jeu, out int i)) return _reserve[i];
			i = _ordre.Count;
			_index[jeu] = i;
			_ordre.Add(jeu);
			if (i == _reserve.Count) _reserve.Add(new LotTriangles { Encodeur = PiecesSol.EncoderAplat });
			return _reserve[i];
		}

		/// <summary>Pose la bête `espece` (toutes ses couches) dans la pose nommée, attache en
		/// `centre` (px canvas), tête vers l'angle MONDE `capMonde` (rad) ramené à l'écran (D35).
		/// `texels` = texels par unité canvas (0 : le palier du jeu — cf. PiecesSol.Poser).
		/// false = aucune pièce à ce palier (l'appelant pose le point).</summary>
		internal bool Poser(string espece, PiecesSol.Jeu jeu, string pose, Vector2 centre, float capMonde,
			float alpha, float texels = 0f)
		{
			string r = FaunePieces.Recette(espece);
			if (jeu == null || !jeu.A(r)) return false;
			return PoserLacet(espece, jeu, pose, centre, PiecesSol.Lacet(jeu, r, capMonde), alpha, texels);
		}

		/// <summary>Idem, lacet CUIT donné (°) — la planche vise des directions d'écran.</summary>
		internal bool PoserLacet(string espece, PiecesSol.Jeu jeu, string pose, Vector2 centre, int lacet,
			float alpha, float texels = 0f)
		{
			string r = FaunePieces.Recette(espece);
			if (jeu == null || !jeu.A(r)) return false;
			var m = jeu.Recettes[r];
			var lot = Lot(jeu);
			int v = PiecesSol.Pose(jeu, r, pose);
			bool pose1 = false;
			for (int c = 0; c < m.Couches.Length; c++)
				pose1 |= PiecesSol.Poser(lot, jeu, new PiecesSol.Cle(r, 100, c, lacet, v), centre,
					PiecesSol.CodeVivant(FaunePieces.Palette(espece, m, c), alpha, c == 0), texels);   // liseré (RETOURS F5 ③)
			return pose1;
		}

		/// <summary>Le point de couleur d'une bête de moins de 3 px : rectangle `taille` (px
		/// canvas) centré, couleur du corps, aplat encodé (palette indexée, ton de base). Il va
		/// dans le PREMIER lot ouvert (tout atlas a le texel plat) : une espèce qui n'est qu'en
		/// points (coccinelle à ×4…) ne coûte pas un envoi GPU de plus.</summary>
		internal void Point(string espece, PiecesSol.Jeu jeu, Vector2 centre, Vector2 taille, float alpha)
		{
			if (jeu == null) return;
			Color c = FauneSilhouettes.De(espece).Couleurs[0];
			c.A = alpha;
			Vector2 a = centre - taille * 0.5f, b = a + taille;
			var lot = _ordre.Count > 0 ? _reserve[0] : Lot(jeu);
			lot.Triangle(a, new Vector2(b.X, a.Y), b, c);
			lot.Triangle(a, b, new Vector2(a.X, b.Y), c);
		}

		/// <summary>Un envoi GPU par lot rempli, dans l'ordre d'apparition (depuis le _Draw de `ci`).</summary>
		internal void Dessiner(CanvasItem ci)
		{
			for (int i = 0; i < _ordre.Count; i++) _reserve[i].Dessiner(ci, _ordre[i].Tex);
		}
	}
}
