// SYMBIOSE — TonneNode.cs (sprint TONNE À EAU ②, D153 §7)
// UNE TONNE À EAU posée au pied d'un mur, lue au pont (`player.tonnes.posees[i]`) : deux pièces cuites,
//   • la tonne (tools/splat/recettes/tonne.js), une pose par état : niveau, couvercle, cerclage sauté ;
//   • la descente de gouttière (recettes/tonne_descente.js) : coude, segments, cuvette, empilés jusqu'à l'égout du bâtiment.
// Le robinet regarde `Sortant` (à l'opposé du mur) : la pièce tourne avec la vue D35. Les semaines de gel, l'eau prend la
// teinte de la GLACE : la même forme, une autre palette, rien de plus à cuire.
// La vue montre, elle ne décide rien : niveau, cerclage et place viennent du moteur (WorldView.Tonne.cs).
//
// 📖 Pédagogie Godot — trier en Y : "Objects" dessine ses enfants dans l'ordre de leur Y (le pied = la profondeur). La
// tonne est collée au bâtiment, dont le pied est au CENTRE de son emprise : à l'angle, elle peut avoir un Y plus petit
// que lui tout en étant devant. WorldView décale donc le nœud, et `Decalage` ramène le DESSIN à sa vraie place.
//
// Repli sans splats : un fût, deux cercles et l'eau en aplats. Golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class TonneNode : Node2D
	{
		// Dimensions (cm) LUES par les recettes (`dimCm`) : les changer ici re-dimensionne la cuisson.
		public const float RayonCm = 25f;      // moteur (sim/tonne_murs.py RAYON_CM)
		public const float HautCm = 100f;      // placeholder F5
		public const float AttacheCm = 50f;
		public const float SegmentCm = 40f;    // un tube de la descente
		public const float CoudeCm = 11f;      // du mur vers l'ouverture
		// Hauteurs de l'égout, propres à la vue (la descente s'y empile, rien à recuire).
		public const float EgoutMaisonCm = 372f;     // haut des murs de la maison (WorldView.Maison.cs)
		public const float EgoutAppentisCm = 150f;   // bas du pan de l'appentis
		public const float EgoutAtelierCm = 171f;    // bout de l'avant-toit de l'Atelier

		private const string RTonne = "tonne", RDescente = "tonne_descente";
		private static readonly string[] Recettes = { RTonne, RDescente };
		private static readonly Color Bois = new("80603e"), Fer = new("4a4e54"), Fond = new("2c2622"), Eau = new("3a6a8a"),
			Glace = new("c4dae4"), Couvercle = new("a8865c"), Laiton = new("b8923e"), Mouille = new("48362a"),
			Flaque = new("2a2c30"), Zinc = new("8c949a"), Collier = new("5e666c");
		private const float AlphaFlaque = 0.5f;

		public int Id;
		/// <summary>Bâtiment du mur : `maison`, `appentis` ou `atelier` (hauteur de l'égout).</summary>
		public string Batiment = "maison";
		/// <summary>Direction MONDE unitaire du mur vers le jardin.</summary>
		public Vector2 Sortant = Vector2.Down;
		/// <summary>Du nœud (clé de tri) au pied dessiné, en px canvas.</summary>
		public Vector2 Decalage;
		private string _pose = "vide";
		private bool _gel;
		private int _signature = int.MinValue;
		private readonly Passes _passes = new();

		/// <summary>Pied dessiné de la tonne (px canvas du monde) : sert au clic.</summary>
		public Vector2 Pied => Position + Decalage;
		public string Pose => _pose;
		public bool Gelee => _gel;

		/// <summary>État lu au pont → pose cuite (en-tête de tonne.js).</summary>
		public static string PoseDe(string niveau, bool couvercle, bool saute)
		{
			string p = couvercle ? "couvercle" : niveau switch { "pleine" => "pleine", "à moitié" => "moitie", "basse" => "basse", _ => "vide" };
			return !saute ? p : p == "pleine" ? "moitie_saute" : p + "_saute";
		}

		public void PoserEtat(string pose, bool gel)
		{
			if (pose == _pose && gel == _gel) return;
			(_pose, _gel) = (pose, gel);
			QueueRedraw();
		}

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		public override void _Draw()
		{
			var j = StructuresSplats.Jeu("tonne", Recettes);
			if (!StructuresSplats.Complet(j, RTonne)) { Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			Poser(lot, j, RTonne, _pose, 0f, AttacheCm);
			PoserDescente(lot, j);       // par-dessus : elle entre dans l'ouverture
			_passes.Dessiner(this);
		}

		// L'égout de l'Atelier avance au-dessus de la tonne : le tuyau tombe droit. Ailleurs il longe le mur, puis coude.
		private void PoserDescente(LotTriangles lot, PiecesSol.Jeu j)
		{
			bool droit = Batiment == "atelier";
			float egout = droit ? EgoutAtelierCm : Batiment == "appentis" ? EgoutAppentisCm : EgoutMaisonCm;
			float x = droit ? 12f : -20f, bas = HautCm + (droit ? -2f : 18f);
			// Égout trop bas pour un segment (l'appentis) : le coude s'emboîte droit sous la cuvette.
			bool court = !droit && egout - bas < SegmentCm;
			for (float y = bas + SegmentCm / 2f; !court; y += SegmentCm)
			{
				float dernier = egout - 10f - SegmentCm / 2f;   // le dernier segment recouvre un peu le précédent
				Poser(lot, j, RDescente, "tube", x, Mathf.Min(y, dernier));
				if (y >= dernier) break;
			}
			if (!droit) Poser(lot, j, RDescente, "coude", x, court ? egout - 29f : HautCm + 8f);
			Poser(lot, j, RDescente, "cuvette", x, egout - 4f);
		}

		// `versJardinCm`, `hautCm` : l'attache de la pièce dans le repère de la tonne.
		private void Poser(LotTriangles lot, PiecesSol.Jeu j, string r, string pose, float versJardinCm, float hautCm)
		{
			if (!j.A(r)) return;
			int lacet = PiecesSol.Lacet(j, r, Mathf.Atan2(Sortant.Y, Sortant.X)), v = PiecesSol.Pose(j, r, pose);
			Vector2 centre = Decalage + WorldView.WorldToScreenOffset(Sortant.X * versJardinCm, Sortant.Y * versJardinCm)
				- new Vector2(0f, hautCm * WorldView.PxPerCmZ);
			var couches = j.Recettes[r].Couches;
			// La flaque d'abord : elle est au sol, sous tout le reste.
			for (int passe = 0; passe < 2; passe++)
				for (int c = 0; c < couches.Length; c++)
					if (couches[c] == "flaque" == (passe == 0) && !(couches[c] == "flaque" && _pose == "vide_saute"))
						PiecesSol.Poser(lot, j, new PiecesSol.Cle(r, 100, c, lacet, v), centre,
							StructuresSplats.Code(Teinte(couches[c]), couches[c] == "flaque" ? AlphaFlaque : 1f));
		}

		private Color Teinte(string couche) => couche switch
		{
			"fer" => Fer, "fond" => Fond, "eau" => _gel ? Glace : Eau, "couvercle" => Couvercle, "laiton" => Laiton,
			"mouille" => Mouille, "flaque" => _gel ? Glace : Flaque, "zinc" => Zinc, "collier" => Collier, _ => Bois,
		};

		private void DessinerRepli()
		{
			float rx = RayonCm * WorldView.PxPerCmX * Mathf.Sqrt2 * 0.8f, h = HautCm * WorldView.PxPerCmZ;
			DrawRect(new Rect2(Decalage + new Vector2(-rx, -h), new Vector2(2f * rx, h)), Bois);
			foreach (float y in new[] { 0.2f, 0.8f }) DrawRect(new Rect2(Decalage + new Vector2(-rx, -h * y), new Vector2(2f * rx, 1f)), Fer);
			Color dessus = _pose.StartsWith("couvercle") ? Couvercle : _pose.StartsWith("vide") ? Fond : _gel ? Glace : Eau;
			DrawRect(new Rect2(Decalage + new Vector2(-rx * 0.8f, -h - 2f), new Vector2(1.6f * rx, 3f)), dessus);
		}
	}
}
