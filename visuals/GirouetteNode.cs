// SYMBIOSE — GirouetteNode.cs (sprint FENÊTRE MÉTÉO & GIROUETTE ⑥, conception §3.3, D8/D14)
// Le COQ sur la souche de cheminée : croix cardinale fixe + coq qui tourne (pièces cuites au ④,
// `girouette_croix` 1 lacet, `girouette_coq` 16 lacets × 4 vues), lues en palette indexée par
// objets_sol.gdshader comme les pièces de la maison. Visible ssi `player.girouette` (pont 0.6.28,
// achat à l'Atelier) — WorldView.Instruments.cs pose et montre le nœud.
//
//  • SENS : une girouette pointe D'OÙ VIENT le vent (le nez au vent, la queue sous le vent).
//    `WindWave.Downwind` est la direction AVAL : le coq vise donc −Downwind, projeté à l'écran
//    (rotation D35 comprise), puis ramené au repère des lacets cuits — même calcul que
//    `PlantRenderer.LacetEcran`, mais CONTINU (l'inertie a besoin d'un angle, pas d'un cran).
//  • INERTIE : l'angle affiché rejoint la cible par approche exponentielle (τ = InertieTauSec), par
//    le plus court chemin angulaire → jamais de saut, même au changement de semaine.
//  • FRÉMISSEMENT : petite oscillation (≤ 1 pose) ∝ force × risée locale, horloge `WindWave.Temps`
//    (déterministe). Au calme : immobile, et la cible ne bouge plus (le coq reste où le vent l'a laissé).
//  • COÛT : un nœud, deux pièces ; redessin seulement quand le lacet affiché ou la signature de vue
//    (palier, soleil, interrupteur) change.
//
// 📖 Pédagogie (embarqué) : c'est un filtre passe-bas du 1er ordre sur un angle — y += (x − y)·(1 − e^(−dt/τ)) —
// avec l'erreur ramenée dans ]−π, π] (le « wrap » d'un codeur absolu) pour tourner du côté court.
//
// Purement visuel, aucun hasard : golden non concerné.

using Godot;

namespace Symbiose
{
	public partial class GirouetteNode : Node2D
	{
		private const string RCroix = "girouette_croix", RCoq = "girouette_coq";
		// Calibrage F5 : τ de l'inertie (95 % du chemin en ~3τ = 1,5 s) et amplitude du frémissement
		// en fraction d'un pas de lacet (22,5°) à force × risée = 1.
		private const float InertieTauSec = 0.5f;
		private const float FremissementPas = 0.6f;
		private const float FremissementOmega = 7f;   // rad/s : quelques battements par seconde
		// Teinte du métal (celle de la planche de contrôle du ④, tools/splat/controle_fenetre_meteo.js).
		private static readonly Color Metal = new("3c3f46");

		/// <summary>Point MONDE (cm) où lire la risée locale (la maison).</summary>
		public Vector2 MondeCm;
		/// <summary>Lacet affiché (degrés entiers du manifeste), lu par le banc.</summary>
		public int LacetAffiche { get; private set; } = -1;

		private float _angle = float.NaN;   // rad, repère des lacets cuits (0 = est cuit, sens trigo)
		private int _signature = int.MinValue;
		private readonly LotTriangles _lot = new() { Encodeur = PiecesSol.EncoderAplat };

		public override void _Process(double delta)
		{
			if (!Visible) return;
			if (WindWave.Active || float.IsNaN(_angle))
			{
				float cible = AngleCuit(-WindWave.Downwind);
				_angle = float.IsNaN(_angle) ? cible
					: _angle + Mathf.Wrap(cible - _angle, -Mathf.Pi, Mathf.Pi) * (1f - Mathf.Exp(-(float)delta / InertieTauSec));
			}
			float pas = Mathf.Tau / 16f, a = _angle;
			if (WindWave.Active)
			{
				float e = Mathf.Min(1f, WindWave.Force * WindWave.RiseeEn(MondeCm.X, MondeCm.Y));
				a += FremissementPas * pas * e * Mathf.Sin(FremissementOmega * (float)WindWave.Temps);
			}
			int lacet = Mathf.PosMod(Mathf.RoundToInt(a / pas), 16) * 360 / 16;
			int s = StructuresSplats.Signature();
			if (lacet == LacetAffiche && s == _signature) return;
			LacetAffiche = lacet;
			_signature = s;
			QueueRedraw();
		}

		/// <summary>Angle (rad) d'une direction MONDE dans le repère des lacets cuits : projection écran
		/// (orientation D35) puis même retour au repère que PlantRenderer.LacetEcran.</summary>
		private static float AngleCuit(Vector2 dirMonde)
		{
			Vector2 s = WorldView.WorldToScreenOffset(dirMonde.X, dirMonde.Y);
			float x = s.X / (2f * WorldView.PxPerCmX) + s.Y / (2f * WorldView.PxPerCmY);
			float y = -s.X / (2f * WorldView.PxPerCmX) + s.Y / (2f * WorldView.PxPerCmY);
			return Mathf.Atan2(-y, x);
		}

		public override void _Draw()
		{
			var j = PiecesSol.JeuDe("girouette", new[] { RCroix, RCoq }, WorldView.ZoomDensite);
			if (j == null || !j.A(RCoq) || LacetAffiche < 0) return;   // pièce absente : rien (pas d'ancien dessin)
			Material = PiecesSol.Materiau;
			_lot.Vider();
			Color code = StructuresSplats.Code(Metal);
			// Le nœud est au PIED de l'axe (dessus du chapeau) ; attaches cuites : centre de la croix, pivot.
			float croix = StructuresSplats.Dim(RCroix, "croix"), pivot = StructuresSplats.Dim(RCoq, "pivot");
			if (j.A(RCroix))
				PiecesSol.Poser(_lot, j, new PiecesSol.Cle(RCroix, 100, 0, 0, 0), new Vector2(0f, -croix * WorldView.PxPerCmZ), code);
			PiecesSol.Poser(_lot, j, new PiecesSol.Cle(RCoq, 100, 0, LacetAffiche, 0), new Vector2(0f, -pivot * WorldView.PxPerCmZ), code);
			_lot.Dessiner(this, j.Tex);
		}
	}
}
