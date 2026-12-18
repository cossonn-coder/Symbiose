// SYMBIOSE — WorldView.BancFinitions.cs (partial de WorldView, sprint FINITIONS INVENTAIRE ①)
// BANC VM des finitions de l'inventaire (D2, D3, D4, D6), joué à la fin du banc d'inventaire
// (`tools/capture_vm.sh -b full -X DIR`) — les « yeux » de l'agent avant le F5. Le curseur
// système n'apparaît pas dans une capture : le TÉMOIN de curseur (WorldView.CurseurTemoin.cs)
// est posé ici, il peint la même image au même point chaud.
//  • `finitions_curseur_neuf.png` : `tailler` armé, sécateur porté → le curseur EST le sécateur ;
//  • `finitions_curseur_emousse.png` : même chose, lame émoussée (état forcé CÔTÉ VUE) ;
//  • `finitions_desarme.png` : clic droit sur le jardin → main gantée, sécateur resté en case ;
//  • `finitions_ramassage.png` : sécateur posé à ~20 cm d'une plante, `tailler` armé, vrai
//    clic gauche sur la plante → le geste part, l'outil RESTE au sol (journal : lieu) ;
//  • puis le banc des RELIQUATS (D172 ②, WorldView.BancReliquats.cs).
//
// 📖 Pédagogie Godot : `Input.ParseInputEvent` injecte un événement comme s'il venait de
// l'OS — il suit le VRAI chemin (interface puis _UnhandledInput), pas un raccourci de banc.

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private async Task BancFinitions()
		{
			// Le banc d'inventaire vient de poser le 1ᵉʳ porté (le sécateur) : on le reprend.
			if (_outils.TryGetValue("secateur", out var auSol) && auSol.Lieu == "jardin")
				await CommandeOutilBanc(() => _bridge.SaisirOutil("secateur"), "saisir secateur");
			if (!_outils.TryGetValue("secateur", out var sec) || (sec.Lieu != "main" && sec.Lieu != "porte"))
			{ GD.Print("[BancFinitions] sécateur pas sur soi : banc sauté"); return; }
			if (_curseurTemoin == null) PoserTemoinCurseur();
			int tailler = IndexDuVerbe("couper");   // LAMES BORNÉES ③ : `tailler` est interne, la lame arme `couper`
			PoserCamera(System.Array.IndexOf(ZoomSteps, 4f), WorldToScreen(BancPoseCm.X, BancPoseCm.Y));
			Input.WarpMouse(GetViewport().GetVisibleRect().Size / 2f);
			SelectGeste(tailler);
			await ClicheEcran("finitions_curseur_neuf.png");
			GD.Print($"[BancFinitions] curseur : verbe {_curseurVerbe}, outil « {_curseurOutilCle} »");
			_outils["secateur"] = _outils["secateur"] with { Etat = new[] { "emousse" } };   // vue seule
			await ClicheEcran("finitions_curseur_emousse.png");
			GD.Print($"[BancFinitions] curseur émoussé : outil « {_curseurOutilCle} »");
			await ClicDroitBanc(GetViewport().GetVisibleRect().Size / 2f);
			await ClicheEcran("finitions_desarme.png");
			GD.Print($"[BancFinitions] clic droit → geste {_gesteIndex}, icône {_curseurIcone}, "
				+ $"sécateur {_outils["secateur"].Lieu}");
			await BancRamassage(tailler);
			await BancReliquats();   // R1-R4 des reliquats d'inventaire (WorldView.BancReliquats.cs, D172 ②)
			await BancLames();       // lames bornées : refus rouge, taillé/coupé (WorldView.BancLames.cs, D165 ③)
			await BancMain();        // la main : tirer / pincer, main crispée, plante tendue (WorldView.BancMain.cs, D165 ④)
		}

		// D6 : un outil posé près d'une plante ne doit pas être ressaisi par le geste sur la plante.
		private async Task BancRamassage(int tailler)
		{
			PlantRenderer cible = null;
			Vector2 clic = Vector2.Zero;
			float best = float.MaxValue;
			foreach (var n in _plantNodes.Values)
			{
				if (!IsInstanceValid(n) || !n.Visible) continue;
				float d = ScreenToWorld(n.Position).DistanceTo(BancPoseCm);
				if (d >= best || !PointSurPlante(n, out Vector2 p)) continue;
				best = d; cible = n; clic = p;
			}
			if (cible == null) { GD.Print("[BancFinitions] aucune plante cliquable : ramassage sauté"); return; }
			Vector2 pied = ScreenToWorld(cible.Position);
			await CommandeOutilBanc(() => _bridge.PoserOutil("secateur", pied.X + 20f, pied.Y), "poser secateur");
			GD.Print($"[BancFinitions] sécateur posé à 20 cm de la plante ({pied.X:F0}, {pied.Y:F0}) : {_outils["secateur"].Lieu}");
			SelectGeste(tailler);
			PoserCamera(System.Array.IndexOf(ZoomSteps, 4f), cible.Position);
			await ToSignal(GetTree().CreateTimer(1.0), SceneTreeTimer.SignalName.Timeout);
			Vector2 ecran = CanvasVersSouris(clic);
			Input.WarpMouse(ecran);
			await ToSignal(GetTree().CreateTimer(0.3), SceneTreeTimer.SignalName.Timeout);
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = true, Position = ecran, GlobalPosition = ecran });
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = false, Position = ecran, GlobalPosition = ecran });
			while (_pendingAction != null || !PipeFree) await ToSignal(GetTree().CreateTimer(0.2), SceneTreeTimer.SignalName.Timeout);
			await ClicheEcran("finitions_ramassage.png");
			GD.Print($"[BancFinitions] clic plante, couper armé → « {_lastActionMsg} », sécateur {_outils["secateur"].Lieu}"
				+ $" ({(_outils["secateur"].Lieu == "jardin" ? "resté au sol : OK" : "RESSAISI : BUG")})");
		}

		// Un point du corps visible de la plante (balayage vertical au-dessus du pied).
		private static bool PointSurPlante(PlantRenderer n, out Vector2 p)
		{
			for (float dy = 2f; dy < 80f; dy += 2f)
			{
				p = n.Position - new Vector2(0f, dy);
				if (n.ContientCurseur(p)) return true;
			}
			p = Vector2.Zero;
			return false;
		}

		private async Task ClicDroitBanc(Vector2 ecran)
		{
			Input.WarpMouse(ecran);
			await ToSignal(GetTree().CreateTimer(0.3), SceneTreeTimer.SignalName.Timeout);
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Right, Pressed = true, Position = ecran, GlobalPosition = ecran });
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Right, Pressed = false, Position = ecran, GlobalPosition = ecran });
		}
	}
}
