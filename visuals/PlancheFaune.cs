// SYMBIOSE — PlancheFaune.cs (sprint CASSÉ À L'ÉCRAN ⑤ — banc de la faune)
// BANC D'OBSERVATION « planche de la faune » : toutes les bêtes (vie macro puis
// butineurs, une RANGÉE par espèce) aux paliers ×2 · ×4 · ×8 · ×16, à la taille
// exacte du jeu, cap 0 (tête à droite), puis deux autres caps (45°, vers le haut)
// au palier ×8. Fond uni (mode planche de `tools/mesure_da.py`, `--pas 1` : ici
// 1 px interne = 1 px écran). Aucun nom affiché (les bêtes ne se nomment jamais à
// l'écran) : l'ordre des rangées est imprimé au journal. Banc VM :
// `tools/capture_vm.sh -K` (= --capture-faune=1). Pas un livrable joueur.
//
// Mêmes portraits, même lot et même shader que les couches du jeu (FauneIcones +
// palette indexée) : ce qu'on mesure ici est ce que le joueur voit, en plus grand.
// F11 coupée (`-L`) : la planche montre les rectangles / grains d'avant.
//
// FAUNE EN SPLATS ⑤ : pièces splat en service (FaunePieces.Actives ; Maj+F11 /
// SYMBIOSE_SPLATS=0 = icônes d'avant) → mêmes colonnes en PIÈCES (pose 0 = repos / vol_a),
// suivies d'une colonne ×8 cap 0 par AUTRE pose (alerte ; vol_b, posé). Un jeu par
// (espèce, palier) : la planche tient quatre paliers à la fois.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class PlancheFaune : Node2D
	{
		private static readonly float[] Paliers = { 2f, 4f, 8f, 16f };
		private const float Marge = 16f, Ecart = 14f;
		private readonly LotTriangles _lot = new();
		private readonly LotsFaune _lots = new();
		private bool _splats;

		public override void _Ready()
		{
			_splats = FaunePieces.Actives;
			if (_splats) Material = PiecesSol.Materiau;
			else if (PaletteIndexee.Active) Material = PaletteIndexee.Materiau;
			var noms = new List<string>();
			foreach (var (esp, _) in Especes()) noms.Add(esp);
			GD.Print($"[PlancheFaune] rangées (haut → bas) : {string.Join(", ", noms)} ; "
				+ "colonnes ×2 ×4 ×8 ×16 (cap 0) puis ×8 cap 1 et cap 6.");
		}

		// (espèce, longueur en px internes au palier ×1).
		private static IEnumerable<(string, float)> Especes()
		{
			foreach (string g in MacroLife.EspecesConnues)
				yield return (g, MacroLife.LongueurCm(g) * WorldView.PxPerCmX);
			foreach (string g in ForagerLayer.GuildesConnues)
				yield return (g, 2f * ForagerLayer.RayonPx(g));
		}

		public override void _Draw()
		{
			_lot.Vider();
			_lots.Vider();
			PiecesSol.Tic();   // soleil courant sur le matériau des pièces
			float y = Marge;
			foreach (var (esp, l1) in Especes())
			{
				// Hauteur de rangée : la bête la plus grande de la rangée (×16), en iso.
				float haut = Mathf.Clamp(l1 * 16f * 0.5f, 6f, 90f);
				float x = Marge, cy = y + haut * 0.5f;
				foreach (float z in Paliers)
					x = Poser(esp, l1, z, x, cy, 0) + Ecart;
				x = Poser(esp, l1, 8f, x + Ecart, cy, 1) + Ecart;
				x = Poser(esp, l1, 8f, x, cy, 6) + Ecart;
				if (_splats) PosesSuivantes(esp, l1, x + Ecart, cy);
				y += haut + Ecart;
			}
			if (_splats) { _lots.Dessiner(this); return; }
			if (!PaletteIndexee.Active) return;
			FauneIcones.Televerser();
			_lot.Dessiner(this, FauneIcones.Texture);
		}

		// Pose une bête de `l1` px à ×1, au palier `z`, au bord gauche `x` ; rend le bord droit.
		private float Poser(string esp, float l1, float z, float x, float cy, int cap)
		{
			float longPx = l1 * z;
			if (longPx < 1f) return x + 2f;   // invisible au jeu à ce palier
			if (_splats) return PoserPiece(esp, l1, z, x, cy, cap, null);
			float largeur = Mathf.Max(longPx, 2f);
			var c = new Vector2(x + largeur * 0.5f, cy);
			if (PaletteIndexee.Active)
				FauneIcones.Poser(_lot, esp, c, longPx, new Vector2(longPx, Mathf.Max(longPx * 0.25f, 1f)),
								  1f, (uint)cap << 16, 0.9f);
			else
				DrawRect(new Rect2(c - new Vector2(longPx, longPx * 0.25f) * 0.5f,
								   new Vector2(longPx, Mathf.Max(longPx * 0.25f, 1f))), MacroLife.CouleurEspece(esp));
			return x + largeur;
		}

		// ⑤ : une colonne ×8 (cap 0) par pose autre que la première, dans l'ordre du manifeste.
		private void PosesSuivantes(string esp, float l1, float x, float cy)
		{
			var jeu = FaunePieces.Jeu(esp, 8f, "planche_" + esp + "_x8");
			if (jeu == null || !jeu.A(FaunePieces.Recette(esp))) return;
			var noms = new List<(int, string)>();
			foreach (var kv in jeu.Recettes[FaunePieces.Recette(esp)].Poses) noms.Add((kv.Value, kv.Key));
			noms.Sort();
			for (int i = 1; i < noms.Count; i++) x = PoserPiece(esp, l1, 8f, x, cy, 0, noms[i].Item2) + Ecart;
		}

		// ⑤ : la bête en pièces au palier de `longPx`, 1 texel = 1 px ; cap k = tête vers
		// k × 45° à l'écran (comme les icônes). Sous 3 px : le point du jeu. Rend le bord droit.
		private float PoserPiece(string esp, float l1, float z, float x, float cy, int cap, string pose)
		{
			float longPx = l1 * z;
			var jeu = FaunePieces.Jeu(esp, z, "planche_" + esp + "_x" + z);
			string r = FaunePieces.Recette(esp);
			if (longPx < FauneIcones.IconeMinPx || jeu == null || !jeu.A(r))
			{
				_lots.Point(esp, jeu, new Vector2(x + 1f, cy), new Vector2(Mathf.Max(longPx, 1f), 1f), 0.9f);
				return x + Mathf.Max(longPx, 2f);
			}
			float a = cap * Mathf.Pi / 4f;
			int lacet = PlantRenderer.LacetEcran(new Vector2(Mathf.Cos(a), Mathf.Sin(a) * 0.5f), jeu.Recettes[r].Lacets);
			pose ??= NomPose(jeu, r, 0);
			int v = PiecesSol.Pose(jeu, r, pose);
			float g = 0f, d = 0f;   // étendue de la pièce de part et d'autre de l'attache (px)
			for (int c = 0; c < jeu.Recettes[r].Couches.Length; c++)
				if (jeu.Pieces.TryGetValue(new PiecesSol.Cle(r, 100, c, lacet, v), out var p))
				{
					g = Mathf.Max(g, p.A.X);
					d = Mathf.Max(d, p.R.Size.X - p.A.X);
				}
			// PASSE PIXEL-ART ① (D145 P1) : au-delà de ×8 le jeu est celui de la densité, agrandi
			// d'un facteur entier (k texels écran par texel cuit) — la planche montre le jeu réel.
			float k = z / jeu.Palier;
			g *= k; d *= k;
			_lots.PoserLacet(esp, jeu, pose, new Vector2(x + g, cy), lacet, 0.9f, 1f / k);
			return x + g + d;
		}

		private static string NomPose(PiecesSol.Jeu jeu, string r, int v)
		{
			foreach (var kv in jeu.Recettes[r].Poses) if (kv.Value == v) return kv.Key;
			return "repos";
		}
	}
}
