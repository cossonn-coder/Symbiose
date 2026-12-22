// SYMBIOSE — PuitsNode.cs (sprint EAU DE L'ARROSOIR ②, D153 §6 E2)
// LE PUITS au jardin : une pièce cuite (tools/splat/recettes/puits.js), margelle de pierre, eau sombre,
// treuil et seau, posée au centre de la margelle (`world.puits` du pont). Il n'a pas d'état : le puits ne
// tarit pas. WorldView.EauArrosoir.cs pose le nœud et le clic (« remplir l'arrosoir »).
//
// 📖 Pédagogie Godot : un Node2D à _Draw, enfant de "Objects" (tri en Y = profondeur iso, le pied au
// centre de la margelle). Il ne se redessine que si la signature de vue (palier, soleil, interrupteur
// Maj+F11) change — jamais par image.
//
// Repli sans splats : un anneau, deux montants et une traverse en aplats. Golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class PuitsNode : Node2D
	{
		// Dimensions (cm) LUES par la recette (`dimCm`) : les changer ici re-dimensionne la cuisson.
		public const float RayonCm = 45f;      // margelle du moteur (sim/puits.py RAYON_CM)
		public const float MargelleCm = 60f;   // placeholders F5 : hauteurs
		public const float HautCm = 160f;
		public const float AttacheCm = 80f;    // milieu de la hauteur : attache de la pièce

		private const string Recette = "puits";
		private static readonly string[] Recettes = { Recette };
		private static readonly Color Pierre = new("8d8578"), Couronne = new("9a9180"), Fond = new("3a3a40"),
			Eau = new("2e5470"), Bois = new("7a5a3c"), Corde = new("b09a68"), Metal = new("6a6e76");

		private int _signature = int.MinValue;
		private readonly Passes _passes = new();

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		public override void _Draw()
		{
			var j = StructuresSplats.Jeu("puits", Recettes);
			if (!StructuresSplats.Complet(j, Recette)) { Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			StructuresSplats.Poser(lot, j, Recette, null, new Vector2(0f, -AttacheCm * WorldView.PxPerCmZ), Teinte);
			_passes.Dessiner(this);
		}

		private static Color Teinte(string couche) => couche switch
		{
			"couronne" => Couronne, "fond" => Fond, "eau" => Eau, "bois" => Bois, "corde" => Corde, "metal" => Metal,
			_ => Pierre,
		};

		private void DessinerRepli()
		{
			float rx = RayonCm * WorldView.PxPerCmX * Mathf.Sqrt2, m = MargelleCm * WorldView.PxPerCmZ, h = HautCm * WorldView.PxPerCmZ;
			DrawRect(new Rect2(-rx, -m, 2f * rx, m), Pierre);
			DrawRect(new Rect2(-rx * 0.6f, -m - 2f, 1.2f * rx, 3f), Eau);
			foreach (float x in new[] { -rx * 0.8f, rx * 0.8f }) DrawLine(new Vector2(x, -m), new Vector2(x, -h), Bois, 2f);
			DrawLine(new Vector2(-rx, -h), new Vector2(rx, -h), Bois, 2f);
		}
	}
}
