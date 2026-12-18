// SYMBIOSE — WorldView.BancMain.cs (partial de WorldView, sprint GESTES DE MAIN ④, D165)
// BANC VM de LA MAIN, joué après le banc des lames (`tools/capture_vm.sh -b full -X DIR`) — les
// « yeux » de l'agent avant le F5. Vrais événements souris (appui, glisser, relâcher) :
//  • `main_pissenlit_sec[_tension].png`    : un pissenlit tiré à pleine force sur son sol tel quel ;
//  • `main_pissenlit_humide[_tension].png` : un autre pissenlit (sinon plantain / mâche), plot arrosé 3× ;
//  • `main_branche_fine[_tension].png`     : la plus épaisse branche ≤ 2 cm du pommier (sinon d'une autre), tirée ;
//  • `main_chene_refus[_tension].png`      : un chêne tiré au collet → refus ROUGE dès que l'appui
//    devient un tirer (pris au ralenti ×10 : le clignotement dure 0,35 s) ;
//  • `main_pincer.png`                     : clic BREF sur la pointe la plus haute d'une plante.
// `_tension` = image prise PENDANT le maintien (~0,5 s, F < 1 visé) : main crispée (témoin de curseur) et
// plante inclinée vers le glisser. Journal `[BancMain]` : résistance sondée, état de la main,
// inclinaison de la plante, message du moteur, Vigueur avant → après.
// Les minuteries ignorent Engine.TimeScale : la force est mesurée à l'horloge murale.

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private const float BancMainMaintienS = 1.3f;   // > ForceDureePleineS : F = 1 au relâcher

		private async Task BancMain()
		{
			int tirer = IndexDuVerbe("tirer"), pincer = IndexDuVerbe("pincer");
			if (tirer < 0 || pincer < 0) { GD.Print("[BancMain] tirer/pincer absents de Gestes[] : banc sauté"); return; }
			if (_curseurTemoin == null) PoserTemoinCurseur();
			int zoom = System.Array.IndexOf(ZoomSteps, 8f);

			PlantRenderer sec = PlanteDuBanc("Taraxacum", null);
			// Le monde full n'a souvent qu'UN pissenlit : l'autre rosette de la prairie prend le relais.
			PlantRenderer humide = PlanteDuBanc("Taraxacum", sec) ?? PlanteDuBanc("PlantainLanceole", sec)
				?? PlanteDuBanc("CornSalad", sec);
			if (humide != null)
			{
				var t = CibleDuBanc(humide);
				if (_outils.ContainsKey("arrosoir"))   // arroser demande l'arrosoir EN MAIN
					await CommandeOutilBanc(() => _bridge.SaisirOutil("arrosoir"), "saisir arrosoir");
				for (int i = 0; i < 3; i++) await ActionBanc("arroser", t, new Godot.Collections.Dictionary { ["urgence"] = false }, humide);
				GD.Print($"[BancMain] pissenlit humide : arrosé 3× → « {_lastActionMsg} »");
			}
			await TirerBanc(tirer, zoom, sec, -1, "main_pissenlit_sec");
			await TirerBanc(tirer, zoom, humide, -1, "main_pissenlit_humide");
			PlantRenderer pommier = null;
			foreach (var n in _plantNodes.Values)
				if (IsInstanceValid(n) && n.SegmentDeDiametre(0.2f, 2f) >= 0 && (pommier == null || n.Espece == "AppleTree"))
					pommier = n;   // le pommier s'il lui reste une branche fine (le banc des lames en a coupé), sinon une autre
			await TirerBanc(tirer, zoom, pommier, pommier?.SegmentDeDiametre(0.2f, 2f) ?? -1, "main_branche_fine");
			await TirerBanc(tirer, zoom, PlanteDuBanc("OakTree", null), -1, "main_chene_refus", ralenti: true);
			await PincerBanc(pincer, zoom);
			GD.Print("[BancMain] FIN");
		}

		private PlantRenderer PlanteDuBanc(string espece, PlantRenderer sauf)
		{
			foreach (var n in _plantNodes.Values)
				if (IsInstanceValid(n) && n != sauf && n.Espece == espece) return n;   // hors écran = masquée : pas de test Visible
			return null;
		}

		private static Godot.Collections.Dictionary CibleDuBanc(PlantRenderer n) => new()
		{
			["tile"] = n.GetMeta("tile"), ["x_cm"] = n.GetMeta("lx"), ["y_cm"] = n.GetMeta("ly"),
		};

		private async Task ActionBanc(string verb, Godot.Collections.Dictionary t, Godot.Collections.Dictionary prms, PlantRenderer n)
		{
			while (!PipeFree) await AttenteMurale(0.2f);
			LaunchAction(verb, t, prms, n);
			while (_pendingAction != null || !PipeFree) await AttenteMurale(0.1f);
		}

		// Appui sur `seg` (−1 = le corps de la plante), glisser vers le haut-droite pendant
		// BancMainMaintienS, image de tension à ~0,9 s, relâcher, image du résultat.
		private async Task TirerBanc(int tirer, int zoom, PlantRenderer n, int seg, string nom, bool ralenti = false)
		{
			if (n == null || !IsInstanceValid(n)) { GD.Print($"[BancMain] {nom} : aucune plante, plan sauté"); return; }
			SelectGeste(tirer);
			Vector2 canvas = seg >= 0 ? n.MilieuSegmentCanvas(seg) : (PointSurPlante(n, out var p) ? p : n.Position);
			PoserCamera(zoom, canvas);
			await AttenteMurale(0.6f);
			Vector2 ecran = CanvasVersSouris(seg >= 0 ? n.MilieuSegmentCanvas(seg) : (PointSurPlante(n, out var q) ? q : n.Position));
			BougerSourisBanc(ecran);
			await AttenteMurale(0.4f);
			double v0 = VigueurAffichee();
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = true, Position = ecran, GlobalPosition = ecran });
			if (ralenti) Engine.TimeScale = 0.1;
			const int pas = 13;
			Vector2 fin = ecran;
			for (int i = 1; i <= pas; i++)
			{
				await AttenteMurale(BancMainMaintienS / pas);
				fin = ecran + new Vector2(3f * i, -2f * i);
				BougerSourisBanc(fin);
				if (i == 5)
				{
					await ImageBrute(nom + "_tension.png");
					GD.Print($"[BancMain] {nom} tension : état {EtatForceMain}, F {ForceMain:F2}, R sondée {_mainResistance:F2}, "
						+ $"inclinaison {(IsInstanceValid(n) ? n.Skew : 0f):F3} rad, refus vu {_sondeMontree}");
				}
			}
			Input.ParseInputEvent(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = false, Position = fin, GlobalPosition = fin });
			await AttenteMurale(0.1f);
			while (_pendingAction != null || !PipeFree) await AttenteMurale(0.1f);
			if (ralenti) await AttenteMurale(0.5f);
			Engine.TimeScale = 1.0;
			await ImageBrute(nom + ".png");
			GD.Print($"[BancMain] {nom} ({n.Espece}, segment {seg}) → « {_lastActionMsg} », Vigueur {v0:F1} → {VigueurAffichee():F1}");
		}

		private async Task PincerBanc(int pincer, int zoom)
		{
			PlantRenderer cible = null;
			foreach (var n in _plantNodes.Values)
				if (IsInstanceValid(n) && n.PointeLaPlusHaute() >= 0 && n.Espece is "Basil" or "Tomato" or "Mint" or "Lavender")
				{ cible = n; break; }
			if (cible == null) { GD.Print("[BancMain] pincer : aucune plante à pointe, plan sauté"); return; }
			SelectGeste(pincer);
			int apex = cible.PointeLaPlusHaute();
			PoserCamera(zoom, cible.MilieuSegmentCanvas(apex));
			await AttenteMurale(0.6f);
			Vector2 ecran = CanvasVersSouris(cible.MilieuSegmentCanvas(apex));
			BougerSourisBanc(ecran);
			await AttenteMurale(0.4f);
			await ClicGaucheBanc(ecran);
			await ImageBrute("main_pincer.png");
			GD.Print($"[BancMain] pincer ({cible.Espece}, pointe {apex}) → « {_lastActionMsg} »");
		}

		private static void BougerSourisBanc(Vector2 ecran)
		{
			Input.WarpMouse(ecran);
			Input.ParseInputEvent(new InputEventMouseMotion { Position = ecran, GlobalPosition = ecran });
		}

		private SignalAwaiter AttenteMurale(float s) =>
			ToSignal(GetTree().CreateTimer(s, true, false, true), SceneTreeTimer.SignalName.Timeout);
	}
}
