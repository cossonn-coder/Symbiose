// SYMBIOSE — SimBridge.Tonne.cs (partial de SimBridge, sprint TONNE À EAU ②, D153 §7)
// Les commandes du pont de la TONNE À EAU (`tools/simserver/tonne_pont.py`, protocole 0.6.49). Toutes répondent comme
// `saisir_outil` (`{result, snapshot}`, snapshot en DELTA : listées dans CommandesOutils). `tonne` = son `id`.
// La commander et prendre le colis passent par le catalogue et la boîte (SimBridge.Outils.cs).
//
// 📖 Pédagogie : la vue dit QUELLE tonne et QUEL mur ; où elle se pose au pied du mur, ce qu'elle contient et ce qui est
// refusé, c'est le moteur qui répond.

using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public sealed partial class SimBridge
	{
		/// <summary>Pose une tonne reçue au pied du mur (`maison`|`appentis`|`atelier`, `nord`|`est`|`sud`|`ouest`).</summary>
		public GDict PoserTonne(string batiment, string facade) =>
			Request(new GDict { ["cmd"] = "poser_tonne", ["batiment"] = batiment, ["facade"] = facade });

		/// <summary>Vide la tonne à son pied.</summary>
		public GDict ViderTonne(int tonne) => Request(new GDict { ["cmd"] = "vider_tonne", ["tonne"] = tonne });

		/// <summary>Remplit l'arrosoir porté à cette tonne.</summary>
		public GDict RemplirATonne(int tonne) =>
			Request(new GDict { ["cmd"] = "remplir", ["source"] = "tonne", ["tonne"] = tonne });

		/// <summary>L'Atelier fait son `couvercle` ou refait son `cerclage` (bois de l'appentis, pas de mini-jeu).</summary>
		public GDict ConstruirePourTonne(string recette, int tonne) =>
			Request(new GDict { ["cmd"] = "construire", ["recette"] = recette, ["tonne"] = tonne });
	}
}
