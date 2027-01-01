// SYMBIOSE — PlantRenderer.Brins.cs (partial, sprint RÉCOLTE GARDÉE ⑥, D137 §3.1)
// CUEILLIR UN BRIN : celui qu'on clique s'en va du dessin, les autres restent, il repousse.
// Le moteur compte des PLACES numérotées (basilic 8, thym 10…) et dit lesquelles sont vides (`brins_pris`) ; il
// ignore où elles sont sur la plante. La vue les attribue aux UNITÉS qu'elle dessine (rameaux, feuilles, têtes…) :
//   • autant d'unités que de places, ou plus : l'unité k montre la place k modulo N ;
//   • moins d'unités : l'unité k porte les places k, k + n, k + 2n… et DIMINUE à mesure qu'on les prend
//     (c'est le repli « en proportion » : le brin visé ne peut pas disparaître seul).
// L'unité vient du port, par espèce (`TraitsBrin`). Chaque fichier de port saute l'unité prise (`PartBrin`) et
// note où il dessine les autres (`NoterBrin`) ; le clic cherche la plus proche (`BrinSous`).
//
// 📖 Pédagogie — pourquoi le numéro et pas l'azimut. Une unité garde son numéro quand la plante pousse ou qu'une
// feuille tombe : la place cueillie reste au même endroit d'une semaine à l'autre. Un tri par angle décalerait tout
// dès qu'une feuille apparaît. Le coussin de thym fait exception : des dizaines de grains, donc des secteurs.
//
// 📖 Pédagogie — pourquoi la liste des points est PARTAGÉE avec le pinceau. Une plante cuite ne se redessine pas :
// c'est un pinceau qui rejoue son dessin hors écran (Bake.cs). Il écrit dans la liste de la plante (même référence,
// comme un pointeur en C) : le clic relit donc les points de l'image affichée, sans rien recalculer.
//
// Vue pure, zéro Random (philo #3), golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		private enum TraitBrin { Aucun, Feuilles, Tetes, Rameaux, Pousses, Cannes, Masse }

		// Ce que le joueur emporte : la feuille, la fleur ou la gousse, le rameau, le haut de la pousse, l'épi et sa canne.
		private static readonly Dictionary<string, TraitBrin> TraitsBrin = new()
		{
			["Borage"] = TraitBrin.Feuilles, ["Mustard"] = TraitBrin.Feuilles, ["CornSalad"] = TraitBrin.Feuilles,
			["Taraxacum"] = TraitBrin.Feuilles, ["PlantainLanceole"] = TraitBrin.Feuilles,
			["Pepper"] = TraitBrin.Tetes, ["Bean"] = TraitBrin.Tetes, ["Vaccinium"] = TraitBrin.Tetes,
			["Yarrow"] = TraitBrin.Tetes, ["SweetViolet"] = TraitBrin.Tetes, ["Jasmine"] = TraitBrin.Tetes,
			["Basil"] = TraitBrin.Rameaux, ["Mint"] = TraitBrin.Pousses, ["Nettle"] = TraitBrin.Pousses,
			["Lavender"] = TraitBrin.Cannes, ["Thyme"] = TraitBrin.Masse,
		};

		/// <summary>Places de brin par espèce (`player.places_de_brin` du pont, constant) ; vide = vieux pont.</summary>
		internal static readonly Dictionary<string, int> PlacesDeBrin = new();

		// Hauteur d'une pousse de menthe ou d'ortie dont tout est pris, en part de la pousse entière.
		private const float MoignonPousse = 0.15f;

		private List<(Vector2 P, int Unite, int Total)> _sitesBrins = new();
		private int _rangFeuille;   // feuilles étagées : leur numéro dans l'ordre de pose

		private int PlacesBrin => PlacesDeBrin.TryGetValue(_structure.SpeciesName, out int n) ? n : 0;

		private TraitBrin Trait => PlacesBrin > 0 && TraitsBrin.TryGetValue(_structure.SpeciesName, out var t) ? t : TraitBrin.Aucun;

		// Début d'un dessin : les points de l'ancien ne valent plus.
		private void CommencerBrins()
		{
			_sitesBrins.Clear();
			_rangFeuille = 0;
		}

		// Part encore là de l'unité `k` sur `n` : 1 entière, 0 cueillie.
		private float PartBrin(int k, int n)
		{
			int places = PlacesBrin;
			if (_structure.BrinsPris == 0 || places == 0 || n <= 0) return 1f;
			int libres = 0, total = 0;
			for (int p = k % places; p < places; p += n)
			{
				total++;
				if ((_structure.BrinsPris >> p & 1) == 0) libres++;
			}
			return libres / (float)total;
		}

		// Une unité dessinée, en cm depuis le collet, ou en px locaux.
		private void NoterBrin(Vector3 p, int k, int n) => NoterBrin(Iso(p.X, p.Y, p.Z), k, n);
		private void NoterBrin(Vector2 p, int k, int n) => _sitesBrins.Add((p, k, n));

		// Secteur d'un grain de coussin : autant de secteurs que de places.
		private int SecteurBrin(float angle) => Mathf.Min(PlacesBrin - 1, (int)(Mathf.PosMod(angle, Mathf.Tau) / Mathf.Tau * PlacesBrin));

		// Poivron en fruit : le port a deux fois plus de têtes que le moteur n'a de poivrons. On n'en dessine
		// qu'une sur deux, pour qu'un clic en retire UN. En fleur, toutes restent.
		private int PasDesTetes(int n, bool fleur) =>
			!fleur && _structure.SpeciesName == "Pepper" && PlacesBrin > 0 ? Mathf.Max(1, n / PlacesBrin) : 1;

		// Une tête dont une partie est prise. Sa pièce cuite n'existe qu'à une ou deux tailles : la réduire ne se
		// verrait pas. On la COUPE net, d'un côté (PoserPieceSplat ne lit qu'une part du rectangle), sans rien étirer ;
		// un bouquet de gousses perd une gousse (PoserGoussesSplat).
		private float _partTete = 1f;

		private void PoserTeteEntamee(FichePort f, float part, Vector2 pied, Vector2 sommet, Color c, int graine)
		{
			_partTete = part;
			PoserTete(f, pied, sommet, c, graine);
			_partTete = 1f;
		}

		// Largeur gardée d'une pièce de tête, en px internes : tout ce qui est à gauche de la coupe.
		private int LargeurEntamee(in SplatPlanches.Piece p)
		{
			if (_partTete >= 1f) return p.Rect.Size.X;
			float rayon = (FicheDeLaPlante ?? LianeDeLaPlante?.Organes)?.TeteCm * WorldView.PxPerCmX * WorldView.ZoomDensite ?? 0f;
			return Mathf.Clamp(p.Attache.X + Mathf.RoundToInt((2f * _partTete - 1f) * rayon), 0, p.Rect.Size.X);
		}

		// Feuilles étagées (bourrache, moutarde), après la collecte : retire les prises, raccourcit les entamées.
		private void RetirerFeuillesPrises()
		{
			if (Trait != TraitBrin.Feuilles) return;
			for (int i = _feuillesPort.Count - 1; i >= 0; i--)
			{
				var (prof, fe) = _feuillesPort[i];
				float part = PartBrin(fe.Rang, _rangFeuille);
				if (part == 0f) { _feuillesPort.RemoveAt(i); continue; }
				if (part < 1f)
				{
					fe = fe with { Long = fe.Long * Mathf.Sqrt(part), Large = fe.Large * Mathf.Sqrt(part) };
					_feuillesPort[i] = (prof, fe);
				}
				NoterBrin(PointFeuille(fe, 0.6f, 0f), fe.Rang, _rangFeuille);
			}
		}

		/// <summary>La place de brin dessinée au plus près du clic (canvas), −1 si rien n'est à prendre : le moteur
		/// répond alors avec ses mots.</summary>
		internal int BrinSous(Vector2 canvasPos)
		{
			if (_structure == null || Trait == TraitBrin.Aucun) return -1;
			Vector2 local = ToLocal(canvasPos);
			float d2 = float.MaxValue;
			int place = -1, places = PlacesBrin;
			foreach (var (pt, k, n) in _sitesBrins)
			{
				float d = local.DistanceSquaredTo(pt);
				if (d >= d2) continue;
				for (int p = k % places; p < places; p += n)
					if ((_structure.BrinsPris >> p & 1) == 0) { place = p; d2 = d; break; }
			}
			return place;
		}

		/// <summary>Distance² (canvas) au brin dessiné sous le clic, l'infini sinon : l'épi d'une lavande est loin de
		/// son pied, le clic re-projeté au sol ne la trouverait pas.</summary>
		internal float DistanceBrin(Vector2 canvasPos)
		{
			float d2 = float.PositiveInfinity, tol = Mathf.Max(ToleranceFruitPx / WorldView.CurrentZoom, 1f);
			if (_structure == null || Trait == TraitBrin.Aucun) return d2;
			Vector2 local = ToLocal(canvasPos);
			foreach (var (p, _, _) in _sitesBrins) d2 = Mathf.Min(d2, local.DistanceSquaredTo(p));
			return d2 <= tol * tol ? d2 : float.PositiveInfinity;
		}

		/// <summary>BANC : combien d'unités cliquables, et le point canvas de l'une d'elles.</summary>
		internal int SitesBrins => _sitesBrins.Count;
		internal bool BrinPris(int place) => place >= 0 && (_structure.BrinsPris >> place & 1) != 0;
		internal int NombreBrinsPris => System.Numerics.BitOperations.PopCount((uint)_structure.BrinsPris);
		internal float HauteurDessineePx => _hauteurReelCm * WorldView.PxPerCmZ;
		internal Vector2 PointBrinCanvas(int i) => ToGlobal(_sitesBrins[i].P);
	}
}
