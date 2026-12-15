// SYMBIOSE — WorldView.PerfPalierCause.cs (partial de WorldView, CUISSON CADRÉE ①, D146 t)
// La CAUSE de la pire fenêtre ~1 s de chaque palier, au rapport C. Le bloc « rendu par palier
// visité » (PerfPaliers.cs) donne un p95 par palier mais pas QUI travaille : ×16/×32 au PC
// montraient p95 ~92 ms [PC, n=1] sans dire si c'est le pinceau CPU (recuire une plante
// entière), le raster GPU d'un grand rectangle ou la création de pages. Ici, pour chaque
// fenêtre ~1 s ouverte par PerfMesure.cs, on prend une PHOTO des compteurs cumulés à
// l'ouverture et à la clôture ; si la fenêtre compte (hors transition) et qu'elle est la plus
// lente de son palier, ses DELTAS sont gardés :
//  • postes CPU (PerfPostes, même méthode de copie/delta que le rapport Z) ;
//  • pause GC .NET (GC.GetTotalPauseDuration) ;
//  • rendu CPU/GPU du serveur de rendu — mesure allumée EN PERMANENCE depuis RAPPORT DES
//    GELS ③ (D154 D2) ; « non mesuré » seulement en repli (voir RenduMesurePermanent) ;
//  • compteurs « GPU » du rapport Z (CompteursGpu : pages créées / resservies / détruites,
//    rendus de page, cuissons, Mpx cuits, mémoire vidéo).
//
// 📖 Pédagogie (côté embarqué) : c'est le même « trigger » que le rapport Z, mais à palier
// FIXE : on ne déclenche pas sur un événement, on garde le PIRE échantillon (un « peak
// hold » d'oscilloscope) de la grandeur « durée moyenne d'image d'une fenêtre ».
// Zéro allocation par image : tableaux préalloués, CompteursGpu est une struct.
//  • RAPPORT DES GELS ③ : le « reste » ventilé (attente pont / hors _Process / inexpliqué,
//    CPU du processus / mur) — WorldView.PerfReste.cs.
// D154 D2 : la mesure du temps de rendu (`ViewportSetMeasureRenderTime`) est allumée pour TOUTE
// la partie. Garde : le ④ mesure son coût ; s'il dépasse 1 ms/image au PC, passer
// `RenduMesurePermanent` à false → repli « allumée 1 s après un changement de palier + après
// une fenêtre déjà lente ».
// ⚠️ Sur la VM, llvmpipe rastérise sur CPU : un « rendu » gonflé n'y prouve rien du GPU du PC.

using Godot;
using System.Diagnostics;
using System.Globalization;
using System.Text;

namespace Symbiose
{
	public partial class WorldView
	{
		private sealed class PireFenetre
		{
			public double Ms = -1;             // durée moyenne d'image de la fenêtre (−1 = aucune)
			public int Images;
			public readonly long[] Postes = new long[PerfPostes.Nombre];   // ticks sur la fenêtre
			public double GcMs, RenduCpuMs, RenduGpuMs;                     // totaux sur la fenêtre
			public bool RenduMesure;
			public CompteursGpu Gpu;                                        // deltas sur la fenêtre
			public ChronosReste Reste;                                      // deltas (PerfReste.cs)
			public double CpuMs, MurMs;                                     // CPU du processus / mur
		}

		// Photo des compteurs à l'ouverture de la fenêtre en cours.
		private readonly long[] _pcPostes0 = new long[PerfPostes.Nombre];
		private readonly long[] _pcPostes1 = new long[PerfPostes.Nombre];
		private double _pcGc0, _pcRenduCpu, _pcRenduGpu;
		private CompteursGpu _pcGpu0;
		private bool _pcRendu;                 // rendu mesuré sur TOUTE la fenêtre
		private ChronosReste _pcReste0;
		private double _pcCpu0;
		// `--capture-paliers` allume la mesure du rendu (banc : son coût n'importe pas).
		private bool _pcRenduBanc;

		// D154 D2 — mesure du rendu permanente ; false = repli (readonly et non const : pas
		// d'avertissement « code inaccessible » sur la branche de repli).
		private static readonly bool RenduMesurePermanent = true;
		private const double RenduRepliSec = 1.0;       // repli : allumée 1 s après un changement de palier
		private const double RenduRepliLenteMs = 33.0;  // repli : … et après une fenêtre plus lente [non calibré]
		private bool _pcRenduAllume;                    // état posé sur les 2 viewports

		private bool RenduMesureActif => _pcRenduAllume;

		// `--capture-rendu-mesure=0` (banc VM, RAPPORT DES GELS ④) : mesure du rendu COUPÉE tout du
		// long (repli compris) — la branche « sans » du relevé A/B de son coût (tools/perf_vm.sh -M).
		private static readonly bool RenduMesureCoupee = ArgCapture("rendu-mesure") == "0";

		private bool RenduMesureVoulu(ulong nowUs) => !RenduMesureCoupee && (
			RenduMesurePermanent || _distMs != null || _pcRenduBanc
			|| nowUs + (ulong)((PalierIgnoreSec - RenduRepliSec) * 1e6) < _ppIgnoreJusqueUs   // < change + 1 s
			|| _pmFrameMs > RenduRepliLenteMs);

		private void PoserMesureRendu(bool on)
		{
			_pcRenduAllume = on;
			RenderingServer.ViewportSetMeasureRenderTime(GetViewport().GetViewportRid(), on);
			RenderingServer.ViewportSetMeasureRenderTime(_worldVp.GetViewportRid(), on);
		}

		/// <summary>Le banc de parcours allume la mesure du temps de rendu (2 viewports).</summary>
		private void AllumerMesureRenduBanc()
		{
			_pcRenduBanc = true;
			PoserMesureRendu(true);
		}

		/// <summary>Ouverture d'une fenêtre ~1 s (PerfMesure.cs) : photo des compteurs.</summary>
		private void OuvrirCause()
		{
			PerfPostes.Copier(_pcPostes0);
			_pcGc0 = GcPauseMs();
			_pcGpu0 = CompteursGpu.Lire();
			_pcRenduCpu = _pcRenduGpu = 0;
			_pcRendu = RenduMesureActif;
			_pcReste0 = LireReste();        // reste ventilé (PerfReste.cs)
			_pcCpu0 = CpuProcessusMs();     // ~1 lecture par seconde
		}

		/// <summary>Une image de la fenêtre : cumule le rendu s'il est mesuré.</summary>
		private void EchantillonCause()
		{
			bool voulu = RenduMesureVoulu(Time.GetTicksUsec());
			if (voulu != _pcRenduAllume) PoserMesureRendu(voulu);   // ne bascule qu'au changement
			if (!RenduMesureActif) { _pcRendu = false; return; }
			Rid w = GetViewport().GetViewportRid(), m = _worldVp.GetViewportRid();
			_pcRenduCpu += RenderingServer.ViewportGetMeasuredRenderTimeCpu(w)
				+ RenderingServer.ViewportGetMeasuredRenderTimeCpu(m);
			_pcRenduGpu += RenderingServer.ViewportGetMeasuredRenderTimeGpu(w)
				+ RenderingServer.ViewportGetMeasuredRenderTimeGpu(m);
		}

		/// <summary>Clôture d'une fenêtre COMPTÉE de son palier : garde-la si c'est la pire.</summary>
		private void ReleverCause(PireFenetre f, double frameMs, int images)
		{
			if (frameMs <= f.Ms) return;
			PerfPostes.Copier(_pcPostes1);
			f.Ms = frameMs;
			f.Images = images;
			// Un PerfPostes.Reset() (ouverture d'un banc) pendant la fenêtre rend un delta
			// négatif : borné à 0 (fenêtre sous-estimée, jamais inventée).
			for (int i = 0; i < PerfPostes.Nombre; i++)
				f.Postes[i] = System.Math.Max(0, _pcPostes1[i] - _pcPostes0[i]);
			f.GcMs = GcPauseMs() - _pcGc0;
			f.RenduMesure = _pcRendu;
			f.RenduCpuMs = _pcRenduCpu;
			f.RenduGpuMs = _pcRenduGpu;
			f.Gpu = CompteursGpu.Lire().Moins(_pcGpu0);
			f.Reste = LireReste().Moins(_pcReste0);
			f.CpuMs = CpuProcessusMs() - _pcCpu0;
			f.MurMs = frameMs * images;
		}

		/// <summary>Ligne « pire fenêtre : … » du rapport C (format PerfPostes.Detail du rapport Z),
		/// tout en ms PAR IMAGE de la fenêtre.</summary>
		private static string LignePireFenetre(PireFenetre f)
		{
			if (f.Ms < 0 || f.Images <= 0) return "pire fenêtre : —";
			var ci = CultureInfo.InvariantCulture;
			int n = f.Images;
			var parImage = new long[PerfPostes.Nombre];
			long somme = 0;
			for (int i = 0; i < parImage.Length; i++) { parImage[i] = f.Postes[i] / n; somme += f.Postes[i]; }
			double postesMs = somme * 1000.0 / Stopwatch.Frequency / n;
			double gc = f.GcMs / n;
			string rendu = f.RenduMesure
				? string.Create(ci, $"rendu CPU {f.RenduCpuMs / n:F1} · GPU {f.RenduGpuMs / n:F1} ms/image (GPU 0 = non mesuré par ce pilote)")
				: "rendu non mesuré (repli : mesure Godot éteinte sur cette fenêtre)";
			double reste = f.Ms - postesMs - gc - (f.RenduMesure ? f.RenduCpuMs / n : 0);
			return string.Create(ci, $"pire fenêtre : image {f.Ms:F1} ms [{n} images] · ")
				+ PerfPostes.Detail(parImage, 0.5) + " (ms/image) · " + rendu
				+ string.Create(ci, $" · GC {gc:F1} ms/image · ")
				+ VentilerReste(reste, f.Reste, f.RenduCpuMs, f.RenduMesure, n, f.CpuMs, f.MurMs)
				+ " · GPU fenêtre : " + f.Gpu.Texte(-1);
		}
	}
}
