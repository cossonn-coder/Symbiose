// SYMBIOSE — WorldView.BancInventaire.cs (partial de WorldView, sprint INVENTAIRE DES OUTILS ②)
// BANC VM de l'INVENTAIRE VISIBLE, joué en tête du banc des outils (`-X`, vue 0) — les
// « yeux » de l'agent avant le F5, pas un livrable joueur. Il passe par le VRAI chemin
// (commandes d'outil sur le créneau des actions, réponse consommée par _Process) :
//  • `inventaire_0.png` : palette + 2 cases vides ;
//  • ramasse les outils de départ un à un → `inventaire_1.png`, `inventaire_2.png`, puis
//    le 3ᵉ est REFUSÉ « les mains pleines » → `inventaire_refus.png` (message au journal) ;
//  • capacité forcée à 3 CÔTÉ VUE (le panier vient au sprint ⑧) → `inventaire_cap3.png` ;
//  • pose le 1ᵉʳ outil porté devant la maison → `inventaire_pose.png` (écran entier) et
//    `pose_sol_x4.png` (le monde, l'outil à terre) ;
//  • puis le banc des FINITIONS (①, WorldView.BancFinitions.cs).

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly Vector2 BancPoseCm = new(710f, 1560f);   // tuile S, sol nu où la grille sera posée ensuite

		private async Task BancInventaire()
		{
			if (_capaciteOutils == 0) { GD.Print("[BancInventaire] pas d'inventaire (clé absente)"); return; }
			await ClicheEcran("inventaire_0.png");
			string[] depart = { "arrosoir", "secateur", "beche" };
			for (int i = 0; i < depart.Length; i++)
			{
				string id = depart[i];
				await CommandeOutilBanc(() => _bridge.SaisirOutil(id), $"saisir {id}");
				GD.Print($"[BancInventaire] saisir {id} → « {_lastActionMsg} », portés {OutilsPortes().Count}/{_capaciteOutils}");
				await ClicheEcran(i < 2 ? $"inventaire_{i + 1}.png" : "inventaire_refus.png");
			}
			_capaciteOutils = 3;
			RafraichirInventaire();
			await ClicheEcran("inventaire_cap3.png");
			var portes = OutilsPortes();
			if (portes.Count == 0) return;
			string pose = portes[0].Id;
			await CommandeOutilBanc(() => _bridge.PoserOutil(pose, BancPoseCm.X, BancPoseCm.Y), $"poser {pose}");
			GD.Print($"[BancInventaire] poser {pose} → « {_lastActionMsg} », lieu {_outils[pose].Lieu} "
				+ $"({_outils[pose].MondeCm.X:F0}, {_outils[pose].MondeCm.Y:F0})");
			bool noeud = _outilNodes.TryGetValue(pose, out var n) && IsInstanceValid(n);
			GD.Print($"[BancInventaire] nœud au sol : {(noeud ? "oui" : "NON")}");
			await ClicheEcran("inventaire_pose.png");
			await Cliche(System.Array.IndexOf(ZoomSteps, 4f), WorldToScreen(BancPoseCm.X, BancPoseCm.Y), "pose_sol_x4.png");
			await BancFinitions();   // curseur-outil, désarmement, ramassage (WorldView.BancFinitions.cs, finitions ①)
		}

		// Une commande d'outil par le créneau des actions, puis attente de sa consommation.
		private async Task CommandeOutilBanc(System.Func<Godot.Collections.Dictionary> appel, string quoi)
		{
			while (!PipeFree) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
			CommandeOutil(appel, quoi);
			while (_pendingAction != null) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
		}

		// L'écran ENTIER (palette, cases, HUD), pas seulement le monde.
		private async Task ClicheEcran(string nom)
		{
			await ToSignal(GetTree().CreateTimer(0.8), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = GetViewport().GetTexture().GetImage();
			GD.Print($"[BancInventaire] {nom} ({img.SavePng(CaptureOutils.PathJoin(nom))})");
		}
	}
}
