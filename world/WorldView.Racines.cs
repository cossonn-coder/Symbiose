// SYMBIOSE — WorldView.Racines.cs (partial de WorldView, sprint SOUS-SOL COMMUN ⑥)
// L'entrée « racines » du cycle F6 : les parcelles où vont les racines de la plante
// SURVOLÉE, y compris sous l'allée et dans la ceinture (jamais sous la maison).
// Mode technique, comme les autres heatmaps.
//
// 📖 Pédagogie — pourquoi ce n'est pas un champ comme les autres : une heatmap est une
// grille PAR TUILE, demandée au serveur (commande `fields`). Les racines, elles,
// appartiennent à UNE plante et sortent des tuiles. Le pont les donne donc avec chaque
// plante (`plants[].parcelles` = [[ligne, colonne], …], cellules MONDE de 50 cm, pont
// 0.6.51, option d'init `sous_sol` posée par SimBridge.Init). Elles sont déjà là, dans le
// dernier snapshot : ce mode n'envoie AUCUNE requête, il relit le dict de la plante
// (`_plantPayloads`, comme le dossier F2).
//
// Teinte unie : le pont ne dit pas combien de racines vont dans chaque parcelle.

using Godot;
using System.Collections.Generic;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		// Plante dont les parcelles sont dessinées (son dict du snapshot), null = aucune.
		private GDict _racinesDe;
		private int _parcelles, _parcellesHors;   // légende : en tout, et hors des tuiles

		private bool ModeRacines => _overlayOn && _fieldNames != null
			&& _fieldNames[_fieldIndex] == FieldOverlay.ChampRacines;

		// Appelée par UpdateInfoBulle, qui vient de chercher la plante survolée : seulement
		// quand le survol a pu changer (souris, caméra, rotation, semaine appliquée). Le dict
		// d'une plante est neuf à chaque snapshot : le même objet = rien à redessiner.
		private void MajRacines(PlantRenderer plante)
		{
			if (!ModeRacines) return;
			GDict p = null;
			if (plante != null) _plantPayloads.TryGetValue(DossierKey(plante), out p);
			if (ReferenceEquals(p, _racinesDe) && _fieldOverlay.FieldName == FieldOverlay.ChampRacines) return;
			_racinesDe = p;
			_parcellesHors = 0;
			var centres = new List<Vector2>();
			if (p != null && LectureSnap.A(p, "parcelles"))   // absent : plante morte, pont < 0.6.51
				using (var parcelles = LectureSnap.Tab(p, "parcelles"))
					for (int i = 0; i < parcelles.Count; i++)
						using (var lc = LectureSnap.Tab(parcelles, i))
							centres.Add(CentreParcelle((int)LectureSnap.D(lc, 0), (int)LectureSnap.D(lc, 1)));
			_parcelles = centres.Count;
			_fieldOverlay.SetRacines(centres.ToArray());
			UpdateFieldHud();
		}

		// Centre écran d'une cellule du monde, remonté du relief dans une tuile (comme le
		// losange de survol) ; l'allée et la ceinture n'ont pas de relief.
		private Vector2 CentreParcelle(int ligne, int colonne)
		{
			var w = new Vector2((colonne + 0.5f) * PlotCm, (ligne + 0.5f) * PlotCm);
			float relief = 0f;
			if (FindPlot(w, out string tile, out int r, out int c)) relief = ReliefRiseAtPlot(tile, r, c);
			else _parcellesHors++;
			return WorldToScreen(w.X, w.Y) - new Vector2(0f, relief);
		}

		private string LegendeRacines() => _racinesDe == null ? "survoler une plante"
			: $"[color=#{FieldOverlay.CouleurRacines.ToHtml(false)}]█[/color] {LectureSnap.S(_racinesDe, "name")}, "
			  + $"{_parcelles} parcelles dont {_parcellesHors} hors des tuiles (allée, ceinture)";
	}
}
