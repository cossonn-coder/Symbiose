// SYMBIOSE — icones/IconesOutils.Eau.cs (sprint EAU DE L'ARROSOIR ②, D153 §6 — données)
// LE NIVEAU D'EAU DE L'ARROSOIR, sans chiffre ni jauge : on le voit d'un peu au-dessus et l'on regarde
// DANS SON COL. Un seul arrosoir est dessiné (IconesOutils.cs, col vide) ; chaque niveau n'est que
// l'intérieur du col, ces cinq lignes-ci, posées par IconeOutil par-dessus la grille :
//   eau_vide → rien, le fond de tôle ; eau_bas → une flaque au fond ; eau_moitie → l'eau à mi-col ;
//   eau_plein → l'eau au ras du bord, un reflet de ciel blanc dessus.
// Les mots `eau_*` sont ajoutés à l'état de l'outil par la vue (WorldView.Outils.cs, `player.outils[*].eau`) :
// case, curseur et cache de textures suivent sans rien savoir de l'eau.
//
// 📖 Pédagogie : plus l'eau est haute, plus elle est CLAIRE — au fond d'un seau l'ombre des parois
// l'assombrit, au ras du bord elle renvoie le ciel. À 32 pixels c'est la clarté qu'on lit, avant la forme.
// Fichier de DONNÉES : aucune logique. Alphabet : en-tête de `visuals/IconeGeste.cs`.

using System.Collections.Generic;

namespace Symbiose
{
	internal static partial class IconesOutils
	{
		/// <summary>Coin haut-gauche (x, y) du col de l'arrosoir dans sa grille 16×16.</summary>
		public static readonly (int X, int Y) ColArrosoir = (6, 2);

		/// <summary>Intérieur du col par niveau d'eau ; `.` = la grille de l'arrosoir reste.</summary>
		public static readonly Dictionary<string, string[]> NiveauxEau = new()
		{
			["eau_vide"] = new[]
			{
				".KKKKK.",
				"KKKKKKK",
				"KKKKKKK",
				"NKKKKKN",
				".NNNNN.",
			},
			["eau_bas"] = new[]
			{
				".KKKKK.",
				"KKKKKKK",
				"KKKKKKK",
				"KKEEEKK",
				".AEEEE.",
			},
			["eau_moitie"] = new[]
			{
				".KKKKK.",
				"KKKKKKK",
				"AAAAAAA",
				"EEAEEEE",
				".EEEEE.",
			},
			["eau_plein"] = new[]
			{
				".AAAAA.",
				"AWWAAAA",
				"AWAAAAA",
				"AAAAAAE",
				".AAAEE.",
			},
		};
	}
}
