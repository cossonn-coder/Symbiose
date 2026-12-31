// SYMBIOSE — WorldView.Pelletee.cs (partial de WorldView, PETITS CORRECTIFS ④ c)
// DÉPLACER UN TAS DE TERRE, sans verbe neuf pour le joueur : `creuser` armé, un clic sur un tas y
// prend une pelletée, le clic suivant la verse sur une autre parcelle de la même tuile. Ailleurs que
// sur un tas, la bêche creuse comme toujours. Le moteur reçoit UN geste, `porter_terre`, au second
// clic : lâcher avant (Échap, clic droit, autre geste) ne bouge rien et ne coûte rien.
//
// Où sont les tas : `tas_de_terre` du snapshot, {tuile: [[r, c, cm], …]}, absent sans tas.
// Avant le clic, le survol dit lequel des deux gestes va se faire : losange ocre sur un tas, et la
// phrase du bandeau. La terre tenue se voit au curseur (WorldView.ObjetEnMain.cs).
//
// 📖 Pédagogie — même patron que les autres gestes à deux temps (WorldView.DeuxTemps.cs) : la vue
// retient la source dans `_grabbedTas`, le moteur reste sans mémoire entre les deux clics.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private static readonly Color LosangeTas = new(1f, 0.72f, 0.35f);

		private (string Tuile, int R, int C)? _grabbedTas;   // d'où vient la terre tenue, null = bêche vide
		private bool _tasVise;                               // `creuser` armé, bêche vide, un tas sous la souris

		private bool TasEn(string tuile, int r, int c)
		{
			if (_lastSnap == null || !_lastSnap.ContainsKey("tas_de_terre")) return false;
			var tas = _lastSnap["tas_de_terre"].AsGodotDictionary();
			if (!tas.ContainsKey(tuile)) return false;
			foreach (var t in tas[tuile].AsGodotArray())
				if (t.AsGodotArray()[0].AsInt32() == r && t.AsGodotArray()[1].AsInt32() == c) return true;
			return false;
		}

		/// <summary>1er clic de `creuser` : sur un tas, la bêche se charge. Faux : elle creuse.</summary>
		private bool PrendrePelletee(Vector2 sol)
		{
			if (!FindPlot(sol, out string tuile, out int r, out int c) || !TasEn(tuile, r, c)) return false;
			_grabbedTas = (tuile, r, c);
			SaisieDeuxTemps("pelletée de terre prise, cliquez où la verser");
			return true;
		}

		/// <summary>2e clic : la parcelle d'arrivée. Hors cible, on le dit et la terre reste en main.</summary>
		private bool ResoudreVerser(Vector2 sol, GDict prms, out GDict target)
		{
			if (_grabbedTerre) return ResoudreVerserBrouette(sol, prms, out target);
			target = null;
			var (deTuile, deR, deC) = _grabbedTas.Value;
			if (!FindPlot(sol, out string tuile, out int r, out int c))
			{ RefusDeuxTemps("verser : aucune parcelle ici (chemin/maison)"); return false; }
			if (tuile != deTuile)
			{ RefusDeuxTemps("verser : à la bêche, la terre reste sur la tuile du tas ; plus loin, il faut la brouette"); return false; }
			if (r == deR && c == deC)
			{ RefusDeuxTemps("verser : elle vient de là, choisissez une autre parcelle"); return false; }
			target = new GDict { ["tile"] = tuile, ["r"] = deR, ["c"] = deC };
			prms["r"] = r;
			prms["c"] = c;
			_grabbedTas = null;   // saisie consommée
			return true;
		}

		/// <summary>Chaque image (UpdateCurseur) : le bandeau suit quand on entre sur un tas ou en sort.</summary>
		private void SuivreTasVise()
		{
			bool brouette = BrouetteOffreTerre && (_survolSale ? BrouetteDeTerre(_sourisCanvas) != null : _brouetteVisee);
			bool creuse = BecheArmee && _grabbedTas == null && !_grabbedTerre && !brouette;
			bool vise = creuse && (_survolSale ? FindPlot(_sourisSol, out string t, out int r, out int c) && TasEn(t, r, c) : _tasVise);
			if (vise == _tasVise && brouette == _brouetteVisee) return;
			_tasVise = vise;
			_brouetteVisee = brouette;
			UpdateActionHud();
		}

		private string RappelCreuser() =>
			_grabbedTas != null && _brouetteVisee ? " : la brouette → cliquez pour y mettre la terre"
			: _grabbedTas != null || _grabbedTerre ? " : terre en main → cliquez où la verser"
			: _brouetteVisee ? $" : la brouette ({TerreBrouette.Mots}) → cliquez pour en prendre une pelletée"
			: _tasVise ? " : un tas → cliquez pour prendre une pelletée" : "";
	}
}
