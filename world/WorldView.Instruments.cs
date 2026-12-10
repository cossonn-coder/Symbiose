// SYMBIOSE — WorldView.Instruments.cs (partial de WorldView, sprint FENÊTRE MÉTÉO & GIROUETTE ⑥)
// Les INSTRUMENTS du ciel au jardin (principe D11 : tout ce qui est débloqué se voit) :
//  • la FENÊTRE MÉTÉO (encart SkyPanel, ⑤), ouverte par la lettre du vieux Gaston ;
//  • la GIROUETTE coq sur la souche de cheminée (GirouetteNode), achetée à l'Atelier ;
//  • l'ANÉMOMÈTRE sur le faîtage (AnemometreNode), dressé par la 2ᵉ lettre (D150 c).
// Trois booléens du pont 0.6.28 (`fenetre_meteo`, `girouette`, `anemometre`), lus d'où qu'ils
// viennent — bloc `player` du snapshot, réponse de `lettre_action`, de l'op debug
// `instruments_meteo` (Maj+P) ou du snapshot joint à un achat d'Atelier — par UNE méthode,
// `AppliquerInstruments`. Lecture TOLÉRANTE : clé absente = faux (vieux pont).
//
// 📖 Pédagogie Godot : les nœuds sont recréés à chaque construction de la maison (rotation D35 :
// tout ce qui est posé par WorldToScreen a une position figée) ; l'ÉTAT débloqué, lui, vit ici
// dans deux champs — il survit aux reconstructions, le nœud neuf naît visible ou caché.
//
// Vue pure, aucune règle : le moteur décide, la vue montre. Golden non concerné.

using Godot;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView
	{
		// Pied de l'axe de la girouette : dessus du chapeau de la cheminée (`maison_cheminee` :
		// HAUT 160 + CHAPEAU 8 cm au-dessus du faîte ; cf. notes de girouette_coq.json).
		private const float GirouettePiedCm = 168f;
		// Anémomètre (D150 c) : pied SUR LE FAÎTE, au bout opposé à la souche (celle-ci est à
		// HouseNode.PosCheminee = 0,3 depuis apexA). Devant la porte il était caché par la maison
		// aux vues 2-3 ; sur le toit il se voit des 4 côtés et ne croise ni la souche ni le coq.
		private const float PosAnemometre = 0.75f;

		private bool _aGirouette, _aAnemometre;
		private GirouetteNode _girouette;
		private AnemometreNode _anemometre;

		/// <summary>Les trois booléens du pont (bloc joueur ou réponse de commande).</summary>
		private void AppliquerInstruments(GDict d)
		{
			if (d == null) return;
			static bool Lu(GDict g, string k) => g.ContainsKey(k) && g[k].AsBool();
			_skyPanel?.SetDebloquee(Lu(d, "fenetre_meteo"));
			_aGirouette = Lu(d, "girouette");
			_aAnemometre = Lu(d, "anemometre");
			if (IsInstanceValid(_girouette)) _girouette.Visible = _aGirouette;
			if (IsInstanceValid(_anemometre)) _anemometre.Visible = _aAnemometre;
			// Une réponse de commande précède le snapshot suivant : on la reporte dans `_lastSnap`,
			// sinon une rotation (RebuildWorld ré-applique `_lastSnap`) re-cacherait l'instrument
			// jusqu'à la semaine suivante (vu au banc ⑥).
			if (_lastSnap == null || !_lastSnap.ContainsKey("player")) return;
			var pl = _lastSnap["player"].AsGodotDictionary();
			if (pl == d) return;
			foreach (string k in new[] { "fenetre_meteo", "girouette", "anemometre" })
				if (d.ContainsKey(k)) pl[k] = d[k];
		}

		/// <summary>Réponse d'un achat d'Atelier : le snapshot joint porte le bloc joueur.</summary>
		private void InstrumentsDepuisReponse(GDict resp)
		{
			if (resp != null && resp.ContainsKey("snapshot") && resp["snapshot"].VariantType == Variant.Type.Dictionary)
			{
				var snap = resp["snapshot"].AsGodotDictionary();
				if (snap.ContainsKey("player")) AppliquerInstruments(snap["player"].AsGodotDictionary());
			}
			else AppliquerInstruments(resp);   // lettre_action : les booléens à la racine
		}

		/// <summary>Appelé par BuildHouse : coq au sommet de la souche et anémomètre sur le faîte,
		/// tous deux ajoutés après la maison dans `_house` (donc peints par-dessus le toit).
		/// `apexA`/`apexB` = extrémités du faîte, locales à `_house` (comme la souche).</summary>
		private void BuildInstruments(Vector2 apexA, Vector2 apexB, float x0, float y0, float x1, float y1)
		{
			// Risée lue au centre de la maison : les deux instruments sentent le même vent.
			var centre = new Vector2((x0 + x1) / 2f, (y0 + y1) / 2f);
			Vector2 souche = apexA.Lerp(apexB, HouseNode.PosCheminee);
			_girouette = new GirouetteNode
			{
				Name = "Girouette", Position = souche + new Vector2(0f, -GirouettePiedCm * PxPerCmZ),
				MondeCm = centre, Visible = _aGirouette,
			};
			_house.AddChild(_girouette);
			_anemometre = new AnemometreNode
			{
				Name = "Anemometre", Position = apexA.Lerp(apexB, PosAnemometre),
				MondeCm = centre, Visible = _aAnemometre,
			};
			_house.AddChild(_anemometre);
		}
	}
}
