// SYMBIOSE — WorldView.Outils.cs (partial de WorldView, sprint OUTILS INCARNÉS ⑦, D149)
// L'OUTIL EST UN OBJET (conception §2.3, D9) — ce que la vue en montre et en fait :
//  • au jardin : un OutilNode par outil au lieu `jardin`, à sa position MONDE du pont ;
//    un clic dessus le SAISIT (`saisir_outil`) ;
//  • en main : le curseur porte l'icône de l'outil DANS SON ÉTAT (IconeOutil : lame
//    émoussée, rouille, manche cassé ou absent) ;
//  • palette : un geste dont l'outil est PORTÉ (`main`/`porte`) est armable tel quel (le
//    moteur l'active au geste) ; outil RANGÉ à l'Atelier → grisé « rangé », mais armer le
//    geste le saisit en un clic (refus « les mains pleines » si l'inventaire est plein) ;
//    outil resté AU JARDIN → grisé « au jardin » (il faut aller le chercher). INVENTAIRE ②
//    (D153) : changer de geste ne REPOSE plus rien — poser est un geste volontaire
//    (WorldView.Inventaire.cs) ;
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
			LireCapaciteOutils(pl);
			PoserOutilsAuJardin();
			MarquerPaletteOutils();
			RafraichirInventaire();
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

		/// <summary>L'outil ARMÉ : celui du geste courant s'il est porté (le moteur l'activera
		/// au geste), sinon l'outil tenu. C'est lui que montrent le curseur et la case surlignée.</summary>
		private string OutilArme()
		{
			if (_gesteIndex >= 0 && _gesteIndex < Gestes.Length
				&& _gestesOutil.TryGetValue(Gestes[_gesteIndex].Verb, out string o)
				&& _outils.TryGetValue(o, out var lu) && (lu.Lieu == "main" || lu.Lieu == "porte"))
				return o;
			return OutilEnMain();
		}

		/// <summary>Lieu de l'outil exigé par `verbe`, ou null (geste sans outil tenu / pas d'objet).</summary>
		private string LieuOutilDu(string verbe) =>
			_gestesOutil.TryGetValue(verbe, out string o) && _outils.TryGetValue(o, out var lu) ? lu.Lieu : null;

		// Palette : grise les gestes dont l'outil n'est pas sur soi (« au jardin », « rangé »,
		// « à la boîte aux lettres ») ; porté ou sans outil → armable, non grisé.
		private void MarquerPaletteOutils()
		{
			if (_slotIcons == null) return;
			foreach (var icon in _slotIcons)
				if (icon != null) icon.OutilAilleurs = LieuOutilDu(icon.Verb) switch
				{
					"jardin" => "au jardin", "appentis" => "rangé", "boite" => "à la boîte aux lettres", _ => null,
				};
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

		/// <summary>Armement d'un geste (SelectGeste) : saisir l'outil RANGÉ qu'il demande ;
		/// porté → rien (le moteur l'active au geste) ; au jardin → le dire. INVENTAIRE ② :
		/// on ne repose plus jamais rien ici. Le moteur juge tout (« les mains pleines »).</summary>
		private void OutilAuChangementDeGeste(string verbe)
		{
			if (_outils.Count == 0) return;   // monde sans outils incarnés
			if (!_gestesOutil.TryGetValue(verbe, out string requis)) { RafraichirInventaire(); return; }
			string lieu = LieuOutilDu(verbe);
			if (lieu == "appentis")   // rangé (appentis visible ①, ex-« atelier »)
				CommandeOutil(() => _bridge.SaisirOutil(requis), $"saisir {requis}");
			else if (lieu == "jardin" || lieu == "boite")
			{
				_lastActionMsg = lieu == "jardin" ? $"{NomObjet(requis)} : au jardin, va le chercher"
					: $"{NomObjet(requis)} : dans un colis, à la boîte aux lettres";
				UpdateActionHud();
			}
			RafraichirInventaire();   // la case armée suit le geste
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

		/// <summary>Chaque image (UpdateCurseur) : l'icône de l'outil armé suit la souris — ou
		/// celle de l'outil qu'on glisse / va poser (WorldView.Inventaire.cs), même sur l'interface.</summary>
		private void SuivreOutilEnMain()
		{
			string id = _outilAPoser ?? OutilArme();
			if (id == null && _outilCurseur == null) return;
			if (_outilCurseur == null)
			{
				var calque = new CanvasLayer { Layer = 110, Name = "OutilEnMain" };
				AddChild(calque);
				_outilCurseur = new Sprite2D { Centered = false };
				calque.AddChild(_outilCurseur);
			}
			bool surInterface = _outilAPoser == null && GetViewport().GuiGetHoveredControl() != null;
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
