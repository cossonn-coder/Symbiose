// SYMBIOSE — WorldView.BancFiche.cs (partial de WorldView, OUTILS LES PREUVES ⑥, D199 h)
// BANC VM : ouvre la FICHE d'une plante (touche F2) pour la voir avant l'essai de Nico, en
// particulier sa ligne « racines ». « Yeux » de l'agent sur la VM, pas un livrable joueur.
//
//   tools/capture_vm.sh -b full -w 12 -z 4 -c 315,815 --fiche -n 20   → `--capture-fiche=1`
//
// 📖 Pédagogie : F2 n'ouvre rien, elle arme le mode inspection ; c'est le clic qui ouvre. Le banc
// appelle les deux fonctions du jeu dans cet ordre, sur le pied de la plante la plus proche de -c.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly bool CaptureFiche = ArgCapture("fiche") == "1";

		// Appelé en fin d'AppliquerCapture (caméra posée sur le point visé).
		private void LancerBancFiche()
		{
			if (!CaptureFiche) return;
			GetTree().CreateTimer(1.0).Timeout += () =>
			{
				PlantRenderer plante = FindPlant(_camera.Position, 1e4f);
				if (plante == null) { GD.Print("[Fiche] aucune plante."); return; }
				ToggleInspectMode();
				InspecterAuClic(plante.Position);
				Vector2 cm = ScreenToWorld(plante.Position);
				GD.Print($"[Fiche] {(_dossier != null ? "ouverte" : "ÉCHEC, rien ne s'ouvre")} : {plante.Espece} en {cm.X:F0},{cm.Y:F0}, "
					+ $"pied à {Mathf.Sqrt(CarreAuPiedCm(plante, _camera.Position)):F0} cm du point visé.");
			};
		}
	}
}
