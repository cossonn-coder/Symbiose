// SYMBIOSE — IconesSplats.cs (sprint ICÔNES EN SPLATS ①)
// LES ICÔNES CUITES EN SPLATS : le manifeste `assets/splats/icones/icones.json` (écrit par
// tools/splat/cuire_icones.js) donne, par verbe, une grille 16×16 de lettres et son point
// chaud — EXACTEMENT le format des grilles C# (visuals/icones/Icones*.cs). Seule la fabrication
// change (un objet sculpté en 3D, réduit à 16 px) ; toute la chaîne d'affichage (cache de
// textures, curseur, silhouettes, animations, témoin de l'automate) est celle d'IconeGeste.
//
// PRÉFÉRENCE ET REPLI : `IconeGeste.Grille` et `IconeGeste.PointChaud` demandent d'abord ici ;
// on ne répond que si les splats sont ACTIFS (Maj+F11 / SYMBIOSE_SPLATS=0, interrupteur commun
// PlantRenderer.SplatsActifs) ET que le verbe est cuit. Sinon null → la grille C# (rien n'est
// supprimé). Une entrée mal formée (pas 16×16, lettre hors alphabet, point chaud hors dessin)
// est ÉCARTÉE au chargement, avec un avertissement : le repli C# prend sa place.
//
// Main gantée du curseur : section `mains` (pose → grille), lue par WorldView.Curseur.cs.
// ③ : section `objets` (verbe → grille de l'objet porté entre les deux clics, lue par
// WorldView.ObjetEnMain.cs, repli visuals/icones/ObjetsEnMain.cs) et section `pastilles`
// (sorte → clé → grille des pastilles de réglage, écrite par tools/splat/cuire_pastilles.js, lue
// par world/ReglagePastille.cs sous la clé « sorte/clé » : graine/Tomato, substrat/compost,
// paillis/brf — repli : le `_Draw` de la pastille).
//
// 📖 Pédagogie C# : chargement PARESSEUX (`_charge`) — le fichier n'est lu qu'à la première
// question, une fois pour toute la partie. Les grilles sont des `string[]` immuables : on peut
// les rendre telles quelles aux appelants sans copie.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal static class IconesSplats
	{
		private const string Chemin = SplatPlanches.Dossier + "icones/icones.json";

		private static bool _charge;
		private static readonly Dictionary<string, (string[] Grille, (int X, int Y) Chaud)> _icones = new();
		private static readonly Dictionary<string, (string[] Grille, (int X, int Y) Chaud)> _mains = new();
		private static readonly Dictionary<string, (string[] Grille, (int X, int Y) Chaud)> _objets = new();
		private static readonly Dictionary<string, (string[] Grille, (int X, int Y) Chaud)> _pastilles = new();

		/// <summary>Les splats sont-ils la source préférée des icônes ?</summary>
		public static bool Actif => PlantRenderer.SplatsActifs;

		/// <summary>Grille cuite du verbe, ou null (splats éteints, verbe non cuit).</summary>
		public static string[] Grille(string verbe) =>
			verbe != null && Actif && Lire(_icones, verbe, out var e) ? e.Grille : null;

		/// <summary>Point chaud de la grille CUITE (vrai seulement si `Grille` en rend une).</summary>
		public static bool PointChaud(string verbe, out (int X, int Y) p)
		{
			p = default;
			if (verbe == null || !Actif || !Lire(_icones, verbe, out var e)) return false;
			p = e.Chaud;
			return true;
		}

		/// <summary>Main gantée cuite (`pointer`…), ou null → la main dessinée du curseur.</summary>
		public static string[] Main(string pose, out (int X, int Y) chaud)
		{
			chaud = default;
			if (!Actif || !Lire(_mains, pose, out var e)) return null;
			chaud = e.Chaud;
			return e.Grille;
		}

		/// <summary>Objet en main cuit du verbe (③), ou null → la grille de ObjetsEnMain.cs.</summary>
		public static string[] Objet(string verbe) =>
			verbe != null && Actif && Lire(_objets, verbe, out var e) ? e.Grille : null;

		/// <summary>Pastille de réglage cuite (③) sous « sorte/clé », ou null → le `_Draw` de
		/// ReglagePastille.</summary>
		public static string[] Pastille(string motif) =>
			motif != null && Actif && Lire(_pastilles, motif, out var e) ? e.Grille : null;

		/// <summary>Objets en main cuits (vérification de démarrage), splats actifs ou non.</summary>
		public static IEnumerable<string> Objets()
		{
			Charger();
			return _objets.Keys;
		}

		/// <summary>Toutes les icônes cuites (vérification de démarrage), splats actifs ou non.</summary>
		public static IEnumerable<string> Verbes()
		{
			Charger();
			return _icones.Keys;
		}

		/// <summary>Entrées écartées au chargement (vérification de démarrage).</summary>
		public static readonly List<string> Ecartees = new();

		private static bool Lire(Dictionary<string, (string[], (int, int))> table, string cle,
			out (string[] Grille, (int X, int Y) Chaud) e)
		{
			Charger();
			return table.TryGetValue(cle, out e);
		}

		private static void Charger()
		{
			if (_charge) return;
			_charge = true;
			if (!FileAccess.FileExists(Chemin)) { GD.PushWarning($"[Icones] manifeste absent : {Chemin} (grilles C#)"); return; }
			var man = Json.ParseString(FileAccess.GetFileAsString(Chemin)).AsGodotDictionary();
			Remplir(man, "icones", _icones);
			Remplir(man, "mains", _mains);
			Remplir(man, "objets", _objets);
			// Pastilles : une section par sorte, rangées à plat sous « sorte/clé ».
			if (man.ContainsKey("pastilles"))
				foreach (var (sorte, d) in man["pastilles"].AsGodotDictionary())
					Remplir(d.AsGodotDictionary(), null, _pastilles, sorte.AsString() + "/");
			GD.Print($"[Icones] splats : {_icones.Count} icône(s), {_mains.Count} main(s), {_objets.Count} objet(s), "
					 + $"{_pastilles.Count} pastille(s), {Ecartees.Count} écartée(s).");
		}

		// `section` null = `man` EST la section (pastilles : une sous-section par sorte) ;
		// `prefixe` précède chaque clé rangée (« graine/ »).
		private static void Remplir(Godot.Collections.Dictionary man, string section,
			Dictionary<string, (string[], (int, int))> table, string prefixe = "")
		{
			if (section != null && !man.ContainsKey(section)) return;
			var entrees = section == null ? man : man[section].AsGodotDictionary();
			foreach (var (cle, val) in entrees)
			{
				var d = val.AsGodotDictionary();
				string[] g = d["grille"].AsStringArray();
				var pc = d["point_chaud"].AsGodotArray();
				(int X, int Y) p = (pc[0].AsInt32(), pc[1].AsInt32());
				string nom = $"{section ?? "pastilles"}.{prefixe}{cle.AsString()}";
				if (!IconeGeste.Valide(g)) { Ecartees.Add($"{nom} : grille qui n'est pas 16×16 dans l'alphabet"); continue; }
				if (p.X < 0 || p.X >= IconeGeste.Cote || p.Y < 0 || p.Y >= IconeGeste.Cote || g[p.Y][p.X] == '.')
				{ Ecartees.Add($"{nom} : point chaud ({p.X}, {p.Y}) hors du dessin"); continue; }
				table[prefixe + cle.AsString()] = (g, p);
			}
		}
	}
}
