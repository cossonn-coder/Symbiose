// SYMBIOSE — WorldView.PerfReport.cs (partial de WorldView, résorption D68)
// Le RAPPORT PERF ENRICHI copié au presse-papier (touche C). Extrait de
// WorldView.Hud.cs le 2026-07-09 (garde-fou taille : le Hud dépassait la
// bande) — un fichier = un concept. Ici : sérialiser en texte collable les
// métriques live du client PUIS le rapport serveur (pires ticks + état
// courant, répartition par tuile/espèce/segments). Aucun changement de
// comportement : simple déplacement (C# résout par type, partial même classe).
// RAPPORT PERF ② (D147, 2026-12-03) : recentré — fenêtre d'un an, pires ticks PROPRES
// (détail) puis CONTAMINÉS (une ligne), rendu par palier, précuisson par famille ; espèces
// compressées en 3 dominantes ; la chronique part sur Maj+C (CopierChronique).

using Godot;
using System.Text;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		// Touche C (demande Nico) : copie un RAPPORT PERF ENRICHI dans le presse-
		// papier système — les métriques live du client, PUIS le rapport serveur
		// (top-K pires ticks + état courant, répartition par tuile/espèce/segments).
		// L'appel `PerfReport()` est SYNCHRONE : sûr même si une Task step/fields est
		// en vol grâce au verrou d'I/O de SimBridge (le bug de pont qu'on vient de
		// corriger). But : coller les chiffres ici, sans les retaper à la main.
		private void CopyPerfReport() => CopierRapport(ConstruireRapportPerf(null));

		// --capture-rapport=<s> (banc VM, RAPPORT PERF ②) : s secondes de jeu après le
		// montage, imprime le texte du rapport C dans le journal (pas de presse-papier sous
		// Xvfb). Sert à contrôler sur la VM les paliers listés et la somme des familles.
		private static readonly float CaptureRapport = ParseFloat(ArgCapture("rapport"));

		// --capture-paliers=SEC:Z1,Z2,… (RETOURS F5 SPLATS ①) : PARCOURS de paliers au même
		// centre (ex. 20:4,8,16,32,1), SEC secondes chacun, puis rapport C au journal et sortie.
		// Sert à relever la précuisson par palier × famille et la latence d'arrivée (D146 s, t).
		// À lancer SANS Movie Maker (temps réel) : les durées mesurées sont murales.
		private static readonly string CaptureParcours = ArgCapture("paliers");

		private void LancerCaptureRapport()
		{
			if (!float.IsNaN(CaptureRapport))
				GetTree().CreateTimer(CaptureRapport).Timeout += () =>
					GD.Print("[RapportC]\n" + ConstruireRapportPerf(null) + "[/RapportC]");
			if (CaptureParcours == null || _camera == null) return;
			AllumerMesureRenduBanc();   // cause de la pire fenêtre : rendu mesuré (CUISSON CADRÉE ①)
			string[] parts = CaptureParcours.Split(':');
			float sec = ParseFloat(parts[0]);
			var suite = new System.Collections.Generic.List<int>();
			foreach (string z in parts[1].Split(','))
			{
				int i = System.Array.IndexOf(ZoomSteps, ParseFloat(z));
				if (i >= 0) suite.Add(i);
			}
			GD.Print($"[Parcours] {suite.Count} paliers, {sec} s chacun.");
			EtapeParcours(suite, 0, sec);
		}

		private void EtapeParcours(System.Collections.Generic.List<int> suite, int k, float sec)
		{
			if (k >= suite.Count)
			{
				GD.Print("[RapportC]\n" + ConstruireRapportPerf(null) + "[/RapportC]");
				GetTree().Quit();
				return;
			}
			PoserCamera(suite[k], _camera.Position);
			GD.Print($"[Parcours] ×{ZoomSteps[suite[k]]}");
			GetTree().CreateTimer(sec).Timeout += () => EtapeParcours(suite, k + 1, sec);
		}

		// Le texte du rapport. `blocBanc` (banc d'étalonnage, touche E — PERF VUE ①)
		// s'insère juste sous l'en-tête : distribution des images + postes CPU.
		private string ConstruireRapportPerf(string blocBanc)
		{
			var sb = new StringBuilder();
			sb.AppendLine($"=== Rapport perf Symbiose — {_season} an {_year} "
				+ $"semaine {_weekInSeason}/13 ===");
			// Machine (VM ou PC de Nico ?) — les FPS ne se comparent qu'à machine égale.
			sb.AppendLine($"[machine] {OS.GetName()} · {OS.GetProcessorName()} "
				+ $"({OS.GetProcessorCount()} threads) · GPU {RenderingServer.GetVideoAdapterName()} "
				+ $"· pilote {RenderingServer.GetCurrentRenderingDriverName()} "
				+ $"· {(CaptureActive ? "banc (arguments de capture)" : "F5")}");
			// Moteur lancé par le pont (FLUIDITÉ PC ①) : le tick ne se compare qu'à
			// interpréteur égal (la VM et le PC n'ont pas forcément le même Python).
			sb.AppendLine($"[moteur] lancé par « {_bridge?.Lanceur ?? "?"} » · pont {_bridge?.EngineVersion ?? "?"} "
				+ $"· {_bridge?.Interpreteur ?? "?"}");
			if (blocBanc != null) sb.Append(blocBanc);
			// Rapport serveur lu D'ABORD (RAPPORT DES GELS ③) : son `emission` ventile le tick
			// client ci-dessous. Un step en vol fait attendre cet appel (verrou du pont).
			bool stepEnVol = _pendingStep != null;
			var rep = _bridge?.PerfReport();
			// Ligne CLIENT (ce que la vue mesure : pipe+parse inclus).
			string tick = _lastTickMs < 0 ? "—" : $"{_lastTickMs:F0} ms";
			string cad = _lastWeekGapSec <= 0 ? "—"
				: $"{_lastWeekGapSec:F1} s/sem ({7.0 / _lastWeekGapSec:F1} j/s)";
			sb.AppendLine($"[client] FPS {Engine.GetFramesPerSecond():F0} · tick {tick} "
				+ $"· cadence {cad}");
			sb.AppendLine($"  {LigneTickVentile(rep, stepEnVol)}");
			sb.AppendLine($"  {LignePontPrincipal()}");   // WorldView.PerfReste.cs
			sb.AppendLine($"  plantes {_plantNodes.Count} (+{_nPousses} pousses) · "
				+ $"segments {_nSegments} · "
				+ $"vie macro {(_macroLife == null ? "—" : $"{_macroLife.Count} entrées dont {_macroLife.CountMourantes} mourantes, {(_macroLife.IsVisibleInTree() ? "AFFICHÉE" : "MASQUÉE")}")} · "
				+ $"butineurs {(_foragerLayer == null ? "—" : _foragerLayer.Count.ToString())} · "
				+ $"ombres {(ShadowsOn ? "ON" : "OFF")} · zoom ×{ZoomSteps[_zoomIndex]}");
			// Bascules de cadence : la même scène coûte autre chose en turbo qu'à 60 s/sem.
			float spw = DebugSecondsPerWeek > 0f ? DebugSecondsPerWeek : SecondsPerWeek;
			sb.AppendLine($"  cadence : phase {_phase} · mode {_simMode} · "
				+ $"{(_simMode == SimMode.Turbo ? "turbo" : $"{spw:F0} s/semaine")} · "
				+ $"monde « {_configLancee} » seed {Seed} · semaine moteur {SemaineMoteur}");
			sb.AppendLine($"  {LigneAutomate()}");   // WorldView.Etalonnage.cs
			// Ligne SERVEUR (tick moteur pur, cf. banc perf).
			string srvTick = _srvMsTick < 0 ? "—" : $"{_srvMsTick:F1} ms";
			sb.AppendLine($"[serveur] tick moteur {srvTick} · N plantes "
				+ $"{(_srvNPlants < 0 ? "—" : _srvNPlants.ToString())} · "
				+ $"RSS {(_srvRssMo < 0 ? "—" : $"{_srvRssMo:F0} Mo")}");
			sb.AppendLine($"[{LignePerfRendu()}]");   // envois GPU (PerfMesure.cs)

			// Rapport serveur (pont ≥ 0.6.27, D147 : propres / contaminés / fenêtre d'un an).
			// Une clé absente (pont plus ancien) → son bloc est omis, rien ne casse.
			if (rep == null)
				sb.AppendLine("\n(rapport serveur indisponible — moteur muet)");
			else
			{
				if (rep.ContainsKey("fenetre")) AppendFenetre(sb, rep["fenetre"].AsGodotDictionary());
				if (rep.ContainsKey("propres"))
				{
					sb.AppendLine("--- pires ticks PROPRES ---");
					var propres = rep["propres"].AsGodotArray();
					if (propres.Count == 0) sb.AppendLine("  (aucun tick propre enregistré)");
					foreach (var wv in propres) AppendDump(sb, wv.AsGodotDictionary());
				}
				if (rep.ContainsKey("contamines"))
				{
					sb.AppendLine("--- pires ticks CONTAMINÉS (machine occupée : ne disent rien du moteur) ---");
					var sales = rep["contamines"].AsGodotArray();
					if (sales.Count == 0) sb.AppendLine("  (aucun)");
					foreach (var wv in sales) AppendContamine(sb, wv.AsGodotDictionary());
				}
			}
			EcrirePaliers(sb);                  // rendu par palier visité (PerfPaliers.cs, R6)
			PrecuissonFamilles.Ecrire(sb);      // précuisson par famille (visuals/, R7)
			if (rep != null)
			{
				sb.AppendLine("--- état courant ---");
				AppendDump(sb, rep["current"].AsGodotDictionary());
				if (rep.ContainsKey("annees")) AppendAnnees(sb, rep["annees"].AsGodotArray());
			}
			// La chronique des espèces n'est PLUS ici (R5) : elle a sa propre copie, Maj+C.
			return sb.ToString();
		}

		// Maj+C (D147 R5) : la CHRONIQUE DES ESPÈCES (D127, pont ≥ 0.6.10), copie séparée du
		// rapport perf — deux usages, deux copies. Le texte est composé côté Python
		// (tools/simserver/chronique.py) et recopié TEL QUEL : la vue ne recalcule rien.
		private void CopierChronique()
		{
			var rep = _bridge?.PerfReport();
			string texte = rep != null && rep.ContainsKey("chronique")
				? "--- chronique des espèces ---\n" + rep["chronique"].AsGodotDictionary()["texte"].AsString()
				: "(chronique indisponible — moteur muet ou pont < 0.6.10)";
			CopierRapport(texte, "chronique des espèces copiée (presse-papier)");
		}

		private void CopierRapport(string texte, string message = "rapport perf copié (presse-papier)")
		{
			DisplayServer.ClipboardSet(texte);
			GD.Print($"[WorldView] {message} ({texte.Length} caractères).");
			// Flash de la 2e ligne HUD comme accusé visuel (réutilise le tween).
			if (_actionLabel != null)
			{
				_lastActionMsg = message;
				UpdateActionHud();
			}
		}

		// Tick client VENTILÉ (D154 D5) : tick = moteur + sérialisation (snapshot + JSON) +
		// transport + parse + vue. moteur = `ms_tick` lu dans la réponse du dernier StepWeek ; sérialisation
		// = `perf_report.emission` (dernier step ÉMIS, pont ≥ 0.6.34) ; pipe/parse/octets = chronos
		// du dernier StepWeek (SimBridge). transport = pipe − moteur − sérialisation ; vue = tick −
		// pipe − parse (lecture des plantes sur le thread du pool + attente du _Process suivant).
		// Un step en vol pendant le rapport peut décaler l'appariement d'une semaine : signalé.
		private string LigneTickVentile(Godot.Collections.Dictionary rep, bool stepEnVol)
		{
			if (_lastTickMs < 0 || _bridge == null) return "tick ventilé : — (aucun step encore)";
			double pipe = _bridge.StepPipeMs, parse = _bridge.StepParseMs;
			// moteur = `ms_tick` de la MÊME réponse que pipe/parse (④ : celui du snapshot appliqué
			// pouvait dater d'un step plus ancien → transport négatif).
			double moteur = System.Math.Max(0, _bridge.StepMoteurMs);
			double snap = -1, json = -1;
			if (rep != null && rep.ContainsKey("emission"))
			{
				var em = rep["emission"].AsGodotDictionary();
				if (em["ms_snapshot"].VariantType != Variant.Type.Nil) snap = em["ms_snapshot"].AsDouble();
				if (em["ms_json"].VariantType != Variant.Type.Nil) json = em["ms_json"].AsDouble();
			}
			var ci = System.Globalization.CultureInfo.InvariantCulture;
			string ser = snap < 0 || json < 0 ? "sérialisation — (pont < 0.6.34)"
				: string.Create(ci, $"sérialisation {snap + json:F0} (snapshot {snap:F0} + JSON {json:F0})");
			double transport = pipe - moteur - System.Math.Max(0, snap) - System.Math.Max(0, json);
			return string.Create(ci, $"tick {_lastTickMs:F0} ms = moteur {moteur:F0} + {ser} + transport {transport:F0} ")
				+ string.Create(ci, $"+ parse {parse:F0} (octets {_bridge.StepOctets}) + vue {_lastTickMs - pipe - parse:F0} ms")
				+ (stepEnVol ? " [step en vol au rapport : appariement à ±1 semaine]" : "");
		}

		// Met en forme UN dump diagnostique (pire tick ou état courant) : ligne de
		// compteurs + répartition par tuile + par espèce. Format lisible, pensé pour
		// être collé tel quel dans un rapport ou un message.
		private static void AppendDump(StringBuilder sb, GDict d)
		{
			string rss = d["rss_mo"].VariantType == Variant.Type.Nil
				? "—" : $"{d["rss_mo"].AsDouble():F0} Mo";
			sb.AppendLine($"  s{d["week"].AsInt32()} (an {d["year"].AsInt32()}) : "
				+ $"{d["ms_tick"].AsDouble():F1} ms · {d["n_plants"].AsInt32()} pl · "
				+ $"{d["n_segments"].AsInt32()} seg · RSS {rss}");
			// Par tuile : id plants/segments.
			var pt = d["par_tuile"].AsGodotDictionary();
			var tuiles = new StringBuilder();
			foreach (var kv in pt)
			{
				var v = kv.Value.AsGodotDictionary();
				tuiles.Append($"{kv.Key.AsString()} {v["plants"].AsInt32()}/"
					+ $"{v["segments"].AsInt32()}  ");
			}
			// Espèces COMPRESSÉES (D147 R4) : les 3 dominantes [[nom, n]] + le nombre d'espèces.
			string dominantes = "";
			if (d.ContainsKey("dominantes"))
			{
				var especes = new StringBuilder();
				foreach (var e in d["dominantes"].AsGodotArray())
				{
					var paire = e.AsGodotArray();
					especes.Append($"{paire[0].AsString()}×{paire[1].AsInt32()} ");
				}
				dominantes = $"   · dominantes : {especes.ToString().TrimEnd()} ({d["n_especes"].AsInt32()} espèces)";
			}
			sb.AppendLine($"    tuiles (pl/seg) : {tuiles.ToString().TrimEnd()}{dominantes}");
			if (d.ContainsKey("sonde") && d["sonde"].VariantType != Variant.Type.Nil)
				AppendSonde(sb, d, d["sonde"].AsGodotDictionary());
		}

		// Les 52 derniers ticks (un an de jeu, D147 R3) : la tendance récente que les pires
		// ticks ne montrent pas. Médiane et p95 calculés côté serveur (perf_fenetre.py).
		private static void AppendFenetre(StringBuilder sb, GDict f)
		{
			var toutes = f["toutes"].AsGodotDictionary();
			var propres = f["propres"].AsGodotDictionary();
			sb.AppendLine($"--- ticks ({toutes["n"].AsInt32()} dernières semaines, fenêtre de {f["taille"].AsInt32()}) ---");
			sb.AppendLine($"  médiane {Ms(toutes["mediane_ms"])} · p95 {Ms(toutes["p95_ms"])} "
				+ $"· propres ({propres["n"].AsInt32()}) : médiane {Ms(propres["mediane_ms"])} · p95 {Ms(propres["p95_ms"])} "
				+ $"· contaminés {f["contamines"].AsInt32()}/{toutes["n"].AsInt32()}");
		}

		private static string Ms(Variant v) => v.VariantType == Variant.Type.Nil ? "—" : $"{v.AsDouble():F0} ms";

		// Un tick CONTAMINÉ en une ligne (D147 R2) : il dit qui occupait la machine, pas ce que
		// coûte le moteur — le détail des phases n'y servirait à rien. Coupable = la plus grosse
		// des colonnes CPU Godot / autres processus (relevé machine de la sonde).
		private static void AppendContamine(StringBuilder sb, GDict d)
		{
			double ms = d["ms_tick"].AsDouble();
			string ligne = $"  s{d["week"].AsInt32()} (an {d["year"].AsInt32()}) : {ms:F0} ms";
			GDict s = d.ContainsKey("sonde") && d["sonde"].VariantType != Variant.Type.Nil
				? d["sonde"].AsGodotDictionary() : null;
			if (s != null && ms > 0)
				ligne += $" · attente {100.0 * (ms - s["cpu_ms"].AsDouble()) / ms:F0} %";
			if (s != null && s.ContainsKey("machine") && s["machine"].VariantType != Variant.Type.Nil)
			{
				var m = s["machine"].AsGodotDictionary();
				int autres = m["autres_ms"].AsInt32();
				int godot = m["godot_ms"].VariantType == Variant.Type.Nil ? -1 : m["godot_ms"].AsInt32();
				ligne += $" · charge {m["charge_pct"].AsInt32()} % · coupable : "
					+ (godot > autres ? $"Godot {godot} ms" : $"autres processus {autres} ms");
			}
			else ligne += " · charge — (pas de relevé machine)";
			sb.AppendLine(ligne);
		}

		// Ce que la sonde a vu pendant ce tick (tools/simserver/perf_tick.py). L'attente
		// est le temps où le moteur ne calculait pas : c'est elle qui sépare une cause
		// dans la simulation d'une machine occupée ou endormie.
		private static void AppendSonde(StringBuilder sb, GDict d, GDict s)
		{
			double attente = d["ms_tick"].AsDouble() - s["cpu_ms"].AsDouble();
			string defauts = s["defauts_page"].VariantType == Variant.Type.Nil
				? "—" : s["defauts_page"].AsInt32().ToString();
			sb.AppendLine($"    contexte : {d["saison"].AsString()} · {d["meteo"].AsString()} "
				+ $"· {d["temperature"].AsDouble():F1} °C · à {s["heure"].AsString()}");
			sb.AppendLine($"    temps : CPU {s["cpu_ms"].AsDouble():F0} ms · attente {attente:F0} ms "
				+ $"· GC {s["gc_ms"].AsDouble():F0} ms ({s["gc_passes"].AsInt32()} passes, "
				+ $"{s["gc_gen2"].AsInt32()} complètes) · défauts de page {defauts} "
				+ $"· échantillons {s["echantillons"].AsInt32()}/{s["attendus"].AsInt32()}");
			AppendMachine(sb, s);
			sb.AppendLine($"    phases : {Classement(s["phases"].AsGodotArray())}");
			sb.AppendLine($"    feuilles : {Classement(s["feuilles"].AsGodotArray())}");
		}

		// Qui occupait le processeur pendant le tick (D127, `charge_machine.py`) : charge
		// de toute la machine, puis CPU de Godot et des autres processus, en ms-cœur.
		// Charge proche de 100 % avec une grosse attente → le moteur, en BelowNormal,
		// cédait sa place ; la colonne la plus lourde nomme le coupable.
		private static void AppendMachine(StringBuilder sb, GDict s)
		{
			if (!s.ContainsKey("machine") || s["machine"].VariantType == Variant.Type.Nil)
				return;
			var m = s["machine"].AsGodotDictionary();
			string godot = m["godot_ms"].VariantType == Variant.Type.Nil
				? "—" : $"{m["godot_ms"].AsInt32()} ms";
			sb.AppendLine($"    machine : charge {m["charge_pct"].AsInt32()} % sur {m["coeurs"].AsInt32()} cœurs "
				+ $"· CPU Godot {godot} · autres processus {m["autres_ms"].AsInt32()} ms");
		}

		private static string Classement(Godot.Collections.Array lignes)
		{
			var texte = new StringBuilder();
			foreach (var l in lignes)
			{
				var paire = l.AsGodotArray();
				texte.Append($"{paire[0].AsString()} {paire[1].AsInt32()} %  ");
			}
			return texte.Length == 0 ? "—" : texte.ToString().TrimEnd();
		}

		// Une ligne par an, relevée à la même date : la tendance que les pires ticks
		// ne peuvent pas montrer (tools/simserver/perf_annees.py).
		private static void AppendAnnees(StringBuilder sb, Godot.Collections.Array annees)
		{
			sb.AppendLine("--- bilan par an (dernière semaine de l'année) ---");
			foreach (var av in annees)
			{
				var a = av.AsGodotDictionary();
				var top = new StringBuilder();
				foreach (var t in a["top"].AsGodotArray())
				{
					var paire = t.AsGodotArray();
					top.Append($"{paire[0].AsString()}×{paire[1].AsInt32()} ");
				}
				string rss = a["rss_mo"].VariantType == Variant.Type.Nil
					? "—" : $"{a["rss_mo"].AsDouble():F0} Mo";
				string neufs = a["plots_neufs_pct"].VariantType == Variant.Type.Nil
					? "—" : $"{a["plots_neufs_pct"].AsInt32()} %";
				sb.AppendLine($"  an {a["an"].AsInt32()} : tick médian {a["tick_median_ms"].AsDouble():F0} ms "
					+ $"· max {a["tick_max_ms"].AsDouble():F0} ms · total {a["total_s"].AsDouble():F0} s "
					+ $"(CPU {a["cpu_s"].AsDouble():F0} s, GC {a["gc_s"].AsDouble():F0} s) · RSS {rss} "
					+ $"· {a["plantes"].AsInt32()} pl · {a["especes"].AsInt32()} espèces "
					+ $"· {top.ToString().TrimEnd()} · plots dominante {a["dominante_plots"].AsInt32()}, neufs {neufs}");
			}
		}
	}
}
