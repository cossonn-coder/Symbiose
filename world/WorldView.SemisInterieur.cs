// SYMBIOSE — WorldView.SemisInterieur.cs (partial de WorldView, retours F5 splats ⑥, D148)
// Le câblage de l'onglet « SEMIS INTÉRIEUR » : la vue lit les godets DANS la maison
// au dernier snapshot (bloc `containers`, drapeau `interieur`, pont 0.6.25), les passe
// au panneau (SemisInterieurPanel) et exécute le geste choisi :
//   · repiquer → 1er temps rempli (motte en main, comme un clic sur le pot) + panneau
//     fermé ; le 2e clic du joueur sur un plot part par TryAction → ResoudreRepiquer ;
//   · semer → `planter_conteneur` envoyé tout de suite sur le godet, avec la graine
//     choisie dans la banque (même verbe, mêmes paramètres qu'un clic sur un pot).
// Aucune donnée de pont nouvelle, moteur intouché : le serveur reste seul juge (gating
// du geste, Vigueur, plot valide) et répond au HUD comme pour un clic dans le monde.

using Godot;
using System.Collections.Generic;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		// Godets `interieur` du dernier snapshot, dans l'ordre du pont (index conservé).
		private List<SemisInterieurPanel.Godet> LireGodets()
		{
			var godets = new List<SemisInterieurPanel.Godet>();
			if (_lastSnap == null || !_lastSnap.ContainsKey("containers")) return godets;
			int idx = 0;
			foreach (var cv in _lastSnap["containers"].AsGodotArray())
			{
				var ct = cv.AsGodotDictionary();
				if (ct.ContainsKey("interieur") && ct["interieur"].AsBool())
					godets.Add(Godet(idx, ct));
				idx++;
			}
			return godets;
		}

		// Le plant du godet (le 1er vivant, sinon le 1er tout court) ; aucun = godet vide.
		private static SemisInterieurPanel.Godet Godet(int idx, GDict ct)
		{
			GDict plant = null;
			foreach (var pv in ct["plants"].AsGodotArray())
			{
				var p = pv.AsGodotDictionary();
				bool vivant = !(p.ContainsKey("dead") && p["dead"].AsBool());
				if (plant == null || vivant) plant = p;
				if (vivant) break;
			}
			if (plant == null) return new(idx, null, null, null, false);
			return new(idx, plant["name"].AsString(), plant["species"].AsString(),
					   plant["stage_name"].AsString(),
					   !(plant.ContainsKey("dead") && plant["dead"].AsBool()));
		}

		// Onglet construit pour la consultation (WorldView.Hub.cs) : met la sim en pause
		// comme une voix — on regarde ses semis, le monde attend.
		private ConsultationPanel.Onglet OngletSemis()
		{
			var panneau = new SemisInterieurPanel();
			panneau.Poser(LireGodets(), RepiquerDepuisOnglet, SemerDepuisOnglet,
						  _seeds.Count > 0 ? _seeds[_seedIndex].Key : null);
			return OngletVoix("Semis intérieur", panneau);
		}

		// REPIQUER : le geste est armé (comme à la palette), puis le godet SAISI — l'état
		// exact d'un 1er clic sur le pot (ResoudreRepiquer) ; le panneau se ferme.
		private void RepiquerDepuisOnglet(int index)
		{
			int g = IndexDuVerbe("repiquer");
			if (g < 0) return;
			SelectGeste(g);              // remet aussi les autres saisies à zéro
			_grabbedRepiquage = index;   // 1er temps rempli
			_consultation?.Fermer();
			SaisieDeuxTemps("plant sorti avec sa motte — cliquez le plot où le mettre en terre");
		}

		// SEMER : `planter_conteneur` sur le godet, graine courante (cf. CiblePotPourPlanter).
		private void SemerDepuisOnglet(int index)
		{
			if (_seeds.Count == 0) return;
			var target = new GDict { ["container"] = index };
			var prms = new GDict { ["species"] = _seeds[_seedIndex].Key };
			_consultation?.Fermer();
			if (PipeFree) LaunchAction("planter_conteneur", target, prms, null);
			else _queuedIntent = ("planter_conteneur", target, prms, null);
		}
	}
}
