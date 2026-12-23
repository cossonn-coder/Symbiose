// SYMBIOSE — WorldView.Corps.cs (partial de WorldView ; économie de la Vigueur ④, D192 §4)
// Le CORPS du jardinier sur la ligne de la Vigueur : faim, forme, repos, en MOTS.
// Aucune règle ici : le moteur choisit les mots (`tools/simserver/corps_pont.py`), la
// vue les recopie. Changer un palier ou un mot se fait donc en Python seulement.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		// Suffixe prêt à coller après « Vigueur 87/100 » ; vide tant que rien n'est reçu.
		private string _corpsMots = "";

		// Lecture TOLÉRANTE : clé absente (pont d'avant 0.6.50) ou null (joueur sans
		// corps) → pas de mots, la ligne reste celle d'avant.
		private void LireCorps(GDict player)
		{
			_corpsMots = "";
			if (!player.ContainsKey("corps")
				|| player["corps"].VariantType != Variant.Type.Dictionary) return;
			var c = player["corps"].AsGodotDictionary();
			_corpsMots = $" · {c["faim"].AsString()}, {c["forme"].AsString()}, {c["repos"].AsString()}";
		}
	}
}
