// SYMBIOSE — SimBridge.Rapport.cs (partial de SimBridge, sprint RAPPORTS COURTS ③)
// Ce que le pont dit des RAPPORTS : quelle version tourne, le rapport perf (touches C et Z),
// et la partie entière (Maj+C).
//
// 📖 Pédagogie — pourquoi la partie ne passe pas par le Json de Godot :
//  - Godot lit tout nombre JSON comme un flottant : relu puis réécrit, « an 12 » deviendrait
//    « 12.0 », et `tools/comparer_parties.py` afficherait autre chose que la partie. Ici on
//    RECOPIE les octets de Python (`GetRawText`), sans jamais convertir un nombre.
//  - Le brut grossit avec la partie : ~3 Mo pour 160 ans [extrapolé de 25 ans]. System.Text.Json
//    le parcourt sans fabriquer un objet Godot par valeur, et hors du fil qui dessine.

using System.Text.Json;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	/// <summary>Une partie, prête à copier et à ranger. `Resume` et `SousSol` : les deux pages ;
	/// `Detail` : la chronique entière ; `Brut` : le JSON que lit `comparer_parties.py`.</summary>
	public sealed record PartieLue(string Resume, string SousSol, string Detail, string Brut);

	public sealed partial class SimBridge
	{
		/// <summary>« commit 81405934, lancé le 2026-12-30 11:05 » : le code que le moteur a chargé
		/// en mémoire à son démarrage. Des fichiers modifiés et non commités ne s'y voient pas.</summary>
		public string Version { get; private set; } = "commit inconnu";

		private void LireLancement(GDict init)
		{
			if (!init.ContainsKey("lancement")) return;   // pont < 0.6.57
			var l = init["lancement"].AsGodotDictionary();
			Version = $"commit {l["commit"].AsString()}, lancé le {l["date"].AsString()}";
		}

		/// <summary>
		/// Rapport perf (touches C et Z) : pires ticks, fenêtre d'un an, mémoire, état courant.
		/// Lecture seule. `sans_chronique` : la partie entière reste au moteur, ces touches ne
		/// la lisent pas. Bloquant ; le verrou d'I/O rend l'appel sûr même si une Task
		/// step/fields est en vol. Null si pas de moteur.
		/// </summary>
		public GDict PerfReport() =>
			Request(new GDict { ["cmd"] = "perf_report", ["sans_chronique"] = true });

		/// <summary>La partie entière (Maj+C), ou null si le moteur ne répond pas. À appeler HORS
		/// du fil principal : la réponse attend le step en vol, puis pèse jusqu'à ~3 Mo
		/// [160 ans, extrapolé].</summary>
		public PartieLue LirePartie()
		{
			if (!IsAlive) return null;
			string ligne;
			lock (_ioLock)   // même règle que Request : écrire puis lire, d'un seul tenant
			{
				_proc.StandardInput.WriteLine("{\"cmd\":\"perf_report\"}");
				_proc.StandardInput.Flush();
				ligne = _proc.StandardOutput.ReadLine();
			}
			if (ligne == null) return null;
			using var doc = JsonDocument.Parse(ligne);
			var rep = doc.RootElement;
			if (!rep.GetProperty("ok").GetBoolean())
				throw new System.InvalidOperationException(rep.GetProperty("error").GetString());
			var chronique = rep.GetProperty("chronique");
			var sousSol = rep.GetProperty("sous_sol");
			return new PartieLue(
				chronique.GetProperty("resume").GetString(),
				sousSol.GetProperty("texte").GetString(),
				chronique.GetProperty("texte").GetString(),
				$"{{\"chronique\":{chronique.GetProperty("brut").GetRawText()},"
					+ $"\"sous_sol\":{sousSol.GetProperty("brut").GetRawText()}}}");
		}
	}
}
