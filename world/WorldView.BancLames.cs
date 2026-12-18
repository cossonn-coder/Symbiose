// SYMBIOSE — WorldView.BancLames.cs (partial de WorldView, sprint LAMES BORNÉES ③, D165)
// BANC VM des LAMES BORNÉES, joué à la fin du banc des reliquats (`tools/capture_vm.sh -b full -X
// DIR`) — les « yeux » de l'agent avant le F5. Le coupe-branches et la scie sont COMMANDÉS au
// catalogue, une semaine passe, le colis est pris ; puis, devant un pommier mûr, chaque plan arme
// UNE lame, survole une branche d'un diamètre choisi et la clique (vrais événements souris) :
//  • `lames_secateur_refus.png`       : sécateur sur une grosse branche (> 4,5 cm) → refus de BORNE :
//    curseur, case du geste et branche en ROUGE (pris au ralenti ×10, le clignotement dure 0,35 s) ;
//  • `lames_coupe_branches_refus.png` : coupe-branches sur la même grosse branche → refus aussi ;
//  • `lames_secateur_fin.png`         : sécateur sur un rameau (≤ 2 cm) → « taillé au sécateur » ;
//  • `lames_coupe_branches_moyen.png` : coupe-branches sur une branche de 2 à 4,5 cm → « coupé » ;
//  • `lames_scie_gros.png`            : scie sur la grosse branche → « coupé à la scie ».
// Journal `[BancLames]` : message du moteur, Vigueur avant → après (le coût ressenti), refus vu.

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly (string Outil, float Min, float Max, string Image)[] PlansLames =
		{
			("secateur", 4.5f, 1000f, "lames_secateur_refus.png"),
			("coupe_branches", 4.5f, 1000f, "lames_coupe_branches_refus.png"),
			("secateur", 0.5f, 2f, "lames_secateur_fin.png"),
			("coupe_branches", 2f, 4.5f, "lames_coupe_branches_moyen.png"),
			("scie", 4.5f, 1000f, "lames_scie_gros.png"),
		};

		private async Task BancLames()
		{
			foreach (string o in new[] { "coupe_branches", "scie" })
				if (!_outils.ContainsKey(o)) await CommandeOutilBanc(() => _bridge.CommanderObjet(o), $"commander {o}");
			while (!PipeFree) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
			SkipWeeks(1);   // le colis arrive la semaine suivante
			await CommandeOutilBanc(() => _bridge.PrendreColis(), "prendre colis");
			GD.Print($"[BancLames] lames : sécateur {LieuDe("secateur")}, coupe-branches {LieuDe("coupe_branches")}, "
				+ $"scie {LieuDe("scie")}");

			PlantRenderer arbre = null;
			foreach (var n in _plantNodes.Values)
				if (IsInstanceValid(n) && n.Visible && n.SegmentDeDiametre(4.5f, 1000f) >= 0
					&& (arbre == null || (n.Espece ?? "").Contains("Apple")))
					arbre = n;
			if (arbre == null) { GD.Print("[BancLames] aucune plante à grosse branche : banc sauté"); return; }
			GD.Print($"[BancLames] arbre : {arbre.Espece} ({arbre.Name})");

			int couper = IndexDuVerbe("couper"), zoom = System.Array.IndexOf(ZoomSteps, 8f);
			foreach (var (outil, min, max, image) in PlansLames)
			{
				if (!_outils.ContainsKey(outil)) { GD.Print($"[BancLames] {outil} absent : plan sauté"); continue; }
				foreach (var p in OutilsPortes())
					await CommandeOutilBanc(() => _bridge.PoserOutil(p.Id, BancPoseCm.X - 60f, BancPoseCm.Y), $"poser {p.Id}");
				await CommandeOutilBanc(() => _bridge.SaisirOutil(outil), $"saisir {outil}");
				SelectGeste(couper);
				int seg = IsInstanceValid(arbre) ? arbre.SegmentDeDiametre(min, max) : -1;
				if (seg < 0) { GD.Print($"[BancLames] {outil} : aucun segment de ]{min}, {max}] cm : plan sauté"); continue; }
				float diam = arbre.DiametreSegment(seg);
				Vector2 cible = arbre.MilieuSegmentCanvas(seg);
				PoserCamera(zoom, cible);
				await ToSignal(GetTree().CreateTimer(0.6), SceneTreeTimer.SignalName.Timeout);
				Vector2 ecran = CanvasVersSouris(arbre.MilieuSegmentCanvas(seg));
				Input.WarpMouse(ecran);
				Input.ParseInputEvent(new InputEventMouseMotion { Position = ecran, GlobalPosition = ecran });
				await ToSignal(GetTree().CreateTimer(0.4), SceneTreeTimer.SignalName.Timeout);
				double v0 = VigueurAffichee();
				Engine.TimeScale = 0.1;   // le rouge dure 0,35 s : ralenti pour le rendu logiciel de la VM
				await ClicGaucheBanc(ecran);
				await ImageBrute(image);
				await ToSignal(GetTree().CreateTimer(0.5), SceneTreeTimer.SignalName.Timeout);
				Engine.TimeScale = 1.0;
				GD.Print($"[BancLames] {outil} en main ({LieuDe(outil)}), segment {seg} ({diam:F1} cm) "
					+ $"→ « {_lastActionMsg} », Vigueur {v0:F1} → {VigueurAffichee():F1}, curseur « {_curseurOutilCle} »");
			}
		}

		private string LieuDe(string outil) => _outils.TryGetValue(outil, out var o) ? o.Lieu : "(absent)";

		private double VigueurAffichee()
		{
			var pl = JoueurAffiche();
			return pl != null && pl.ContainsKey("vigueur") ? pl["vigueur"].AsDouble() : double.NaN;
		}
	}
}
