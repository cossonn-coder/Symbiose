// SYMBIOSE — icones/IconesMainForce.cs (sprint GESTES DE MAIN ④, D165 — données)
// LA MAIN QUI SE CRISPE : cinq grilles 16×16 de la main gantée (alphabet de
// `visuals/IconeGeste.cs` : K contour, W gant, S ombre du gant, Y effort), de la main
// OUVERTE qui va saisir (0) au poing SERRÉ qui tire de toutes ses forces (4). L'état
// est `WorldView.EtatForceMain` (0-4), posé chaque frame d'un `tirer` (WorldView.Main.cs) ;
// le curseur montre la grille de l'état courant (WorldView.MainEffort.cs). Pas de barre,
// pas de chiffre (philo #5) : la force se LIT dans la main.
//
// DA : grilles DESSINÉES À LA MAIN, comme toutes les icônes — l'essai d'icônes cuites en
// splats n'a pas été retenu par Nico (2026-12-03, `IconesSplats.Retenu = false`, D145).
// L'état 0 est aussi l'icône du geste `tirer` (IconesMain) : même gant que le curseur.
// Fichier de DONNÉES : aucune logique. Planche : `tools/capture_vm.sh -I`.

namespace Symbiose
{
	internal static class IconesMainForce
	{
		public static readonly string[][] Etats =
		{
			// 0 — main ouverte, doigts tendus : elle va saisir.
			new[]
			{
				"................",
				"..KK.KK.KK.KK...",
				".KWWKWWKWWKWWK..",
				".KWWKWWKWWKWSK..",
				".KWWKWWKWWKWSK..",
				".KWWKWWKWWKWSK..",
				".KWWWWWWWWWWSK..",
				"KKKWWWWWWWWWSK..",
				"KWWKWWWWWWWWSK..",
				"KWWWKWWWWWWSSK..",
				".KWWWWWWWWWSSK..",
				"..KWWWWWWWSSK...",
				"...KWWWWWSSK....",
				"....KSSSSSK.....",
				".....KKKKK......",
				"................",
			},
			// 1 — les doigts se referment : bouts recourbés (ombre au pli).
			new[]
			{
				"................",
				"................",
				"..KK.KK.KK.KK...",
				".KWWKWWKWWKWWK..",
				".KSSKSSKSSKSSK..",
				".KWWKWWKWWKWSK..",
				".KWWWWWWWWWWSK..",
				"KKKWWWWWWWWWSK..",
				"KWWKWWWWWWWWSK..",
				"KWWWKWWWWWWSSK..",
				".KWWWWWWWWWSSK..",
				"..KWWWWWWWSSK...",
				"...KWWWWWSSK....",
				"....KSSSSSK.....",
				".....KKKKK......",
				"................",
			},
			// 2 — main mi-close : on ne voit plus que les phalanges.
			new[]
			{
				"................",
				"................",
				"................",
				"..KKKKKKKKKKK...",
				".KWWKWWKWWKWWK..",
				".KSSKSSKSSKSSK..",
				".KWWWWWWWWWWSK..",
				"KKKWWWWWWWWWSK..",
				"KWWKWWWWWWWWSK..",
				"KWWWKWWWWWWSSK..",
				".KWWWWWWWWWSSK..",
				"..KWWWWWWWSSK...",
				"...KWWWWWSSK....",
				"....KSSSSSK.....",
				".....KKKKK......",
				"................",
			},
			// 3 — poing fermé, le pouce rabattu en travers : la main tient.
			new[]
			{
				"................",
				"................",
				"................",
				"................",
				"..KKKKKKKKKKK...",
				".KWWKWWKWWKWSK..",
				".KSWKSWKSWKSSK..",
				"KKKKKKKKWWWWSK..",
				"KWWWWWWWKWWWSK..",
				"KSSSSSSKWWWSSK..",
				".KKKKKKWWWWSSK..",
				"..KWWWWWWWSSK...",
				"...KWWWWWSSK....",
				"....KSSSSSK.....",
				".....KKKKK......",
				"................",
			},
			// 4 — poing serré, remonté d'un cran (il TIRE), éclats d'effort aux coins.
			new[]
			{
				"................",
				".Y...........Y..",
				"Y.............Y.",
				"..KKKKKKKKKKK...",
				".KSWKSWKSWKSSK..",
				".KSSKSSKSSKSSK..",
				"KKKKKKKKWWWSSK..",
				"KWWWWWWWKWWSSK..",
				"KSSSSSSKWWWSSK..",
				".KKKKKKWWWWSSK..",
				"..KWWWWWWWSSK...",
				"...KWWWWWSSK....",
				"....KSSSSSK.....",
				".....KKKKK......",
				".Y...........Y..",
				"................",
			},
		};
	}
}
