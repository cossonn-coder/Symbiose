// SYMBIOSE — WorldView.MainEffort.cs (partial de WorldView, sprint GESTES DE MAIN ④, D165)
// L'EFFORT SE VOIT, SANS BARRE (conception_bornes_outils.md §3.4, philo #5). Pendant un `tirer`
// (WorldView.Main.cs pose `EtatForceMain` 0-4, `ForceMain`, `MainSaisie`) :
//   • LE CURSEUR est la main gantée qui se CRISPE : une grille par état (IconesMainForce.cs),
//     de la main ouverte au poing serré ; la main lâchée, l'icône du geste revient ;
//   • LA PLANTE SAISIE se TEND puis PLIE vers où l'on tire : un cisaillement (Skew) du nœud
//     autour de son collet — le collet ne bouge pas, l'apex se couche, comme la flexion au
//     vent (PlantRenderer.Wind.cs). Au-delà de sa résistance elle CÈDE : elle s'étire vers le
//     haut, comme une racine qui lâche. Une plante hors de portée (sonde `borne`) ne bouge pas.
// APERÇU PUREMENT VISUEL : le moteur ne tranche qu'au relâcher (indemne / plié / arraché…).
// La lecture F / R n'est qu'une anticipation, à partir de la résistance SONDÉE à l'appui.
//
// Pourquoi pas les poses de vent cuites (piste de la conception, vérifiée au code et ÉCARTÉE) :
// l'atlas ne plie que dans la direction du vent cuite (`WindWave.BakedDir`), et par temps calme
// il ne peint QU'UNE pose (`BakePosesUtiles`) — la plante tirée ne plierait pas. Le cisaillement
// du nœud vaut pour l'image cuite, les pièces splats et la surbrillance (même canvas item),
// sans recuisson ni coût ; il est quantifié en 8 crans comme les 8 poses de vent.
//
// 📖 Pédagogie Godot : `Node2D.Skew` incline l'axe vertical du nœud : un point à la hauteur h
// au-dessus de l'origine glisse de h·sin(skew) — l'origine (ici le collet) reste fixe. Rien
// n'est redessiné : c'est la matrice de transformation qui change, la carte graphique fait le
// reste. On remet Skew = 0 et Scale = 1 quand la main lâche.

using Godot;

namespace Symbiose
{
	public partial class WorldView
	{
		// --- Placeholders F5 (ressenti seul) --------------------------------------------------
		private const float TensionTendRad = 0.06f;    // inclinaison à la fin de « se tend » (~3°)
		private const float TensionPlieRad = 0.45f;    // inclinaison juste avant de céder (~26°), tige souple
		private const float TensionEtirement = 0.03f;  // allongement vertical pendant la tension
		private const float CedeEtirement = 0.10f;     // allongement quand elle cède (la racine lâche)
		private const float TensionGlissePx = 24f;     // glisser horizontal qui donne la pleine direction
		private const int TensionCrans = 8;            // crans d'inclinaison (= 8 poses de vent)
		// MIROIR de `sim/actions/main_tirer.SEUIL_EFFET` (0,5) : sous ce rapport F/R le moteur rend
		// « indemne », au-dessus « plié ». Aperçu seulement — c'est le moteur qui décide.
		private const float ApercuSeuilPlie = 0.5f;

		private ImageTexture[] _mainEtatsTex;   // les 5 états, cuits une fois (échelle du curseur)
		private int _mainEtatMontre = -1;
		private PlantRenderer _plantTendue;

		/// <summary>Chaque frame d'un appui de la main (MajMain) : curseur à l'état de force,
		/// plante tendue selon F / R. `tire` faux = encore un pincement possible : rien.</summary>
		private void MajEffortMain(bool tire)
		{
			if (!tire) return;
			MontrerEtatMain(EtatForceMain);
			TendrePlante(MainSaisie);
		}

		/// <summary>La main lâche (FinirMain) : la plante se redresse, l'icône du geste revient.</summary>
		private void RelacherEffortMain()
		{
			if (_plantTendue != null && IsInstanceValid(_plantTendue))
			{
				_plantTendue.Skew = 0f;
				_plantTendue.Scale = Vector2.One;
			}
			_plantTendue = null;
			if (_mainEtatMontre < 0) return;
			_mainEtatMontre = -1;
			if (_curseurIcone) PoserReposCurseur(IconeGeste.Texture(_curseurVerbe, CurseurEchelle));
			else Input.SetDefaultCursorShape(Input.CursorShape.Arrow);
		}

		// Le curseur ne change qu'au changement d'état (5 images au plus par tirer). Même point
		// chaud que l'icône `tirer` pour les 5 : c'est le dessin qui se crispe, pas le point visé.
		// Si `pincer` est armé, un appui qui devient un tirer montre aussi la main.
		private void MontrerEtatMain(int etat)
		{
			if (etat < 0 || etat == _mainEtatMontre || !IconeGeste.PointChaud("tirer", out var p)) return;
			_mainEtatsTex ??= System.Array.ConvertAll(IconesMainForce.Etats, g => IconeGeste.Cuire(g, CurseurEchelle));
			ArreterAnimationCurseur();   // le « tap » de l'appui s'efface devant la main qui serre
			_mainEtatMontre = etat;
			Input.SetCustomMouseCursor(_mainEtatsTex[etat], FormeGeste, Centre(p));
			Input.SetDefaultCursorShape(FormeGeste);
		}

		private void TendrePlante(PlantRenderer p)
		{
			if (p == null || !IsInstanceValid(p)) return;
			_plantTendue = p;
			if (_sondeRefus != null) { p.Skew = 0f; p.Scale = Vector2.One; return; }   // hors de portée : rien ne bouge
			// Rapport F / R : la résistance sondée (fraction de force_max) ; inconnue → R = force_max.
			float r = _mainResistance > 0f ? _mainResistance : 1f;
			float q = ForceMain / r;
			float incl, etire;
			if (q < ApercuSeuilPlie)        // se tend : à peine incliné, la tige se raidit
			{
				float u = q / ApercuSeuilPlie;
				incl = TensionTendRad * u;
				etire = TensionEtirement * u;
			}
			else if (q < 1f)                // plie franchement
			{
				incl = Mathf.Lerp(TensionTendRad, TensionPlieRad, (q - ApercuSeuilPlie) / (1f - ApercuSeuilPlie));
				etire = TensionEtirement;
			}
			else                            // cède : se redresse à demi et monte (arrachée / déracinée)
			{
				incl = TensionPlieRad * 0.5f;
				etire = CedeEtirement;
			}
			// Un port raide (arbre) plie peu : même raideur que sous le vent (PlantRenderer.Wind.cs).
			incl *= p.RaideurVent;
			float pas = TensionPlieRad / (TensionCrans - 1);
			incl = Mathf.Round(incl / pas) * pas;
			float dir = Mathf.Clamp((_sourisPx.X - _mainDepartPx.X) / TensionGlissePx, -1f, 1f);
			p.Skew = incl * dir;
			p.Scale = new Vector2(1f, 1f + etire);
		}

		/// <summary>Sortie du jeu (LibererCurseur) : les images d'état, libérées tout de suite.</summary>
		private void LibererEffortMain()
		{
			if (_mainEtatsTex != null) foreach (var t in _mainEtatsTex) t.Dispose();
			_mainEtatsTex = null;
		}

		/// <summary>Témoin de curseur (capture VM) : l'image d'état montrée et son point chaud, ou faux.</summary>
		private bool TemoinEtatMain(out Texture2D tex, out Vector2 chaud)
		{
			tex = null; chaud = default;
			if (_mainEtatMontre < 0 || _mainEtatsTex == null || !IconeGeste.PointChaud("tirer", out var p)) return false;
			tex = _mainEtatsTex[_mainEtatMontre];
			chaud = Centre(p);
			return true;
		}
	}
}
