// SYMBIOSE — WorldView.BancPan.cs (partial de WorldView, CUISSON CADRÉE ①, D146 t)
// BANC DE PAN : `--capture-banc-pan=Z:SEC[:CMS]` (tools/capture_vm.sh -N). À palier Z FIXE, la
// caméra traverse le jardin en ligne droite (axe x du monde), à vitesse constante CMS cm de
// monde par seconde, pendant SEC secondes ; la distribution des images et leurs à-coups
// (DemarrerDistribution / EcrireDistribution, PerfMesure.cs + PerfAcoups.cs, réutilisés tels
// quels) sont imprimés au journal entre `[BancPan] DEBUT` et `[BancPan] FIN`, puis le jeu quitte.
// C'est le GARDE-FOU du remède ③ (cuisson recadrée) : un recadrage recuit quand le cadre bouge,
// il peut AJOUTER des à-coups au pan — ce banc les compte, avant et après.
//
// Déroulé : la caméra est posée au DÉPART (centre −SEC·CMS/2 sur x monde), on attend le repos
// du montage (≥ 2 s puis BakeQueue.AuRepos : cadre de départ cuit) — sinon on mesurerait la
// cuisson initiale, pas le pan — puis la caméra glisse jusqu'à l'ARRIVÉE (centre +SEC·CMS/2).
// Le déplacement passe par DeplacerCamera, le MÊME chemin que les flèches du joueur
// (MargeVue.Mettre, CullPlants, file de cuisson, régulateur) : on mesure le vrai pan.
//
// 📖 Pédagogie : la position est une fonction du TEMPS MURAL écoulé (pas d'un pas par image) —
// comme un profil de consigne de moteur pas-à-pas : si une image dure 200 ms, la caméra saute
// d'autant, exactement ce que le joueur verrait en gardant la flèche enfoncée.
// Défaut CMS = 150 cm/s [non calibré] ≈ une largeur d'écran par seconde à ×16 (SubViewport
// 960 px internes / 16 ≈ 60 px canvas ≈ 150 cm de monde sur l'axe x). Sans Movie Maker.

using Godot;
using System.Text;

namespace Symbiose
{
	public partial class WorldView
	{
		// ⚠️ `--capture-pan` existe déjà (saut caméra après le turbo, -p, D106 T4) : d'où « banc-pan ».
		private static readonly string CaptureBancPan = ArgCapture("banc-pan");
		private const float BancPanCmsDefaut = 150f;   // [non calibré] cf. en-tête
		private const double BancPanReposMinSec = 2.0, BancPanReposMaxSec = 60.0;

		private Vector2 _bpanDepart, _bpanPasCm;   // canvas : départ, déplacement par cm de monde
		private float _bpanCms, _bpanSec;
		private ulong _bpanT0Us;

		private void LancerBancPan()
		{
			if (CaptureBancPan == null || _camera == null) return;
			string[] p = CaptureBancPan.Split(':');
			int idx = System.Array.IndexOf(ZoomSteps, ParseFloat(p[0]));
			_bpanSec = p.Length > 1 ? ParseFloat(p[1]) : float.NaN;
			_bpanCms = p.Length > 2 ? ParseFloat(p[2]) : BancPanCmsDefaut;
			if (idx < 0 || float.IsNaN(_bpanSec) || _bpanSec <= 0 || float.IsNaN(_bpanCms))
			{
				GD.PushError($"[BancPan] argument invalide « {CaptureBancPan} » (attendu Z:SEC[:CMS]).");
				GetTree().Quit(2);
				return;
			}
			// Axe x du monde projeté (vecteur : la rotation D35 est suivie, pas la translation).
			_bpanPasCm = WorldToScreenOffset(1f, 0f);
			_bpanDepart = _camera.Position - _bpanPasCm * (_bpanCms * _bpanSec / 2f);
			PoserCamera(idx, _bpanDepart);
			GD.Print($"[BancPan] ×{ZoomSteps[idx]} · {_bpanSec} s à {_bpanCms} cm/s · attente du repos du montage.");
			ulong t0 = Time.GetTicksUsec();
			AttendreReposPan(t0);
		}

		// Sondage toutes les 0,25 s : repos de la file de cuisson, au moins 2 s après la pose.
		private void AttendreReposPan(ulong t0)
		{
			double ecoule = (Time.GetTicksUsec() - t0) / 1e6;
			bool pret = ecoule >= BancPanReposMinSec && BakeQueue.AuRepos;
			if (!pret && ecoule < BancPanReposMaxSec)
			{
				GetTree().CreateTimer(0.25).Timeout += () => AttendreReposPan(t0);
				return;
			}
			GD.Print(pret ? $"[BancPan] repos atteint en {ecoule:F1} s, départ."
				: $"[BancPan] ⚠️ pas de repos après {BancPanReposMaxSec:F0} s : départ quand même (mesure contaminée).");
			DemarrerDistribution();
			_bpanT0Us = Time.GetTicksUsec();
			GetTree().ProcessFrame += AvancerBancPan;
		}

		// Chaque image (signal process_frame) : position = départ + vitesse × temps mural.
		private void AvancerBancPan()
		{
			double t = (Time.GetTicksUsec() - _bpanT0Us) / 1e6;
			DeplacerCamera(_bpanDepart + _bpanPasCm * (float)(_bpanCms * System.Math.Min(t, _bpanSec)));
			if (t < _bpanSec) return;
			GetTree().ProcessFrame -= AvancerBancPan;
			var sb = new StringBuilder();
			sb.AppendLine($"=== Banc de pan ×{CurrentZoom} · {_bpanSec} s à {_bpanCms} cm/s (axe x du monde) "
				+ $"· monde « {_configLancee} » seed {Seed} · plantes {_plantNodes.Count} ===");
			EcrireDistribution(sb);
			sb.AppendLine($"  plantes (fin de pan) : {PrecuissonPlantes.Ligne(PrecuissonPlantes.Lire())}");
			GD.Print("[BancPan] DEBUT\n" + sb + "[BancPan] FIN");
			GetTree().Quit();
		}
	}
}
