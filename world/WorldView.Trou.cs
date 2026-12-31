// SYMBIOSE — WorldView.Trou.cs (partial de WorldView, LIRE SOUS TERRE ④, EX-43)
// QUAND le trou s'ouvre au regard (visuals/ParoisTrou.cs) : au coup de bêche, puis tant que la
// bêche en main survole une parcelle creusée. Sinon, rien : le trou garde son dessin de toujours.
//
// Où regarder : `trous` du snapshot (absent = rien de creusé), donc survoler une terre fermée ne
// demande rien au moteur. Quoi montrer : la `coupe`, jointe à la réponse de `creuser`, puis
// redemandée quand le monde a changé (semaine, geste).
//
// 📖 Pédagogie — l'horloge de la coupe est le SNAPSHOT : tant que `_lastSnap` est le même objet,
// la terre n'a pas bougé et la coupe tient. La demande part sur un autre fil (Task) quand le tube
// est libre, comme les heatmaps : l'image n'attend jamais le moteur. Pendant l'aller-retour on
// garde l'ancien dessin du même trou, sinon il clignoterait à chaque semaine.

using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private const ulong TrouTenuMs = 2500;   // après le geste, même si la souris file ailleurs

		private ParoisTrou _parois;
		private (string Tuile, int R, int C)? _trouVise;      // sous la bêche, null = aucun
		private (string Tuile, int R, int C)? _trouMontre;    // celui du dessin
		private GDict _coupeSnap;                             // snapshot dont la coupe montrée est l'image
		private GDict _coupeSnapDemande;
		private Task<GDict> _pendingCoupe;                    // compté dans PipeFree
		private ulong _trouFinMs;

		// Réponse d'un geste, après ApplySnapshot : la coupe n'y est que si l'on vient de creuser.
		private void MontrerTrouCreuse(GDict res)
		{
			if (!res.ContainsKey("coupe") || res["coupe"].VariantType != Variant.Type.Dictionary) return;
			OuvrirTrou(res["coupe"].AsGodotDictionary(), _lastSnap);
			_trouFinMs = Time.GetTicksMsec() + TrouTenuMs;
		}

		private void OuvrirTrou(GDict coupe, GDict snap)
		{
			if (_parois == null)
			{
				// Au ras du sol, comme les fils de la bêche : au-dessus du paillis, sous les plantes.
				_parois = new ParoisTrou { Name = "ParoisTrou", ZIndex = 4 };
				AddWorld(_parois);
			}
			var vue = CoupeTrou.Lire(coupe, _origins);
			_parois.Montrer(vue, ReliefRiseAtPlot(vue.Tuile, vue.R, vue.C));
			_trouMontre = (vue.Tuile, vue.R, vue.C);
			_coupeSnap = snap;
		}

		/// <summary>Chaque image, avant le lancement de la semaine. Au repos : deux comparaisons.</summary>
		private void SuivreTrou()
		{
			if (_survolSale) _trouVise = TrouSousLaBeche();
			if (_pendingCoupe != null && _pendingCoupe.IsCompleted)
			{
				var rep = _pendingCoupe;
				_pendingCoupe = null;
				if (!rep.IsFaulted && rep.Result != null && rep.Result["coupe"].VariantType == Variant.Type.Dictionary)
					OuvrirTrou(rep.Result["coupe"].AsGodotDictionary(), _coupeSnapDemande);
				else _trouVise = null;   // refus ou panne : on ne redemande pas en boucle
			}
			if (_trouMontre != null && _trouMontre != _trouVise && Time.GetTicksMsec() >= _trouFinMs)
			{
				_parois.Visible = false;
				_trouMontre = null;
			}
			if (_trouVise == null || (_trouVise == _trouMontre && ReferenceEquals(_coupeSnap, _lastSnap))) return;
			if (!PipeFree || _queuedIntent != null) return;   // un regard ne double jamais un geste
			var (tuile, r, c) = _trouVise.Value;
			_coupeSnapDemande = _lastSnap;
			_pendingCoupe = Task.Run(() => _bridge.Coupe(tuile, r, c));
		}

		// La parcelle que le clic viserait, si elle est creusée ; sinon le trou DESSINÉ sous la souris.
		// Les deux diffèrent là où la terre est haute : le clic vise au niveau du sol de base, alors
		// que le trou, lui, est peint à la hauteur de sa parcelle.
		private (string, int, int)? TrouSousLaBeche()
		{
			if (_lastSnap == null || !_lastSnap.ContainsKey("trous") || !BecheEnMain()) return null;
			FindPlot(_sourisMonde, out string visee, out int r, out int c);
			(string, int, int)? vu = null;
			foreach (var kv in _lastSnap["trous"].AsGodotDictionary())
				foreach (var t in kv.Value.AsGodotArray())
				{
					string tuile = kv.Key.AsString();
					int tr = t.AsGodotArray()[0].AsInt32(), tc = t.AsGodotArray()[1].AsInt32();
					if (tuile == visee && tr == r && tc == c) return (tuile, tr, tc);
					Vector2 o = _origins[tuile] + new Vector2(tc + 0.5f, tr + 0.5f) * PlotCm;
					Vector2 e = _sourisCanvas - WorldToScreen(o.X, o.Y) + new Vector2(0f, ReliefRiseAtPlot(tuile, tr, tc));
					if (Mathf.Abs(e.X) / TileWPx + Mathf.Abs(e.Y) / TileHPx < 0.5f) vu = (tuile, tr, tc);
				}
			return vu;
		}

		// L'outil de `creuser` est dans la main, ou c'est lui que montre le curseur (geste armé).
		private bool BecheEnMain()
		{
			if (!_gestesOutil.TryGetValue("creuser", out string beche)) return false;
			return (_outils.TryGetValue(beche, out var lu) && lu.Lieu == "main")
				|| (_gesteIndex >= 0 && OutilDuCurseur(Gestes[_gesteIndex].Verb) == beche);
		}
	}
}
