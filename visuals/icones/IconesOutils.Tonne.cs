// SYMBIOSE — icones/IconesOutils.Tonne.cs (sprint TONNE À EAU ②, D153 §7 — données)
// L'icône de la TONNE À EAU au catalogue (world/MagazinePanel.cs) : un fût debout, ouvert, deux cercles de fer, l'eau au ras
// du bord. Ce n'est pas un outil à main : ni manche ni lame (masque vide), jamais dans une case ni au curseur.
// Fichier de DONNÉES : aucune logique. Alphabet : en-tête de `visuals/IconeGeste.cs`.

using System.Collections.Generic;

namespace Symbiose
{
	internal static partial class IconesOutils
	{
		private static Dictionary<string, (string[] Grille, string[] Masque)> AvecTonne(
			Dictionary<string, (string[] Grille, string[] Masque)> d)
		{
			d["tonne"] = (new[]
			{
				"................",
				"....KKKKKKK.....",
				"..KKAAWWAAAKK...",
				"..KCEEAAAEECK...",
				"..KCCKKKKKCBK...",
				"..KSSSMSSMMMK...",
				".KCCKCCCKCBKBK..",
				".KCCKCCCKCBKBK..",
				".KCCKCCCKCBKBK..",
				".KCCKCCCKCBKBK..",
				".KSSSSMSSSMMMK..",
				"..KCKCCCKCBBK...",
				"..KCKCYYKCBBK...",
				"..KCKCCYKCBBK...",
				"...KKKKKKKKK....",
				"................",
			}, Vide);
			return d;
		}
	}
}
