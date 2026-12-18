// SYMBIOSE — WorldView.BancReliquats.cs (partial de WorldView, sprint RELIQUATS INVENTAIRE ②, D172)
// BANC VM des règles R1-R4 (WorldView.Outils.cs / .ObjetsCliquables.cs), joué à la fin du banc
// des finitions (`tools/capture_vm.sh -b full -X DIR`) — les « yeux » de l'agent avant le F5.
// Tout passe par de VRAIS événements souris (Input.ParseInputEvent → _UnhandledInput), le
// témoin de curseur (posé par le banc des finitions) peint le curseur dans la capture :
//  • `reliquats_survol.png` : mains libres, souris sur un outil posé → lui seul s'allume (R3) ;
//  • `reliquats_ramasse.png` : clic gauche dessus → en main, son geste armé, curseur = l'outil (R1) ;
//  • `reliquats_geste_arme.png` : sécateur en main, clic sur l'arrosoir posé contre une plante →
//    le geste part, l'arrosoir RESTE au sol (R2) ;
//  • `reliquats_droit_gauche.png` : clic droit puis clic gauche sur l'arrosoir → ramassé (Q5) ;
//  • `reliquats_retombe_0..3.png` : mains pleines, clic sur un outil posé → refusé, il se
//    soulève et retombe à sa place (R4 ; hauteur au journal à chaque image).

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task BancReliquats()
		{
			if (!_outils.TryGetValue("secateur", out var sec) || sec.Lieu != "jardin"
				|| !_outils.ContainsKey("arrosoir"))
			{ GD.Print("[BancReliquats] sécateur pas au sol ou arrosoir absent : banc sauté"); return; }
			int zoom = System.Array.IndexOf(ZoomSteps, 4f);
			Vector2 pied = sec.MondeCm;   // posé à 20 cm d'une plante par le banc des finitions
			// Mains vides et libres : on range ce qui est porté au pied de la grille.
			foreach (var p in OutilsPortes())
				await CommandeOutilBanc(() => _bridge.PoserOutil(p.Id, BancPoseCm.X - 60f, BancPoseCm.Y), $"poser {p.Id}");
			DesarmerGeste();

			// R3 + R1 : survol puis clic sur le sécateur posé.
			Vector2 ecran = await ViserOutilBanc("secateur", zoom);
			await ClicheEcran("reliquats_survol.png");
			GD.Print($"[BancReliquats] survol mains libres : surligné « {_surligneCle} » "
				+ $"({(_surligneCle == "outil:secateur" && _objetSurligne.Visible ? "OK" : "ÉCHEC")})");
			await ClicGaucheBanc(ecran);
			await ClicheEcran("reliquats_ramasse.png");
			string verbe = _gesteIndex >= 0 ? Gestes[_gesteIndex].Verb : "(aucun)";
			GD.Print($"[BancReliquats] clic → sécateur {_outils["secateur"].Lieu}, geste {verbe}, curseur outil "
				+ $"« {_curseurOutilCle} », surligné « {_surligneCle} » "
				+ $"({(_gestesOutil.TryGetValue(verbe, out var o) && o == "secateur" ? "OK" : "ÉCHEC")})");

			// R2 : l'arrosoir (pris par le pont, sans armer) reposé contre la plante du banc des finitions.
			if (_outils["arrosoir"].Lieu == "jardin")
				await CommandeOutilBanc(() => _bridge.SaisirOutil("arrosoir"), "saisir arrosoir");
			await CommandeOutilBanc(() => _bridge.PoserOutil("arrosoir", pied.X - 20f, pied.Y), "poser arrosoir");
			GD.Print($"[BancReliquats] arrosoir posé contre la plante : {_outils["arrosoir"].Lieu}, geste armé "
				+ $"{(_gesteIndex >= 0 ? Gestes[_gesteIndex].Verb : "(aucun)")}");
			ecran = await ViserOutilBanc("arrosoir", zoom);
			await ClicGaucheBanc(ecran);
			await ClicheEcran("reliquats_geste_arme.png");
			GD.Print($"[BancReliquats] clic armé sur l'arrosoir → « {_lastActionMsg} », arrosoir "
				+ $"{_outils["arrosoir"].Lieu} ({(_outils["arrosoir"].Lieu == "jardin" ? "resté au sol : OK" : "RAMASSÉ : BUG")})");

			// Q5 : clic droit (déséquiper) puis clic gauche → ramassé.
			await ClicDroitBanc(ecran);
			await ClicGaucheBanc(ecran);
			await ClicheEcran("reliquats_droit_gauche.png");
			GD.Print($"[BancReliquats] droit puis gauche → arrosoir {_outils["arrosoir"].Lieu} "
				+ $"({(_outils["arrosoir"].Lieu is "main" or "porte" ? "OK" : "ÉCHEC")}), geste "
				+ $"{(_gesteIndex >= 0 ? Gestes[_gesteIndex].Verb : "(aucun)")}");

			// R4 : mains pleines (arrosoir + bêche), le sécateur posé refuse de monter.
			await CommandeOutilBanc(() => _bridge.PoserOutil("secateur", pied.X + 30f, pied.Y), "poser secateur");
			if (_outils.TryGetValue("beche", out var be) && be.Lieu is not ("main" or "porte"))
				await CommandeOutilBanc(() => _bridge.SaisirOutil("beche"), "saisir beche");
			GD.Print($"[BancReliquats] portés {OutilsPortes().Count}/{_capaciteOutils}, sécateur {_outils["secateur"].Lieu}");
			DesarmerGeste();
			ecran = await ViserOutilBanc("secateur", zoom);
			float y0 = _outilNodes["secateur"].Position.Y;
			// Ralenti ×10 (le Tween suit Engine.TimeScale) : le rendu logiciel de la VM ne tient
			// que quelques images par seconde, l'animation de 0,4 s tiendrait en une ou deux.
			Engine.TimeScale = 0.1;
			await ClicGaucheBanc(ecran);
			for (int i = 0; i < 4; i++)
			{
				await ImageBrute($"reliquats_retombe_{i}.png");
				GD.Print($"[BancReliquats] retombe {i} : soulevé {y0 - _outilNodes["secateur"].Position.Y:F1} px");
				await ToSignal(GetTree().CreateTimer(0.08), SceneTreeTimer.SignalName.Timeout);
			}
			await ToSignal(GetTree().CreateTimer(0.6), SceneTreeTimer.SignalName.Timeout);
			Engine.TimeScale = 1.0;
			GD.Print($"[BancReliquats] après refus « {_lastActionMsg} » : sécateur {_outils["secateur"].Lieu}, "
				+ $"écart final {y0 - _outilNodes["secateur"].Position.Y:F1} px "
				+ $"({(_outils["secateur"].Lieu == "jardin" ? "resté au sol : OK" : "ÉCHEC")})");
		}

		// Caméra ×4 sur l'outil posé, souris sur le centre de sa silhouette ; renvoie le point écran.
		private async Task<Vector2> ViserOutilBanc(string id, int zoom)
		{
			var n = _outilNodes[id];
			Vector2 centre = n.Position + n.Silhouette.GetCenter();
			PoserCamera(zoom, centre);
			await ToSignal(GetTree().CreateTimer(0.5), SceneTreeTimer.SignalName.Timeout);
			Vector2 ecran = CanvasVersSouris(centre);
			Input.WarpMouse(ecran);
			Input.ParseInputEvent(new InputEventMouseMotion { Position = ecran, GlobalPosition = ecran });
			await ToSignal(GetTree().CreateTimer(0.3), SceneTreeTimer.SignalName.Timeout);
			return ecran;
		}

		// Vrai clic gauche, puis attente de la réponse du moteur (s'il y en a une).
		private async Task ClicGaucheBanc(Vector2 ecran)
		{
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = true, Position = ecran, GlobalPosition = ecran });
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = false, Position = ecran, GlobalPosition = ecran });
			await ToSignal(GetTree().CreateTimer(0.1), SceneTreeTimer.SignalName.Timeout);
			while (_pendingAction != null || !PipeFree) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
		}

		// Capture sans attente (une animation en cours) : l'image suivante telle quelle.
		private async Task ImageBrute(string nom)
		{
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			var img = GetViewport().GetTexture().GetImage();
			GD.Print($"[BancReliquats] {nom} ({img.SavePng(CaptureOutils.PathJoin(nom))})");
		}
	}
}
