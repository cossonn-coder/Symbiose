// SYMBIOSE — WorldView.Inventaire.cs (partial de WorldView, sprint INVENTAIRE DES OUTILS ②)
// L'INVENTAIRE VISIBLE (D153 §2) : une rangée discrète de cases sous la palette de gestes,
// autant que `player.capacite_outils` (2, +1 panier, +10 brouette, moins une par pelletée de terre). Chaque case = un outil PORTÉ (lieu
// `main` ou `porte`) dans son état d'usure ; les cases libres sont dessinées vides. Pas de
// chiffre (philo #5). FINITIONS INVENTAIRE ① (D3) : plus de surlignage d'outil armé — le
// seul surlignage est celui du geste dans la palette ; le curseur montre l'outil (D2).
// BROUETTE ② : un outil prend `places` cases (le broyeur : une double) ; la brouette qui suit n'en prend aucune, elle
// ferme la rangée, à part, et se pose ou se range comme un outil porté.
//
// POSER est un geste VOLONTAIRE (plus aucun reposé automatique) :
//  • glisser une case et la lâcher sur le jardin → `poser_outil` au point du sol lâché ;
//  • clic droit sur une case → menu court : « Poser au sol » (le prochain clic gauche sur
//    le jardin donne le point ; clic droit annule) ou « Ranger à l'Atelier ».
// Le moteur juge tout (`pas sur toi`, `trop las`) ; un refus joue l'animation existante.
//
// UNE SOURCE : `_outils` (WorldView.Outils.cs) + `capacite_outils`, relus à chaque
// snapshot. Clé `capacite_outils` absente (smoke, bancs, vieux pont) → pas de rangée.
//
// 📖 Pédagogie Godot : la rangée vit dans le CanvasLayer de la palette (coordonnées
// ÉCRAN) et se recale sous la colonne à chaque `Resized` de celle-ci — un signal, pas un
// calcul par image.

using System.Collections.Generic;
using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		private const int MenuPoser = 0, MenuRanger = 1;

		private HBoxContainer _inventaireBox;
		private readonly List<CaseOutil> _cases = new();
		private CaseOutil _caseBrouette;      // au bout de la rangée, visible tant qu'elle suit
		private int _capaciteOutils;          // 0 = pas d'inventaire (clé absente)
		private string _outilAPoser;          // outil en cours de glisser OU en attente du point
		private bool _poseAuClic;             // « Poser au sol » choisi : le prochain clic pose
		private PopupMenu _menuCase;
		private string _outilDuMenu;

		// Appelée par BuildPalette, une fois.
		private void BuildInventaire()
		{
			_inventaireBox = new HBoxContainer { Name = "Inventaire", Visible = false };
			_inventaireBox.AddThemeConstantOverride("separation", 4);
			_paletteLayer.AddChild(_inventaireBox);
			_paletteBox.Resized += PlacerInventaire;
			PlacerInventaire();
		}

		private void PlacerInventaire() =>
			_inventaireBox.Position = _paletteBox.Position + new Vector2(0f, _paletteBox.Size.Y + 10f);

		/// <summary>AppliquerOutils : lit la capacité puis redessine les cases.</summary>
		private void LireCapaciteOutils(GDict pl) =>
			_capaciteOutils = pl.ContainsKey("capacite_outils") ? pl["capacite_outils"].AsInt32() : 0;

		/// <summary>Outils portés, dans l'ordre du snapshot (stable : ordre du registre).</summary>
		private List<OutilLu> OutilsPortes()
		{
			var l = new List<OutilLu>();
			foreach (var o in _outils.Values) if (o.Lieu == "main" || o.Lieu == "porte") l.Add(o);
			return l;
		}

		/// <summary>Snapshot ou changement de geste : cases = capacité, outils portés.</summary>
		private void RafraichirInventaire()
		{
			if (_inventaireBox == null) return;
			_inventaireBox.Visible = _capaciteOutils > 0 && _outils.Count > 0;
			var portes = OutilsPortes();
			int pris = 0;
			foreach (var o in portes) pris += o.Places;
			int n = portes.Count + System.Math.Max(0, _capaciteOutils - pris);   // jamais d'outil invisible
			while (_cases.Count < n)
			{
				_cases.Add(NouvelleCase());
			}
			while (_cases.Count > n)
			{
				_cases[^1].QueueFree();
				_cases.RemoveAt(_cases.Count - 1);
			}
			for (int i = 0; i < n; i++)
				_cases[i].Poser(i < portes.Count ? portes[i].Id : null, i < portes.Count ? portes[i].Etat : null, i < portes.Count ? portes[i].Places : 1);
			RafraichirCaseBrouette();
			// L'outil qu'on s'apprêtait à poser n'est plus sur soi (rangé, posé) → on oublie.
			if (_outilAPoser != null && !portes.Exists(o => o.Id == _outilAPoser)
				&& !(_outilAPoser == Brouette && BrouetteSuit)) AnnulerPoseOutil();
		}

		private CaseOutil NouvelleCase()
		{
			var c = new CaseOutil { OnMenu = OuvrirMenuCase, OnGlisse = DebutGlisse, OnLache = LacheCase };
			c.OnGlisseAnnule = () => { if (!_poseAuClic) _outilAPoser = null; };
			c.OnClic = id => { if (id != Brouette || !ClicTerreBrouette()) ArmerOutilPris(id); };   // RELIQUATS INVENTAIRE ① R1 : cliquer sa poche = le prendre en main
			_inventaireBox.AddChild(c);
			return c;
		}

		private void RafraichirCaseBrouette()
		{
			if (_caseBrouette == null && !BrouetteSuit) return;
			_caseBrouette ??= NouvelleCase();
			_caseBrouette.Visible = BrouetteSuit;
			if (!BrouetteSuit) return;
			_inventaireBox.MoveChild(_caseBrouette, -1);
			_caseBrouette.Poser(Brouette, _outils[Brouette].Etat, poche: false);
			_caseBrouette.TooltipText = TerreBrouette is { } t ? $"brouette : {t.Mots}" : "brouette";
		}

		private void DebutGlisse(string outil)
		{
			_outilAPoser = outil;
			_poseAuClic = false;
		}

		// Lâcher hors de la case : sur l'interface → rien ; sur le jardin → poser au point.
		private void LacheCase(string outil, Vector2 ecran)
		{
			_outilAPoser = null;
			if (SurInterfaceHorsCases(ecran)) return;
			PoserOutilAuPoint(outil, SourisVersCanvas(ecran, _worldVp.GetCanvasTransform()));
		}

		// Lâché sur la palette, la rangée elle-même, ou un panneau de consultation ouvert ?
		// Alors ce n'est pas le jardin : on ne pose rien.
		private bool SurInterfaceHorsCases(Vector2 ecran)
		{
			if (_paletteBox.GetGlobalRect().HasPoint(ecran) || _inventaireBox.GetGlobalRect().HasPoint(ecran)) return true;
			return _consultation != null && IsInstanceValid(_consultation);
		}

		private void PoserOutilAuPoint(string outil, Vector2 canvas)
		{
			Vector2 monde = PointSol(canvas);   // un outil posé est dessiné sur la terre
			CommandeOutil(() => _bridge.PoserOutil(outil, monde.X, monde.Y), $"poser {outil} ({monde.X:F0}, {monde.Y:F0})");
		}

		private void OuvrirMenuCase(CaseOutil c)
		{
			if (_menuCase == null)
			{
				_menuCase = new PopupMenu { Name = "MenuCaseOutil" };
				_menuCase.AddItem("Poser au sol", MenuPoser);
				_menuCase.AddItem("Ranger à l'Atelier", MenuRanger);
				_menuCase.IdPressed += ChoixMenuCase;
				_paletteLayer.AddChild(_menuCase);
			}
			_outilDuMenu = c.Outil;
			_menuCase.Position = (Vector2I)(c.GetScreenPosition() + new Vector2(0f, GesteIcon.Taille + 2f));
			_menuCase.Popup();
		}

		private void ChoixMenuCase(long id)
		{
			string outil = _outilDuMenu;
			if (outil == null) return;
			if (id == MenuRanger)
			{
				CommandeOutil(() => _bridge.RangerOutil(outil), $"ranger {outil}");
				return;
			}
			_outilAPoser = outil;
			_poseAuClic = true;
			_lastActionMsg = $"{NomObjet(outil)} : clique où le poser";
			UpdateActionHud();
		}

		/// <summary>Clic gauche sur le jardin (Controls) : « Poser au sol » attendait ce point ?</summary>
		private bool ClicPoseOutil(Vector2 canvas)
		{
			if (!_poseAuClic || _outilAPoser == null) return false;
			string outil = _outilAPoser;
			AnnulerPoseOutil();
			PoserOutilAuPoint(outil, canvas);
			return true;
		}

		/// <summary>Clic droit (Controls) : annule une pose en attente. Vrai si annulée.</summary>
		private bool AnnulerPoseOutil()
		{
			bool enCours = _outilAPoser != null;
			_outilAPoser = null;
			_poseAuClic = false;
			return enCours;
		}
	}
}
