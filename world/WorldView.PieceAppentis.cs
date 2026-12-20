// SYMBIOSE — WorldView.PieceAppentis.cs (partial de WorldView, sprint INTÉRIEUR APPENTIS ④, D166)
// Les DEUX PORTES de la pièce de l'appentis (I4) : le clic sur l'abri au jardin
// (WorldView.Appentis.cs `ClicSurAppentis`, hors clic sur un outil couché) et l'onglet
// « Appentis » du hub (WorldView.Hub.cs) ouvrent la MÊME pièce (world/PieceInterieure.cs, table
// de places world/PlacesAppentis.cs). Une seule pièce à la fois ; le conteneur d'onglets se ferme
// d'abord (sa pause est restaurée, puis la pièce prend la sienne).
//
// 📖 Pédagogie : la pièce reçoit les MÊMES branchements que l'onglet Atelier — bloc joueur
// affiché, réponse du pont appliquée au monde, « Prendre » qui arme le geste — elle n'a donc
// aucun chemin à elle vers le moteur.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private PieceInterieure _piece;

		/// <summary>Ouvre la pièce de l'appentis (ferme d'abord le conteneur d'onglets).</summary>
		private void OuvrirPieceAppentis()
		{
			if (_consultation != null && IsInstanceValid(_consultation)) _consultation.Fermer();
			if (_piece != null && IsInstanceValid(_piece)) return;
			_piece = new PieceInterieure
			{
				Name = "PieceAppentis",
				Contenu = new PlacesAppentis(_bridge, ArmerOutilPris),
				Joueur = JoueurAffiche,
				SurReponse = ReponseOutilDepuisPanneau,
			};
			AddChild(_piece);
			_piece.Ouvrir(onFerme: () => _piece = null);
		}

		/// <summary>Le conteneur d'onglets bascule sur « Appentis » : la pièce s'ouvre à sa place
		/// (différé : on ne ferme pas un TabContainer au milieu de son propre signal).</summary>
		private void SurOngletConsultation(string nom)
		{
			if (nom == "Appentis") Callable.From(OuvrirPieceAppentis).CallDeferred();
		}
	}
}
