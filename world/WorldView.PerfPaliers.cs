// SYMBIOSE — WorldView.PerfPaliers.cs (partial de WorldView, sprint RAPPORT PERF ②, D147 R6)
// Le RENDU PAR PALIER VISITÉ du rapport C. Avant, le rapport ne donnait qu'un relevé de
// rendu (la dernière fenêtre ~1 s, au palier du moment) : impossible de voir ce que coûte
// ×16 ou ×32, là où les splats pèsent. Ici, chaque fenêtre ~1 s close par PerfMesure.cs est
// versée dans l'accumulateur DE SON PALIER : temps passé, images, appels de dessin, durée
// moyenne de chaque fenêtre (pour un p95), précuisson au dernier relevé.
//
// 📖 Pédagogie :
//  - Le changement de palier est détecté en COMPARANT l'index de palier à celui vu à
//    l'image précédente (comme un détecteur de front sur une entrée en embarqué), et non
//    en s'accrochant à StepZoom : le palier change aussi par la planche L, la capture,
//    le défilé, le banc… — tous passent par `_zoomIndex`.
//  - Juste après un changement de palier, la vue cuit en rafale (pages, planches, tapis)
//    pendant ~2 s : ces images mesurent la TRANSITION, pas le palier. On les ignore
//    (`PalierIgnoreSec`) : une fenêtre ouverte avant la fin de ce délai est jetée.
//  - Le p95 porte sur les MOYENNES DES FENÊTRES ~1 s (pas sur chaque image : garder toutes
//    les images d'une longue session coûterait sans borne). Mémoire bornée : au plus
//    `FenetresMax` fenêtres par palier, la plus ancienne est écrasée au-delà.

using System.Collections.Generic;
using System.Text;

namespace Symbiose
{
	public partial class WorldView
	{
		// Délai ignoré après un changement de palier [non calibré, conception R6 : ~2 s].
		private const double PalierIgnoreSec = 2.0;
		private const int FenetresMax = 3600;   // une heure de fenêtres ~1 s par palier

		private sealed class AccuPalier
		{
			public double Sec;                  // temps mesuré (hors transitions)
			public long Images;
			public double Appels;               // somme des appels de dessin (par image)
			public readonly List<double> FenetresMs = new();   // moyenne d'image de chaque fenêtre
			public int Ecrase;                  // prochain indice écrasé une fois FenetresMax atteint
			public long PrecuissonOctets;       // BudgetCuisson.Courant au dernier relevé
		}

		private readonly Dictionary<int, AccuPalier> _paliers = new();
		private int _ppIndexVu = -1;
		private ulong _ppIgnoreJusqueUs;

		// Appelé à CHAQUE image par MesurerPerfRendu : détecte un changement de palier.
		private void SuivrePalier(ulong nowUs)
		{
			if (_zoomIndex == _ppIndexVu) return;
			_ppIndexVu = _zoomIndex;
			_ppIgnoreJusqueUs = nowUs + (ulong)(PalierIgnoreSec * 1e6);
		}

		// Appelé quand la fenêtre ~1 s se clôt (moyennes _pmFrameMs / _pmDrawMoy fraîches).
		// `debutUs` = ouverture de la fenêtre : si elle chevauche le délai ignoré, on la jette.
		private void ReleverPalier(ulong debutUs, double sec, int images)
		{
			if (images <= 0 || debutUs < _ppIgnoreJusqueUs) return;
			if (!_paliers.TryGetValue(_zoomIndex, out var a)) _paliers[_zoomIndex] = a = new AccuPalier();
			a.Sec += sec;
			a.Images += images;
			a.Appels += _pmDrawMoy * images;
			if (a.FenetresMs.Count < FenetresMax) a.FenetresMs.Add(_pmFrameMs);
			else { a.FenetresMs[a.Ecrase] = _pmFrameMs; a.Ecrase = (a.Ecrase + 1) % FenetresMax; }
			a.PrecuissonOctets = BudgetCuisson.Courant;
		}

		// Bloc du rapport C : une ligne par palier visité, dans l'ordre des paliers.
		private void EcrirePaliers(StringBuilder sb)
		{
			sb.AppendLine($"--- rendu par palier visité (hors {PalierIgnoreSec:F0} s après chaque changement) ---");
			bool aucun = true;
			for (int i = 0; i < ZoomSteps.Length; i++)
			{
				if (!_paliers.TryGetValue(i, out var a) || a.Images == 0) continue;
				aucun = false;
				var t = new List<double>(a.FenetresMs);
				t.Sort();
				// p95 au rang le plus proche (même méthode que le serveur, perf_fenetre.p95).
				double p95 = t[System.Math.Max(0, (int)System.Math.Ceiling(0.95 * t.Count) - 1)];
				sb.AppendLine($"  ×{ZoomSteps[i]} : {a.Sec:F0} s · {a.Images / a.Sec:F0} FPS "
					+ $"· image {1000.0 * a.Sec / a.Images:F1} ms (p95 {p95:F1} [sur {t.Count} fenêtres ~1 s]) "
					+ $"· {a.Appels / a.Images:F0} appels · précuisson {a.PrecuissonOctets / 1048576.0:F0} Mo");
			}
			if (aucun) sb.AppendLine("  (aucun relevé hors transition)");
		}
	}
}
