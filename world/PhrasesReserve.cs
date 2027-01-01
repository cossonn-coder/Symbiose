// SYMBIOSE — PhrasesReserve.cs (sprint RÉCOLTE GARDÉE ⑥, D137 §3.5)
// Les lignes du journal de l'automate qui parlent de la RÉSERVE, en français. Le pont donne des mots-clés
// (`geste`, `facteur_limitant`, `nombre`, cible « Basilic@réserve ») ; l'onglet les dit en une phrase.
// Le nom d'espèce arrive déjà en français ; on ne le met jamais au pluriel (on compte des « pièces »).
//
// 📖 Pédagogie : une table plutôt que des `if`. Chaque geste a sa phrase au singulier et au pluriel, car c'est
// l'accord, pas la logique, qui change.

using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	internal static class PhrasesReserve
	{
		private const string Suffixe = "@réserve";

		/// <summary>La phrase d'un geste sur la réserve, ou null si la ligne parle d'autre chose.</summary>
		public static string Geste(GDict e)
		{
			string cible = e["cible"].AsString();
			if (!cible.EndsWith(Suffixe)) return null;
			int n = Nombre(e);
			bool un = n == 1;
			string fait = e["geste"].AsString() switch
			{
				"manger" => un ? "mangée, il avait faim" : "mangées, il avait faim",
				"secher" => un ? "mise à sécher avant qu'elle ne se perde" : "mises à sécher avant qu'elles ne se perdent",
				"graines" => un ? "ouverte pour ses graines, la banque n'en avait plus" : "ouvertes pour leurs graines, la banque n'en avait plus",
				"compost" => un ? "gâtée, portée au compost" : "gâtées, portées au compost",
				var autre => autre,
			};
			return $"réserve, {cible[..^Suffixe.Length]} : {Pieces(n)} {fait}";
		}

		/// <summary>La phrase d'une impasse sur la réserve, ou null.</summary>
		public static string Impasse(GDict e) => e["cause"].AsString() == "sans_bac"
			? "réserve : des récoltes gâtées attendent, le jardin n'a pas de bac à compost" : null;

		/// <summary>« , 3 pièces » après une cueillette ; rien pour un geste qui ne compte pas.</summary>
		public static string Cueilli(GDict e) => Nombre(e) is var n and > 0 ? ", " + Pieces(n) : "";

		private static string Pieces(int n) => n == 1 ? "1 pièce" : $"{n} pièces";

		private static int Nombre(GDict e) =>
			e.ContainsKey("nombre") && e["nombre"].VariantType != Godot.Variant.Type.Nil ? e["nombre"].AsInt32() : 0;
	}
}
