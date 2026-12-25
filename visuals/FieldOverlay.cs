// SYMBIOSE — FieldOverlay.cs
// Heatmap des champs écologiques (tranche 6·C — le « mode debug champs
// écologiques » de la conception, étiqueté debug, philo #5 : autorisé hors
// HUD primaire). Touche F6 dans WorldView ; ce nœud ne fait que DESSINER la
// dernière grille reçue du serveur (commande `fields`) — zéro requête ici,
// la machine maître/esclave vit dans WorldView.
//
// 📖 Pédagogie — pourquoi des losanges en _Draw et pas une ImageTexture
// (le kickoff §9 laissait le choix) : une texture rows×cols en Nearest
// étirée sur la tuile ferait moins de primitives, MAIS il faudrait gérer
// Image/ImageTexture/Transform2D oblique (le losange iso est l'image affine
// du rectangle monde) et la re-projeter à chaque rotation D35. Le _Draw
// batch fait tout ça gratuitement : on re-projette par WorldToScreen au
// moment du dessin, et le redraw est RARE (1×/semaine quand la grille
// arrive, toggle, rotation) — 1 188 DrawColoredPolygon une fois par minute
// n'est pas un coût (BuildGround en pose autant en permanence). C'est le
// même patron qu'un seul CanvasItem que MacroLife — et l'inverse de son
// problème : lui redessine souvent peu de points, ici rarement tout le sol.

using Godot;
using System.Linq;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class FieldOverlay : Node2D
	{
		// Semi-transparent : la heatmap se lit PAR-DESSUS le terrain sans
		// l'effacer (l'œil garde les plantes et la maison pour se repérer).
		private const float Alpha = 0.7f;
		private const float AlphaRacines = 0.4f;   // plus léger : le contour dit la parcelle

		// Palette PAR CHAMP (correctif t6·C2, demande Nico F5) : un dégradé
		// unique bleu→rouge mentirait — « chaud » n'a pas de sens pour de
		// l'humidité. Chaque champ porte SES deux pôles (couleur basse →
		// haute) et SES libellés, affichés en légende quand il est à l'écran.
		// Les espèces (⑥b) reprennent les teintes des points MacroLife/ForagerLayer
		// (un seul langage visuel : la heatmap d'une espèce double ses points).
		//
		// 📖 Échelle FIXE par champ (t6·C3, retour F5 « rendu binaire ») :
		// le min/max AUTO étalait le bruit d'un champ quasi uniforme sur
		// toute la palette (om_stable : span 0,001 → psychédélique). Quand le
		// champ a des bornes PHYSIQUES côté moteur, on les fige ici — la
		// couleur devient comparable d'une semaine à l'autre (une carte
		// météo, pas un contraste auto). Provenance des bornes :
		//   temperature −5..35 °C  : temp_norm = 11 ± 7 °C + dérive + gel/canicule ;
		//   humidite/microbiome/n/p/k 0..3 : le moteur normalise par /3.0
		//     (effects.py, ecofields.py — min(1, x/3) ; n/p/k = max_val 3.0) ;
		//   ph 4..8.5 : héritage roche-mère 5.8→7.6 + dérive/amendements ;
		//   structure_sol 0..1 : GridField max_val 1.0 ;
		//   lumiere/disturbance/guildes 0..1 : _clamp01 et stability = 1 − d.
		// NaN = pas de bornes naturelles (om_*, soil_memory*) → repli min/max
		// AUTO de la grille, comme avant.
		private static readonly System.Collections.Generic.Dictionary<string,
			(Color Low, Color High, string LowLabel, string HighLabel,
			 float FixMin, float FixMax)> Palettes = new()
		{
			["temperature"]      = (new Color("3a6fd8"), new Color("d83a3a"), "froid", "chaud", -5f, 35f),
			["humidite"]         = (new Color("c8a96e"), new Color("2f6fd0"), "sec", "humide", 0f, 3f),
			// L'eau des trois étages (sprint TROIS PROFONDEURS ⑥, pont 0.6.52) : PART de la
			// réserve, 1 = pleine, au-delà l'eau est dans les gros pores et l'air manque.
			// Mêmes couleurs, mêmes bornes : on compare les étages d'un appui à l'autre.
			["eau_haut"]         = (new Color("c8a96e"), new Color("2f6fd0"), "vide", "gorgé", 0f, 1.6f),
			["eau_milieu"]       = (new Color("c8a96e"), new Color("2f6fd0"), "vide", "gorgé", 0f, 1.6f),
			["eau_fond"]         = (new Color("c8a96e"), new Color("2f6fd0"), "vide", "gorgé", 0f, 1.6f),
			["lumiere"]          = (new Color("2e2e38"), new Color("f5e36b"), "ombre", "plein soleil", 0f, 1f),
			// Borne HAUTE recalibrée 3f→0.6f (sprint calibration réaliste ①/②) :
			// le microbiome opère réellement en [0, ~0.5] (MICROBE_EFFECT_REF=0.6
			// côté moteur), l'ancienne borne 3f aplatissait tout à « inerte ».
			["microbiome"]       = (new Color("d8d2c0"), new Color("2f8f8f"), "inerte", "vivant", 0f, 0.6f),
			// Chimie du sol (sprint physico-chimie ①→⑧) : pH maître-régulateur
			// (rouge=acide, convention papier) + N/P/K distincts (loi de Liebig,
			// `fertilite` supprimé net au ③) + structure (compaction). Bornes
			// PHYSIQUES figées → couleur comparable de semaine en semaine.
			["ph"]               = (new Color("d83a3a"), new Color("9b59b6"), "acide", "alcalin", 4.0f, 8.5f),
			["n"]                = (new Color("d8cfa8"), new Color("2f8f4f"), "pauvre", "riche N", 0f, 3f),
			["p"]                = (new Color("d8cfa8"), new Color("8f6f2f"), "pauvre", "riche P", 0f, 3f),
			["k"]                = (new Color("d8cfa8"), new Color("8f2f6f"), "pauvre", "riche K", 0f, 3f),
			// Le milieu (20-60 cm) et le fond (60-200 cm), sprint NOURRITURE ET RACINES ⑤, pont
			// 0.6.55. Même unité, mêmes couleurs et mêmes bornes que le haut : d'un appui à
			// l'autre on descend dans la terre, et l'œil compare. Un milieu plus riche que le
			// haut = la pluie est passée par là.
			["n_milieu"]         = (new Color("d8cfa8"), new Color("2f8f4f"), "pauvre", "riche N", 0f, 3f),
			["n_fond"]           = (new Color("d8cfa8"), new Color("2f8f4f"), "pauvre", "riche N", 0f, 3f),
			["p_milieu"]         = (new Color("d8cfa8"), new Color("8f6f2f"), "pauvre", "riche P", 0f, 3f),
			["p_fond"]           = (new Color("d8cfa8"), new Color("8f6f2f"), "pauvre", "riche P", 0f, 3f),
			["k_milieu"]         = (new Color("d8cfa8"), new Color("8f2f6f"), "pauvre", "riche K", 0f, 3f),
			["k_fond"]           = (new Color("d8cfa8"), new Color("8f2f6f"), "pauvre", "riche K", 0f, 3f),
			["structure_sol"]    = (new Color("a8744a"), new Color("4f8f4f"), "compacté", "grumeleux", 0f, 1f),
			// Micro-relief topographique (hydrologie ①, catena ②) : lire l'altitude
			// est la CLÉ de lecture de la catena (sprint DIVERSITÉ FONDATRICE ③) — le
			// gradient édaphique (NPK/microbiome riches EN BAS) SUIT cette pente. Bornes
			// physiques ALT_BASE ± ALT_AMPLITUDE = 20 ± 20 → [0, 40] cm (fields/ecofields/
			// constants.py). Bas de pente foncé (creux humide), haut clair (butte sèche).
			["altitude"]         = (new Color("4a3a2a"), new Color("d8c8a8"), "creux", "butte", 0f, 40f),
			// Hydrologie de surface (sprint HYDROLOGIE & MARÉCAGES ②/③) : la LAME
			// d'eau stagnante `eau_surface` (excédent de saturation qui ruisselle vers
			// les creux d'altitude) et la MÉMOIRE de milieu `marais_memory` (hystérèse
			// → tourbe). Palettes CALÉES sur PuddleLayer (même langage visuel que la vue
			// jeu : bleu d'eau, brun-noir de tourbe) — la heatmap double le calque de
			// sol. Bornes PHYSIQUES : lame [0, HUM_CAP=3], mémoire [0, 1].
			["eau_surface"]      = (new Color("d8cfc0"), new Color("2f6a8f"), "sec", "flaque", 0f, 3f),
			["marais_memory"]    = (new Color("d8cfc0"), new Color("241d16"), "drainé", "marais", 0f, 1f),
			["om_fresh"]         = (new Color("e0d6a8"), new Color("8f7a3a"), "sol nu", "litière", float.NaN, float.NaN),
			["om_active"]        = (new Color("e0d6a8"), new Color("6f5a2a"), "peu", "en digestion", float.NaN, float.NaN),
			["om_stable"]        = (new Color("e0d6a8"), new Color("5a4630"), "peu", "humus", float.NaN, float.NaN),
			["soil_memory"]      = (new Color("c8c8c8"), new Color("4f4f9f"), "jeune", "ancien", float.NaN, float.NaN),
			["soil_memory_fast"] = (new Color("c8c8c8"), new Color("6f6fb8"), "jeune", "récent", float.NaN, float.NaN),
			["soil_memory_deep"] = (new Color("c8c8c8"), new Color("3a3a8f"), "jeune", "profond", float.NaN, float.NaN),
			["disturbance"]      = (new Color("d8d8d0"), new Color("a83a78"), "calme", "perturbé", 0f, 1f),
			// Vent spatialisé + périphérie (D112 ②, D99) — en TÊTE du cycle F6, bornes
			// FIXES (leçon D45c : jamais d'auto-échelle sur un champ souvent uniforme).
			// vent = facteur d'abri × force de la masse d'air ∈ [0, 1 + venturi 0,15]
			// → 0..1,2 ; lisiere ∈ [0,1] (GridField) ; turbulence = multiplicateur de
			// rafale ≥ 1, plafond moteur TURBULENCE_PLAFOND = 2 → 1..2 (neutre 1 =
			// pôle bas : « aucune rafale de décollement »).
			["vent"]             = (new Color("d8dce0"), new Color("3a5f8f"), "calme", "venté", 0f, 1.2f),
			["lisiere"]          = (new Color("e0d8c4"), new Color("3f6a2f"), "ouvert", "lisière", 0f, 1f),
			["turbulence"]       = (new Color("d8dce0"), new Color("8f3a5a"), "laminaire", "rafales", 1f, 2f),
			// Vitalité du SOL (sprint calibration réaliste ③) : synthèse DÉRIVÉE
			// (méthode moteur eco.vitalite, matérialisée à la demande par le pont),
			// jamais un GridField. Borne HAUTE 0.8f = plage recalibrée au ① (jeune
			// ~0.1-0.2, mûr riche ~0.5+ ; un vieux sol humifère grimpe encore) :
			// on veut que « sol vivant » colore franc sans saturer d'emblée.
			["vitalite"]         = (new Color("d8d2c0"), new Color("2f6f3a"), "pauvre", "vivant", 0f, 0.8f),
			// Réseau mycélien (sprint mycélium ①→⑥) : le champ souterrain `mycelium`
			// (GridField max_val 1.0) auto-découvert par l'introspection `fields`.
			// Visible UNIQUEMENT en mode technique F6 (le réseau reste souterrain en
			// jeu — seuls les carpophores le trahissent en surface). Pôle haut = blanc
			// cassé mycélien (calé sur le voile fongique CompostStructure), bas =
			// parchemin « sol nu ». Bornes physiques 0..1 → échelle comparable.
			["mycelium"]         = (new Color("e0d8c4"), new Color("e6e9e0"), "sol nu", "réseau dense", 0f, 1f),
			// Les QUATRE réseaux (réseaux fongiques ⑤, pont 0.6.56). Quatre teintes éloignées, et le
			// pôle bas garde un peu de la sienne : même une carte vide dit de quel réseau elle
			// parle. Mêmes bornes : d'un appui à l'autre, l'œil compare qui tient le terrain.
			["reseau_racines"]   = (new Color("bfe0e6"), new Color("0f6478"), "aucun fil", "réseau dense", 0f, 1f),
			["reseau_bois"]      = (new Color("f8cf9c"), new Color("b84a0a"), "aucun fil", "réseau dense", 0f, 1f),
			["reseau_humus"]     = (new Color("e0ea9c"), new Color("5a7208"), "aucun fil", "réseau dense", 0f, 1f),
			["reseau_parasite"]  = (new Color("ecc8e8"), new Color("46103e"), "aucun fil", "réseau dense", 0f, 1f),
			// Allélopathie racinaire (sprint ALLÉLOPATHIE ①→⑥) : champ souterrain
			// `allelopathie` = concentration d'allélochimiques exsudés par les
			// racines (juglone du noyer, artémisinine de l'armoise…) qui inhibent
			// germination ② et croissance ③ des voisines sensibles. Bornes
			// PHYSIQUES 0..ALLELO_MAX(=3, ≡ échelle n/p/k côté moteur) → couleur
			// comparable de semaine en semaine. Pôle bas = parchemin « sol propre »,
			// pôle haut = brun-violacé toxique (la « zone morte » sous le noyer).
			// `autotox` = la MÊME chimie accumulée par MONOCULTURE (④, fatigue du sol
			// spécifique à l'espèce récurrente) : même palette, teinte plus rouge
			// (auto-empoisonnement, la pépite pédagogique de la rotation). Les deux
			// champs sont auto-découverts par l'introspection `fields` (GridField).
			["allelopathie"]     = (new Color("d8cfc0"), new Color("6f3a5a"), "sol propre", "inhibé", 0f, 3f),
			["autotox"]          = (new Color("d8cfc0"), new Color("8f2f2f"), "sol propre", "fatigué", 0f, 3f),
			// Mémoire d'inoculum du sol (sprint mémoire d'inoculum ④) : charge
			// pathogène PERSISTANTE par plot (résidus hivernants d'une maladie
			// hôte-spécifique), matérialisée par le pont en grille dense de
			// `inoculum.total` (Σ des familles). Un plot sain = 0 ; une planche en
			// monoculture malade se charge saison après saison → la heatmap vire au
			// rouge/brun vicié, et TOURNER de famille la fait refluer (pédagogie de
			// rotation, philo #2/#6). Bornes physiques 0..INOC_MAX(=1) → échelle
			// comparable de semaine en semaine. Pôle bas = parchemin « sol sain ».
			["inoculum"]         = (new Color("d8cfc0"), new Color("7a2f22"), "sol sain", "vicié", 0f, 1f),
			// Heatmaps PAR ESPÈCE (catalogue enrichi ⑥b) : le registre `fields`
			// expose désormais une grille par espèce (eco.populations, 15 clés)
			// au lieu des 3 anciennes guildes. Pôle haut = la couleur du point
			// MacroLife/ForagerLayer de l'espèce (un seul langage visuel : la
			// heatmap double les points). Pôle bas = parchemin neutre « absent ».
			// Densités bornées 0..1 côté moteur → échelle FIXE comparable.
			// Ravageurs
			["puceron"]          = (new Color("e8e2d4"), new Color("6f8f3a"), "absent", "infesté", 0f, 1f),
			["limace"]           = (new Color("e8e2d4"), new Color("7a5a3a"), "absent", "présente", 0f, 1f),
			["doryphore"]        = (new Color("e8e2d4"), new Color("d8a83a"), "absent", "infesté", 0f, 1f),
			// Auxiliaires
			["coccinelle"]       = (new Color("e8e2d4"), new Color("c43a2e"), "absent", "présente", 0f, 1f),
			["chrysope"]         = (new Color("e8e2d4"), new Color("9fd86e"), "absent", "présente", 0f, 1f),
			["carabe"]           = (new Color("e8e2d4"), new Color("2e3a44"), "absent", "présent", 0f, 1f),
			["merle"]            = (new Color("e8e2d4"), new Color("1e1e22"), "absent", "présent", 0f, 1f),
			["herisson"]         = (new Color("e8e2d4"), new Color("8a6a4a"), "absent", "présent", 0f, 1f),
			// Détritivores
			["lombric"]          = (new Color("e8e2d4"), new Color("8a4a3a"), "absent", "fouisseur", 0f, 1f),
			["cloporte"]         = (new Color("e8e2d4"), new Color("8a8a8a"), "absent", "présent", 0f, 1f),
			// Pollinisateurs (butineurs ForagerLayer ; heatmap = densité d'ancrage)
			["abeille"]          = (new Color("e8e2d4"), new Color("e9c83c"), "absent", "butinant", 0f, 1f),
			["syrphe"]           = (new Color("e8e2d4"), new Color("d98f2e"), "absent", "butinant", 0f, 1f),
			["papillon"]         = (new Color("e8e2d4"), new Color("dcb4d2"), "absent", "butinant", 0f, 1f),
			["bourdon"]          = (new Color("e8e2d4"), new Color("d8a020"), "absent", "butinant", 0f, 1f),
			["osmie"]            = (new Color("e8e2d4"), new Color("b5651d"), "absent", "butinant", 0f, 1f),
			// Herbivore vertébré (category="herbivore_vertebre") — sommet trophique ③
			["campagnol"]        = (new Color("e8e2d4"), new Color("9a6a3a"), "absent", "galeries", 0f, 1f),
			// Disperseurs de graines (category="disperseur", zoochorie ⑧) — pôle haut
			// = couleur MacroLife de l'espèce, comme les autres.
			["geai"]             = (new Color("e8e2d4"), new Color("c09a88"), "absent", "en lisière", 0f, 1f),
			["ecureuil"]         = (new Color("e8e2d4"), new Color("b8582a"), "absent", "dans les cimes", 0f, 1f),
			["mulot"]            = (new Color("e8e2d4"), new Color("a87a48"), "absent", "sous couvert", 0f, 1f),
			// Super-prédateurs (category="super_predateur") — ferment le sommet
			["rapace"]           = (new Color("e8e2d4"), new Color("b58a4a"), "absent", "en chasse", 0f, 1f),
			["couleuvre"]        = (new Color("e8e2d4"), new Color("5a7a3a"), "absent", "au soleil", 0f, 1f),
			// Faune de mare (sprint HYDROLOGIE & MARÉCAGES ④) — proie + prédateur
			// aquatiques, densités bornées 0..1. Pôles hauts calés sur MacroLife
			// (moustique gris-brun, libellule bleu-vert iridescent) : la heatmap
			// double les points de la vue jeu (un seul langage visuel).
			["moustique"]        = (new Color("e8e2d4"), new Color("6a5f57"), "absent", "nuée", 0f, 1f),
			["libellule"]        = (new Color("e8e2d4"), new Color("2f9f8f"), "absent", "en vol", 0f, 1f),
		};
		// Tête du cycle Maj+F6 (D112 ②) : le vent d'abord — le champ qu'on vient
		// chercher dans l'overlay — puis la périphérie qui le module. Le reste garde
		// l'ordre du registre serveur.
		private static readonly string[] TeteDeCycle = { "vent", "lisiere", "turbulence" };
		// Les trois étages d'eau, du haut vers le bas, juste après les racines qui y boivent.
		private static readonly string[] Eaux = { "eau_haut", "eau_milieu", "eau_fond" };
		// Puis ce que cette eau porte, un minéral après l'autre, chacun du haut vers le bas.
		private static readonly string[] Mineraux =
			{ "n", "n_milieu", "n_fond", "p", "p_milieu", "p_fond", "k", "k_milieu", "k_fond" };

		// Et les quatre réseaux de champignons, qui portent ces minéraux aux racines ou défont
		// ce qui les contient. Le dernier est l'ennemi des arbres.
		private static readonly string[] Reseaux =
			{ "reseau_racines", "reseau_bois", "reseau_humus", "reseau_parasite" };

		/// <summary>Entrée du cycle ajoutée par la VUE (sous-sol commun ⑥) : pas une grille
		/// du serveur, les parcelles de la plante survolée (WorldView.Racines.cs).</summary>
		public const string ChampRacines = "racines";
		/// <summary>Teinte unie des parcelles racinaires (losanges et légende).</summary>
		public static readonly Color CouleurRacines = new("e8a23a");

		/// <summary>Registre serveur réordonné pour le cycle F6 : TeteDeCycle (si
		/// présents), les racines, l'eau puis les minéraux des trois étages, les réseaux de
		/// champignons, puis les autres noms dans leur ordre d'arrivée.</summary>
		public static string[] OrdreCycle(string[] registre)
		{
			return TeteDeCycle.Where(registre.Contains).Append(ChampRacines)
				.Concat(Eaux.Concat(Mineraux).Concat(Reseaux).Where(registre.Contains))
				.Concat(registre.Where(n => !TeteDeCycle.Contains(n) && !Eaux.Contains(n)
					&& !Mineraux.Contains(n) && !Reseaux.Contains(n))).ToArray();
		}

		// Champ inconnu de la table (futur champ moteur ramassé par
		// l'introspection) : bleu→rouge générique en échelle auto, jamais un
		// crash.
		private static readonly (Color, Color, string, string, float, float) DefaultPalette =
			(new Color("3a6fd8"), new Color("d83a3a"), "min", "max", float.NaN, float.NaN);

		/// <summary>Palette du champ (couleurs basse/haute + libellés +
		/// bornes fixes, NaN = auto) — lue par WorldView pour la légende.</summary>
		public static (Color Low, Color High, string LowLabel, string HighLabel,
					   float FixMin, float FixMax)
			PaletteOf(string field) =>
			field != null && Palettes.TryGetValue(field, out var p) ? p : DefaultPalette;

		/// <summary>Le champ a-t-il une palette propre (sinon DefaultPalette) ?
		/// Lu par les jauges Maj+F3 (pastille de champ, D112 ②).</summary>
		public static bool APalette(string field) => field != null && Palettes.ContainsKey(field);

		/// <summary>Nom du champ affiché (HUD) ; null si aucune grille.</summary>
		public string FieldName { get; private set; }
		/// <summary>Bornes de la NORMALISATION (fixes si le champ en a,
		/// sinon min/max de la grille) — celles de la rampe de légende.</summary>
		public float Min { get; private set; }
		public float Max { get; private set; }
		/// <summary>Min/max RÉELS de la grille reçue (HUD : sur une échelle
		/// fixe, dit où la grille vit — « grille 14.1..14.1 » = uniforme).</summary>
		public float GridMin { get; private set; }
		public float GridMax { get; private set; }
		/// <summary>true si le champ affiché a des bornes physiques figées.</summary>
		public bool FixedScale { get; private set; }

		// Dernière réponse `fields` du serveur (grilles par tuile) + origins.
		private GDict _tiles;
		private System.Collections.Generic.Dictionary<string, Vector2> _origins;
		// Mode « racines » : centres écran des parcelles, déjà projetés ; null = mode grille.
		private Vector2[] _racines;

		/// <summary>Remplace la grille par les parcelles d'une plante (vide = aucune
		/// plante survolée). WorldView les recalcule à chaque rotation.</summary>
		public void SetRacines(Vector2[] centres)
		{
			FieldName = ChampRacines;
			_racines = centres;
			_tiles = null;
			QueueRedraw();
		}

		/// <summary>
		/// Nouvelle grille reçue : mémorise, choisit la normalisation
		/// (bornes FIXES du champ si la table en donne, sinon min/max AUTO
		/// de la grille — t6·C3), redessine. La projection se fait au
		/// _Draw : la rotation D35 n'a besoin que d'un QueueRedraw.
		/// </summary>
		public void SetGrid(string fieldName, GDict tiles,
							System.Collections.Generic.Dictionary<string, Vector2> origins)
		{
			FieldName = fieldName;
			_tiles = tiles;
			_racines = null;
			_origins = origins;
			float mn = float.MaxValue, mx = float.MinValue;
			foreach (var kv in tiles)
			{
				var vals = kv.Value.AsGodotDictionary()["values"].AsGodotArray();
				foreach (var v in vals)
				{
					float f = (float)v.AsDouble();
					if (f < mn) mn = f;
					if (f > mx) mx = f;
				}
			}
			GridMin = mn; GridMax = mx;
			var pal = PaletteOf(fieldName);
			FixedScale = !float.IsNaN(pal.FixMin);
			Min = FixedScale ? pal.FixMin : mn;
			Max = FixedScale ? pal.FixMax : mx;
			QueueRedraw();
		}

		public override void _Draw()
		{
			if (!Visible || (_tiles == null && _racines == null)) return;
			// Le losange d'un plot, en offsets écran constants (la projection
			// iso d'un carré de 50 cm — mêmes cotes que MakeLozenge du sol).
			Vector2 n = new(0f, -WorldView.TileHPx / 2f);
			Vector2 e = new(WorldView.TileWPx / 2f, 0f);
			Vector2 s = new(0f, WorldView.TileHPx / 2f);
			Vector2 o = new(-WorldView.TileWPx / 2f, 0f);
			if (_racines != null)
			{
				Color fond = new(CouleurRacines, AlphaRacines);
				foreach (Vector2 ctr in _racines)
				{
					DrawColoredPolygon(new[] { ctr + n, ctr + e, ctr + s, ctr + o }, fond);
					// Teinte unie : sans contour, les parcelles voisines feraient une seule tache.
					DrawPolyline(new[] { ctr + n, ctr + e, ctr + s, ctr + o, ctr + n }, CouleurRacines, -1f);
				}
				return;
			}
			float span = Max - Min;
			var (low, high, _, _, _, _) = PaletteOf(FieldName);
			foreach (var kv in _tiles)
			{
				if (!_origins.TryGetValue(kv.Key.AsString(), out Vector2 org))
					continue;
				var t = kv.Value.AsGodotDictionary();
				int rows = t["rows"].AsInt32(), cols = t["cols"].AsInt32();
				var vals = t["values"].AsGodotArray();
				for (int r = 0; r < rows; r++)
					for (int c = 0; c < cols; c++)
					{
						// row-major : l'index recompose (r, c) — l'ordre du
						// serveur (boucle rows puis cols), pas un 2e contrat.
						float v = (float)vals[r * cols + c].AsDouble();
						// Clamp : sur une échelle fixe, une valeur hors
						// bornes (canicule à 36 °C) sature au pôle au lieu
						// d'extrapoler la couleur.
						float tt = span > 1e-6f
							? Mathf.Clamp((v - Min) / span, 0f, 1f) : 0.5f;
						// Interpolation entre les 2 pôles du champ (la légende
						// du HUD montre exactement ces couleurs-là).
						Color col = low.Lerp(high, tt);
						col.A = Alpha;
						Vector2 ctr = WorldView.WorldToScreen(
							org.X + (c + 0.5f) * WorldView.PlotCm,
							org.Y + (r + 0.5f) * WorldView.PlotCm);
						DrawColoredPolygon(
							new[] { ctr + n, ctr + e, ctr + s, ctr + o }, col);
					}
			}
		}
	}
}
