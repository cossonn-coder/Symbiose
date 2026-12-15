// SYMBIOSE — WorldView.PerfHorsJeu.cs (partial de WorldView, sprint RAPPORT DES GELS ②, D154 D1)
// Les fenêtres « HORS JEU » : quand la fenêtre du jeu perd le focus (Nico passe à une autre
// application, copie le rapport…) ou est réduite, les temps d'image mesurés ne disent rien du
// jeu — Windows peut endormir l'application, Godot ralentit son rendu. Cas réel : une fenêtre
// ×2 de 16 030 ms pour 2 images, pendant que Nico collait le rapport C ailleurs. Ces mesures
// sont MARQUÉES, EXCLUES des statistiques et LISTÉES À PART (comme le serveur le fait pour
// les ticks contaminés : une mesure prise quand la machine fait autre chose est écartée,
// mais on dit combien on en a écarté).
//
// Ce qui est exclu :
//  • fenêtres ~1 s du rendu par palier (PerfPaliers.cs) → FPS, image moyenne, p95, et la
//    « pire fenêtre » (PerfPalierCause.cs, qui n'est relevée que pour les fenêtres comptées) ;
//  • mesure d'arrivée d'un palier (changement → file de cuisson au repos) : abandonnée ;
//  • distribution du banc E (PerfMesure.cs) et à-coups (PerfAcoups.cs) : image par image ;
//  • fenêtre d'à-coup de zoom (ZoomJournal.cs) : marquée, sortie de la synthèse par paire.
//
// 📖 Pédagogie Godot/C# :
//  - `_Notification(int what)` est le « vecteur d'interruption » générique d'un nœud Godot :
//    le moteur y livre des événements numérotés (entrée dans l'arbre, focus, fermeture…).
//    On compare `what` aux constantes `Node.Notification…`.
//  - Deux familles de focus, gardées TOUTES LES DEUX (doc Godot 4.6) :
//      · `NotificationApplicationFocusOut/In` : l'APPLICATION entière perd/reprend le focus
//        au profit du bureau ou d'un autre programme (« implémenté sur desktop ») ;
//      · `NotificationWMWindowFocusOut/In` : la FENÊTRE ancêtre du nœud (ici la fenêtre
//        racine) perd/reprend le focus ; reçu aussi en cas de bascule vers une autre appli.
//    Le focus est « perdu » si l'UNE des deux le dit (OU logique) : si un pilote n'émet que
//    l'une, on ne rate rien. Nos menus (Palette, Tiroir) sont des sous-fenêtres INTÉGRÉES
//    (embed_subwindows par défaut) : elles ne retirent pas le focus à la fenêtre racine.
//  - « Réduite » n'a pas de notification dédiée : on INTERROGE (polling) l'état de la fenêtre
//    à chaque image par `DisplayServer.WindowGetMode()` — un appel bon marché.
//  - Une image (intervalle entre deux appels de MesurerPerfRendu) est hors jeu si l'état
//    hors jeu valait VRAI à son début OU à sa fin, OU s'il a basculé pendant : l'image géante
//    qui SUIT une restauration (16 s) commence en effet hors jeu et finit en jeu. C'est un
//    détecteur de front + niveau, comme sur une entrée logique en embarqué.

using Godot;
using System.Globalization;
using System.Text;

namespace Symbiose
{
	public partial class WorldView
	{
		// État courant, mis à jour par les notifications (focus) et le polling (réduite).
		private bool _hjFocusAppPerdu, _hjFocusFenPerdu, _hjReduite;
		private int _hjBascules;              // nombre de bascules d'état (toutes causes)
		private int _hjBasculesVues;          // valeur au début de l'image en cours
		private bool _hjEtaitHorsJeu;         // état au début de l'image en cours
		// Image courante hors jeu ? (lu par PerfPaliers / ZoomJournal / PerfMesure).
		private bool _imageHorsJeu;
		// Fenêtre ~1 s en cours touchée par au moins une image hors jeu.
		private bool _hjFenetreTouchee;
		// Bilan du rapport C : fenêtres exclues, durée cumulée, épisodes par cause.
		private int _hjFenetres, _hjEpisodesFocus, _hjEpisodesReduite;
		private double _hjSec;
		// Banc E : images exclues de la distribution et leur durée.
		private int _distHjImages;
		private double _distHjMs;

		private bool FocusPerdu => _hjFocusAppPerdu || _hjFocusFenPerdu;

		public override void _Notification(int what)
		{
			bool avant = FocusPerdu;
			if (what == NotificationApplicationFocusOut) _hjFocusAppPerdu = true;
			else if (what == NotificationApplicationFocusIn) _hjFocusAppPerdu = false;
			else if (what == NotificationWMWindowFocusOut) _hjFocusFenPerdu = true;
			else if (what == NotificationWMWindowFocusIn) _hjFocusFenPerdu = false;
			else return;
			if (FocusPerdu == avant) return;
			_hjBascules++;
			if (FocusPerdu) _hjEpisodesFocus++;
		}

		/// <summary>Appelé à chaque image par MesurerPerfRendu, AVANT les échantillonneurs :
		/// décide si l'image qui vient de finir est hors jeu (`_imageHorsJeu`).</summary>
		private void SuivreHorsJeu()
		{
			bool reduite = DisplayServer.WindowGetMode() == DisplayServer.WindowMode.Minimized;
			if (reduite != _hjReduite)
			{
				_hjReduite = reduite;
				_hjBascules++;
				if (reduite) _hjEpisodesReduite++;
			}
			bool maintenant = FocusPerdu || _hjReduite;
			_imageHorsJeu = _hjEtaitHorsJeu || maintenant || _hjBascules != _hjBasculesVues;
			_hjEtaitHorsJeu = maintenant;
			_hjBasculesVues = _hjBascules;
			if (_imageHorsJeu)
			{
				_hjFenetreTouchee = true;
				_ppTransDebutUs = 0;   // arrivée de palier faussée : abandonnée (PerfPaliers.cs)
			}
		}

		/// <summary>Clôture d'une fenêtre ~1 s : vrai si elle doit être EXCLUE (comptée à part).</summary>
		private bool FermerFenetreHorsJeu(double sec)
		{
			bool touchee = _hjFenetreTouchee;
			_hjFenetreTouchee = false;
			if (!touchee) return false;
			_hjFenetres++;
			_hjSec += sec;
			return true;
		}

		/// <summary>Banc E : une image hors jeu n'entre pas dans la distribution. On recale les
		/// références des à-coups (postes, GC) pour que l'image suivante ne porte pas son travail,
		/// et on RETIRE ses postes CPU des cumuls (sinon « inexpliqué » serait faussé).</summary>
		private void ExclureImageDistribution(double frameMs)
		{
			_distHjImages++;
			_distHjMs += frameMs;
			PerfPostes.Copier(_acCour);
			for (int i = 0; i < PerfPostes.Nombre; i++) _acCour[i] -= _acPrec[i];
			PerfPostes.Retirer(_acCour);   // après retrait, les cumuls valent de nouveau _acPrec
			_acGcPrecMs = GcPauseMs();
			_acGcNbPrec = GcNombre();
			RecalerResteAcoups();          // reste ventilé : l'image exclue ne compte pas (③)
		}

		/// <summary>Ligne du rapport C (bloc « rendu par palier visité »).</summary>
		private string LigneHorsJeu() => _hjFenetres == 0
			? $"hors jeu : aucune fenêtre (focus perdu ×{_hjEpisodesFocus}, réduite ×{_hjEpisodesReduite})"
			: string.Create(CultureInfo.InvariantCulture,
				$"hors jeu (exclues ci-dessous) : {_hjFenetres} fenêtres, {_hjSec:F1} s cumulées "
				+ $"(focus perdu ×{_hjEpisodesFocus}, réduite ×{_hjEpisodesReduite})");

		/// <summary>Ligne du banc E : images exclues de la distribution.</summary>
		private void EcrireHorsJeuDistribution(StringBuilder sb)
		{
			if (_distHjImages == 0) return;
			sb.AppendLine(string.Create(CultureInfo.InvariantCulture,
				$"  hors jeu (focus perdu / réduite) : {_distHjImages} images, {_distHjMs / 1000.0:F1} s exclues"));
		}
	}
}
