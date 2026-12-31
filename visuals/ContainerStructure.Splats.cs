// SYMBIOSE — ContainerStructure.Splats.cs (partial, sprint STRUCTURES & MAISON EN SPLATS ④)
// Le pot et le bac de culture en PIÈCES SPLAT (atelier : StructuresSplats.cs). Règles INCHANGÉES
// (ContainerStructure.cs : substrat, fond ouvert, effet nain, pot intérieur) — seule l'image change :
//  • POT : terre cuite cuite en 3 classes de volume (godet 2 L, moyen, grand 75 L : la classe la plus
//    proche en rapport du volume du moteur), couches `arriere` / `avant` ; la surface du SUBSTRAT
//    (matériau du tapis + palette de la table SubstratTeinte) est posée entre les deux, sous la lèvre ;
//  • BAC N×M : chaque cellule assemblée de modules (parois 44 cm `gauche`/`droite` selon l'axe monde,
//    coins) — parois du fond, substrat, parois de devant ; cellules du fond vers l'avant ;
//  • RACINES : chevelu pâle sous l'arête avant d'un bac à fond ouvert, racines tassées à la lèvre
//    d'un pot nain — pièces dès ×4 (cordons de 2-3 mm, ② c), traits d'avant en dessous ;
//  • POT INTÉRIEUR (S8, ⑤) : la pièce `maison_fenetre` de la maison derrière le godet, appui sous
//    le pot (pose `gauche`, taille réelle) ; pièce absente → la fenêtre en aplats du ④.
// Planche absente, palier illisible ou Maj+F11 → l'ancien dessin, entier.
//
// Déterministe, purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class ContainerStructure
	{
		private const string RPot = "struct_pot", RBacC = "struct_bac_culture", RRacines = "struct_racines";
		private static readonly string[] RecettesSplats = { RPot, RBacC, RRacines };
		private static readonly string[] ClassesPot = { "godet", "moyen", "grand" };
		// Matériau du tapis (e) qui porte la texture de chaque substrat (la teinte reste la table).
		private static readonly Dictionary<string, string> SubstratMatiere = new()
		{
			["terreau"] = "terre_fine", ["compost"] = "terre_motteuse", ["drainant_mineral"] = "sable_gravier",
			["lasagnes"] = "feuilles_mortes", ["terre_jardin"] = "terre_fine", ["mycelium_use"] = "paille",
		};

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
			var j = StructuresSplats.Jeu("structures_conteneurs", RecettesSplats);
			if (!StructuresSplats.Complet(j, _kind == "bac" ? RBacC : RPot)) { Material = null; return false; }
			Material = PiecesSol.Materiau;
			if (_kind == "bac") BacSplats(j); else PotSplats(j);
			_passes.Dessiner(this);
			return true;
		}

		private string Matiere() => SubstratMatiere.TryGetValue(_substrat, out var m) ? m : "terre_fine";

		/// <summary>Hauteur (cm) de la terre au-dessus du pied : là où ses plantes prennent racine.</summary>
		internal float SurfaceCm
		{
			get
			{
				if (_kind == "bac") return BacWallCm - 2f;
				float h = StructuresSplats.Dim(RPot, "hauteurs", ClassePot());
				return h - Mathf.Min(1.5f, 0.2f * h);
			}
		}

		private void PotSplats(PiecesSol.Jeu j)
		{
			string classe = ClassePot();
			float h = StructuresSplats.Dim(RPot, "hauteurs", classe), levre = StructuresSplats.Dim(RPot, "rayon_levre");
			Vector2 up = new(0f, -h * WorldView.PxPerCmZ);
			if (_interieur && !FenetreMaison()) FenetreSplats(_passes.Lot(j.Tex), Footprint(up, PotHalfCm));
			StructuresSplats.Poser(_passes.Lot(j.Tex), j, RPot, classe, Vector2.Zero, _ => PotTerreCuite, 1f, "arriere");
			// Surface : disque DANS la paroi (rayon − débord de lèvre 0,9 − paroi 1 cm, structure_pot.js),
			// 1,5 cm sous la lèvre au plus — le contrôle ② prenait −0,9 : la lèvre arrière disparaissait.
			Vector2 s = new(0f, -SurfaceCm * WorldView.PxPerCmZ);
			float r = levre - 1.9f;
			var disque = new Vector2[32];
			for (int i = 0; i < 32; i++)
				disque[i] = s + WorldView.WorldToScreenOffset(r * Mathf.Cos(i * Mathf.Pi / 16f), r * Mathf.Sin(i * Mathf.Pi / 16f));
			StructuresSplats.Surface(_passes, j, disque, Position, Matiere(), Surface());
			StructuresSplats.Poser(_passes.Lot(j.Tex), j, RPot, classe, Vector2.Zero, _ => PotTerreCuite, 1f, "avant");
			if (!_rootBound) return;
			// Racines tassées au point le plus avant de la lèvre (cercle : invariant à la rotation).
			Vector2 avant = up + new Vector2(0f, levre * WorldView.PxPerCmY * Mathf.Sqrt2);
			if (!StructuresSplats.Poser(_passes.Lot(j.Tex), j, RRacines, "tassees", avant, _ => RacineTassee))
			{
				var lot = _passes.Lot(j.Tex);
				Vector2 e = new(levre * WorldView.PxPerCmX, 0f), bas = new(0f, 5f * WorldView.PxPerCmZ);
				for (int i = 0; i <= 3; i++)
				{
					Vector2 a = (avant - e).Lerp(avant + e, i / 3f);
					lot.Ligne(a, a + bas, RacineTassee, 1.2f);
				}
			}
		}

		/// <summary>Classe de pot cuite la plus proche du volume (écart en log) ; lue aussi
		/// par BoiteOmbre (ombres reçues, D156 ③) pour la hauteur du pot.</summary>
		private string ClassePot()
		{
			string classe = ClassesPot[0];
			float ecart = float.MaxValue;
			foreach (string c in ClassesPot)
			{
				float d = Mathf.Abs(Mathf.Log(StructuresSplats.Dim(RPot, "classes_l", c) / Mathf.Max(0.05f, _volume)));
				if (d < ecart) { ecart = d; classe = c; }
			}
			return classe;
		}

		// S8 (⑤) : la fenêtre de la maison derrière le godet — attache = centre de la baie, le bas de
		// la baie (dessus de l'appui) au pied du pot ; false = pièce absente (repli en aplats).
		private bool FenetreMaison()
		{
			const string r = "maison_fenetre";
			var p = MaisonSplats.Piece(r);
			if (p.J == null) return false;
			Vector2 centre = new(0f, -MaisonSplats.Dim(r, "hauteur") / 2f * WorldView.PxPerCmZ);
			MaisonSplats.PoserPiece(_passes.Lot(p.J.Tex), p, r, "gauche", centre);
			return true;
		}

		// Départ ⑥ : la fenêtre derrière un godet intérieur (DrawFenetre) en aplats du lot.
		private static void FenetreSplats(LotTriangles lot, Vector2[] lipR)
		{
			float minX = lipR[0].X, maxX = lipR[0].X;
			foreach (Vector2 p in lipR) { minX = Mathf.Min(minX, p.X); maxX = Mathf.Max(maxX, p.X); }
			float demi = (maxX - minX) / 2f * FenetreLargeur, cx = (minX + maxX) / 2f;
			float haut = -FenetreHautCm * WorldView.PxPerCmZ, cadre = Mathf.Max(1.5f, demi * 0.12f);
			Rect(lot, new Rect2(cx - demi - cadre, haut - cadre, 2f * (demi + cadre), -haut + cadre), Palette16.GraniteClair);
			Rect(lot, new Rect2(cx - demi, haut, 2f * demi, -haut), Palette16.VitreSombre);
			lot.Ligne(new Vector2(cx, haut), new Vector2(cx, 0f), Palette16.MenuiserieSombre, cadre * 0.6f);
			lot.Ligne(new Vector2(cx - demi, haut / 2f), new Vector2(cx + demi, haut / 2f), Palette16.MenuiserieSombre, cadre * 0.6f);
			Rect(lot, new Rect2(cx - demi - 2f * cadre, -cadre, 2f * (demi + 2f * cadre), 2f * cadre), Palette16.GraniteClair);
		}

		private static void Rect(LotTriangles lot, Rect2 r, Color c) =>
			lot.Polygone(new[] { r.Position, new Vector2(r.End.X, r.Position.Y), r.End, new Vector2(r.Position.X, r.End.Y) }, c);

		private void BacSplats(PiecesSol.Jeu j)
		{
			float H = BacCellHalfCm;
			string pX = "paroi_" + StructuresSplats.Oblique(1f, 0f), pY = "paroi_" + StructuresSplats.Oblique(0f, 1f);
			// Modules d'une cellule : (ancrage monde autour du centre, état), triés fond → avant.
			var modules = new List<(Vector2 Off, string Etat)>();
			foreach (var (x, y, e) in new[] { (-H, -H, "coin"), (H, -H, "coin"), (H, H, "coin"), (-H, H, "coin"),
				(0f, -H, pX), (0f, H, pX), (-H, 0f, pY), (H, 0f, pY) })
				modules.Add((WorldView.WorldToScreenOffset(x, y), e));
			modules.Sort((a, b) => a.Off.Y.CompareTo(b.Off.Y));
			Vector2 up = new(0f, -SurfaceCm * WorldView.PxPerCmZ);
			var cells = new List<Vector2>();
			for (int r = 0; r < _rows; r++)
				for (int c = 0; c < _cols; c++)
					cells.Add(WorldView.WorldToScreenOffset((c + 0.5f) * WorldView.PlotCm - _cols * WorldView.PlotCm / 2f,
						(r + 0.5f) * WorldView.PlotCm - _rows * WorldView.PlotCm / 2f));
			cells.Sort((a, b) => a.Y.CompareTo(b.Y));
			Vector2[] avant = null;
			foreach (Vector2 centre in cells)
			{
				foreach (var (off, e) in modules)
					if (off.Y < -0.01f) StructuresSplats.Poser(_passes.Lot(j.Tex), j, RBacC, e, centre + off, _ => BacBoisClair);
				Vector2[] g = Footprint(centre, H), top = new Vector2[4];
				for (int i = 0; i < 4; i++) top[i] = g[i] + up;
				StructuresSplats.Surface(_passes, j, top, Position, Matiere(), Surface());
				foreach (var (off, e) in modules)
					if (off.Y >= -0.01f) StructuresSplats.Poser(_passes.Lot(j.Tex), j, RBacC, e, centre + off, _ => BacBoisClair);
				int f = 0;
				for (int i = 1; i < 4; i++) if (g[i].Y > g[f].Y) f = i;
				avant = new[] { g[(f + 3) % 4], g[f], g[(f + 1) % 4] };
			}
			if (avant != null) FondSplats(j, avant);
		}

		// ⑥c.A : fond ouvert = chevelu sous les deux faces avant (pièce au milieu de chacune, ou
		// les traits d'avant sous ×4) ; fond fermé = le liseré d'arête plein.
		private void FondSplats(PiecesSol.Jeu j, Vector2[] avant)
		{
			var lot = _passes.Lot(j.Tex);
			if (!_fondOuvert) { lot.Ligne(avant[0], avant[1], BacArete, 2.4f); lot.Ligne(avant[1], avant[2], BacArete, 2.4f); return; }
			if (StructuresSplats.Poser(lot, j, RRacines, "chevelu", (avant[0] + avant[1]) / 2f, _ => RacineFond))
			{
				StructuresSplats.Poser(lot, j, RRacines, "chevelu", (avant[1] + avant[2]) / 2f, _ => RacineFond);
				return;
			}
			for (int i = 0; i <= 6; i++)
			{
				Vector2 a = avant[0].Lerp(avant[2], i / 6f);
				lot.Ligne(a, a + new Vector2(0f, (6f + (i % 3) * 3f) * WorldView.PxPerCmZ), RacineFond, 1.1f);
			}
		}
	}
}
