// SYMBIOSE — BoiteAuxLettresNode.cs (sprint OUTILS INCARNÉS ⑦, conception §5, D13/D17)
// LA BOÎTE AUX LETTRES en lisière, au bout du chemin de terre : un poteau de bois
// (`boite_lettres_poteau`, attache au milieu, 50 cm), la boîte tunnel et son drapeau
// (`boite_lettres`, attache au haut du poteau, 100 cm ; pose `bas` ou `leve`) et, au
// pied, un COLIS par objet livré (`colis`, attache au sol). Pièces cuites au ⑥.
//
// Le drapeau se lève quand une lettre n'est pas lue OU qu'un colis attend
// (`player.boite.drapeau`, règle du moteur `sim/boite_aux_lettres.drapeau`) : la vue
// montre, elle ne décide rien. WorldView.Boite.cs pose le nœud et le clic.
//
// 📖 Pédagogie : trois pièces à trois hauteurs, posées dans UN lot (un seul envoi GPU).
// Les colis s'alignent le long du bord (`AxeColis`) (décalage MONDE projeté : la file
// tourne avec la vue D35).
//
// Repli sans splats : un poteau, une boîte, un drapeau en aplats. Golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class BoiteAuxLettresNode : Node2D
	{
		private const string RBoite = "boite_lettres", RPoteau = "boite_lettres_poteau", RColis = "colis";
		private static readonly string[] Recettes = { RBoite, RPoteau, RColis };
		private const float HautPoteauCm = 100f, MilieuPoteauCm = 50f;
		private const float ColisPasCm = 45f, ColisRecul = 40f;   // file des colis au pied (placeholders F5)
		private static readonly Color BoisPoteau = new("7a5a3c"), Tole = new("4a6a58"), Drapeau = new("c03828"),
			Carton = new("b08a5a"), Ficelle = new("e0d4b0");

		/// <summary>Point MONDE (cm) du poteau : sert au clic.</summary>
		public Vector2 MondeCm;
		/// <summary>Direction MONDE de la file des colis : le long du bord, à l'opposé du chemin.</summary>
		public Vector2 AxeColis = Vector2.Right;
		private bool _drapeau;
		private int _colis;
		private int _signature = int.MinValue;
		private readonly Passes _passes = new();

		/// <summary>État lu au pont (drapeau, nombre de colis). Redessine s'il change.</summary>
		public void PoserEtat(bool drapeau, int colis)
		{
			if (drapeau == _drapeau && colis == _colis) return;
			_drapeau = drapeau;
			_colis = colis;
			QueueRedraw();
		}

		/// <summary>OMBRES MURS ③ (D156) : la boîte reçoit les ombres comme une boîte
		/// perchée — corps de 45 × 22 cm, de 100 à 124 cm (manifeste boite_lettres ; le
		/// poteau, fin, est exclu comme les tuteurs). Hypothèse : le tunnel court le long
		/// du chemin, perpendiculaire au bord (donc à AxeColis). Demi-côtés est-ouest ×
		/// nord-sud, bas, haut (cm).</summary>
		internal (float Hx, float Hy, float Bas, float Haut) BoiteOmbre() =>
			AxeColis.X != 0f ? (11f, 22.5f, HautPoteauCm, HautPoteauCm + 24f)
							 : (22.5f, 11f, HautPoteauCm, HautPoteauCm + 24f);

		/// <summary>Lu par le banc.</summary>
		public bool DrapeauLeve => _drapeau;

		public override void _Process(double delta)
		{
			int s = StructuresSplats.Signature();
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		public override void _Draw()
		{
			var j = StructuresSplats.Jeu("boite_aux_lettres", Recettes);
			if (!StructuresSplats.Complet(j, Recettes)) { Material = null; DessinerRepli(); return; }
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			float z = WorldView.PxPerCmZ;
			// Les colis d'abord : posés au pied, côté caméra ou non, ils restent sous la boîte.
			for (int i = 0; i < _colis; i++)
				StructuresSplats.Poser(lot, j, RColis, null, Colis(i),
					c => c == "ficelle" ? Ficelle : Carton);
			StructuresSplats.Poser(lot, j, RPoteau, null, new Vector2(0f, -MilieuPoteauCm * z), _ => BoisPoteau);
			StructuresSplats.Poser(lot, j, RBoite, _drapeau ? "leve" : "bas", new Vector2(0f, -HautPoteauCm * z),
				c => c == "drapeau" ? Drapeau : Tole);
			_passes.Dessiner(this);
		}

		// Point écran (relatif au poteau) du i-ème colis.
		private Vector2 Colis(int i)
		{
			Vector2 d = AxeColis * (ColisRecul + i * ColisPasCm);
			return WorldView.WorldToScreenOffset(d.X, d.Y);
		}

		private void DessinerRepli()
		{
			float z = WorldView.PxPerCmZ;
			DrawLine(Vector2.Zero, new Vector2(0f, -HautPoteauCm * z), BoisPoteau, 2f);
			DrawRect(new Rect2(-6f, -HautPoteauCm * z - 6f, 12f, 6f), Tole);
			Vector2 pied = new(6f, -HautPoteauCm * z - 3f);
			DrawLine(pied, pied + new Vector2(0f, _drapeau ? -8f : 0f) + new Vector2(_drapeau ? 0f : -8f, 0f), Drapeau, 2f);
			for (int i = 0; i < _colis; i++)
				DrawRect(new Rect2(Colis(i) - new Vector2(5f, 4f), new Vector2(10f, 6f)), Carton);
		}
	}
}
