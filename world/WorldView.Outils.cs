// SYMBIOSE — WorldView.Outils.cs (partial de WorldView, sprint OUTILS INCARNÉS ⑦, D149)
// L'OUTIL EST UN OBJET (conception §2.3, D9) — ce que la vue en montre et en fait :
//  • au jardin : un OutilNode par outil au lieu `jardin`, à sa position MONDE du pont ;
//    un clic dessus le SAISIT (`saisir_outil`) ;
//  • en main : le curseur porte l'icône de l'outil DANS SON ÉTAT (IconeOutil : lame
//    émoussée, rouille, manche cassé ou absent) ;
//  • palette : armer un geste dont l'outil est RANGÉ à l'Atelier le saisit en un clic ;
//    un geste dont l'outil est resté AU JARDIN est grisé « au jardin » (il faut aller le
//    chercher) ; armer un geste qui n'en a pas besoin, ou d'un autre outil, REPOSE celui
//    qu'on tient (`reposer_outil` — le moteur décide où : au dernier point d'usage) ;
//  • réglage « garder le bois » des gestes qui coupent (`params.garder_bois`).
// Refus « pas l'outil en main » / « manche cassé » : le moteur refuse sans dépense, la vue
// joue l'animation de refus existante (consommation d'action, WorldView.cs).
//
// UNE SEULE SOURCE : `player.outils` + `player.gestes_outil` du snapshot (pont 0.6.30+),
// relus à chaque snapshot (une commande d'outil renvoie un snapshot frais, appliqué par le
// même chemin qu'une action). Lecture TOLÉRANTE : clés absentes (smoke, bancs, vieux pont)
// → aucun outil-objet, aucune exigence, la palette se comporte comme avant.
//
// 📖 Pédagogie C# : les commandes d'outil partent sur le MÊME créneau que les gestes
// (`_pendingAction`, une tâche en arrière-plan) : leur réponse a la même forme
// (`result` + `snapshot`), donc un seul consommateur l'applique. Godot reste « bête ».

using System.Collections.Generic;
using System.Threading.Tasks;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private readonly record struct OutilLu(string Id, string Lieu, Vector2 MondeCm, string[] Etat);

		// Gestes qui coupent du bois (doc §4.1, vérifié au ③) : réglage « laisser / garder ».
		private static readonly HashSet<string> GestesQuiCoupent = new() { "tailler", "couper", "abattre", "receper", "eteter" };
		private const float OutilPickMinPx = 6f, OutilPickCm = 35f;   // rayon du clic sur un outil (canvas)
		private static readonly Vector2 OutilCurseurDecalage = new(-34f, 14f);   // en bas à gauche de la pointe

		private readonly Dictionary<string, OutilLu> _outils = new();
		private readonly Dictionary<string, string> _gestesOutil = new();
		private readonly Dictionary<string, OutilNode> _outilNodes = new();
		private Sprite2D _outilCurseur;
		private bool _garderBois;

		/// <summary>`player.outils` + `player.gestes_outil` → objets au jardin, palette, curseur.</summary>
		private void AppliquerOutils(GDict pl)
		{
			_outils.Clear();
			if (pl.ContainsKey("outils") && pl["outils"].VariantType == Variant.Type.Array)
				foreach (var v in pl["outils"].AsGodotArray())
				{
					var o = v.AsGodotDictionary();
					var etat = new List<string>();
					if (o.ContainsKey("etat")) foreach (var m in o["etat"].AsGodotArray()) etat.Add(m.AsString());
					Vector2 p = o["x_cm"].VariantType == Variant.Type.Nil ? Vector2.Zero
						: new Vector2((float)o["x_cm"].AsDouble(), (float)o["y_cm"].AsDouble());
					_outils[o["id"].AsString()] = new OutilLu(o["id"].AsString(), o["lieu"].AsString(), p, etat.ToArray());
				}
			_gestesOutil.Clear();
			if (pl.ContainsKey("gestes_outil") && pl["gestes_outil"].VariantType == Variant.Type.Dictionary)
			{
				var g = pl["gestes_outil"].AsGodotDictionary();
				foreach (var k in g.Keys) _gestesOutil[k.AsString()] = g[k].AsString();
			}
			PoserOutilsAuJardin();
			MarquerPaletteOutils();
		}

		// Un nœud par outil au jardin ; les autres disparaissent. Un nœud resté dans
		// l'ancien "Objects" (rotation : RebuildWorld l'a libéré) est recréé.
		private void PoserOutilsAuJardin()
		{
			if (_objects == null) return;
			foreach (var id in new List<string>(_outilNodes.Keys))
			{
				var n = _outilNodes[id];
				bool garde = IsInstanceValid(n) && n.GetParent() == _objects
					&& _outils.TryGetValue(id, out var o) && o.Lieu == "jardin";
				if (garde) continue;
				if (IsInstanceValid(n) && n.GetParent() == _objects) n.QueueFree();
				_outilNodes.Remove(id);
			}
			foreach (var o in _outils.Values)
			{
				if (o.Lieu != "jardin" || System.Array.IndexOf(OutilNode.Outils, o.Id) < 0) continue;
				if (!_outilNodes.TryGetValue(o.Id, out var n))
				{
					n = new OutilNode { Name = "Outil_" + o.Id, Outil = o.Id };
					_objects.AddChild(n);
					_outilNodes[o.Id] = n;
				}
				float leve = FindPlot(o.MondeCm, out string t, out int r, out int c) ? ReliefRiseAtPlot(t, r, c) : 0f;
				n.MondeCm = o.MondeCm;
				n.Position = WorldToScreen(o.MondeCm.X, o.MondeCm.Y) - new Vector2(0f, leve);
				n.ZIndex = ZObjet(o.MondeCm.X, o.MondeCm.Y);
				n.PoserEtat(o.Etat);
			}
		}

		/// <summary>L'outil tenu, ou null (mains nues).</summary>
		private string OutilEnMain()
		{
			foreach (var o in _outils.Values) if (o.Lieu == "main") return o.Id;
			return null;
		}

		/// <summary>Lieu de l'outil exigé par `verbe`, ou null (geste sans outil tenu / pas d'objet).</summary>
		private string LieuOutilDu(string verbe) =>
			_gestesOutil.TryGetValue(verbe, out string o) && _outils.TryGetValue(o, out var lu) ? lu.Lieu : null;

		// Palette : grise « au jardin » les gestes dont l'outil y est resté.
		private void MarquerPaletteOutils()
		{
			if (_slotIcons == null) return;
			foreach (var icon in _slotIcons)
				if (icon != null) icon.AuJardin = LieuOutilDu(icon.Verb) == "jardin";
		}

		/// <summary>Clic gauche : un outil au jardin sous la souris ? → le saisir.</summary>
		private bool ClicSurOutil(Vector2 canvas)
		{
			OutilNode proche = null;
			float best = Mathf.Max(OutilPickMinPx, OutilPickCm * PxPerCmX);
			foreach (var n in _outilNodes.Values)
			{
				if (!IsInstanceValid(n) || n.GetParent() != _objects) continue;
				float d = canvas.DistanceTo(n.Position);
				if (d < best) { best = d; proche = n; }
			}
			if (proche == null) return false;
			string id = proche.Outil;
			CommandeOutil(() => _bridge.SaisirOutil(id), $"saisir {id}");
			return true;
		}

		/// <summary>Armement d'un geste (SelectGeste) : saisir l'outil rangé qu'il demande, ou
		/// reposer celui qu'on tient s'il ne sert pas ce geste. Le moteur juge tout.</summary>
		private void OutilAuChangementDeGeste(string verbe)
		{
			if (_outils.Count == 0) return;   // monde sans outils incarnés
			string tenu = OutilEnMain();
			_gestesOutil.TryGetValue(verbe, out string requis);
			if (requis != null && requis == tenu) return;
			if (requis != null && LieuOutilDu(verbe) == "atelier")
				CommandeOutil(() => _bridge.SaisirOutil(requis), $"saisir {requis}");   // repose le tenu
			else if (tenu != null)
				CommandeOutil(() => _bridge.ReposerOutil(), $"reposer {tenu}");
			if (requis != null && LieuOutilDu(verbe) == "jardin")
			{
				_lastActionMsg = $"{NomObjet(requis)} : au jardin, va le chercher";
				UpdateActionHud();
			}
		}

		/// <summary>Une commande d'outil sur le créneau des actions (réponse result + snapshot,
		/// consommée par _Process comme un geste). Créneau occupé → message, rien n'est perdu
		/// côté moteur (l'état reste le sien).</summary>
		private void CommandeOutil(System.Func<GDict> appel, string quoi)
		{
			if (_bridge == null) return;
			if (_pendingAction != null)
			{
				_lastActionMsg = "un geste est en cours";
				UpdateActionHud();
				return;
			}
			GD.Print($"[WorldView] → outil : {quoi}.");
			_actionTargetNode = null;
			_pendingAction = Task.Run(appel);
		}

		/// <summary>Réponse d'une commande d'outil venue d'un panneau (Atelier, Magazine,
		/// Appentis) : le snapshot joint devient le monde affiché.</summary>
		private void ReponseOutilDepuisPanneau(GDict resp)
		{
			if (resp != null && resp.ContainsKey("snapshot") && resp["snapshot"].VariantType == Variant.Type.Dictionary)
				ApplySnapshot(resp["snapshot"].AsGodotDictionary(), fade: false);
		}

		/// <summary>Le bloc joueur affiché (panneaux : outils, appentis, boîte).</summary>
		private GDict JoueurAffiche() =>
			_lastSnap != null && _lastSnap.ContainsKey("player") ? _lastSnap["player"].AsGodotDictionary() : null;

		/// <summary>TryAction : un geste qui coupe porte `garder_bois` si le réglage le dit.</summary>
		private void AjouterGarderBois(string verbe, GDict prms)
		{
			if (_garderBois && GestesQuiCoupent.Contains(verbe)) prms["garder_bois"] = true;
		}

		/// <summary>Chaque image (UpdateCurseur) : l'icône de l'outil tenu suit la souris.</summary>
		private void SuivreOutilEnMain()
		{
			string id = OutilEnMain();
			if (id == null && _outilCurseur == null) return;
			if (_outilCurseur == null)
			{
				var calque = new CanvasLayer { Layer = 110, Name = "OutilEnMain" };
				AddChild(calque);
				_outilCurseur = new Sprite2D { Centered = false };
				calque.AddChild(_outilCurseur);
			}
			bool surInterface = GetViewport().GuiGetHoveredControl() != null;
			Texture2D tex = id != null && !surInterface ? IconeOutil.Texture(id, _outils[id].Etat, ObjetEchelle) : null;
			_outilCurseur.Visible = tex != null;
			if (tex == null) return;
			if (_outilCurseur.Texture != tex) _outilCurseur.Texture = tex;
			Vector2 souris = float.IsNaN(_sourisPx.X) ? GetViewport().GetMousePosition() : _sourisPx;
			_outilCurseur.Position = souris + OutilCurseurDecalage;
		}

		/// <summary>Nom AFFICHÉ d'un objet du registre (Nico lit du français, jamais une clé).</summary>
		internal static string NomObjet(string cle) => cle switch
		{
			"secateur" => "sécateur",
			"beche" => "bêche",
			"voile" => "voile d'hivernage",
			"pots" => "pots",
			"botte_paille" => "botte de paille",
			_ => cle?.Replace('_', ' '),
		};
	}
}
