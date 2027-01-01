// SYMBIOSE — PlantRenderer.FruitsSuivis.cs (partial, sprint RÉCOLTE GARDÉE ⑥, D137 §3.1)
// LE FRUIT CLIQUÉ EST CELUI QUI DISPARAÎT. Le moteur range ses fruits dans une liste : en cueillir un décale
// l'index de tous les suivants. Or la place d'un fruit dessiné sortait de cet index : cueillir la première fraise
// faisait sauter les autres. Ici, chaque entrée de la liste garde une PLACE fixe tant qu'elle existe :
//   • fruits d'un même segment, dans l'ordre : on retrouve chacun d'une semaine à l'autre par sa maturité, qui ne
//     recule jamais ; un fruit neuf prend la plus petite place libre ;
//   • arbre : une entrée est une COHORTE (`nombre` fruits nés ensemble). Le moteur n'en retient que le compte ; la
//     vue retient donc lesquels ont été cueillis au clic (`_fruitsOtes`) et les saute : le fruit cliqué, et ses
//     plus proches voisins quand la maîtrise en fait prendre une poignée. Le nombre dessiné reste celui du moteur (au plafond de dessin près, PlantRenderer.FruitsArbre.cs).
//
// 📖 Pédagogie (embarqué) : c'est la différence entre un index de tableau et un « handle ». L'index change quand on
// compacte ; le handle (segment, place) reste valable, et on le traduit en index au moment d'envoyer la commande.
//
// Mémoire de VUE : un monde rouvert redessine les fruits aux premières places, le compte reste juste.
// Zéro Random (philo #3), golden non concerné.

using Godot;
using System.Collections.Generic;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		private readonly record struct FruitSuivi(int Cle, int Place, float Maturite);

		/// <summary>Un fruit visé au clic, stable d'un snapshot à l'autre (`K` = rang dans la cohorte d'un arbre).</summary>
		internal readonly record struct FruitVise(int Cle, int Place, int K);

		private List<FruitSuivi> _fruitsSuivis = new();   // parallèle à `_structure.Fruits`
		private HashSet<FruitVise> _fruitsOtes = new();
		// Cueillette dont on attend le snapshot : les fruits de la cohorte, du plus proche du clic au plus loin, et son compte d'avant.
		private (List<FruitVise> Voisins, int Nombre, float Garde)? _poignee;

		// La place du fruit `i` : ce qui remplace l'index dans tous les tirages au hash.
		private int PlaceFruit(int i) => i < _fruitsSuivis.Count ? _fruitsSuivis[i].Place : i;

		/// <summary>Rotation de la vue : le nœud est neuf, la plante est la même. Il reprend la mémoire de l'ancien.</summary>
		internal void ReprendreFruits(PlantRenderer ancien)
		{
			_fruitsSuivis = ancien._fruitsSuivis;
			_fruitsOtes = ancien._fruitsOtes;
		}

		/// <summary>BANC : où est dessiné chaque fruit, en canvas (un arbre : chaque fruit de chaque cohorte).</summary>
		internal List<Vector2> PointsFruits()
		{
			var l = new List<Vector2>();
			Vector3 c = _structure.ColletCm;
			if (FicheDeLaPlante == null && Houppier)
				foreach (var p in FruitsPoses()) l.Add(ToGlobal(Iso(p.P.X - c.X, p.P.Y - c.Y, p.P.Z)));
			else
				for (int i = 0; i < NombreFruits; i++) l.Add(PointFruitCanvas(i));
			return l;
		}

		/// <summary>Appelé par SetStructure : rattache les fruits du nouveau snapshot à leurs places.</summary>
		private void SuivreFruits()
		{
			int n = _structure?.Fruits.Count ?? 0;
			var poignee = _poignee;
			_poignee = null;
			if (n == 0) { _fruitsSuivis.Clear(); _fruitsOtes.Clear(); return; }
			if (_structure.Segments.Count == 0) return;
			bool port = FicheDeLaPlante != null;   // un port pose ses fruits sans regarder les segments : une seule suite de places
			var vieux = _fruitsSuivis;
			var neuf = new List<FruitSuivi>(n);
			var pris = new bool[vieux.Count];
			var prises = new HashSet<(int, int)>();
			for (int i = 0; i < n; i++)
			{
				var f = _structure.Fruits[i];
				int cle = port ? 0 : CleSegment(_structure.Segments[Mathf.Clamp(f.SegmentId, 0, _structure.Segments.Count - 1)]), place = -1;
				for (int j = 0; j < vieux.Count && place < 0; j++)
					if (!pris[j] && vieux[j].Cle == cle && f.Maturite >= vieux[j].Maturite - 0.002f) { pris[j] = true; place = vieux[j].Place; }
				if (place >= 0) prises.Add((cle, place));
				neuf.Add(new FruitSuivi(cle, place, f.Maturite));
			}
			for (int i = 0; i < n; i++)
			{
				if (neuf[i].Place >= 0) continue;
				int place = 0;
				while (!prises.Add((neuf[i].Cle, place))) place++;
				_fruitsOtes.RemoveWhere(o => o.Cle == neuf[i].Cle && o.Place == place);   // cohorte neuve : rien d'ôté
				neuf[i] = neuf[i] with { Place = place };
			}
			_fruitsSuivis = neuf;
			if (poignee is not { } g || IndexDe(g.Voisins[0]) is var c && c < 0) return;
			int ote = Mathf.Max(1, Mathf.RoundToInt((g.Nombre - _structure.Fruits[c].Nombre) * g.Garde));
			for (int k = 0; k < ote && k < g.Voisins.Count; k++) _fruitsOtes.Add(g.Voisins[k]);
		}

		/// <summary>Le fruit dessiné au plus près du clic, ou null.</summary>
		internal FruitVise? ViserFruit(Vector2 canvasPos)
		{
			int i = FindFruitNear(canvasPos);
			if (i < 0 || i >= _fruitsSuivis.Count) return null;
			int k = FicheDeLaPlante == null && Houppier ? RangFruitArbre(ToLocal(canvasPos)) : 0;
			return new FruitVise(_fruitsSuivis[i].Cle, _fruitsSuivis[i].Place, k);
		}

		/// <summary>Index moteur ACTUEL du fruit visé (−1 s'il n'est plus là).</summary>
		internal int IndexDe(FruitVise v) => _fruitsSuivis.FindIndex(s => s.Cle == v.Cle && s.Place == v.Place);

		/// <summary>Le moteur a pris ce fruit : à appeler AVANT d'appliquer le snapshot qui le dit.</summary>
		internal void OterFruit(FruitVise v)
		{
			int i = IndexDe(v);
			if (i < 0 || _structure == null || i >= _structure.Fruits.Count) return;
			if (_structure.Fruits[i].Nombre > 1) _poignee = (VoisinsFruitArbre(i, v), _structure.Fruits[i].Nombre, GardeFruits());
			else _fruitsSuivis.RemoveAt(i);   // sa place se libère, les autres gardent la leur
		}
	}
}
