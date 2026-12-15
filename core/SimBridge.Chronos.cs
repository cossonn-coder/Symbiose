// SYMBIOSE — SimBridge.Chronos.cs (partial de SimBridge, sprint RAPPORT DES GELS ③, D154 D3)
// Combien de temps le FIL PRINCIPAL (celui qui dessine) passe BLOQUÉ dans le pont.
// Les appels synchrones (Observer au survol, Palette, SaisirOutil, PerfReport…) partent du
// fil principal ; si une Task step_week est en vol, ils attendent d'abord le verrou d'I/O
// (`_ioLock`) que le step tient jusqu'à la réponse de Python — l'image gèle pendant ce temps.
// Hypothèse de la conception D154 à TRANCHER par la mesure ; ce fichier ne corrige rien.
//
// Trois cumuls, en ticks Stopwatch, SEULEMENT pour les appels faits depuis le fil principal :
//  • verrou      = attente du verrou (un step ou une autre Task tient le tube) ;
//  • aller-retour = écriture de la commande → ligne de réponse lue (calcul Python compris) ;
//  • parse       = Json.ParseString de la réponse, fait lui aussi sur le fil principal.
// La vue (WorldView.PerfReste.cs) en fait des deltas par image / par fenêtre ~1 s.
//
// 📖 Pédagogie (côté embarqué) : c'est mesurer le temps passé à attendre un mutex tenu par
// une tâche de fond, séparé du temps de la transaction elle-même — la différence entre
// « le bus est occupé » et « la transaction est lente ».
//  - Le fil principal est reconnu par son id managé, capturé à la CONSTRUCTION : le pont
//    est créé dans WorldView._Ready (fil principal Godot). Un id de thread du pool ne
//    lui est jamais égal → les steps/actions/fields en Task ne sont pas comptés.
//  - Les cumuls ne sont écrits ET lus que par le fil principal : aucun verrou nécessaire.

using System.Diagnostics;

namespace Symbiose
{
	public sealed partial class SimBridge
	{
		private readonly int _filPrincipal = System.Environment.CurrentManagedThreadId;
		private long _fpVerrou, _fpAllerRetour, _fpParse;

		/// <summary>Appels du pont faits depuis le fil principal (cumul de session).</summary>
		public int AppelsPrincipal { get; private set; }
		public double PrincipalVerrouMs => Ms(_fpVerrou);
		public double PrincipalAllerRetourMs => Ms(_fpAllerRetour);
		public double PrincipalParseMs => Ms(_fpParse);
		/// <summary>Total bloqué dans le pont par le fil principal (verrou + aller-retour + parse).</summary>
		public double PrincipalTotalMs => Ms(_fpVerrou + _fpAllerRetour + _fpParse);

		private static double Ms(long ticks) => ticks * 1000.0 / Stopwatch.Frequency;

		/// <summary>`perf.ms_tick` du DERNIER step reçu (−1 si absent), lu dans la MÊME réponse que
		/// StepPipeMs/StepParseMs. RAPPORT DES GELS ④ : le banc VM a montré que le `ms_tick` du
		/// dernier snapshot APPLIQUÉ (vue) peut dater d'un step plus ancien que le pipe (application
		/// étalée) → « transport » négatif dans le tick ventilé. Écrit par le thread du pool, lu
		/// après IsCompleted (même barrière que StepPipeMs).</summary>
		public double StepMoteurMs { get; private set; } = -1;

		private static double MsTick(Godot.Collections.Dictionary resp)
		{
			if (resp == null || !resp.ContainsKey("snapshot")) return -1;
			var snap = resp["snapshot"].AsGodotDictionary();
			if (!snap.ContainsKey("perf")) return -1;
			var mt = snap["perf"].AsGodotDictionary()["ms_tick"];
			return mt.VariantType == Godot.Variant.Type.Nil ? -1 : mt.AsDouble();
		}

		/// <summary>Appelé par Request avec ses 4 horodatages : avant le verrou, verrou pris,
		/// réponse lue, parse fini. Ne compte que le fil principal.</summary>
		private void NoterFilPrincipal(long t0, long tVerrou, long tLu, long tFin)
		{
			if (System.Environment.CurrentManagedThreadId != _filPrincipal) return;
			AppelsPrincipal++;
			_fpVerrou += tVerrou - t0;
			_fpAllerRetour += tLu - tVerrou;
			_fpParse += tFin - tLu;
		}
	}
}
