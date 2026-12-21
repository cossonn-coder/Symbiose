// SYMBIOSE — WorldView.PieceAppentis.cs (partial de WorldView, sprint INTÉRIEUR APPENTIS ④, D166)
// Les PORTES des pièces intérieures (I4) : chaque pièce s'ouvre par le clic sur son bâtiment au jardin
// (WorldView.Appentis.cs, WorldView.Abri.cs, WorldView.Atelier.cs) OU par son onglet du hub (WorldView.Hub.cs), et c'est la MÊME
// pièce (world/PieceInterieure.cs) ; seule change la table de places :
//   • Appentis → world/PlacesAppentis.cs (les ressources, la hache, le broyeur) ;
//   • Abri     → world/PlacesAbri.cs (les outils ; PERSPECTIVE DES INTÉRIEURS ④, D185) ;
//   • Atelier  → world/PlacesAtelier.cs, seulement une fois BÂTI (INTÉRIEUR ATELIER ④, D185) ; avant, la page
//     en texte (world/AtelierPanel.cs : bâtir, suivre le chantier).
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

		private void OuvrirPieceAtelier() => OuvrirPiece("PieceAtelier", new PlacesAtelier(_bridge, ArmerOutilPris, DireAuJardin));

		// Une phrase du moteur reçue au moment où la pièce se ferme (atelier démonté) : au bandeau du jardin.
		private void DireAuJardin(string message)
		{
			_lastActionMsg = message;
			UpdateActionHud();
		}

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

		/// <summary>Le conteneur d'onglets bascule sur « Appentis », « Abri » ou « Atelier » (bâti) : la pièce s'ouvre à sa place
		/// (différé : on ne ferme pas un TabContainer au milieu de son propre signal).</summary>
		private void SurOngletConsultation(string nom)
		{
			if (nom == "Appentis") Callable.From(OuvrirPieceAppentis).CallDeferred();
			else if (nom == "Abri") Callable.From(OuvrirPieceAbri).CallDeferred();
			else if (nom == "Atelier" && AtelierBati) Callable.From(OuvrirPieceAtelier).CallDeferred();
		}
	}
}
