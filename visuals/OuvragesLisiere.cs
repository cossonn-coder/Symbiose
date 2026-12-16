// SYMBIOSE — OuvragesLisiere.cs (sprint RIVIÈRE & CHEMIN EN SPLATS ④)
// Les OUVRAGES D'EAU de la lisière, en pièces cuites au ② (tools/splat/recettes/lisiere_
// {seuil,fascine,restes}.js) : seuil de pierres d'un `endiguer`, fascines/pieux des berges et
// d'une rigole de `deriver`, restes d'un ouvrage rompu. Nœud ENFANT de DecorLayer, dessiné
// APRÈS l'eau (RiviereEau) et les rives : une pierre posée dans le lit passe devant l'eau.
//
// Le nœud ne décide RIEN : DecorLayer.Ouvrages.cs calcule les poses (cm MONDE, angle MONDE)
// depuis le bloc `ceinture` du pont ; ici on les projette et on les peint, en palette indexée
// (objets_sol.gdshader, soleil réel), comme la boîte aux lettres (StructuresSplats).
//
// 📖 Pédagogie — pourquoi un nœud à part et pas la maille du décor : la maille du décor est
// figée par palier et coûte des centaines de ms à reconstruire [VM]. Les restes d'un ouvrage
// rompu, eux, s'ESTOMPENT au fil des semaines (on retire des pièces) : avec une petite couche
// à part, ce vieillissement redessine une dizaine de quads, jamais le décor. En embarqué : un
// sprite matériel au-dessus du fond, plutôt que recomposer le fond.
//
// Repli : splats éteints (Maj+F11) ou planche absente → rien (la rivière en aplats d'avant
// ne dessinait pas d'ouvrage). Déterministe (poses au hash), purement visuel : golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class OuvragesLisiere : Node2D
	{
		/// <summary>Une pièce d'ouvrage : recette, variante (= pose a/b/c), angle MONDE (rad) de
		/// son axe long au sol, pied en cm MONDE.</summary>
		/// RIVIÈRE & CHEMIN ⑤ : `HauteurCm` relève la pièce à l'écran (marches posées à mi-face).
		internal readonly record struct PoseOuvrage(string Recette, int Variante, float AngleMonde, Vector2 Monde, float HauteurCm = 0f);

		internal const string RSeuil = "lisiere_seuil", RFascine = "lisiere_fascine", RRestes = "lisiere_restes";
		internal const string RPasserelle = "lisiere_passerelle", RMarches = "lisiere_marches";   // ⑤
		internal const string RLampion = "lisiere_lampion";   // D157 ③ : bouts de passerelle
		private static readonly string[] Recettes = { RSeuil, RFascine, RRestes, RPasserelle, RMarches, RLampion };

		private readonly List<PoseOuvrage> _poses = new();
		private readonly List<(float Y, PoseOuvrage P)> _tri = new();
		private readonly Passes _passes = new();
		private int _signature = int.MinValue;

		/// <summary>Nouvelles poses (à chaque snapshot) : redessin seulement si elles changent.</summary>
		internal void Publier(List<PoseOuvrage> poses)
		{
			bool pareil = poses.Count == _poses.Count;
			for (int i = 0; pareil && i < poses.Count; i++) pareil = poses[i] == _poses[i];
			if (pareil) return;
			_poses.Clear();
			_poses.AddRange(poses);
			QueueRedraw();
		}

		public override void _Process(double delta)
		{
			// Interrupteur, LUT, soleil, palier (StructuresSplats) + rotation de vue D35 : les
			// poses sont en cm MONDE, leur projection change avec la vue.
			int s = StructuresSplats.Signature() * 4 + WorldView.OrientationVue;
			if (s == _signature) return;
			_signature = s;
			QueueRedraw();
		}

		public override void _Draw()
		{
			if (_poses.Count == 0) return;
			var j = PiecesSol.JeuDe("ouvrages_lisiere", Recettes, WorldView.ZoomDensite, true);
			if (j == null) return;
			Material = PiecesSol.Materiau;
			var lot = _passes.Lot(j.Tex);
			// Tri du fond vers l'avant (Y écran du pied) : une pierre plus proche couvre l'autre.
			_tri.Clear();
			// ⑤ : à même pied, la pièce la plus haute (volée de marches suivante) passe devant.
			foreach (var p in _poses) _tri.Add((WorldView.WorldToScreen(p.Monde.X, p.Monde.Y).Y, p));
			_tri.Sort((a, b) => a.Y != b.Y ? a.Y.CompareTo(b.Y) : a.P.HauteurCm.CompareTo(b.P.HauteurCm));
			foreach (var (_, p) in _tri)
			{
				if (!j.A(p.Recette)) continue;
				var m = j.Recettes[p.Recette];
				int lacet = PiecesSol.Lacet(j, p.Recette, p.AngleMonde);
				int v = p.Variante % m.Variantes;
				Vector2 pied = WorldView.WorldToScreen(p.Monde.X, p.Monde.Y) - new Vector2(0f, p.HauteurCm * WorldView.PxPerCmZ);
				for (int c = 0; c < m.Couches.Length; c++)
					PiecesSol.Poser(lot, j, new PiecesSol.Cle(p.Recette, 100, c, lacet, v), pied,
						StructuresSplats.Code(Teinte(m.Couches[c])));
			}
			_passes.Dessiner(this);
		}

		// D157 ③ : papier huilé d'un lampion ÉTEINT (ton chaud, pas de lumière émise : la vue n'a
		// pas de jour/nuit). Même témoin que la planche de contrôle du ② (placeholder F5).
		private static readonly Color PapierLampion = new("d8a058");

		// Palette de chaque couche : la roche de la falaise pour les pierres, le bois de la lisière
		// pour pieux et fagots (placeholders F5).
		private static Color Teinte(string couche) => couche switch
		{
			"pieux" => Palette16.EcorceBrune,
			"fagot" => Palette16.BoisMur,
			"bois"  => Palette16.BoisMort,
			"tablier"   => Palette16.BoisMur,       // ⑤ passerelle : planches
			"charpente" => Palette16.EcorceBrune,   // ⑤ passerelle : longerons, poteaux, main courante (+ lampion D157)
			"papier"    => PapierLampion,           // D157 ③ : globe du lampion, éteint
			_       => Palette16.RocheMedian,   // « pierre »
		};
	}
}
