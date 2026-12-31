// SYMBIOSE — TapisSol.Eau.cs (partial de TapisSol, sprint SOL & MÉTÉO EN SPLATS ④)
// Ce que l'EAU fait au tapis du sol : une 3ᵉ carte par tuile, `carte_e` (1 texel par
// plot, FILTRÉE comme carte_q → bords organiques avec le seuil par hauteur du shader) :
//   · R = FLAQUE  (lame normalisée du bloc `eau_surface`, plots hors mare) ;
//   · G = MARAIS  (`marais_memory`) → palette TOURBE sur la terre, creux d'abord ;
//   · B = SEC     (plots craquelés, hystérésis DÉJÀ appliquée par TracesSolLayer) ;
//   · A = BERGE   (plot marécageux voisin d'une mare) → palette VASE.
// Et l'eau DANS la terre (sprint TROIS PROFONDEURS ⑥, carte `eau_haut` du pont) : canal A
// de carte_q = plot MOUILLÉ → la même terre, assombrie. `carte_e` est pleine ; carte_q
// avait un canal libre, déjà filtré comme il faut.
// La MARE elle-même reste peinte par `eau_mare.gdshader` (PuddleLayer) : eau permanente,
// au-dessus du tapis. Le ciel (nébulosité) et la pluie arrivent en uniforms partagés.
//
// 📖 Pédagogie : on ne RECALCULE aucune hydrologie. PuddleLayer et TracesSolLayer ont
// déjà lu et classé les blocs (mare / flaque / berge, craquelé avec sa marge
// d'hystérésis) ; ils nous tendent leurs listes et on les range dans une image. Comme
// carte_q, l'image n'est renvoyée au GPU que si ses octets changent.
//
// Planchers de présence (philo #5, une flaque naissante se voit) : une valeur exportée
// commence au plancher, puis croît avec la quantité. Avec le seuil « creux d'abord » du
// shader, un plancher de 0,3 remplit les tons 0-1 (≈ 24 % des pixels de terre, ①).
// Déterministe, purement visuel : golden non concerné.
//
// 📖 La couleur de la terre dit quand arroser, en TROIS états et sans chiffre : sombre
// (mouillée), claire (elle sèche), craquelée (TracesSolLayer). Un plot fonce à
// `SeuilMouille` et ne s'éclaircit que sous `SeuilRessuye` : c'est une bascule de Schmitt,
// comme sur une entrée bruitée. Entre les deux il garde son état → pas de clignotement.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class TapisSol
	{
		private const float PlancherFlaque = 0.3f, PlancherMarais = 0.3f, PlancherSec = 0.35f;
		// Tourbe : la terre MOUILLÉE de la tuile tirée vers le brun-noir du voile de marais
		// (PuddleLayer.TourbeColor).
		private static readonly Color Tourbe = new("241d16");
		private const float PartTourbe = 0.55f;
		// Terre mouillée : part de la réserve où un plot fonce, où il s'éclaircit (1 = réserve
		// pleine). Calés sur le jeu : après une vraie pluie 0,9 à 1,05, trois semaines sèches
		// plus tard 0,2 à 0,8 [tuile O, graine 42].
		private const float SeuilMouille = 0.85f, SeuilRessuye = 0.7f;
		// L'eau assombrit la terre, sa litière fine et les flancs. Il faut cet écart pour que
		// l'état se lise encore sous le voile gris de la pluie, qui éclaircit les sombres.
		private const float OmbreMouille = 0.45f;

		private bool _saleEau;
		private float _pluie = -1f, _cielClair = -1f;
		private int _ecrituresEau;

		private sealed partial class Tuile
		{
			public float[] Lame, Marais, Sec, Berge;
			public bool[] Mouille;
			public byte[] E;
			public ImageTexture TexE;
		}

		private static void AssurerEau(Tuile t)
		{
			if (t.Lame != null) return;
			int n = t.Rows * t.Cols;
			t.Lame = new float[n]; t.Marais = new float[n]; t.Sec = new float[n]; t.Berge = new float[n];
		}

		/// <summary>Carte `eau_haut` du pont (0.6.52), `{tuile: grille rows × cols}` en part de
		/// réserve. Les cartes ne sont refaites que si un plot change d'état.</summary>
		public void SetEauHaut(GDict carte)
		{
			foreach (var kv in carte)
			{
				if (!_tuiles.TryGetValue(kv.Key.AsString(), out var t)) continue;
				var rangs = kv.Value.AsGodotArray();
				for (int r = 0; r < t.Rows; r++)
				{
					var rang = rangs[r].AsGodotArray();
					for (int c = 0; c < t.Cols; c++)
					{
						int i = r * t.Cols + c;
						bool mouille = rang[c].AsDouble() >= (t.Mouille[i] ? SeuilRessuye : SeuilMouille);
						if (mouille == t.Mouille[i]) continue;
						t.Mouille[i] = mouille;
						_sale = true;
					}
				}
			}
		}

		/// <summary>Nouveau monde : la terre de l'ancien ne compte plus dans l'hystérésis.</summary>
		public void OublierMouille()
		{
			foreach (var t in _tuiles.Values) System.Array.Clear(t.Mouille);
			_sale = true;
		}

		/// <summary>Plots mouillés hors mare, déjà classés par PuddleLayer : (tuile, r, c,
		/// lame 0..1, marais 0..1, berge). Un plot peut venir deux fois (flaque ET marais).</summary>
		public void SetEau(IEnumerable<(string Tile, int R, int C, float Lame, float Marais, bool Berge)> plots)
		{
			foreach (var t in _tuiles.Values)
			{
				AssurerEau(t);
				System.Array.Clear(t.Lame); System.Array.Clear(t.Marais); System.Array.Clear(t.Berge);
			}
			foreach (var p in plots)
			{
				if (!Plot(p.Tile, p.R, p.C, out var t, out int i)) continue;
				if (p.Lame > 0f) t.Lame[i] = Mathf.Max(t.Lame[i], Presence(p.Lame, PlancherFlaque));
				if (p.Marais > 0f) t.Marais[i] = Mathf.Max(t.Marais[i], Presence(p.Marais, PlancherMarais));
				if (p.Berge) t.Berge[i] = 1f;
			}
			_saleEau = true;
		}

		/// <summary>Plots craquelés (sécheresse 0..1) tels que TracesSolLayer les garde.</summary>
		public void SetSec(IEnumerable<(string Tile, int R, int C, float Sec)> plots)
		{
			foreach (var t in _tuiles.Values) { AssurerEau(t); System.Array.Clear(t.Sec); }
			foreach (var p in plots)
				if (Plot(p.Tile, p.R, p.C, out var t, out int i)) t.Sec[i] = Presence(p.Sec, PlancherSec);
			_saleEau = true;
		}

		/// <summary>Nébulosité du bloc `weather` : un ciel dégagé se reflète dans l'eau.</summary>
		public void SetCiel(float nebulosite)
		{
			float clair = 1f - Mathf.Clamp(nebulosite, 0f, 1f);
			if (clair == _cielClair) return;
			_cielClair = clair;
			Partout("ciel_clair", clair);
		}

		// Chaque image : la pluie (même lecture que le feuillage mouillé) → ronds d'impact.
		private void MajCiel()
		{
			float pluie = MeteoPlantes.Pluie;
			if (pluie == _pluie) return;
			_pluie = pluie;
			Partout("pluie", pluie);
		}

		private bool Plot(string id, int r, int c, out Tuile t, out int i)
		{
			i = -1;
			if (!_tuiles.TryGetValue(id, out t) || r < 0 || r >= t.Rows || c < 0 || c >= t.Cols) return false;
			AssurerEau(t);
			i = r * t.Cols + c;
			return true;
		}

		private static float Presence(float v, float plancher) =>
			plancher + (1f - plancher) * Mathf.Clamp(v, 0f, 1f);

		/// <summary>Rampe EXACTE d'une terre (RampesDa) selon son état : nue, seche, mouillee.
		/// Sol sans rampe (allées, substrats) : dérivée de sa teinte, comme avant.</summary>
		private static int PaletteTerre(string sol, string etat)
		{
			if (sol is "terre" or "argile") return PaletteIndexee.PaletteNommee($"{sol}_{etat}");
			if (sol == "sable")
				return PaletteIndexee.PaletteNommee(etat switch { "nue" => "sable_nu", "seche" => "sable_sec", _ => "sable_mouille" });
			Color c = WorldView.CouleurSol(sol);
			return PaletteIndexee.Palette(etat switch
			{ "nue" => c.Lightened(0.06f), "seche" => c.Lightened(0.18f), _ => c.Darkened(OmbreMouille) });
		}

		// Palettes de l'eau : par tuile (dérivées de son sol) et partagées (rampes exactes).
		private void PoserPalettesEau()
		{
			Partout("pal_eau", PaletteIndexee.PaletteNommee("eau_mare"));
			Partout("pal_vase", PaletteIndexee.PaletteNommee("vase"));
			if (_cielClair >= 0f) Partout("ciel_clair", _cielClair);   // tuile neuve : ciel et pluie reposés
			_pluie = -1f;
			foreach (var t in _tuiles.Values)
			{
				Color sol = WorldView.CouleurSol(t.Sol), mouille = sol.Darkened(OmbreMouille);
				t.Mat.SetShaderParameter("pal_mouille", PaletteTerre(t.Sol, "mouillee"));
				t.Mat.SetShaderParameter("pal_tourbe", PaletteIndexee.Palette(mouille.Lerp(Tourbe, PartTourbe)));
				t.Mat.SetShaderParameter("pal_sec", PaletteTerre(t.Sol, "seche"));
			}
		}

		// Réécrit les cartes d'eau dont les octets ont changé (toujours posées une fois).
		private void EcrireCartesEau()
		{
			_saleEau = false;
			int n = 0, nL = 0, nM = 0, nS = 0, nB = 0;
			foreach (var t in _tuiles.Values)
			{
				AssurerEau(t);
				int np = t.Rows * t.Cols;
				var e = new byte[np * 4];
				for (int i = 0; i < np; i++)
				{
					if (t.Lame[i] > 0f) nL++;
					if (t.Marais[i] > 0f) nM++;
					if (t.Sec[i] > 0f) nS++;
					if (t.Berge[i] > 0f) nB++;
					e[i * 4] = Octet(t.Lame[i]); e[i * 4 + 1] = Octet(t.Marais[i]);
					e[i * 4 + 2] = Octet(t.Sec[i]); e[i * 4 + 3] = Octet(t.Berge[i]);
				}
				if (t.TexE != null && Egaux(e, t.E)) continue;
				t.E = e;
				t.TexE = Envoyer(t.TexE, e, t.Cols, t.Rows);
				t.Mat.SetShaderParameter("carte_e", t.TexE);
				n++;
			}
			if (n > 0 && _ecrituresEau++ < 6)
				GD.Print($"[TapisSol] cartes d'eau réécrites : {n}/{_tuiles.Count} tuiles"
					+ $" (plots : flaque {nL}, marais {nM}, sec {nS}, berge {nB}).");
		}

	}
}
