// SYMBIOSE — icones/IconesOutils.cs (sprint OUTILS INCARNÉS ⑥ — données)
// Grilles 16×16 des OUTILS À MAIN (sim/outils.py, `en_main`), dessinés SEULS (l'objet, pas le geste) :
// l'outil NEUF, manche entier, lame nette. Chaque outil a son MASQUE des pièces (même format 16×16) :
//
//   .  pixel sans rôle (tête, contour de la tête, poignées…)
//   m  MANCHE au-delà de la cassure : effacé si le manche est cassé ou absent
//   c  MOIGNON (le bout de manche tenu par la tête) : effacé seulement si le manche est absent ;
//      à la cassure, le bord du moignon devient une ligne dentelée (IconeOutil)
//   t  FIL de la lame (liseré clair `W`) : redevient du métal sombre `M` quand la lame est émoussée
//
// Les variantes (émoussé, manche cassé, sans manche, rouille) sont CALCULÉES par `IconeOutil` à partir
// de cette grille et de ce masque : aucune grille de variante dessinée à part (D8, D12).
// Alphabet : en-tête de `visuals/IconeGeste.cs`. Dessins repris des icônes de gestes quand l'outil y
// figurait déjà (sécateur ← `tailler`, serpe ← `receper`, hache ← `abattre`, pioche ← `entailler`,
// bêche ← `becher`, grelinette, arrosoir ← `arroser`, broyeur ← `broyer`), sans le décor du geste.
// Fichier de DONNÉES : aucune logique. Planche : `tools/capture_vm.sh -I`.

using System.Collections.Generic;

namespace Symbiose
{
	internal static partial class IconesOutils
	{
		// Les LAMES BORNÉES (scie, coupe-branches) vivent dans IconesOutils.Lames.cs (D165 ③).
		public static readonly Dictionary<string, (string[] Grille, string[] Masque)> Outils = AvecTonne(AvecLames(new()
		{
			// Sécateur : bec de métal, fil clair sur le tranchant intérieur, poignées rouges.
			["secateur"] = (new[]
			{
				"................",
				".KK.............",
				".KSKK...........",
				"..KSWKK.........",
				"..KMSSWK........",
				"...KMSSWK.......",
				"....KKMSWK......",
				"......KYYKKK....",
				"......KYYRRRKK..",
				".....KRRKKRRRRK.",
				".....KRRK.KKRRK.",
				"....KRRK....KK..",
				"....KRRK........",
				"...KRRK.........",
				"...KRK..........",
				"....K...........",
			}, new[]
			{
				"................",
				"................",
				"................",
				"....t...........",
				"......t.........",
				".......t........",
				"........t.......",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
			}),
			// Greffoir : lame droite à pointe, fil clair dessous, mitre, manche de bois en diagonale.
			["greffoir"] = (new[]
			{
				"................",
				".KK.............",
				".KSKK...........",
				"..KWSKK.........",
				"...KWSSK........",
				"....KWSMK.......",
				".....KWSMK......",
				"......KWMMK.....",
				".......KKSKK....",
				"........KCCBK...",
				".........KCCBK..",
				"..........KCCBK.",
				"...........KCCBK",
				"............KCBK",
				".............KK.",
				"................",
			}, new[]
			{
				"................",
				"................",
				"................",
				"...t............",
				"....t...........",
				".....t..........",
				"......t.........",
				".......t........",
				"................",
				"........ccccc...",
				".........ccccc..",
				"..........mmmmm.",
				"...........mmmmm",
				"............mmmm",
				".............mm.",
				"................",
			}),
			// Serpe : longue lame en bec, fil clair sur le bord intérieur, virole, manche court.
			["serpe"] = (new[]
			{
				"................",
				"......KKKKKK....",
				"....KKSSSSSSK...",
				"...KSSSSKKKSK...",
				"...KSSWK...KSK..",
				"...KSSWK....K...",
				"...KSSWK........",
				"...KSSWK........",
				"...KSSWK........",
				"...KSMMK........",
				"...KKKKK........",
				"....KCBK........",
				"....KCBK........",
				"....KCBK........",
				"....KCBK........",
				"....KKKK........",
			}, new[]
			{
				"................",
				"................",
				"................",
				"................",
				"......t.........",
				"......t.........",
				"......t.........",
				"......t.........",
				"......t.........",
				"................",
				"................",
				"....cccc........",
				"....cccc........",
				"....mmmm........",
				"....mmmm........",
				"....mmmm........",
			}),
			// Hache : fer tourné à gauche (fil clair au taillant), manche long qui traverse l'œil.
			["hache"] = (new[]
			{
				"................",
				"...KK...KKK.....",
				"..KWSKKKKCK.....",
				".KWSSSSSKCKK....",
				".KWSSSSMKCMK....",
				".KWSSSMMKCMK....",
				".KWSMMMMKCKK....",
				"..KWMKKKKCK.....",
				"...KK...KCK.....",
				"........KBK.....",
				"........KCK.....",
				"........KCK.....",
				"........KBK.....",
				"........KCK.....",
				"........KCK.....",
				"........KKK.....",
			}, new[]
			{
				"................",
				"........ccc.....",
				"...t.....c......",
				"..t......c......",
				"..t......c......",
				"..t......c......",
				"..t......c......",
				"...t.....c......",
				"........ccc.....",
				"........ccc.....",
				"........ccc.....",
				"........mmm.....",
				"........mmm.....",
				"........mmm.....",
				"........mmm.....",
				"........mmm.....",
			}),
			// Pioche : fer en T (pointe à gauche, panne à droite), manche qui descend de l'œil.
			["pioche"] = (new[]
			{
				"................",
				"...KKKKKKKKK....",
				".KKSSSSSSSSSKK..",
				"KSSKKKKCKKKKSMK.",
				"KSK...KCK...KMK.",
				".K....KCK....K..",
				"......KBK.......",
				"......KCK.......",
				"......KCK.......",
				"......KBK.......",
				"......KCK.......",
				"......KCK.......",
				"......KBK.......",
				"......KCK.......",
				"......KCK.......",
				"......KKK.......",
			}, new[]
			{
				"................",
				"................",
				"................",
				".......c........",
				"......ccc.......",
				"......ccc.......",
				"......ccc.......",
				"......ccc.......",
				"......mmm.......",
				"......mmm.......",
				"......mmm.......",
				"......mmm.......",
				"......mmm.......",
				"......mmm.......",
				"......mmm.......",
				"......mmm.......",
			}),
			// Bêche : poignée en T, manche, douille, fer plat au fil clair en bas.
			["beche"] = (new[]
			{
				"................",
				".....KKKKKK.....",
				".....KCCCCK.....",
				".....KKCCKK.....",
				"......KCBK......",
				"......KCBK......",
				"......KCBK......",
				"......KCBK......",
				"....KKKCBKKK....",
				"....KSSKKSMK....",
				"....KSSSSSMK....",
				"....KSSSSSMK....",
				"....KSSSSSMK....",
				"....KSSSSMMK....",
				".....KWWWWK.....",
				"......KKKK......",
			}, new[]
			{
				"................",
				".....mmmmmm.....",
				".....mmmmmm.....",
				".....mmmmmm.....",
				"......mmmm......",
				"......mmmm......",
				"......cccc......",
				"......cccc......",
				".......cc.......",
				"................",
				"................",
				"................",
				"................",
				"................",
				"......tttt......",
				"................",
			}),
			// Grelinette : deux manches, traverse, quatre dents.
			["grelinette"] = (new[]
			{
				".KKK.........KKK",
				".KCK.........KCK",
				".KCK.........KCK",
				".KCK.........KCK",
				".KCK.........KCK",
				".KCK.........KCK",
				".KCK.........KCK",
				".KBK.........KBK",
				".KKKKKKKKKKKKKKK",
				".KSSSSSSSSSSSSMK",
				".KKKKKKKKKKKKKKK",
				".KSK.KSK.KSK.KMK",
				".KSK.KSK.KSK.KMK",
				".KSK.KSK.KSK.KMK",
				".KSK.KSK.KSK.KMK",
				"..K...K...K...K.",
			}, new[]
			{
				".mmm.........mmm",
				".mmm.........mmm",
				".mmm.........mmm",
				".mmm.........mmm",
				".mmm.........mmm",
				".ccc.........ccc",
				".ccc.........ccc",
				".ccc.........ccc",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
			}),
			// Arrosoir : pomme en haut à gauche, panse, anse à droite (sans les gouttes du geste). Vu d'un peu
			// au-dessus, col ouvert et vide ; le niveau d'eau s'y pose (IconesOutils.Eau.cs).
			["arrosoir"] = (new[]
			{
				".......KKKKK....",
				"......KSSSSSK...",
				".....KSKKKKKSKK.",
				".KK..SKKKKKKKSSK",
				"KSSK.SKKKKKKKMKS",
				"KMSSKSNKKKKKNMKS",
				".KMSSKSNNNNNMK.S",
				"..KMSSKSSSSMK..S",
				"...KMSSKKKKSMKSK",
				"....KMSSSSSSMSK.",
				".....KMSSSSMMK..",
				".....KMSSSSMMK..",
				".....KMMMMMMMK..",
				".....KKKKKKKKK..",
				"................",
				"................",
			}, Vide),
			// Broyeur : trémie de métal, carter orangé, roue, timon (sans les copeaux du geste).
			["broyeur"] = (new[]
			{
				"................",
				"KKKKKKKK........",
				"KMSSSSMK........",
				".KMSSMK..KKKKK..",
				".KMSSMK..KSSSMK.",
				"KKKKKKKKKKSKKKK.",
				"KOOOOOOOOOSK....",
				"KOOOOOOOOOOK....",
				"KOOOWWOOOOOK....",
				"KOOOOOOOOOBK....",
				"KOBBBBBBBBBK....",
				"KKKKKKKKKKKK....",
				"..KKK...K.K.....",
				".KMSMK..K.K.....",
				".KMMMK..KKK.....",
				"..KKK...........",
			}, Vide),
		}));

		// Masque vide : outil sans manche ni lame (métal seul).
		private static string[] Vide => new[]
		{
			"................", "................", "................", "................",
			"................", "................", "................", "................",
			"................", "................", "................", "................",
			"................", "................", "................", "................",
		};
	}
}
