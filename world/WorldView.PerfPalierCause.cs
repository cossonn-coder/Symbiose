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
//  • rendu CPU/GPU du serveur de rendu — SEULEMENT si sa mesure est allumée (bancs :
//    distribution, `--capture-paliers`) ; en F5 elle est éteinte → « non mesuré » ;
//  • compteurs « GPU » du rapport Z (CompteursGpu : pages créées / resservies / détruites,
//    rendus de page, cuissons, Mpx cuits, mémoire vidéo).
//
// 📖 Pédagogie (côté embarqué) : c'est le même « trigger » que le rapport Z, mais à palier
// FIXE : on ne déclenche pas sur un événement, on garde le PIRE échantillon (un « peak
// hold » d'oscilloscope) de la grandeur « durée moyenne d'image d'une fenêtre ».
// Zéro allocation par image : tableaux préalloués, CompteursGpu est une struct.
// ⚠️ La mesure du temps de rendu (`ViewportSetMeasureRenderTime`) n'est PAS allumée hors banc :
// son coût en F5 n'a pas été mesuré, on ne l'allume donc pas (kickoff ①, « ne pas deviner »).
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
		}

		// Photo des compteurs à l'ouverture de la fenêtre en cours.
		private readonly long[] _pcPostes0 = new long[PerfPostes.Nombre];
		private readonly long[] _pcPostes1 = new long[PerfPostes.Nombre];
		private double _pcGc0, _pcRenduCpu, _pcRenduGpu;
		private CompteursGpu _pcGpu0;
		private bool _pcRendu;                 // rendu mesuré sur TOUTE la fenêtre
		// `--capture-paliers` allume la mesure du rendu (banc : son coût n'importe pas).
		private bool _pcRenduBanc;

		private bool RenduMesureActif => _distMs != null || _pcRenduBanc;

		/// <summary>Le banc de parcours allume la mesure du temps de rendu (2 viewports).</summary>
		private void AllumerMesureRenduBanc()
		{
			_pcRenduBanc = true;
			RenderingServer.ViewportSetMeasureRenderTime(GetViewport().GetViewportRid(), true);
			RenderingServer.ViewportSetMeasureRenderTime(_worldVp.GetViewportRid(), true);
		}

		/// <summary>Ouverture d'une fenêtre ~1 s (PerfMesure.cs) : photo des compteurs.</summary>
		private void OuvrirCause()
		{
			PerfPostes.Copier(_pcPostes0);
			_pcGc0 = GcPauseMs();
			_pcGpu0 = CompteursGpu.Lire();
			_pcRenduCpu = _pcRenduGpu = 0;
			_pcRendu = RenduMesureActif;
		}

		/// <summary>Une image de la fenêtre : cumule le rendu s'il est mesuré.</summary>
		private void EchantillonCause()
		{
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
				: "rendu non mesuré (mesure Godot éteinte hors banc)";
			double reste = f.Ms - postesMs - gc - (f.RenduMesure ? f.RenduCpuMs / n : 0);
			return string.Create(ci, $"pire fenêtre : image {f.Ms:F1} ms [{n} images] · ")
				+ PerfPostes.Detail(parImage, 0.5) + " (ms/image) · " + rendu
				+ string.Create(ci, $" · GC {gc:F1} ms/image · reste {reste:F1} ms/image")
				+ " · GPU fenêtre : " + f.Gpu.Texte(-1);
		}
	}
}
