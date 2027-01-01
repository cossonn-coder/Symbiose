// SYMBIOSE — WorldView.BancConstruireReel.cs (partial de WorldView, sprint MINI-JEUX DE L'ATELIER ⑤, D185)
// BANC VM du panier et des tuteurs faits par le VRAI moteur, bloc joueur VRAI (rien de forgé, sauf le « geste sûr ») :
//  1. le geste sûr, refusé en mots tant qu'il n'est pas acquis ;
//  2. sans osier : le refus arrive tout de suite, aucun mini-jeu ne s'ouvre ;
//  3. de l'osier coupé au saule du jardin, la lettre de Gaston qui vient par les semaines, puis deux paniers : un lâche, un
//     serré ; le pont dit chacun en mots selon q ;
//  4. deux fagots à tuteurs coupés au jardin, le SECOND choisi au menu : la botte est faite, c'est ce fagot qui se vide ;
//     ensuite, « tu as déjà des tuteurs » sans mini-jeu.
// Le monde du banc est modifié : jamais un chemin de jeu. Golden non concerné.

using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const string Tresser = "Tresser un panier d'osier", Tailler = "Tailler des tuteurs";

		private static GDict AppentisLu(GDict joueur) => PlacesPiece.Appentis(joueur);

		private async Task ConstruireReel()
		{
			await GesteSurConstruire();
			if (AppentisLu(JoueurAffiche())["osier"].AsBool()) GD.Print("[BancPiece] construire : osier déjà là, refus direct non éprouvé");
			else await RefusDirect("sans osier", Tresser, "tresser|osier");

			for (int i = 0; i < 2; i++) await CouperBrin("osier", (e, d, _, masse, _) => e == "Willow" && d <= 1.5f && masse >= 3f);
			FinirLaLettreDuBasilic();
			for (int s = 0; s < 3; s++) if (_bridge.StepWeek() is GDict snap) ApplySnapshot(snap, fade: false);   // la lettre, puis le savoir
			foreach (var (m, mot) in new[] { (new MainFine(Faux: 3), "un peu lâche"), (new MainFine(), "serré") })
			{
				int avant = AppentisLu(JoueurAffiche())["paniers"].AsInt32();
				var (q, dit) = await ConstruireAuMoteur(Tresser, m);
				var ap = AppentisLu(JoueurAffiche());
				string lu = ap["paniers_qualite"].AsGodotArray().LastOrDefault().AsString();
				VerdictConstruire("moteur, panier", dit == "un panier d'osier tressé" && ap["paniers"].AsInt32() == avant + 1 && lu == mot, $"« {dit} », q = {q:0.000}, lu « {lu} »");
			}

			await CouperBrin("tuteurs, gros lot", (_, d, l, masse, droit) => droit && d is > 1.5f and < 2.4f && l >= 105f && masse >= 4.5f);
			await CouperBrin("tuteurs, une seule botte", (_, d, l, masse, droit) => droit && d < 2.4f && l >= 100f && masse is > 2.1f and < 3.9f);
			var lots = LotsATuteurs();
			if (lots.Count < 2) { VerdictConstruire("moteur, tuteurs", false, $"{lots.Count} fagot à tuteurs coupé au jardin, il en faut 2"); return; }
			var (qt, dite) = await ConstruireAuMoteur(Tailler + " avec…", new MainFine(Hauteur: 5), ligne: lots.Count - 1);
			var reste = LotsATuteurs();
			string soin = AppentisLu(JoueurAffiche())["tuteurs_qualite"].AsString(), attendu = qt < 0.4 ? "mal ébranchés" : qt < 0.75 ? "à peu près droits" : "nets et bien appointés";
			VerdictConstruire("moteur, tuteurs", dite == "une botte de tuteurs appointés" && soin == attendu, $"« {dite} », q = {qt:0.000}, lu « {soin} »");
			VerdictConstruire("moteur, fagot choisi", !reste.Contains(lots[^1]) && reste.Contains(lots[0]), $"lots {string.Join(",", lots)} → {string.Join(",", reste)}, choisi {lots[^1]}");
			await RefusDirect("tuteurs déjà taillés", Tailler, "déjà des tuteurs");
			var abri = new PlacesAbri(_bridge, null);
			var bulles = abri.Composer(new ToileInterieure(abri.Cadre.X, abri.Cadre.Y, Colors.Black), JoueurAffiche()).ConvertAll(o => o.Bulle);
			string paniers = bulles.Find(b => b.Contains("panier")), tuteurs = bulles.Find(b => b.Contains("tuteurs"));
			VerdictConstruire("moteur, bulles de l'abri", paniers?.EndsWith("un peu lâche, serré") == true && tuteurs?.EndsWith(soin) == true, $"« {paniers} », « {tuteurs} »");
		}

		// Le vrai bloc, le vrai moteur → q joué et sa phrase.
		private async Task<(double, string)> ConstruireAuMoteur(string verbe, MainFine m, int ligne = 0)
		{
			var p = PieceBanc(JoueurAffiche);
			p.SurReponse = ReponseOutilDepuisPanneau;
			var j = await OuvrirConstruire(p, verbe, ligne);
			if (j == null) { VerdictConstruire(verbe, false, $"le mini-jeu ne s'ouvre pas, « {p.MessageAffiche} »"); p.Fermer(); return (0, ""); }
			await JouerConstruire(p, m, null);
			var r = (j.Q, p.MessageAffiche);
			p.Fermer();
			await Images(2);
			return r;
		}

		private async Task RefusDirect(string quoi, string verbe, string attendu)
		{
			var p = PieceBanc(JoueurAffiche);
			p.SurReponse = ReponseOutilDepuisPanneau;
			await OuvrirJeu<MiniJeu>(p, "établi", verbe);
			VerdictConstruire($"{quoi}, refus sans mini-jeu", p.JeuOuvert == null && attendu.Split('|').Any(p.MessageAffiche.Contains), $"« {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}

		private async Task GesteSurConstruire()
		{
			var bloc = AvecMains(BlocAtelierMele(), true);
			var p = PieceBanc(() => bloc);
			p.SurReponse = ReponseOutilDepuisPanneau;
			await OuvrirJeu<MiniJeu>(p, "établi", Tresser + " — geste sûr");
			VerdictConstruire("panier, geste sûr, un clic", p.JeuOuvert == null && p.MessageAffiche.Contains("assez sûre"), $"« {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
			p = PieceBanc(() => bloc);
			p.SurReponse = ReponseOutilDepuisPanneau;
			await OuvrirConstruire(p, Tailler + " avec…", ligne: 1);
			VerdictConstruire("tuteurs, geste sûr, un clic", p.JeuOuvert == null && p.MessageAffiche.Contains("assez sûre"), $"« {p.MessageAffiche} »");
			p.Fermer();
			await Images(2);
		}

		// Le courrier tient six lettres ouvertes, pas plus, et il est plein depuis la semaine 24 : celle de la vannerie
		// n'arriverait pas. On finit celle d'Amélie (trois cueillettes de basilic) pour lui faire une place.
		private void FinirLaLettreDuBasilic()
		{
			var basilic = _plantNodes.Values.FirstOrDefault(n => IsInstanceValid(n) && n.Espece == "Basil");
			for (int i = 0; i < 3 && basilic != null; i++)
				_bridge.Action("recolter", new GDict { ["tile"] = basilic.GetMeta("tile"), ["x_cm"] = basilic.GetMeta("lx"), ["y_cm"] = basilic.GetMeta("ly") });
			foreach (var l in _bridge.Courrier().Select(l => l.AsGodotDictionary()).Where(l => l["id"].AsString() == "lettre_pots_amelie"))
				GD.Print($"[BancPiece] construire, lettre du basilic finie : {(l["accomplie"].AsBool() ? "ok" : "ÉCHEC")}");
		}

		private List<int> LotsATuteurs() => AppentisLu(JoueurAffiche())["fagots"].AsGodotArray().Select(f => f.AsGodotDictionary())
			.Where(f => f["recettes"].AsGodotArray().Contains("tuteurs")).Select(f => f["id"].AsInt32()).ToList();

		// Coupe et garde le premier brin qui plaît (classe d'espèce de la vue, diamètre moyen, longueur, masse, droit), puis une semaine passe
		// (sinon deux coupes voisines fusionnent en un fagot). Les vraies règles restent au moteur, ici on cherche.
		private async Task CouperBrin(string quoi, System.Func<string, float, float, float, bool, bool> plait)
		{
			ReponseOutilDepuisPanneau(_bridge.SaisirOutil("scie"));
			foreach (var n in _plantNodes.Values.Where(n => IsInstanceValid(n) && n.StructureLue != null))
			{
				var segs = n.StructureLue.Segments;
				for (int i = 1; i < segs.Count; i++)
				{
					var dedans = new HashSet<int> { i };
					for (int k = i + 1; k < segs.Count; k++) if (dedans.Contains(segs[k].Parent)) dedans.Add(k);
					float cm = dedans.Sum(k => segs[k].LengthCm);
					// Diamètre moyen pesé par la masse de bois, comme le fagot au moteur (`diam_pondere`) : sinon un brin
					// d'« osier » arrive à l'appentis en fagot de saule trop gros pour tresser.
					float masseBois = dedans.Sum(k => segs[k].LengthCm * segs[k].ThicknessCm * segs[k].ThicknessCm);
					float diam = dedans.Sum(k => segs[k].LengthCm * segs[k].ThicknessCm * segs[k].ThicknessCm * segs[k].ThicknessCm) / masseBois;
					float longueur = dedans.Max(k => (segs[k].Base + segs[k].Dir * segs[k].LengthCm - segs[i].Base).Length());
					if (!plait(n.Espece, diam, longueur, cm / 30f, dedans.All(k => segs[k].Dir.Z >= 0.87f))) continue;
					var resp = _bridge.Action("couper", new GDict { ["tile"] = n.GetMeta("tile"), ["x_cm"] = n.GetMeta("lx"), ["y_cm"] = n.GetMeta("ly"), ["segment"] = i },
						new GDict { ["garder_bois"] = true });
					GD.Print($"[BancPiece] coupe {quoi} : {n.Espece} segment {i}, {diam:0.0} × {longueur:0} cm : « {resp?["result"].AsGodotDictionary()["message"]} »");
					if (_bridge.StepWeek() is GDict snap) ApplySnapshot(snap, fade: false);
					await Images(3);
					return;
				}
			}
			GD.Print($"[BancPiece] ÉCHEC : aucun brin à couper au jardin ({quoi})");
		}
	}
}
