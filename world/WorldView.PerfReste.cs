// SYMBIOSE — WorldView.PerfReste.cs (partial de WorldView, sprint RAPPORT DES GELS ③, D154 D3-D4)
// VENTILER LE « RESTE ». Le rapport C appelle « reste » ce qu'aucun chrono ne voit :
// image − postes CPU − GC − rendu CPU. Il atteignait 955 ms à 4 s sur les pires images [PC].
// On le coupe en trois morceaux mesurés + un résidu :
//  • attente pont a  = temps où le FIL PRINCIPAL est bloqué dans un appel synchrone au pont
//                      (verrou tenu par un step en vol + aller-retour + parse —
//                      core/SimBridge.Chronos.cs) ;
//  • hors _Process b = temps mural ENTRE la fin d'un _Process de WorldView et le début du
//                      suivant, MOINS ce qui y est déjà attribué (postes CPU qui y tombent,
//                      comme les _Draw ; appels au pont faits depuis les entrées ; rendu CPU
//                      mesuré par Godot). Reste : entrées, autres nœuds, attente pilote/vsync ;
//  • inexpliqué c    = reste − a − b : du temps DANS notre _Process que nul poste ne couvre ;
//  • CPU d / mur e   = temps CPU consommé par le processus Godot (tous ses threads) pendant
//                      l'intervalle, à côté de sa durée murale : CPU ≪ mur → on ATTEND
//                      (pont, pilote, CPU volé) ; CPU ≈ mur → on CALCULE.
//
// 📖 Pédagogie (côté embarqué) : mêmes « compteurs cumulés + photo aux bornes » que les postes
// (PerfPostes) — un compteur ne fait que monter ; le delta entre deux photos décrit exactement
// l'intervalle, quelle que soit sa longueur (image ou fenêtre ~1 s). Zéro allocation par image
// (struct). La pause GC, si elle tombe hors _Process, est déjà retirée du reste ET comptée
// dans b : c peut alors devenir légèrement négatif — on l'affiche tel quel, jamais corrigé.
// Le CPU du processus (`Process.TotalProcessorTime`) relit /proc sous Linux : on ne le lit
// qu'aux bornes de fenêtre (~1/s) et, au banc E seulement, à chaque image ; le coût de la
// dernière lecture est affiché pour que le ④ tranche.

using Godot;
using System.Diagnostics;
using System.Globalization;

namespace Symbiose
{
	public partial class WorldView
	{
		/// <summary>Compteurs cumulés du reste (ms) ; un delta = un intervalle.</summary>
		private struct ChronosReste
		{
			public double HorsMs, HorsAttribMs, PontMs, VerrouMs;

			public readonly ChronosReste Moins(ChronosReste o) => new()
			{
				HorsMs = HorsMs - o.HorsMs, HorsAttribMs = HorsAttribMs - o.HorsAttribMs,
				PontMs = PontMs - o.PontMs, VerrouMs = VerrouMs - o.VerrouMs,
			};
		}

		// Cumuls du hors _Process, et photo prise à la fin du dernier _Process (0 = aucun).
		private double _rsHorsMs, _rsHorsAttribMs;
		private ulong _rsFinUs;
		private double _rsFinPostesMs, _rsFinPontMs;
		// CPU du processus : instance gardée (pas une allocation par lecture d'objet Process).
		private Process _rsProc;
		private double _rsCpuLectureUs = -1;   // coût de la dernière lecture (µs)

		private double PontPrincipalMs => _bridge?.PrincipalTotalMs ?? 0;

		private ChronosReste LireReste() => new()
		{
			HorsMs = _rsHorsMs, HorsAttribMs = _rsHorsAttribMs,
			PontMs = PontPrincipalMs, VerrouMs = _bridge?.PrincipalVerrouMs ?? 0,
		};

		/// <summary>Début du _Process : l'intervalle depuis la fin du précédent est « hors
		/// _Process » ; ce que postes et pont y ont mesuré est déjà attribué.</summary>
		private void DebutProcessChrono()
		{
			ulong now = Time.GetTicksUsec();
			if (_rsFinUs == 0) return;
			_rsHorsMs += (now - _rsFinUs) / 1000.0;
			// Un PerfPostes.Reset() (ouverture du banc E) entre-temps rend un delta négatif : borné à 0.
			_rsHorsAttribMs += System.Math.Max(0, PerfPostes.TotalMs() - _rsFinPostesMs)
				+ System.Math.Max(0, PontPrincipalMs - _rsFinPontMs);
		}

		private void FinProcessChrono()
		{
			_rsFinUs = Time.GetTicksUsec();
			_rsFinPostesMs = PerfPostes.TotalMs();
			_rsFinPontMs = PontPrincipalMs;
		}

		/// <summary>Temps CPU cumulé du processus Godot (ms, tous threads).</summary>
		private double CpuProcessusMs()
		{
			long t0 = Stopwatch.GetTimestamp();
			_rsProc ??= Process.GetCurrentProcess();
			double ms = _rsProc.TotalProcessorTime.TotalMilliseconds;
			_rsCpuLectureUs = (Stopwatch.GetTimestamp() - t0) * 1e6 / Stopwatch.Frequency;
			return ms;
		}

		/// <summary>« reste r = attente pont a (verrou v) · hors _Process b · inexpliqué c »
		/// en ms PAR IMAGE sur `n` images ; + « CPU d / mur e ms » sur l'intervalle si cpuMs ≥ 0.
		/// `renduCpuMs` = rendu CPU mesuré sur l'intervalle (déjà hors du reste, retiré de b).</summary>
		private static string VentilerReste(double reste, ChronosReste d, double renduCpuMs,
			bool renduMesure, int n, double cpuMs, double murMs)
		{
			var ci = CultureInfo.InvariantCulture;
			double a = d.PontMs / n, v = d.VerrouMs / n;
			double b = System.Math.Max(0, d.HorsMs - d.HorsAttribMs - (renduMesure ? renduCpuMs : 0)) / n;
			string s = string.Create(ci,
				$"reste {reste:F1} = attente pont {a:F1} (verrou {v:F1}) · hors _Process {b:F1}"
				+ $"{(renduMesure ? "" : " (rendu inclus)")} · inexpliqué {reste - a - b:F1} ms/image");
			if (cpuMs >= 0) s += string.Create(ci, $" · CPU {cpuMs:F0} / mur {murMs:F0} ms");
			return s;
		}

		/// <summary>Ligne de session du rapport C : le pont vu du fil principal.</summary>
		private string LignePontPrincipal()
		{
			if (_bridge == null) return "pont depuis le fil principal : —";
			var ci = CultureInfo.InvariantCulture;
			string lecture = _rsCpuLectureUs < 0 ? "—" : string.Create(ci, $"{_rsCpuLectureUs:F0} µs");
			return string.Create(ci,
				$"pont depuis le fil principal (cumul session) : {_bridge.AppelsPrincipal} appels · "
				+ $"verrou {_bridge.PrincipalVerrouMs:F0} ms · aller-retour {_bridge.PrincipalAllerRetourMs:F0} ms · "
				+ $"parse {_bridge.PrincipalParseMs:F0} ms · lecture CPU processus {lecture}");
		}
	}
}
