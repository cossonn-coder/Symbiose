// SYMBIOSE — WorldView.Outils.cs (partial de WorldView, sprint OUTILS INCARNÉS ⑦, D149)
// L'OUTIL EST UN OBJET (conception §2.3, D9) — ce que la vue en montre et en fait :
//  • au jardin : un OutilNode par outil au lieu `jardin`, à sa position MONDE du pont ;
//    un clic dessus le SAISIT (`saisir_outil`) ;
//  • en main : le curseur EST l'icône de l'outil armé DANS SON ÉTAT (IconeOutil : lame
//    émoussée, rouille, manche cassé ou absent — WorldView.Curseur.cs, finitions ① D2) ;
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
// UNE SEULE SOURCE : `player.outils` + `player.gestes_outils` du snapshot (pont 0.6.39+ ;
// `gestes_outil` des ponts 0.6.30+ en repli),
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
		private readonly record struct OutilLu(string Id, string Lieu, Vector2 MondeCm, string[] Etat, int Places = 1, TerreLue Terre = null);

		// Gestes qui coupent du bois (doc §4.1, vérifié au ③) : réglage « laisser / garder ».
		private static readonly HashSet<string> GestesQuiCoupent = new() { "tailler", "couper", "abattre", "receper", "eteter" };
		// Rayon du clic sur un outil RANGÉ sous l'abri (canvas). FINITIONS INVENTAIRE ① (D6) : 35 →
		// 15 cm. RELIQUATS INVENTAIRE ① (R3) : au jardin, la zone de prise est la SILHOUETTE
		// dessinée (OutilNode.Contient) ; OutilPickMinPx en reste le plancher (palier ×0,5).
		private const float OutilPickMinPx = 6f, OutilPickCm = 15f;
		// R4 : l'outil qu'on n'a pas pu prendre se soulève de quelques px puis retombe.
		private const float RetombeHautPx = 5f, RetombeMonteeS = 0.12f, RetombeChuteS = 0.28f;
		private static readonly Vector2 OutilCurseurDecalage = new(-34f, 14f);   // en bas à gauche de la pointe

		private readonly Dictionary<string, OutilLu> _outils = new();
		private readonly Dictionary<string, string> _gestesOutil = new();
		private readonly Dictionary<string, OutilNode> _outilNodes = new();
		private Sprite2D _outilCurseur;
		private bool _garderBois;
		private string _armerApresPrise;   // outil saisi (jardin, abri) : armer son geste si accepté
		private string _retombeSiRefus;    // outil saisi AU JARDIN : il retombe si le moteur refuse (R4)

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
					if (MotEau(o) is string eau) etat.Add(eau);   // niveau de l'arrosoir (WorldView.EauArrosoir.cs)
					Vector2 p = o["x_cm"].VariantType == Variant.Type.Nil ? Vector2.Zero
						: new Vector2((float)o["x_cm"].AsDouble(), (float)o["y_cm"].AsDouble());
					_outils[o["id"].AsString()] = new OutilLu(o["id"].AsString(), o["lieu"].AsString(), p, etat.ToArray(),
						o.ContainsKey("places") ? o["places"].AsInt32() : 1, LireTerre(o));
				}
			LireGestesOutils(pl);
			LireCapaciteOutils(pl);
			GarerBrouette();   // celle qui suit a sa place à l'écran (WorldView.Brouette.cs)
			PoserOutilsAuJardin();
			MarquerPaletteOutils();
			RafraichirInventaire();
		}

		// LAMES BORNÉES ③ (pont 0.6.39) : `gestes_outils` = verbe → LISTE des outils qui le servent
		// (`couper` ← sécateur, coupe-branches, scie). Le geste retient l'outil QUI SERVIRA, comme
		// le moteur (`sim/outils.outil_servant`) : en main > porté > le premier de la liste qui n'est
		// pas dans un colis (rangé, au jardin) > le premier. Vieux pont → `gestes_outil` (un outil).
		private void LireGestesOutils(GDict pl)
		{
			_gestesOutil.Clear();
			if (pl.ContainsKey("gestes_outils") && pl["gestes_outils"].VariantType == Variant.Type.Dictionary)
			{
				var g = pl["gestes_outils"].AsGodotDictionary();
				foreach (var k in g.Keys)
				{
					var liste = new List<string>();
					foreach (var o in g[k].AsGodotArray()) liste.Add(o.AsString());
					if (liste.Count > 0) _gestesOutil[k.AsString()] = OutilServant(liste);
				}
			}
			else if (pl.ContainsKey("gestes_outil") && pl["gestes_outil"].VariantType == Variant.Type.Dictionary)
			{
				var g = pl["gestes_outil"].AsGodotDictionary();
				foreach (var k in g.Keys) _gestesOutil[k.AsString()] = g[k].AsString();
			}
		}

		private string OutilServant(List<string> liste)
		{
			foreach (string lieu in new[] { "main", "porte" })
				foreach (string o in liste)
					if (_outils.TryGetValue(o, out var lu) && lu.Lieu == lieu) return o;
			foreach (string o in liste)
				if (_outils.TryGetValue(o, out var lu) && lu.Lieu != "boite") return o;
			return liste[0];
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
					&& _outils.TryGetValue(id, out var o) && AuSol(o);
				if (garde) continue;
				if (IsInstanceValid(n) && n.GetParent() == _objects) n.QueueFree();
				_outilNodes.Remove(id);
			}
			foreach (var o in _outils.Values)
			{
				if (!AuSol(o) || System.Array.IndexOf(OutilNode.Outils, o.Id) < 0) continue;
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
				if (o.Id == Brouette) n.PoserCharge(ChargeBrouette(), OutilsPortes().Count, AspectTerre(o.Terre));
			}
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
					_ when SertSurPlace(icon.Verb) => null,   // le broyeur : on va travailler à côté de lui
					"jardin" => "au jardin", "appentis" or "abri" or "atelier" => "rangé", "boite" => "à la boîte aux lettres", _ => null,
				};
		}

		/// <summary>Clic gauche : un outil au jardin sous la souris ? → le saisir.
		/// RELIQUATS INVENTAIRE ① (R2, Q5) : outil en main = jamais de ramassage — un geste armé
		/// s'applique là où l'on clique, même sur un outil posé (TryAction), sauf la bêche et la
		/// terre de la brouette (WorldView.TerreBrouette.cs) ; pour ramasser, clic
		/// droit (déséquiper) puis clic gauche. R1 : la saisie ACCEPTÉE arme le geste principal de
		/// l'outil (ApresPriseOutil) ; refusée (« les mains pleines »), l'outil retombe (R4).</summary>
		private bool ClicSurOutil(Vector2 canvas)
		{
			if (_gesteIndex >= 0) return BrouetteDeTerre(canvas) != null && ClicTerreBrouette();
			OutilNode n = OutilJardinSous(canvas);
			if (n == null) return false;
			string id = n.Outil;
			if (id == Brouette && LaisserBrouette()) return true;
			if (CommandeOutil(() => _bridge.SaisirOutil(id), $"saisir {id}"))
				_armerApresPrise = _retombeSiRefus = id;
			return true;
		}

		/// <summary>L'outil posé au jardin dont la SILHOUETTE dessinée est sous la souris (R3) ; entre
		/// deux silhouettes qui se chevauchent, celle dont le centre est le plus proche. null sinon.</summary>
		private OutilNode OutilJardinSous(Vector2 canvas)
		{
			OutilNode vise = null;
			float best = float.MaxValue;
			foreach (var n in _outilNodes.Values)
			{
				if (!IsInstanceValid(n) || n.GetParent() != _objects || !n.Contient(canvas - n.Position, OutilPickMinPx)) continue;
				float d = canvas.DistanceTo(n.Position + n.Silhouette.GetCenter());
				if (d < best) { best = d; vise = n; }
			}
			return vise;
		}

		/// <summary>Réponse d'une saisie (WorldView._Process, après le snapshot). Acceptée → l'outil est
		/// en main : son geste principal s'arme (même chemin que « Prendre »). Refusée au jardin → R4 :
		/// l'objet se soulève et retombe à sa place (aucune commande : il n'a pas bougé côté moteur).</summary>
		private void ApresPriseOutil(bool applique)
		{
			string id = _armerApresPrise, sol = _retombeSiRefus;
			_armerApresPrise = _retombeSiRefus = null;
			bool rempli = _remplissage;   // le bandeau garde la phrase du moteur (armer un geste l'efface)
			string dit = _lastActionMsg;
			_remplissage = false;
			if (applique && id != null)
			{
				ArmerOutilPris(id);
				if (rempli) { _lastActionMsg = dit; UpdateActionHud(); }
			}
			else if (!applique && sol != null && _outilNodes.TryGetValue(sol, out var n) && IsInstanceValid(n))
			{
				Vector2 p = n.Position;
				var t = n.CreateTween();
				t.TweenProperty(n, "position", p - new Vector2(0f, RetombeHautPx), RetombeMonteeS).SetEase(Tween.EaseType.Out);
				t.TweenProperty(n, "position", p, RetombeChuteS).SetTrans(Tween.TransitionType.Bounce).SetEase(Tween.EaseType.Out);
			}
		}

		/// <summary>Armement d'un geste (SelectGeste) : saisir l'outil RANGÉ qu'il demande ;
		/// porté → rien (le moteur l'active au geste) ; au jardin → le dire. INVENTAIRE ② :
		/// on ne repose plus jamais rien ici. Le moteur juge tout (« les mains pleines »).</summary>
		private void OutilAuChangementDeGeste(string verbe)
		{
			if (_outils.Count == 0) return;   // monde sans outils incarnés
			if (!_gestesOutil.TryGetValue(verbe, out string requis)) { RafraichirInventaire(); return; }
			string lieu = LieuOutilDu(verbe);
			if (SertSurPlace(verbe)) DireAuJardin(MotSurPlace(requis));
			else if (lieu == "appentis" || lieu == "abri" || lieu == "atelier")   // rangé (appentis visible ① ; abri ①, atelier ④, D185)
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
		/// côté moteur (l'état reste le sien). Vrai si la commande est PARTIE (sa réponse viendra).</summary>
		private bool CommandeOutil(System.Func<GDict> appel, string quoi)
		{
			if (_bridge == null) return false;
			if (_pendingAction != null)
			{
				_lastActionMsg = "un geste est en cours";
				UpdateActionHud();
				return false;
			}
			GD.Print($"[WorldView] → outil : {quoi}.");
			_actionTargetNode = null;
			_pendingAction = Task.Run(appel);
			return true;
		}

		/// <summary>Réponse d'une commande d'outil venue d'un panneau (Atelier, Magazine,
		/// Appentis) : le snapshot joint devient le monde affiché.</summary>
		private void ReponseOutilDepuisPanneau(GDict resp)
		{
			if (resp != null && resp.ContainsKey("snapshot") && resp["snapshot"].VariantType == Variant.Type.Dictionary)
				ApplySnapshot(resp["snapshot"].AsGodotDictionary(), fade: false);
		}

		/// <summary>« Prendre » accepté à l'onglet Atelier (FINITIONS INVENTAIRE ① D5) : l'outil est
		/// en main (snapshot déjà appliqué) → armer son geste PRINCIPAL, le premier de
		/// `player.outils[*].gestes` présent dans Gestes[] et ouvert ; le panneau se ferme pour
		/// rendre le jardin à la main qui tient l'outil. Aucun geste ouvert → l'outil reste en main.</summary>
		private void ArmerOutilPris(string outil)
		{
			var pl = JoueurAffiche();
			if (pl == null || !pl.ContainsKey("outils")) return;
			foreach (var v in pl["outils"].AsGodotArray())
			{
				var o = v.AsGodotDictionary();
				if (o["id"].AsString() != outil || !o.ContainsKey("gestes")) continue;
				foreach (var gv in o["gestes"].AsGodotArray())
				{
					int g = IndexDuVerbe(gv.AsString());
					if (g < 0 || !EstDebloque(g)) continue;
					SelectGeste(g);
					_consultation?.Fermer();
					return;
				}
			}
		}

		/// <summary>Le bloc joueur affiché (panneaux : outils, appentis, boîte).</summary>
		private GDict JoueurAffiche() =>
			_lastSnap != null && _lastSnap.ContainsKey("player") ? _lastSnap["player"].AsGodotDictionary() : null;

		/// <summary>TryAction : un geste qui coupe porte `garder_bois` si le réglage le dit.</summary>
		private void AjouterGarderBois(string verbe, GDict prms)
		{
			if (_garderBois && GestesQuiCoupent.Contains(verbe)) prms["garder_bois"] = true;
		}

		/// <summary>Chaque image (UpdateCurseur) : l'icône de l'outil qu'on glisse / va poser
		/// (WorldView.Inventaire.cs) suit la souris, même sur l'interface. FINITIONS INVENTAIRE ①
		/// (D2, un seul signe) : l'outil ARMÉ n'est plus doublé ici — le curseur l'est lui-même
		/// (WorldView.Curseur.cs) ; sans geste armé, la main gantée seule.</summary>
		private void SuivreOutilEnMain()
		{
			string id = _outilAPoser;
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
			"coupe_branches" => "coupe-branches",
			"beche" => "bêche",
			"voile" => "voile d'hivernage",
			"pierre" => "pierre à aiguiser",
			"pots" => "pots",
			"botte_paille" => "botte de paille",
			"etau" => "étau",
			"brosse" => "brosse métallique",
			"huile_lin" => "huile de lin",
			"tonne" => "tonne à eau",
			"chene" => "chêne",
			"hetre" => "hêtre",
			"frene" => "frêne",
			_ => cle?.Replace('_', ' '),
		};
	}
}
