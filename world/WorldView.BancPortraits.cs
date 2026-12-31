// SYMBIOSE — WorldView.BancPortraits.cs (partial de WorldView, PRÉCUISSON SPLATS ⑦)
// BANC VM : ouvre la consultation sur une fiche d'ENCYCLOPÉDIE ou du MAGAZINE pour
// voir les portraits d'espèce (D6) avant le F5. « Yeux » de l'agent sur la VM sans
// écran — pas un livrable joueur. Inactif sans l'argument.
//
// Arguments (après `--`) :
//   --capture-portraits=encyclo:<clé>    fiche d'encyclopédie (ex. encyclo:tomate) ;
//                                        le niveau vient du pont → combiner avec
//                                        --capture-palier3=1 (niveau 3) ou rien de plus
//                                        (espèce non vue → pas de fiche, pas de portrait)
//   --capture-portraits=magazine:<clé>   fiche produit du magazine (portrait mûr)
//   --capture-portraits=encyclo:<clé>:suivante   idem, puis flèche → (fiche voisine, ⑥)
//   --capture-portraits=ciel             planche des 6 états de l'encart ciel (D146 q)
//   --capture-portraits=semis            onglet « Semis intérieur » (D148, retours ⑥)
//   --capture-portraits=semis:X,Y        idem, puis 2 s après : « Repiquer » du 1er godet
//                                        vivant et clic au point MONDE X,Y (cm) ; verdict
//                                        `[Semis]` au journal (message du pont)
//
// 📖 Pédagogie : la consultation construit ses onglets elle-même ; on retrouve le
// contenu voulu en parcourant l'arbre de nœuds (`is EncyclopediePanel`), puis on
// lui demande d'ouvrir la fiche — le même chemin qu'un clic dans l'index.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		private static readonly string CapturePortraits = ArgCapture("portraits");

		// Appelé en fin d'AppliquerCapture (debug palier3 éventuel déjà envoyé).
		private void LancerBancPortraits()
		{
			string[] a = CapturePortraits?.Split(':');
			if (a?.Length >= 1 && a[0] == "ciel") { BancCiel(); return; }   // WorldView.BancCiel.cs
			if (a?.Length >= 1 && a[0] == "semis") { BancSemis(a.Length > 1 ? a[1] : null); return; }
			if (a == null || a.Length < 2) return;
			GetTree().CreateTimer(2.0).Timeout += () =>
			{
				bool magazine = a[0] == "magazine";
				OuvrirConsultation(magazine ? "Magazine" : "Encyclopédie");
				foreach (Node n in _consultation.FindChildren("*", "", true, false))
				{
					if (!magazine && n is EncyclopediePanel enc) enc.OuvrirFiche(a[1]);
					if (magazine && n is MagazinePanel mag) mag.OuvrirFiche(a[1]);
				}
				GD.Print($"[Capture] portraits : fiche {CapturePortraits} ouverte.");
				if (a.Length < 3 || a[2] != "suivante") return;
				// Navigation (⑥) : une flèche → simulée 2 s après, par le chemin du clavier.
				GetTree().CreateTimer(2.0).Timeout += () =>
				{
					Input.ParseInputEvent(new InputEventKey { Keycode = Key.Right, Pressed = true });
					GD.Print("[Capture] portraits : flèche → envoyée.");
				};
			};
		}

		// Onglet Semis intérieur ouvert ; avec un point, repiquage de bout en bout.
		private void BancSemis(string point)
		{
			GetTree().CreateTimer(2.0).Timeout += () =>
			{
				var godets = LireGodets();
				OuvrirConsultation("Semis intérieur");
				GD.Print($"[Semis] onglet ouvert : {godets.Count} godet(s) · "
					+ string.Join(", ", godets.ConvertAll(g => $"{g.Index}:{g.Nom ?? "vide"}/{g.Stade}/{(g.Vivant ? "vivant" : "-")}")));
				if (point == null) return;
				GetTree().CreateTimer(2.0).Timeout += () =>
				{
					var g = godets.Find(x => x.Vivant);
					if (g.Nom == null) { GD.Print("[Semis] aucun godet vivant."); return; }
					RepiquerDepuisOnglet(g.Index);
					GD.Print($"[Semis] repiquer godet {g.Index} : en main = {VerbeEnMain() ?? "rien"}, onglet fermé = {_consultation == null}");
					string[] p = point.Split(',');
					TryAction(PointACliquer(new Vector2(ParseFloat(p[0]), ParseFloat(p[1]))), false);
					GetTree().CreateTimer(3.0).Timeout += () =>
						GD.Print($"[Semis] après le clic au plot : « {_lastActionMsg} » · godets restants : "
							+ string.Join(", ", LireGodets().ConvertAll(x => $"{x.Index}:{x.Nom ?? "vide"}")));
				};
			};
		}
	}
}
