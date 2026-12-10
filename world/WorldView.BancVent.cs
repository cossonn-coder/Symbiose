// SYMBIOSE — WorldView.BancVent.cs (partial de WorldView, FENÊTRE MÉTÉO & GIROUETTE ①, D146 q)
// BANC DU VENT : `--capture-vent-rampe=<R>` (tools/capture_vm.sh -u R). Question posée par le F5 :
// quand le vent FORCIT puis FAIBLIT, les plantes suivent-elles, sans SAUTER ni rester FIGÉES ?
// Outillage seul : aucun remède ici (lissage / pose pendant recuisson = tronçon ②).
//
// Déroulé (temps MURAL après le repos du montage, R = durée d'une rampe, défaut 10 s) :
//   0 s     calme (force 0)                       — atlas à 1 pose, comme un jardin sans vent
//   3 s     MARCHE ↑ 0,6   (SetWind applique d'un coup au changement de semaine)
//   9 s     MARCHE ↓ 0,2
//   12 s    RAMPE 0,2 → 1,0 en R s, puis 1,0 → 0,2 en R s
//   +0      MARCHE ↑ 0,8, tenue 6 s, puis MARCHE ↓ 0,2 (la marche descendante du kickoff), 6 s
// La force passe par WindWave.SetCaptureOverride — le MÊME chemin que `--capture-vent` (Apply :
// invalidation des atlas quand le vent forcit, file de cuisson) : on mesure le vrai jeu.
//
// Mesures, à CHAQUE image, sur les plantes visibles (liste figée au départ : la caméra ne bouge
// pas, la simulation est en planification) — aucune allocation par image (tableaux parallèles) :
//  · SAUT affiché  = |Δ pose AFFICHÉE| > 1 cran d'une image à l'autre ;
//    SAUT d'onde   = |Δ pose DEMANDÉE| > 1 : le modèle lui-même (front d'onde à bas FPS) ;
//    SAUT d'atlas  = saut affiché SANS saut d'onde : c'est la cuisson qui fait sauter (le suspect).
//  · FIGÉE = pose demandée > plus couchée PEINTE de l'image affichée (recuisson en file).
//  · SUIVI = pose moyenne demandée / affichée vs force, ~4×/s, entre `[BancVent] DEBUT/FIN`.
// 📖 Pédagogie : on lit l'état au signal process_frame, émis AVANT les _Process des nœuds —
// c'est donc l'état que l'image précédente a dessiné (l'onde, la file et le Commit ont tourné).
// Comme un analyseur logique échantillonné sur le front d'horloge : on mesure, puis on change
// la consigne ; l'effet de la consigne apparaît à l'échantillon suivant.

using Godot;
using System.Collections.Generic;
using System.Text;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly float CaptureVentRampe = ParseFloat(ArgCapture("vent-rampe"));
		private const double BvReposMinSec = 2.0, BvReposMaxSec = 90.0;
		private const double BvFenetreSec = 1.0;    // « la seconde qui suit une marche »
		private const double BvEchantSec = 0.25;    // courbe de suivi ~4×/s
		private const float BvSeuilFigees = 0.10f;  // porte ② b [non calibré, kickoff]

		// Étapes du scénario : instant de début (s), force de départ et d'arrivée (rampe si ≠).
		private readonly List<(double T, float F0, float F1, string Nom)> _bvEtapes = new();
		private double _bvFin;
		private ulong _bvT0Us;

		// État par plante visible (tableaux parallèles, taille fixée au départ).
		private PlantRenderer[] _bvPlantes;
		private int[] _bvAffPrec, _bvDemPrec, _bvDemMax;
		private int[] _bvSautAff, _bvSautOnde, _bvSautAtlas;   // n° du dernier événement compté

		// Événement suivi (marche ou rampe montante) : comptes de la fenêtre + figées.
		private sealed class BvEvenement
		{
			public string Nom; public double T; public bool Forcit;
			public int Images, Visibles, SautsAff, SautsOnde, SautsAtlas;   // dans la 1ʳᵉ seconde
			public float PicFigees; public double SecAuDessus = 0, Rattrapage = -1;
		}
		private readonly List<BvEvenement> _bvEvts = new();
		private BvEvenement _bvCourant;
		private int _bvEtape = -1;
		private float _bvConsigne;

		// Courbe de suivi et cumul de la tranche.
		private readonly StringBuilder _bvCourbe = new();
		private double _bvEchantT, _bvTPrec;
		private int _bvTrImages, _bvTrSauts;

		private void LancerBancVent()
		{
			if (float.IsNaN(CaptureVentRampe)) return;
			double r = CaptureVentRampe > 0f ? CaptureVentRampe : 10.0;
			_bvEtapes.Add((0, 0f, 0f, "calme"));
			_bvEtapes.Add((3, 0.6f, 0.6f, "marche ↑ 0,6"));
			_bvEtapes.Add((9, 0.2f, 0.2f, "marche ↓ 0,2"));
			_bvEtapes.Add((12, 0.2f, 1.0f, "rampe ↑ 0,2→1,0"));
			_bvEtapes.Add((12 + r, 1.0f, 0.2f, "rampe ↓ 1,0→0,2"));
			_bvEtapes.Add((12 + 2 * r, 0.8f, 0.8f, "marche ↑ 0,8"));
			_bvEtapes.Add((18 + 2 * r, 0.2f, 0.2f, "marche ↓ 0,2"));
			_bvFin = 24 + 2 * r;
			WindWave.SetCaptureOverride(0f, float.NaN);   // calme pendant le montage : atlas à 1 pose
			GD.Print($"[BancVent] rampe {r} s · ×{CurrentZoom} · attente du repos du montage.");
			ulong t0 = Time.GetTicksUsec();
			AttendreReposVent(t0);
		}

		private void AttendreReposVent(ulong t0)
		{
			double ecoule = (Time.GetTicksUsec() - t0) / 1e6;
			bool pret = ecoule >= BvReposMinSec && BakeQueue.AuRepos;
			if (!pret && ecoule < BvReposMaxSec)
			{
				GetTree().CreateTimer(0.25).Timeout += () => AttendreReposVent(t0);
				return;
			}
			GD.Print(pret ? $"[BancVent] repos atteint en {ecoule:F1} s, départ."
				: $"[BancVent] ⚠️ pas de repos après {BvReposMaxSec:F0} s : départ quand même (mesure contaminée).");
			var vis = new List<PlantRenderer>();
			foreach (var p in BakeQueue.All) if (p.IsVisibleInTree()) vis.Add(p);
			_bvPlantes = vis.ToArray();
			int n = _bvPlantes.Length;
			_bvAffPrec = new int[n]; _bvDemPrec = new int[n]; _bvDemMax = new int[n];
			_bvSautAff = new int[n]; _bvSautOnde = new int[n]; _bvSautAtlas = new int[n];
			for (int i = 0; i < n; i++)
			{
				_bvAffPrec[i] = _bvPlantes[i].PoseAffichee;
				_bvDemPrec[i] = _bvPlantes[i].PoseDemandee;
			}
			_bvCourbe.AppendLine("  t_s   force  pose_dem  pose_aff  figées%  sauts_aff  fps");
			_bvT0Us = Time.GetTicksUsec();
			GetTree().ProcessFrame += AvancerBancVent;
		}

		// Chaque image : (1) mesurer l'état dessiné, (2) appliquer la consigne du scénario.
		private void AvancerBancVent()
		{
			double t = (Time.GetTicksUsec() - _bvT0Us) / 1e6;
			MesurerVent(t);
			if (t >= _bvFin) { TerminerBancVent(); return; }
			// Étape courante (les étapes sont triées par instant de début).
			int e = _bvEtape;
			while (e + 1 < _bvEtapes.Count && t >= _bvEtapes[e + 1].T) e++;
			var et = _bvEtapes[e];
			double tFin = e + 1 < _bvEtapes.Count ? _bvEtapes[e + 1].T : _bvFin;
			float u = et.F0 == et.F1 ? 0f : (float)((t - et.T) / (tFin - et.T));
			float f = Mathf.Lerp(et.F0, et.F1, Mathf.Clamp(u, 0f, 1f));
			if (e != _bvEtape)
			{
				_bvEtape = e;
				if (e > 0)   // l'état « calme » initial n'est pas un événement
				{
					_bvCourant = new BvEvenement { Nom = et.Nom, T = et.T, Forcit = et.F1 > _bvConsigne };
					_bvEvts.Add(_bvCourant);
				}
			}
			// FENÊTRE MÉTÉO ② : consigne LISSÉE, comme le vent du jeu (SetWind) — on compare la cible.
			if (f != _bvConsigne) { _bvConsigne = f; WindWave.SetCaptureOverride(f, float.NaN, lisser: true); }
		}

		private void MesurerVent(double t)
		{
			int vis = 0, sautsAff = 0, figees = 0, id = _bvEvts.Count;
			var ev = _bvCourant;
			bool fen = ev != null && t - ev.T <= BvFenetreSec;
			long sDem = 0, sAff = 0;
			for (int i = 0; i < _bvPlantes.Length; i++)
			{
				var p = _bvPlantes[i];
				if (!GodotObject.IsInstanceValid(p) || !p.IsVisibleInTree()) continue;
				vis++;
				int dem = p.PoseDemandee, aff = p.PoseAffichee;
				sDem += dem; sAff += aff;
				if (dem > _bvDemMax[i]) _bvDemMax[i] = dem;
				if (aff < dem) figees++;
				bool sa = System.Math.Abs(aff - _bvAffPrec[i]) > 1;
				bool so = System.Math.Abs(dem - _bvDemPrec[i]) > 1;
				_bvAffPrec[i] = aff; _bvDemPrec[i] = dem;
				if (sa) sautsAff++;
				if (!fen) continue;
				// Plantes DISTINCTES de la 1ʳᵉ seconde : marquées du n° d'événement (1, 2, …).
				if (sa && _bvSautAff[i] != id) { _bvSautAff[i] = id; ev.SautsAff++; }
				if (so && _bvSautOnde[i] != id) { _bvSautOnde[i] = id; ev.SautsOnde++; }
				if (sa && !so && _bvSautAtlas[i] != id) { _bvSautAtlas[i] = id; ev.SautsAtlas++; }
			}
			double dt = t - _bvTPrec;
			_bvTPrec = t;
			_bvTrImages++;
			_bvTrSauts += sautsAff;
			float partFigees = vis > 0 ? figees / (float)vis : 0f;
			NoterEvenementVent(t, dt, vis, partFigees);
			if (t - _bvEchantT < BvEchantSec) return;
			double fps = _bvTrImages / System.Math.Max(t - _bvEchantT, 1e-6);
			_bvCourbe.AppendLine($"  {t,5:F2}  {WindWave.Force,5:F2}  {(vis > 0 ? sDem / (double)vis : 0),8:F2}  "
				+ $"{(vis > 0 ? sAff / (double)vis : 0),8:F2}  {100f * partFigees,7:F1}  {_bvTrSauts,9}  {fps,4:F1}");
			_bvEchantT = t;
			_bvTrImages = _bvTrSauts = 0;
		}

		// Événement courant : images de la 1ʳᵉ seconde, pic et durée des figées, instant du rattrapage.
		private void NoterEvenementVent(double t, double dt, int vis, float partFigees)
		{
			var ev = _bvCourant;
			if (ev == null) return;
			double depuis = t - ev.T;
			if (depuis <= BvFenetreSec) { ev.Images++; ev.Visibles = System.Math.Max(ev.Visibles, vis); }
			if (partFigees > ev.PicFigees) ev.PicFigees = partFigees;
			if (partFigees > BvSeuilFigees) ev.SecAuDessus += dt;
			if (ev.Rattrapage < 0 && partFigees == 0f && depuis > 0) ev.Rattrapage = depuis;
		}

		private void TerminerBancVent()
		{
			GetTree().ProcessFrame -= AvancerBancVent;
			var sb = new StringBuilder();
			sb.AppendLine($"=== Banc du vent ×{CurrentZoom} · monde « {_configLancee} » seed {Seed} · "
				+ $"{_bvPlantes.Length} plantes visibles · seuils : saut > 1 cran, figées > {100 * BvSeuilFigees:F0} % ===");
			sb.AppendLine("  événement          F_avant→  vis  img/1s  fps/1s  sauts_aff  sauts_onde  sauts_atlas  "
				+ "pic_figées  s_>seuil  rattrapage_s");
			foreach (var ev in _bvEvts)
			{
				string ratt = ev.Rattrapage < 0 ? "jamais" : $"{ev.Rattrapage:F2}";
				sb.AppendLine($"  {ev.Nom,-18} {(ev.Forcit ? "forcit " : "faiblit")}  {ev.Visibles,4}  {ev.Images,6}  "
					+ $"{ev.Images / BvFenetreSec,6:F1}  {Pct(ev.SautsAff, ev.Visibles),9}  {Pct(ev.SautsOnde, ev.Visibles),10}  "
					+ $"{Pct(ev.SautsAtlas, ev.Visibles),11}  {100f * ev.PicFigees,9:F1}%  {ev.SecAuDessus,8:F2}  {ratt,12}");
			}
			// Diagnostic : pose la plus couchée demandée sur tout le banc (force max 1,0), et ce qui
			// la borne — l'abri local (clé `abri` du snapshot) et la raideur du port.
			var histo = new int[PlantRenderer.MaxPoses];
			double sAbri = 0, sRaid = 0;
			for (int i = 0; i < _bvPlantes.Length; i++)
			{
				histo[_bvDemMax[i]]++;
				if (!GodotObject.IsInstanceValid(_bvPlantes[i])) continue;
				sAbri += _bvPlantes[i].AbriVent;
				sRaid += _bvPlantes[i].RaideurVent;
			}
			int nb = System.Math.Max(_bvPlantes.Length, 1);
			sb.AppendLine($"  pose max demandée sur le banc (plantes par pose 0..7) : {string.Join(" ", histo)} · "
				+ $"abri moyen {sAbri / nb:F2} · raideur moyenne {sRaid / nb:F2}");
			sb.AppendLine("--- suivi (pose moyenne des plantes visibles, 0..7) ---");
			sb.Append(_bvCourbe);
			GD.Print("[BancVent] DEBUT\n" + sb + "[BancVent] FIN");
			GetTree().Quit();
		}

		private static string Pct(int n, int sur) => sur > 0 ? $"{n} ({100.0 * n / sur:F1}%)" : "—";
	}
}
