// SYMBIOSE — WorldView.Tonne.cs (partial de WorldView, sprint TONNE À EAU ②, D153 §7)
// LES TONNES À EAU POSÉES, lues au pont (`player.tonnes`), et ce qu'on en fait :
//  • un TonneNode par tonne, à sa place MONDE, dans son état (niveau, couvercle, cerclage, glace si l'air est sous zéro,
//    comme le moteur) ; reposé à chaque snapshot, donc aussi après une rotation (D35) ;
//  • le CLIC : « arroser » armé → l'arrosoir se remplit ; mains libres → un MENU (remplir, vider, couvercle, cerclage).
//    Un autre geste armé garde son clic, comme au puits (WorldView.EauArrosoir.cs).
// Le menu propose d'après ce qu'on voit, le moteur juge : pas d'Atelier, pas de bois, tonne vide → c'est sa phrase qui
// l'explique. Poser une tonne reçue : WorldView.PoseTonne.cs.
// Lecture TOLÉRANTE : clé absente ou nulle (smoke, bancs, vieux pont) → rien.
//
// 📖 Pédagogie : le puits se remplit d'un clic mains libres, la tonne ouvre un menu. Le puits n'a qu'un usage ; la tonne
// en a quatre, dont un qui la vide : on ne le déclenche pas par accident.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const int MenuTonneRemplir = 1, MenuTonneVider = 2, MenuTonneCouvercle = 3, MenuTonneCerclage = 4;

		private readonly Dictionary<int, TonneNode> _tonnes = new();
		private GDict _tonnesBloc;            // dernier `player.tonnes` lu (null = pas de tonne dans ce monde)
		private PopupMenu _menuTonne;
		private int _tonneDuMenu;

		// Côté du monde → direction MONDE (x est, y sud).
		private static Vector2 DirectionFacade(string facade) => facade switch
		{
			"nord" => Vector2.Up, "est" => Vector2.Right, "ouest" => Vector2.Left, _ => Vector2.Down,
		};

		// Un mur dont le pied avance vers le bas de l'écran est vu de face.
		private static bool VuDeFace(Vector2 sortant) => WorldToScreenOffset(sortant.X, sortant.Y).Y > 0f;

		/// <summary>Snapshot : `player.tonnes` → nœuds posés, retirés ou mis à jour (après l'appentis et l'Atelier).</summary>
		private void AppliquerTonnes(GDict pl, GDict snap)
		{
			_tonnesBloc = pl.ContainsKey("tonnes") && pl["tonnes"].VariantType == Variant.Type.Dictionary
				? pl["tonnes"].AsGodotDictionary() : null;
			var vues = new HashSet<int>();
			if (_tonnesBloc != null && _objects != null)
			{
				bool gel = snap.ContainsKey("weather") && snap["weather"].AsGodotDictionary() is GDict w
					&& w.ContainsKey("t_air") && w["t_air"].AsDouble() < 0.0;
				foreach (var v in _tonnesBloc["posees"].AsGodotArray())
				{
					var t = v.AsGodotDictionary();
					vues.Add(t["id"].AsInt32());
					PoserTonneNode(t, gel);
				}
			}
			foreach (int id in new List<int>(_tonnes.Keys))
				if (!vues.Contains(id))
				{
					if (IsInstanceValid(_tonnes[id])) _tonnes[id].QueueFree();
					_tonnes.Remove(id);
				}
			SuivreTonnesAPoser();
		}

		private void PoserTonneNode(GDict t, bool gel)
		{
			int id = t["id"].AsInt32();
			string batiment = t["batiment"].AsString(), facade = t["facade"].AsString();
			if (!_tonnes.TryGetValue(id, out var n) || !IsInstanceValid(n) || n.GetParent() != _objects)
			{
				n = new TonneNode { Name = $"Tonne_{id}", Id = id };
				_objects.AddChild(n);
				_tonnes[id] = n;
			}
			float x = (float)t["x_cm"].AsDouble(), y = (float)t["y_cm"].AsDouble();
			Vector2 pied = WorldToScreen(x, y);
			(n.Batiment, n.Sortant) = (batiment, DirectionFacade(facade));
			(n.Position, n.ZIndex) = (pied, ZObjet(x, y));
			// Contre l'appentis ou l'Atelier : juste après lui si le mur est vu de face, juste avant s'il tourne le dos.
			Node2D mur = batiment == "appentis" ? _appentis : batiment == "atelier" ? _atelierNode : null;
			if (IsInstanceValid(mur) && mur.GetParent() == _objects)
			{
				n.ZIndex = mur.ZIndex;
				n.Position = new Vector2(pied.X, VuDeFace(n.Sortant) ? Mathf.Max(pied.Y, mur.Position.Y + 0.5f)
					: Mathf.Min(pied.Y, mur.Position.Y - 0.5f));
			}
			n.Decalage = pied - n.Position;
			n.PoserEtat(TonneNode.PoseDe(t["niveau"].AsString(), t["couvercle"].AsBool(), t["cerclage"].AsString() == "sauté"), gel);
			n.QueueRedraw();
		}

		private TonneNode TonneA(Vector2 canvas)
		{
			if (!SourceEcoute) return null;
			TonneNode vise = null;
			foreach (var n in _tonnes.Values)
			{
				if (!IsInstanceValid(n) || n.GetParent() != _objects) continue;
				Vector2 d = canvas - n.Pied;
				float rx = TonneNode.RayonCm * Mathf.Sqrt2 * PxPerCmX, ry = TonneNode.RayonCm * Mathf.Sqrt2 * PxPerCmY;
				if (Mathf.Abs(d.X) > rx || d.Y > ry || d.Y < -TonneNode.HautCm * PxPerCmZ - ry) continue;
				if (n.ZIndex == ZDerriereMaison && ClicSurMaison(canvas)) continue;   // cachée : le clic va à ce qu'on voit
				if (!VuDeFace(n.Sortant) && (AbriSous(canvas, false) ?? AtelierSous(canvas)) != null) continue;
				if (vise == null || n.Pied.Y > vise.Pied.Y) vise = n;
			}
			return vise;
		}

		/// <summary>La tonne sous la souris → sa zone de clic, que le survol surligne ; null sinon.</summary>
		private ObjetVise? TonneSous(Vector2 canvas) => TonneA(canvas) is TonneNode n
			? new ObjetVise($"tonne:{n.Id}", n.Pied, 2f * TonneNode.RayonCm * PxPerCmX + SurligneMargePx) : null;

		/// <summary>Clic gauche sur une tonne : remplir (« arroser » armé) ou le menu (mains libres).</summary>
		private bool ClicSurTonne(Vector2 canvas)
		{
			if (TonneA(canvas) is not TonneNode n) return false;
			if (_gesteIndex >= 0) RemplirATonne(n.Id);
			else OuvrirMenuTonne(n.Id);
			return true;
		}

		private void RemplirATonne(int id) => Remplir(() => _bridge.RemplirATonne(id), "tonne");

		private void OuvrirMenuTonne(int id)
		{
			GDict t = null;
			foreach (var v in _tonnesBloc["posees"].AsGodotArray())
				if (v.AsGodotDictionary()["id"].AsInt32() == id) t = v.AsGodotDictionary();
			if (t == null) return;
			if (_menuTonne == null)
			{
				_menuTonne = new PopupMenu { Name = "MenuTonne" };
				_menuTonne.IdPressed += ChoixMenuTonne;
				_paletteLayer.AddChild(_menuTonne);
			}
			_tonneDuMenu = id;
			_menuTonne.Clear();
			// L'état en mots : sous un couvercle, l'eau ne se voit plus.
			bool saute = t["cerclage"].AsString() == "sauté", couvercle = t["couvercle"].AsBool();
			_menuTonne.AddSeparator($"tonne à eau : {t["niveau"].AsString()}{(saute ? ", cerclage sauté" : "")}");
			_menuTonne.AddItem("Remplir l'arrosoir", MenuTonneRemplir);
			_menuTonne.AddItem("Vider la tonne à son pied", MenuTonneVider);
			if (!couvercle) _menuTonne.AddItem("Lui faire un couvercle", MenuTonneCouvercle);
			if (saute) _menuTonne.AddItem("Refaire son cerclage", MenuTonneCerclage);
			_menuTonne.ResetSize();
			_menuTonne.Position = (Vector2I)GetViewport().GetMousePosition();
			_menuTonne.Popup();
		}

		private void ChoixMenuTonne(long choix)
		{
			int id = _tonneDuMenu;
			switch ((int)choix)
			{
				case MenuTonneRemplir: RemplirATonne(id); break;
				case MenuTonneVider: CommandeOutil(() => _bridge.ViderTonne(id), $"vider la tonne {id}"); break;
				case MenuTonneCouvercle: CommandeOutil(() => _bridge.ConstruirePourTonne("couvercle", id), $"couvercle de la tonne {id}"); break;
				case MenuTonneCerclage: CommandeOutil(() => _bridge.ConstruirePourTonne("cerclage", id), $"cerclage de la tonne {id}"); break;
			}
		}
	}
}
