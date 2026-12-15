// SYMBIOSE — WorldView.BancGels.cs (partial de WorldView, sprint RAPPORT DES GELS ④, D154 D6)
// BANC DES GELS SIMULÉS : `--capture-gels=1` (tools/capture_vm.sh --gels).
// Avant que Nico ne se fie au rapport C sur son PC, on PROVOQUE sur la VM trois gels connus,
// chacun à un palier distinct (la « pire fenêtre » est gardée par palier → une cause par palier),
// puis on imprime le rapport C au journal ; tools/verifier_gels.py relit le texte et vérifie que
// chaque gel tombe dans la bonne case :
//   ×4  — ATTENTE DU PONT : à chaque image où un step turbo est en vol, un appel SYNCHRONE au pont
//         (Legende, lecture seule) part du fil principal → il attend le verrou d'I/O tenu par le
//         step. Doit apparaître en « attente pont … (verrou …) » de la pire fenêtre ×4.
//   ×8  — ATTENTE HORS PONT : OS.DelayMsec dans notre _Process, à chaque image. Aucun chrono ne
//         la voit → « inexpliqué » de la pire fenêtre ×8, PAS « attente pont ».
//   ×16 — HORS JEU : perte de focus SIMULÉE (Xvfb n'en produit pas) en appelant directement
//         _Notification(ApplicationFocusOut) — le même chemin que Godot — puis une image géante
//         (DelayMsec long) pendant la perte de focus, puis retour du focus. La ligne « hors jeu »
//         doit compter ≥ 1 fenêtre et la pire fenêtre ×16 ne PAS contenir l'image géante.
// Le moteur tourne en TURBO pendant tout le banc (steps en vol en continu). Sans Movie Maker
// (temps réel : les durées sont murales). Inactif sans l'argument : aucun effet sur le F5.
//
// 📖 Pédagogie (côté embarqué) : c'est une INJECTION DE FAUTES — comme forcer un timeout de bus
// ou une interruption longue sur un banc de test pour vérifier que le superviseur l'attribue
// au bon module. Les durées injectées [non calibrées] sont choisies GRANDES devant le bruit de
// la VM (llvmpipe : ~50-150 ms/image) pour que les seuils du vérificateur restent larges.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly bool CaptureGels = ArgCapture("gels") == "1";
		private const int GelHorsPontMs = 60;      // ×8 : attente injectée par image [non calibré]
		private const int GelHorsJeuMs = 1500;     // ×16 : image géante pendant la perte de focus
		private const double GelReposSec = 3.0;    // > PalierIgnoreSec : fenêtres comptées
		private const double GelInjectionSec = 5.0;

		private enum GelMode { Aucun, Pont, HorsPont, HorsJeu }
		private GelMode _gelMode;
		private int _gelAppels;                     // appels synchrones lancés pendant un step en vol
		private bool _gelGeantFait;

		private void LancerBancGels()
		{
			if (!CaptureGels || _camera == null) return;
			_simMode = SimMode.Turbo;
			SetPhase(Phase.Saison);
			GD.Print("[BancGels] DEBUT — ×4 attente pont · ×8 attente hors pont · ×16 hors jeu simulé");
			Palier(4f, () => Attendre(GelReposSec, () => Injecter(GelMode.Pont, () =>
				Palier(8f, () => Attendre(GelReposSec, () => Injecter(GelMode.HorsPont, () =>
					Palier(16f, () => Attendre(GelReposSec, HorsJeu))))))));
		}

		private void Palier(float z, System.Action suite)
		{
			PoserCamera(System.Array.IndexOf(ZoomSteps, z), _camera.Position);
			GD.Print($"[BancGels] palier ×{z}");
			suite();
		}

		private void Attendre(double sec, System.Action suite) => GetTree().CreateTimer(sec).Timeout += suite;

		private void Injecter(GelMode mode, System.Action suite)
		{
			_gelMode = mode;
			GD.Print($"[BancGels] injection {mode} ({GelInjectionSec} s)");
			Attendre(GelInjectionSec, () => { _gelMode = GelMode.Aucun; suite(); });
		}

		// ×16 : focus perdu → image géante → focus rendu ; puis des fenêtres comptées, puis rapport.
		private void HorsJeu()
		{
			GD.Print("[BancGels] focus perdu (simulé)");
			_Notification((int)NotificationApplicationFocusOut);
			_gelMode = GelMode.HorsJeu;
			GetTree().CreateTimer(2.0).Timeout += () =>
			{
				_gelMode = GelMode.Aucun;
				_Notification((int)NotificationApplicationFocusIn);
				GD.Print("[BancGels] focus rendu (simulé)");
				GetTree().CreateTimer(GelReposSec + 2.0).Timeout += () =>
				{
					GD.Print($"[BancGels] appels synchrones pendant un step en vol : {_gelAppels}");
					GD.Print("[RapportC]\n" + ConstruireRapportPerf(null) + "[/RapportC]");
					GD.Print("[BancGels] FIN");
					GetTree().Quit();
				};
			};
		}

		/// <summary>Appelé à chaque image DANS le _Process encadré (WorldView.cs) : le gel injecté
		/// tombe donc dans « notre _Process », comme un vrai gel du code de la vue.</summary>
		private void ImageBancGels()
		{
			switch (_gelMode)
			{
				case GelMode.Pont:
					if (_pendingStep != null && !_pendingStep.IsCompleted)
					{
						// Step lancé à CETTE image : le thread du pool n'a peut-être pas encore pris
						// le verrou — l'appel le devancerait (c'est le step qui attendrait, 1er run VM :
						// verrou 2 ms pour 8 appels). 5 ms lui laissent la main [non calibré].
						if (Time.GetTicksMsec() - _stepStartMs < 5) OS.DelayMsec(5);
						_bridge?.Legende();
						_gelAppels++;
					}
					break;
				case GelMode.HorsPont:
					OS.DelayMsec(GelHorsPontMs);
					break;
				case GelMode.HorsJeu:
					if (!_gelGeantFait) { _gelGeantFait = true; OS.DelayMsec(GelHorsJeuMs); }
					break;
			}
		}
	}
}
