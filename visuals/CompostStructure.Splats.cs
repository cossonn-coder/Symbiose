// SYMBIOSE — CompostStructure.Splats.cs (partial, sprint STRUCTURES & MAISON EN SPLATS ④)
// Le bac à compost, la pile de bois et la ruche en PIÈCES SPLAT (atelier : StructuresSplats.cs).
// Jauges et règles de seuil INCHANGÉES (CompostStructure.cs) — seule l'image change :
//  • BAC : caisse cuite en deux couches (`arriere` / `avant`) ; la surface du compost (matériau
//    `terre_motteuse` du tapis, palette CompostCol) est posée ENTRE les deux, à la hauteur ∝ masse
//    (MasseRef, plancher 12 %) → cachée par les planches avant sans aucun tri ;
//  • PILE : assise d'humus pavée (opacité ∝ masse, comme avant) + 1 à 10 rondins cuits (pyramide
//    4-3-2-1, gros/fin alternés par rang), oblique choisie selon l'axe monde du rondin (D35) ;
//  • VOILE FONGIQUE : brins cuits `leger | moyen | dense` ∝ colonisation (dès ×4 ; en dessous les
//    traits d'avant), + 0 à 3 boutons de coprin (le champignon du compost, stade `bouton` de (c)) ;
//    dans le bac il est posé SUR le compost, sous les planches avant (l'ancien flottait à 6 cm) ;
//  • RUCHE (S3) : plateau + corps + 1 → 3 HAUSSES selon le miel (geste apicole réel : on rehausse
//    quand la réserve monte), toit ; abeilles de (c) au trou de vol (face sud), nombre ∝ essaim
//    (règle actuelle), ailes `vol_a`/`vol_b` à cadence LENTE, déphasées au rang — seul ce nœud se
//    redessine, et seulement tant qu'il porte des abeilles.
// Planche absente, palier illisible ou Maj+F11 → l'ancien dessin, entier.
//
// Déterministe (rang, horloge), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class CompostStructure
	{
		private const string RBac = "struct_bac_compost", RRondin = "struct_rondin", RRuche = "struct_ruche",
			RVoile = "struct_voile_fongique", RBouton = "carpo_coprin";
		private static readonly string[] RecettesSplats = { RBac, RRondin, RRuche, RVoile };
		// Hausses posées en plus du corps : 1 + floor(HaussesEnPlus × miel/MielMaxRef) → 1 au
		// démarrage, 2 dès la moitié, 3 au plein (calibrage post-F5 par cette seule constante).
		private const int HaussesEnPlus = 2;
		private const float AbeillesHz = 2f;    // cadence lente des ailes (pas un battement réel)
		private const int BoutonsMax = 3;       // boutons de coprin à pleine colonisation
		// Couleurs des couches cuites sans équivalent dans l'ancien dessin.
		private static readonly Color RucheSombre = new Color("2e3038");   // trou de vol, poignées
		private static readonly Color RucheTole = new Color("9aa0a6");     // tôle du toit
		private static readonly Color BoutRondin = new Color("d8b98a");    // bout scié du rondin

		private readonly Passes _passes = new();
		private int _signature = int.MinValue, _imageAbeilles = -1;

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			bool redessin = s != _signature;
			_signature = s;
			if (_kind == "ruche" && _essaim > 0f && PlantRenderer.SplatsActifs)
			{
				int i = (int)(Time.GetTicksMsec() / 1000f * AbeillesHz);
				redessin |= i != _imageAbeilles;
				_imageAbeilles = i;
			}
			if (redessin) QueueRedraw();
		}

		/// <summary>Dessin en pièces ; false = repli (ancien dessin, matériau coupé).</summary>
		private bool DessinerSplats()
		{
			var j = StructuresSplats.Jeu("structures_compost", RecettesSplats);
			string r = _kind == "ruche" ? RRuche : _kind == "pile" ? RRondin : RBac;
			if (!StructuresSplats.Complet(j, r)) { Material = null; return false; }
			Material = PiecesSol.Materiau;
			float sat = Mathf.Clamp(_masse / MasseRef, 0f, 1f);
			if (_kind == "ruche") RucheSplats(j);
			else if (_kind == "pile") PileSplats(j, sat);
			else BacSplats(j, sat);
			if (_kind == "pile" && _colonisation > 0.01f) VoileSplats(j, PileHalfCm, new Vector2(0f, -6f * WorldView.PxPerCmZ));
			_passes.Dessiner(this);
			return true;
		}

		private void BacSplats(PiecesSol.Jeu j, float sat)
		{
			StructuresSplats.Poser(_passes.Lot(j.Tex), j, RBac, null, Vector2.Zero, _ => BoisClair, 1f, "arriere");
			if (sat > 0.01f)
			{
				float paroi = StructuresSplats.Dim(RBac, "paroi");
				Vector2 niveau = new(0f, -paroi * WorldView.PxPerCmZ * Mathf.Max(0.12f, sat));
				Vector2[] g = Footprint(StructuresSplats.Dim(RBac, "demi_cote"));
				for (int i = 0; i < 4; i++) g[i] += niveau;
				StructuresSplats.Surface(_passes, j, g, Position, "terre_motteuse", CompostCol);
			}
			// Le voile HABITE le tas : posé sur la surface du compost, sous les planches avant.
			if (_colonisation > 0.01f)
				VoileSplats(j, BacHalfCm, new Vector2(0f, -StructuresSplats.Dim(RBac, "paroi") * WorldView.PxPerCmZ * Mathf.Max(0.12f, sat)));
			StructuresSplats.Poser(_passes.Lot(j.Tex), j, RBac, null, Vector2.Zero, _ => BoisClair, 1f, "avant");
		}

		private void PileSplats(PiecesSol.Jeu j, float sat)
		{
			var humus = HumusCol;
			humus.A = 0.30f + 0.55f * sat;
			StructuresSplats.Surface(_passes, j, Footprint(PileHalfCm), Position, "terre_motteuse", humus);
			// Mêmes rondins que DrawPile (nombre ∝ masse, pyramide), triés du fond vers l'avant.
			string ob = StructuresSplats.Oblique(1f, 0f);
			float lift = 9f * WorldView.PxPerCmZ;
			int n = 1 + Mathf.RoundToInt(9f * sat);
			var rondins = new List<(int Rang, Vector2 Centre)>();
			for (int k = 0, rang = 0; k < n; rang++)
				for (int i = 0; i < 4 - rang && k < n; i++, k++)
					rondins.Add((rang, WorldView.WorldToScreenOffset(0f, (i - (3 - rang) * 0.5f) * 9f)
						+ new Vector2(0f, -rang * lift - lift * 0.4f)));
			rondins.Sort((a, b) => a.Rang != b.Rang ? a.Rang.CompareTo(b.Rang) : a.Centre.Y.CompareTo(b.Centre.Y));
			var lot = _passes.Lot(j.Tex);
			foreach (var (rang, c) in rondins)
				StructuresSplats.Poser(lot, j, RRondin, (rang % 2 == 1 ? "fin_" : "gros_") + ob, c,
					couche => couche == "bout" ? BoutRondin : RondinCol);
		}

		private void RucheSplats(PiecesSol.Jeu j)
		{
			float miel = Mathf.Clamp(_miel / MielMaxRef, 0f, 1f);
			int hausses = 1 + Mathf.FloorToInt(HaussesEnPlus * miel);
			var lot = _passes.Lot(j.Tex);
			float y = 0f;
			var etages = new List<string> { "plateau", "corps" };
			for (int i = 0; i < hausses; i++) etages.Add("hausse");
			etages.Add("toit");
			foreach (string e in etages)
			{
				StructuresSplats.Poser(lot, j, RRuche, e, new Vector2(0f, -y * WorldView.PxPerCmZ),
					c => c == "sombre" ? RucheSombre : c == "tole" ? RucheTole : RucheBois);
				y += StructuresSplats.Dim(RRuche, "hauteurs", e);
			}
			Abeilles(j);
		}

		// Trou de vol : bas du corps, milieu de la face SUD de la pièce (cuite à 1 lacet → fixe à
		// l'écran) ; abeilles placées comme l'ancien dessin autour de lui, cap au rang. Sous le
		// plancher de lisibilité de la pièce (< 3 px) : le grain d'avant, en aplat.
		private void Abeilles(PiecesSol.Jeu j)
		{
			int n = Mathf.RoundToInt(_essaim * 6f);
			if (n == 0) return;
			float h = StructuresSplats.Dim(RRuche, "demi_cote"), z = WorldView.ZoomDensite;
			Vector2 vol = new Vector2(-h * WorldView.PxPerCmX, h * WorldView.PxPerCmY)
				- new Vector2(0f, (StructuresSplats.Dim(RRuche, "hauteurs", "plateau") + 0.8f) * WorldView.PxPerCmZ);
			string r = FaunePieces.Recette("abeille");
			var jeu = PiecesSol.PalierLisible(r) <= z ? FaunePieces.Jeu("abeille", z) : null;
			if (jeu != null && !jeu.A(r)) jeu = null;
			for (int i = 0; i < n; i++)
			{
				float a = i * 1.3f;
				Vector2 p = vol + new Vector2(Mathf.Cos(a) * 5f, -2f - Mathf.Sin(a) * 4f);
				if (jeu == null) { _passes.Lot(j.Tex).Grain(p, 1.4f, AbeilleCol); continue; }
				var m = jeu.Recettes[r];
				int v = PiecesSol.Pose(jeu, r, ((_imageAbeilles + i * 7) & 1) == 0 ? "vol_a" : "vol_b");
				int lacet = PiecesSol.Lacet(jeu, r, i * (Mathf.Pi / 4f));
				var lot = _passes.Lot(jeu.Tex);
				for (int c = 0; c < m.Couches.Length; c++)
					PiecesSol.Poser(lot, jeu, new PiecesSol.Cle(r, 100, c, lacet, v), p,
						PiecesSol.Code(FaunePieces.Palette("abeille", m, c)));
			}
		}

		// Voile fongique : brins cuits (dès ×4) ou traits d'avant, puis boutons de coprin.
		private void VoileSplats(PiecesSol.Jeu j, float halfCm, Vector2 lift)
		{
			float col = Mathf.Clamp(_colonisation, 0f, 1f);
			var c = VoileCol;
			c.A = 0.35f + 0.45f * col;
			string etat = col < 0.55f ? "leger" : col < 0.85f ? "moyen" : "dense";   // âges cuits 0,4 / 0,7 / 1
			if (!j.A(RVoile) || !StructuresSplats.Poser(_passes.Lot(j.Tex), j, RVoile, etat, lift, _ => VoileCol, c.A))
			{
				var lot = _passes.Lot(j.Tex);
				int n = Mathf.RoundToInt(VoileBrins * col);
				for (int i = 0; i < n; i++)
				{
					float a = i * 2.39996f, len = halfCm * (0.35f + 0.55f * col);
					lot.Ligne(lift, lift + WorldView.WorldToScreenOffset(Mathf.Cos(a) * len, Mathf.Sin(a) * len), c, 1.2f);
				}
			}
			var jb = PiecesSol.PalierLisible(RBouton) <= WorldView.ZoomDensite
				? PiecesSol.JeuDe("structures_bouton", new[] { RBouton + ":100" }, WorldView.ZoomDensite, true) : null;
			int nb = Mathf.RoundToInt(BoutonsMax * col);
			for (int i = 0; i < nb && jb != null && jb.A(RBouton); i++)
			{
				float a = i * 2.39996f, len = halfCm * (0.35f + 0.55f * col);
				StructuresSplats.Poser(_passes.Lot(jb.Tex), jb, RBouton, "bouton",
					lift + WorldView.WorldToScreenOffset(Mathf.Cos(a) * len, Mathf.Sin(a) * len), _ => VoileCol);
			}
		}
	}
}
