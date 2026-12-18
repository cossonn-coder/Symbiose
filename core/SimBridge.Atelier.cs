// SYMBIOSE — SimBridge.Atelier.cs (partial de SimBridge, sprint ATELIER BÂTI ③, D153 §4)
// Les commandes du pont de l'ATELIER BÂTI (`tools/simserver/atelier_pont.py`, protocole 0.6.41
// → 0.6.42). `poser_atelier`, `demonter_atelier` et `debug_atelier` répondent comme
// `saisir_outil` (`{result, snapshot}`, snapshot reçu en DELTA : listées dans CommandesOutils) ;
// `sonder_atelier` est une LECTURE PURE (verdict de pose pour la pose fantôme, sans snapshot).
//
// 📖 Pédagogie : la vue ne connaît AUCUNE règle de pose (ligneux, mare, structure, perches…) :
// elle demande au moteur « et si je posais ici ? » et teinte le fantôme selon la réponse.

using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public sealed partial class SimBridge
	{
		/// <summary>Pose l'Atelier (chantier) centré sur le point TUILE-local (cm) ; orientation
		/// 0-3 = façade sud|est|nord|ouest.</summary>
		public GDict PoserAtelier(string tile, float xCm, float yCm, int orientation) =>
			Request(new GDict { ["cmd"] = "poser_atelier", ["tile"] = tile, ["x_cm"] = xCm, ["y_cm"] = yCm,
				["orientation"] = orientation });

		/// <summary>Démonte l'Atelier (bâti ou en chantier).</summary>
		public GDict DemonterAtelier() => Request(new GDict { ["cmd"] = "demonter_atelier" });

		/// <summary>Verdict de pose SANS l'appliquer : {possible, message, rect?} (rect MONDE).</summary>
		public GDict SonderAtelier(string tile, float xCm, float yCm, int orientation) =>
			Request(new GDict { ["cmd"] = "sonder_atelier", ["tile"] = tile, ["x_cm"] = xCm, ["y_cm"] = yCm,
				["orientation"] = orientation });

		/// <summary>DEBUG (Maj+F10) : la lettre de Gaston, puis perches + permis.</summary>
		public GDict DebugAtelier() => Request(new GDict { ["cmd"] = "debug_atelier" });
	}
}
