// SYMBIOSE — AnemometreNode.cs (sprint FENÊTRE MÉTÉO & GIROUETTE ⑥, conception §3.3, D9/D13)
// L'ANÉMOMÈTRE à coupelles dressé sur le faîtage (D150 c) : mât fixe + tête à 4 poses (pièces cuites au ④,
// `anemometre_mat` et `anemometre_tete` r0/r30/r60/r90 — la pose 4 = la pose 0, symétrie d'ordre 3).
// Visible ssi `player.anemometre` (2ᵉ lettre du vieux Gaston, pont 0.6.28). Il est SUR LE TOIT :
// WorldView.Instruments.cs le pose enfant de la maison, après elle (comme le coq), pied sur le faîte.
//
//  • VITESSE : les coupelles défilent leurs poses à une cadence ∝ force EFFECTIVE = WindWave.Force
//    (déjà lissée, ② a) × risée locale — la même valeur qui couche les plantes à cet endroit. Au
//    calme : arrêt sur la pose courante. Aucun chiffre (philo #5) : on LIT la vitesse en regardant.
//  • COÛT : redessin seulement quand la pose ou la signature de vue change.
//
// 📖 Pédagogie : un anémomètre de Robinson tourne d'autant plus vite que le vent souffle — la
// coupelle concave offre plus de prise que la convexe. Ici un accumulateur de phase (comme un
// compteur d'impulsions) avance de vitesse × dt ; la pose affichée = partie entière modulo 4.
//
// Purement visuel, aucun hasard : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class AnemometreNode : Node2D
	{
		private const string RMat = "anemometre_mat", RTete = "anemometre_tete";
		// Calibrage F5 : poses par seconde à force × risée = 1 (10 poses/s ≈ 2,5 tours de 120° par s).
		private const float PosesParSecMax = 10f;
		// Teintes de la planche de contrôle du ④ (tools/splat/controle_fenetre_meteo.js).
		private static readonly Color Mat = new("9a9ea4"), Coupelles = new("d6d8dc");

		/// <summary>Position MONDE (cm) du pied : risée locale.</summary>
		public Vector2 MondeCm;
		/// <summary>Pose affichée (0..3), lue par le banc.</summary>
		public int Pose { get; private set; }

		private double _phase;
		private int _signature = int.MinValue, _poseDessinee = -1;
		private readonly LotTriangles _lot = new() { Encodeur = PiecesSol.EncoderAplat };

		public override void _Process(double delta)
		{
			if (!Visible) return;
			if (WindWave.Active)
				_phase += delta * PosesParSecMax * Mathf.Min(1.5f, WindWave.Force * WindWave.RiseeEn(MondeCm.X, MondeCm.Y));
			Pose = (int)(_phase % 4.0);
			int s = StructuresSplats.Signature();
			if (Pose == _poseDessinee && s == _signature) return;
			_poseDessinee = Pose;
			_signature = s;
			QueueRedraw();
		}

		public override void _Draw()
		{
			var j = PiecesSol.JeuDe("anemometre", new[] { RMat, RTete }, WorldView.ZoomDensite, true);
			if (j == null || !j.A(RMat) || !j.A(RTete)) return;   // pièce absente : rien
			Material = PiecesSol.Materiau;
			_lot.Vider();
			// Le nœud est au PIED ; attaches cuites : milieu du mât, haut du mât (tête).
			float h = StructuresSplats.Dim(RMat, "mat");
			Teinter(j, RMat, 0, new Vector2(0f, -h / 2f * WorldView.PxPerCmZ));
			Teinter(j, RTete, Pose, new Vector2(0f, -h * WorldView.PxPerCmZ));
			_lot.Dessiner(this, j.Tex);
		}

		// Toutes les couches d'une pièce, chacune dans sa teinte.
		private void Teinter(PiecesSol.Jeu j, string r, int variante, Vector2 centre)
		{
			var couches = j.Recettes[r].Couches;
			for (int c = 0; c < couches.Length; c++)
				PiecesSol.Poser(_lot, j, new PiecesSol.Cle(r, 100, c, 0, variante), centre,
					StructuresSplats.Code(couches[c] == "coupelles" ? Coupelles : Mat));
		}
	}
}
