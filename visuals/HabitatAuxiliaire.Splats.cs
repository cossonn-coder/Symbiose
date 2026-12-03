// SYMBIOSE — HabitatAuxiliaire.Splats.cs (partial, sprint STRUCTURES & MAISON EN SPLATS ④)
// L'habitat d'auxiliaires en PIÈCES SPLAT (S4) : une BÛCHE PERCÉE par rondelle du moteur (1 à 3,
// états `a | b | c` = rang, trous de 8-12 mm cuits au ②) sur une tige en ruban de bois scié, à la
// place des rondelles rouges symboliques. Signal d'habitation : une OSMIE de (c), posée à un trou
// choisi au hash de la position (fixe), seulement si sa pièce fait ≥ 3 px à ce palier.
// Sous ×1 (bande non cuite), planche absente ou Maj+F11 → l'ancien dessin, entier.
//
// Déterministe (hash de position), purement visuel : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class HabitatAuxiliaire
	{
		private const string RHabitat = "struct_habitat";
		private static readonly string[] RecettesSplats = { RHabitat };
		private const float TigeLargeur = 0.6f;   // en bandes de piquet : ≈ 3 px à ×1, la tige d'avant
		private static readonly Color BoutBuche = new Color("d8b98a"), FondTrou = new Color("241a14");

		private readonly Passes _passes = new();
		private int _signature = int.MinValue;

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		/// <summary>Dessin en pièces ; false = repli (ancien dessin, matériau coupé).</summary>
		private bool DessinerSplats()
		{
			var j = StructuresSplats.Jeu("structures_habitat", RecettesSplats);
			var bois = StructuresSplats.Bois();
			if (bois == null || !StructuresSplats.Complet(j, RHabitat)) { Material = null; return false; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(bois.Tex);
			lot.Polygone(new[] { new Vector2(-3f, -1f), new Vector2(3f, -1f), new Vector2(3f, 1f), new Vector2(-3f, 1f) }, Ombre);
			StructuresSplats.Fut(lot, bois, Vector2.Zero, TigeHautPx / WorldView.PxPerCmZ, StructuresSplats.Code(Bois), TigeLargeur);
			var lp = _passes.Lot(j.Tex);
			for (int i = 0; i < _rondelles; i++)
				StructuresSplats.Poser(lp, j, RHabitat, "abc"[i].ToString(), CentreBuche(i), Teinte);
			Osmie();
			_passes.Dessiner(this);
			return true;
		}

		private static Color Teinte(string couche) => couche == "bout" ? BoutBuche : couche == "trous" ? FondTrou : Bois;

		// Centre de la bûche du rang i (là où l'ancien dessin posait sa rondelle).
		private static Vector2 CentreBuche(int i) => new(0f, -TigeHautPx + 2f + i * PasRondellePx + RondelleHautPx / 2f);

		// L'osmie à un trou : rang et décalage le long de la bûche au hash de la position du nœud.
		private void Osmie()
		{
			float z = WorldView.ZoomDensite;
			string r = FaunePieces.Recette("osmie");
			if (_rondelles == 0 || PiecesSol.PalierLisible(r) > z) return;
			var jeu = FaunePieces.Jeu("osmie", z);
			if (jeu == null || !jeu.A(r)) return;
			uint h = (uint)Mathf.RoundToInt(Position.X * 7f) * 2654435761u ^ (uint)Mathf.RoundToInt(Position.Y * 7f) * 2246822519u;
			h ^= h >> 15;
			Vector2 p = CentreBuche((int)(h % (uint)_rondelles)) + new Vector2(((int)(h >> 8 & 3) % 3 - 1) * 0.3f * RondelleLargePx, 0f);
			var m = jeu.Recettes[r];
			int v = PiecesSol.Pose(jeu, r, "pose"), lacet = PiecesSol.Lacet(jeu, r, (h >> 16) % 8u * (Mathf.Pi / 4f));
			var lot = _passes.Lot(jeu.Tex);
			for (int c = 0; c < m.Couches.Length; c++)
				PiecesSol.Poser(lot, jeu, new PiecesSol.Cle(r, 100, c, lacet, v), p, PiecesSol.Code(FaunePieces.Palette("osmie", m, c)));
		}
	}
}
