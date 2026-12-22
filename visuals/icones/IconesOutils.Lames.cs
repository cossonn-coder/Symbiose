// SYMBIOSE — icones/IconesOutils.Lames.cs (sprint LAMES BORNÉES ③, D165 — données)
// Grilles 16×16 des deux LAMES commandées au catalogue (sim/outils.py `coupe_branches`, `scie`),
// au même format que IconesOutils.cs (grille + masque des pièces m/c/t, alphabet d'IconeGeste) :
//   • scie d'élagage : le dessin de l'icône du geste `couper` (IconesTaille.cs), son bord denté
//     devenu le FIL clair `W` (la denture affûtée) ; poignée de bois = le manche ;
//   • coupe-branches : le sécateur EN GRAND — bec et contre-lame en haut à gauche, boulon jaune,
//     DEUX longs bras de bois qui s'écartent (le manche : tous deux se cassent ensemble).
// et de la BROUETTE construite à l'Atelier (BROUETTE ②), sans lame.
// Les variantes (émoussé, manche cassé, sans manche, rouille) restent CALCULÉES par IconeOutil.
// Fichier de DONNÉES : aucune logique (le seul code est l'ajout au dictionnaire de l'autre moitié).
//
// 📖 Pédagogie C# : `partial` coupe UNE classe en deux fichiers ; le compilateur les recolle.
// L'ordre d'initialisation des champs statiques ENTRE fichiers n'est pas garanti : on passe donc
// par une MÉTHODE (`AvecLames`), appelée par l'initialiseur d'`Outils`, et pas par un second champ.

using System.Collections.Generic;

namespace Symbiose
{
	internal static partial class IconesOutils
	{
		private static Dictionary<string, (string[] Grille, string[] Masque)> AvecLames(
			Dictionary<string, (string[] Grille, string[] Masque)> d)
		{
			// Scie : longue lame courbe, denture claire au bord bas, poignée de bois en bas à droite.
			d["scie"] = (new[]
			{
				"................",
				".K..............",
				"KSK.............",
				"KSSKK...........",
				".KSSSKK.........",
				".KWSSSSKK.......",
				"..KWSSSSSKK.....",
				"..K.KWSSSSSKK...",
				"....K.KWSSSSSK..",
				"......K.KWSSKKK.",
				"........K.KKCCCK",
				"..........KCCKCK",
				"..........KCBKCK",
				"...........KBBBK",
				"............KKK.",
				"................",
			}, new[]
			{
				"................",
				"................",
				"................",
				"................",
				"................",
				"..t.............",
				"...t............",
				".....t..........",
				".......t........",
				".........t......",
				"..........cccccc",
				"..........cccccc",
				"..........mmmmmm",
				"...........mmmmm",
				"............mmm.",
				"................",
			});
			// Coupe-branches : bec (fil clair), contre-lame, boulon, deux longs bras qui s'écartent.
			d["coupe_branches"] = (new[]
			{
				".KKK............",
				"KSSMK...........",
				".KSSMK..........",
				".KWSSMK.........",
				"..KWSSMK........",
				"...KWSSKKK......",
				"....KKYYCCKK....",
				".....KYKBBCCKK..",
				".....KCBKKBBCCK.",
				".....KCBK.KKBBCK",
				"......KCBK..KKBK",
				"......KCBK....K.",
				".......KCBK.....",
				".......KCBK.....",
				"........KCBK....",
				".........KK.....",
			}, new[]
			{
				"................",
				"................",
				"................",
				"..t.............",
				"...t............",
				"....t...cc......",
				"........ccmm....",
				"........ccmmmm..",
				".....cccccmmmmm.",
				".....cccc.mmmmmm",
				"......mmmm..mmmm",
				"......mmmm....m.",
				".......mmmm.....",
				".......mmmm.....",
				"........mmmm....",
				".........mm.....",
			});
			// Brouette (BROUETTE ②) : roue de bois à gauche, caisse, pied, poignée à droite (le manche).
			d["brouette"] = (new[]
			{
				"................",
				"................",
				"................",
				".KKKKKKKKKKK....",
				".KCCCCCCCCCK....",
				"..KCCCCCCCBK.KKK",
				"..KKKKKKKKKKKCCK",
				"..KCCCCCCCKKCCK.",
				"...KBBBBBBKCCK..",
				"..KKKKKKKKCCK...",
				".KTCTKCCCCCK....",
				"KTCMCTK.KBK.....",
				"KCMSMCK.KBK.....",
				"KTCMCTK.KBK.....",
				".KTCTK..KKK.....",
				"..KKK...........",
			}, new[]
			{
				"................",
				"................",
				"................",
				"................",
				"................",
				".............mmm",
				"............mmmm",
				"...........mmmm.",
				"...........mmm..",
				"...........cc...",
				"................",
				"................",
				"................",
				"................",
				"................",
				"................",
			});
			return d;
		}
	}
}
