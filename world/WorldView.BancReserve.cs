// SYMBIOSE — WorldView.BancReserve.cs (partial de WorldView, sprint RÉCOLTE GARDÉE ⑥, D137)
// BANC VM des ÉTAGÈRES de l'appentis (suite de WorldView.BancPiece.cs, `--interieur appentis`) :
//  1. trois réserves FORGÉES au format du pont : celle d'un automate (28 contenants), celle d'un joueur qui laisse
//     gâter (22), une qui DÉBORDE (plus de contenants que de places, dont un gâté en fin de liste) ;
//  2. les QUATRE VERBES au VRAI moteur, si son monde a une réserve (banc `recolte_gardee`) : de vrais clics
//     sur le contenant puis sur la ligne du menu, et la réponse lue en entier à l'écran.
// Les listes sont celles de la planche de contrôle du ⑤ (tools/splat/controle_perspective_recolte.js).
// Banc : golden non concerné.

using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;
using GArray = Godot.Collections.Array;

namespace Symbiose
{
	public partial class WorldView
	{
		private const string ReserveAutomate = "Yarrow:sp Basil:qp Basil:sP Borage:sp Carrot:fp Strawberry:qp Strawberry:sp Raspberry:qp Bean:fm Bean:qP Bean:sP "
			+ "BeechTree:fp Lavender:sp CornSalad:sp Mint:qp Mint:sm Mustard:sp Vaccinium:fp Vaccinium:qp Vaccinium:sm HazelTree:fp Nettle:qp Nettle:sm Pepper:fp "
			+ "Pepper:qp Pepper:sp Thyme:qm Thyme:sP";
		private const string ReserveJoueur = "Basil:fm Basil:gP Carrot:fp CherryTree:gP OakTree:fP Fig:gP Strawberry:gm Bean:fm BeechTree:fP Lavender:gm CornSalad:gm "
			+ "Mint:fm Mint:gP Mustard:gm HazelTree:fP WalnutTree:fP Nettle:gp Taraxacum:gm PlantainLanceole:gp AppleTree:fP Thyme:fP SweetViolet:gP";
		private const string ReserveDebordante = "AppleTree:fP AppleTree:aP AppleTree:sP Tomato:fP Tomato:am Tomato:qP Zucchini:fP Fig:fm Raspberry:fP CherryTree:fP "
			+ "Vaccinium:fP Strawberry:fm Carrot:fP Carrot:am WalnutTree:fP HazelTree:fm Wheat:fP Rye:fP Pepper:fP Pepper:sp Bean:fP BeechTree:fP Strawberry:gP "
			+ "Garlic:fP Garlic:aP Basil:fP Lavender:fP";

		// « Espèce:étatniveau » abrégés → contenants du pont ; le texte, unique, sert de repère aux clics du banc.
		private static GArray ReserveForgee(string liste)
		{
			var l = new GArray();
			foreach (string mot in liste.Split(' '))
			{
				string[] m = mot.Split(':');
				string etat = m[1][0] switch { 'f' => "frais", 'a' => "avance", 'q' => "qui_seche", 's' => "seche", _ => "gate" };
				string niveau = m[1][1] switch { 'p' => "peu", 'm' => "moyen", _ => "plein" };
				bool gate = etat == "gate";
				l.Add(new GDict
				{
					["id"] = l.Count + 1, ["espece"] = m[0], ["organe"] = "fruit", ["etat"] = etat, ["niveau"] = niveau,
					["texte"] = $"{m[0]} {etat} {niveau}",
					["verbes"] = gate ? new GArray { "compost" } : new GArray { "manger", "compost" },
					["refus"] = gate ? new GDict { ["manger"] = "c'est gâté, bon pour le compost" }
						: new GDict { ["graines"] = "on n'en tire pas de graines à semer" },
				});
			}
			return l;
		}

		// La réserve qui déborde : l'image, la bulle de la dernière place, et chaque contenant visible au clic.
		private async Task BancReserveForgee()
		{
			GDict bloc = BlocMele();
			bloc["reserve"] = ReserveForgee(ReserveDebordante);
			await ClichePiece(() => bloc, "reserve_deborde", "rangés derrière", false);
			await ClichePiece(() => bloc, "reserve_menu", "Strawberry gate", true);
			await BalayerClics(() => bloc, "débordant");
		}

		private async Task BancReserveReel()
		{
			if (PlacesPiece.Liste(JoueurAffiche(), "reserve").Count == 0) return;
			await ClichePiece(JoueurAffiche, "reserve_reelle", "fraises", false);
			foreach (var (quoi, verbe) in new[] { ("fraises", "Manger"), ("pommes", "Mettre à sécher"), ("tomates", "Prendre les graines"), ("cerises", "Porter au compost") })
			{
				bool clique = await VerbeReel(quoi, verbe);
				string dit = IsInstanceValid(_piece) ? _piece.MessageAffiche : "";
				await ClichePieceImage($"piece_appentis_verbe_{quoi}.png");
				GD.Print($"[BancPiece] réserve, {verbe} ({quoi}) : {(clique && dit.Length > 0 ? "ok" : "ÉCHEC")} — « {dit} » ; reste : "
					+ string.Join(" | ", System.Linq.Enumerable.Select(PlacesPiece.Liste(JoueurAffiche(), "reserve"), v => v.AsGodotDictionary()["texte"].AsString())));
				if (IsInstanceValid(_piece)) _piece.Fermer();
				await Images(2);
			}
		}
	}
}
