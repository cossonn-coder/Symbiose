// SYMBIOSE — WorldView.PieceAppentis.cs (partial de WorldView, sprint INTÉRIEUR APPENTIS ④, D166)
// Les PORTES des pièces intérieures (I4) : chaque pièce s'ouvre par le clic sur son bâtiment au jardin
// (WorldView.Appentis.cs, WorldView.Abri.cs) OU par son onglet du hub (WorldView.Hub.cs), et c'est la MÊME
// pièce (world/PieceInterieure.cs) ; seule change la table de places :
//   • Appentis → world/PlacesAppentis.cs (les ressources, la hache, le broyeur) ;
//   • Abri     → world/PlacesAbri.cs (les outils ; PERSPECTIVE DES INTÉRIEURS ④, D185).
// Une seule pièce à la fois ; le conteneur d'onglets se ferme d'abord (sa pause est restaurée, puis
// la pièce prend la sienne).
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

		private void OuvrirPieceAppentis() => OuvrirPiece("PieceAppentis", new PlacesAppentis(_bridge, ArmerOutilPris));

		private void OuvrirPieceAbri() => OuvrirPiece("PieceAbri", new PlacesAbri(_bridge, ArmerOutilPris));

		/// <summary>Ouvre une pièce (ferme d'abord le conteneur d'onglets).</summary>
		private void OuvrirPiece(string nom, IContenuPiece contenu)
		{
			if (_consultation != null && IsInstanceValid(_consultation)) _consultation.Fermer();
			if (_piece != null && IsInstanceValid(_piece)) return;
			_piece = new PieceInterieure
			{
				Name = nom, Contenu = contenu, Joueur = JoueurAffiche, SurReponse = ReponseOutilDepuisPanneau,
			};
			AddChild(_piece);
			_piece.Ouvrir(onFerme: () => _piece = null);
		}

		/// <summary>Le conteneur d'onglets bascule sur « Appentis » ou « Abri » : la pièce s'ouvre à sa place
		/// (différé : on ne ferme pas un TabContainer au milieu de son propre signal).</summary>
		private void SurOngletConsultation(string nom)
		{
			if (nom == "Appentis") Callable.From(OuvrirPieceAppentis).CallDeferred();
			else if (nom == "Abri") Callable.From(OuvrirPieceAbri).CallDeferred();
		}
	}
}
