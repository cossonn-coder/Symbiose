// SYMBIOSE — WorldView.BancEauArrosoir.cs (partial de WorldView, sprint EAU DE L'ARROSOIR ②, D153 §6)
// BANC VM de l'eau de l'arrosoir (`tools/capture_vm.sh -b full -S 1 --eau` : la graine 1 a une rivière, la 42 non) :
//  1. au VRAI pont et aux VRAIS clics : arroser jusqu'à vide (la case et le curseur à chaque niveau), refus à vide,
//     remplir au puits « arroser » armé, refus déjà plein, clic laissé à un autre geste, remplir à la rivière mains
//     libres, refus sans l'arrosoir sur soi ;
//  2. le puits aux 4 vues × (×2, ×4, ×8), plantes comprises (tri devant / derrière).
// Verdicts `[BancEau]` (ÉCHEC → code de sortie 1), images DOSSIER/eau_*.png. Le monde du banc est modifié : jamais un
// chemin de jeu. Golden non concerné.

using System.Threading.Tasks;
using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CaptureEau = ArgCapture("eau");

		// Appelé en fin d'AppliquerCapture.
		private async void LancerBancEau()
		{
			if (CaptureEau == null || _bridge == null) return;
			try { await DeroulerBancEau(); }
			catch (System.Exception e) { GD.Print($"[BancEau] ÉCHEC : {e}"); }
			GD.Print($"[BancEau] FIN → {CaptureEau}");
			GetTree().Quit();
		}

		private static void VerdictEau(string quoi, bool ok, string detail) =>
			GD.Print($"[BancEau] {quoi} : {(ok ? "ok" : "ÉCHEC")} — {detail}");

		private string EauLue => System.Array.Find(_outils[Arrosoir].Etat, m => m.StartsWith("eau_")) ?? "?";

		private async Task DeroulerBancEau()
		{
			await ToSignal(GetTree().CreateTimer(5.0), SceneTreeTimer.SignalName.Timeout);
			await PipeLibre();
			GD.Print("[BancEau] DEBUT");
			if (_curseurTemoin == null) PoserTemoinCurseur();
			VerdictEau("puits posé", IsInstanceValid(_puits), IsInstanceValid(_puits) ? $"{ScreenToWorld(_puits.Position)}" : "aucun nœud");
			await EauReelle();
			await PuitsQuatreVues();
		}

		// --- 1. Le vrai moteur, de vrais clics ------------------------------------------------

		private async Task EauReelle()
		{
			DesarmerGeste();
			await CommandeOutilBanc(() => _bridge.SaisirOutil(Arrosoir), "saisir arrosoir");
			SelectGeste(IndexDuVerbe("arroser"));
			VerdictEau("départ", EauLue == "eau_plein", $"{EauLue}, {_outils[Arrosoir].Lieu}");
			Vector2 terre = TerrePresDuPuits();
			foreach (string attendu in new[] { "eau_moitie", "eau_moitie", "eau_bas", "eau_vide" })
			{
				await ClicheEauEcran($"eau_ecran_{EauLue}.png");
				await ClicEau(terre);
				VerdictEau("arroser", EauLue == attendu, $"{EauLue}, « {_lastActionMsg} »");
			}
			await ClicEau(terre);
			VerdictEau("arroser à vide", _verdictGeste == AnimationGeste.Sorte.Refus && _lastActionMsg == "l'arrosoir est vide", $"« {_lastActionMsg} »");
			await ClicheEauEcran("eau_ecran_eau_vide.png");

			Vector2 seau = _puits.Position - new Vector2(0f, PuitsNode.MargelleCm * PxPerCmZ);
			await ViserEau(seau);
			VerdictEau("survol du puits", ObjetSous(_sourisCanvas)?.Cle == "puits", $"{ObjetSous(_sourisCanvas)?.Cle}");
			await ClicheEauEcran("eau_ecran_survol_puits.png");
			_verdictGeste = default;
			await ClicEau(seau);
			VerdictEau("remplir au puits", EauLue == "eau_plein" && _verdictGeste != AnimationGeste.Sorte.Execution, $"{EauLue}, « {_lastActionMsg} »");
			await ClicEau(seau);
			VerdictEau("déjà plein", _lastActionMsg.Contains("déjà plein"), $"« {_lastActionMsg} »");

			await ClicEau(terre);
			SelectGeste(IndexDuVerbe("manger"));
			string avant = EauLue;
			await ClicEau(seau);
			VerdictEau("autre geste armé", ObjetSous(_sourisCanvas)?.Cle != "puits" && EauLue == avant && !_lastActionMsg.Contains("arrosoir"), $"geste {Gestes[_gesteIndex].Verb}, eau {EauLue}, « {_lastActionMsg} »");
			DesarmerGeste();
			await RiviereReelle();

			await CommandeOutilBanc(() => _bridge.RangerOutil(Arrosoir), "ranger arrosoir");
			DesarmerGeste();
			await ClicEau(seau);
			VerdictEau("sans l'arrosoir", _outils[Arrosoir].Lieu is not ("main" or "porte") && _lastActionMsg.Contains("pas l'outil sur toi"), $"« {_lastActionMsg} »");
		}

		private async Task RiviereReelle()
		{
			if (EauDansLaLisiere() is not Vector2 eau) { VerdictEau("rivière", false, "aucune eau de lisière (graine sans rivière ?)"); return; }
			await ViserEau(eau, 2f);
			VerdictEau("survol de la rivière", ObjetSous(_sourisCanvas)?.Cle == "riviere", $"{ObjetSous(_sourisCanvas)?.Cle}, monde {ScreenToWorld(eau)}");
			await ClicheEauEcran("eau_ecran_riviere.png");
			await ClicEau(eau, 2f);
			VerdictEau("remplir à la rivière, mains libres", EauLue == "eau_plein" && _gesteIndex >= 0 && Gestes[_gesteIndex].Verb == "arroser"
				&& _lastActionMsg.Contains("rivière"), $"{EauLue}, « {_lastActionMsg} »");
			// La berge et le jardin ne sont pas de l'eau.
			VerdictEau("le jardin n'est pas la rivière", RiviereSous(WorldToScreen(1000f, 1700f)) == null && RiviereSous(WorldToScreen(30f, 30f)) == null, "deux points du jardin");
			DesarmerGeste();
		}

		// Un point d'eau au milieu d'un bord, là où la vue 0 le montre (premier trouvé, N E S O).
		private Vector2? EauDansLaLisiere()
		{
			for (int cote = 0; cote < 4; cote++)
				for (float d = 100f; d < 900f; d += 20f)
				{
					Vector2 m = DecorLayer.EdgeMonde(cote, WorldCm * 0.6f, d);
					if (_decorLayer.EauRiviereA(m) && _decorLayer.EauRiviereA(DecorLayer.EdgeMonde(cote, WorldCm * 0.6f, d + 60f))) return WorldToScreen(m.X, m.Y);
				}
			return null;
		}

		// Un plot de terre à côté du puits, hors de sa zone de clic.
		private Vector2 TerrePresDuPuits()
		{
			Vector2 p = ScreenToWorld(_puits.Position);
			for (float r = 100f; r < 400f; r += 25f)
				foreach (var d in new[] { new Vector2(r, 0f), new Vector2(0f, r), new Vector2(-r, 0f), new Vector2(0f, -r) })
				{
					Vector2 m = p + d, c = WorldToScreen(m.X, m.Y);
					if (FindPlot(m, out _, out _, out _) && PuitsSous(c) == null && !ClicSurMaison(c) && !PointeUnPot(c)) return c;
				}
			return _puits.Position;
		}

		private async Task ViserEau(Vector2 canvas, float zoom = 4f)
		{
			PoserCamera(System.Array.IndexOf(ZoomSteps, zoom), canvas);
			await ToSignal(GetTree().CreateTimer(0.5), SceneTreeTimer.SignalName.Timeout);
			Vector2 ecran = CanvasVersSouris(canvas);
			Input.WarpMouse(ecran);
			Input.ParseInputEvent(new InputEventMouseMotion { Position = ecran, GlobalPosition = ecran });
			await Images(3);
		}

		private async Task ClicEau(Vector2 canvas, float zoom = 4f)
		{
			await PipeLibre();
			await ViserEau(canvas, zoom);
			await ClicGaucheBanc(CanvasVersSouris(canvas));
			await Images(3);   // le clic simulé n'arrive qu'à l'image suivante (la VM en rend quelques-unes par seconde)
			await PipeLibre();
			await Images(2);
		}

		// --- 2. Le puits aux 4 vues -------------------------------------------------------------

		private async Task PuitsQuatreVues()
		{
			for (int o = 0; o < 4; o++)
			{
				if (o > 0)
				{
					RotateView(+1);
					await ToSignal(GetTree().CreateTimer(3.0), SceneTreeTimer.SignalName.Timeout);
				}
				GD.Print($"[BancEau] vue {o} : {(_puits.ZIndex == ZDerriereMaison ? "derrière" : "devant ou à côté de")} la maison");
				foreach (float z in new[] { 2f, 4f, 8f })
				{
					PoserCamera(System.Array.IndexOf(ZoomSteps, z), _puits.Position - new Vector2(0f, PuitsNode.AttacheCm * PxPerCmZ));
					await ToSignal(GetTree().CreateTimer(2.0), SceneTreeTimer.SignalName.Timeout);
					await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
					_worldVp.GetTexture().GetImage().SavePng(CaptureEau.PathJoin($"eau_puits_o{o}_x{z}.png"));
				}
			}
		}

		private async Task ClicheEauEcran(string nom)
		{
			await ToSignal(GetTree().CreateTimer(0.8), SceneTreeTimer.SignalName.Timeout);
			await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
			GetViewport().GetTexture().GetImage().SavePng(CaptureEau.PathJoin(nom));
		}
	}
}
