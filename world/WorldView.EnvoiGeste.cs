// SYMBIOSE — WorldView.EnvoiGeste.cs (partial de WorldView)
// Sorti de WorldView.ActionDispatch.cs (PETITS CORRECTIFS ④ d) : un geste RÉSOLU part au pont, tout
// de suite ou dès que le tube est libre. Servi par TryAction et par le clic sur la brouette
// (WorldView.TerreBrouette.cs).

using Godot;
using System.Threading.Tasks;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private void EnvoyerGeste(string verb, GDict target, GDict prms, PlantRenderer node)
		{
			// Pipe occupé (step, action ou fields en vol) → l'intention est
			// MÉMORISÉE (une seule, la dernière gagne) et partira dès que le
			// tube se libère — indispensable en Turbo où le pipe ne dort jamais.
			if (!PipeFree)
			{
				_queuedIntent = (verb, target, prms, node);
				GD.Print($"[WorldView] pipe occupé — intention {verb} mémorisée.");
				return;
			}
			LaunchAction(verb, target, prms, node);
		}

		private void LaunchAction(string verb, GDict target, GDict prms, PlantRenderer node)
		{
			RetraduireFruit(verb, target, node);   // WorldView.Recolte.cs
			GD.Print($"[WorldView] → action {verb} "
					 + (target != null ? Json.Stringify(target) : "(sans cible)")
					 + (prms != null && prms.Count > 0 ? $" params {Json.Stringify(prms)}" : "") + ".");
			_actionTargetNode = node;
			_actionCible = target;   // la réponse ne redit pas la parcelle (WorldView.FilsReseau.cs)
			var prmsArg = prms != null && prms.Count > 0 ? prms : null;
			_pendingAction = Task.Run(() => _bridge.Action(verb, target, prmsArg));
		}
	}
}
