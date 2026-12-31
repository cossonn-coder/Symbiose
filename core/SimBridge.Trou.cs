// SYMBIOSE — SimBridge.Trou.cs (partial de SimBridge, LIRE SOUS TERRE ④)
// La commande `coupe` (pont 0.6.64) : la terre d'une parcelle CREUSÉE, étage par étage. Lecture
// pure, sans snapshot. Terre fermée → `coupe` null et `refus: "terre_fermee"`, sans erreur.

using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public sealed partial class SimBridge
	{
		public GDict Coupe(string tile, int r, int c) =>
			Request(new GDict { ["cmd"] = "coupe", ["tile"] = tile, ["r"] = r, ["c"] = c });
	}
}
