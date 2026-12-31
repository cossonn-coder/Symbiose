// SYMBIOSE — WorldView.InfoBulle.cs (partial de WorldView, PLANTE ASSEMBLÉE ⑦)
// L'INFO-BULLE À DEUX NIVEAUX au survol (plantes ET bêtes) + l'observation d'un
// SIGNE. Spec : docs/rendu/pixelart/conception_plante_assemblee.md §3 (décision 4)
// et §4.4.
//
// 📖 Pédagogie — deux niveaux, une seule bascule :
//   - par DÉFAUT, l'info-bulle dit ce qu'on VOIT (le `vu` du corpus Python : « liseré
//     brun-noir au bord des feuilles », « petit coléoptère rouge à points noirs »),
//     jamais la cause ni le nom ;
//   - une fois APPRIS (liste `player.appris` du snapshot — c'est Python qui décide,
//     la vue LIT), elle ajoute la cause du signe / le nom de la bête. Même seuil que
//     le carnet interprétatif : la note se comprend, la fiche « signe » s'ouvre et
//     l'info-bulle nomme la cause AU MÊME MOMENT.
//   - Maj+F3 = AFFICHAGE TECHNIQUE (comme F6) : cause brute + intensité, clé
//     d'espèce. Seul endroit avec des chiffres (philo #5), étiqueté comme tel.
//     D112 ② : chaque valeur y porte une JAUGE (visuals/JaugesInfoBulle.cs, sens
//     fixe vert = bon / rouge = mauvais, repère au seuil de visibilité) + un mot
//     léger/marqué/grave ; le chiffre brut reste entre parenthèses.
//
// Bête / carpophore : WorldView.InfoBulleVivant.cs (INFO-BULLE DU VIVANT ③).
//
// Pas de 4ᵉ système de survol : même picking (FindPlant / BeteSousSouris), même
// clé de survol (`_survolSale`), même couche nette que les étiquettes. Le texte
// n'est recalculé que quand la clé change ; la légende statique (`vu`, `cause`)
// est demandée UNE fois au pont, au démarrage.
//
// « Visible au palier » = ce que le DESSIN montre (PlantRenderer.SigneVisible) :
// teinte de santé dès ×2, marques foliaires fines dès ×16 ; la vie macro dès ×4.
// INFO-BULLE DU VIVANT ② : visible = au palier ET au-dessus du SEUIL MESURÉ au rendu
// (banc WorldView.BancSeuil.cs) — un symptôme qui ne change aucun pixel se tait,
// le carnet ne le note pas non plus. Sans signe visible, la VOIX SAINE décrit le
// feuillage (vert franc / couleurs d'automne / terne), textes de la légende Python.

using Godot;
using System.Collections.Generic;
using System.Text;
using GDict = Godot.Collections.Dictionary;

namespace Symbiose
{
	public partial class WorldView : Node2D
	{
		private Label _infoBulle;
		private JaugesInfoBulle _jauges;   // barres du mode technique (D112 ②)
		private bool _infoTechnique;   // Maj+F3

		// Légende statique du pont (commande `legende`) : signe → (vu, cause) ; bête → vu.
		private readonly Dictionary<string, (string Vu, string Cause)> _legendeSignes = new();
		private readonly Dictionary<string, string> _legendeFaune = new();
		// Voix saine (légende `voix_saine` ①) : franc / automne / terne → texte.
		private readonly Dictionary<string, string> _voixSaine = new();
		// Voix du bilan (légende `voix_bilan`, plante vivante ⑥) : clairsemé / épuisé / refait.
		private readonly Dictionary<string, string> _voixBilan = new();
		// Voix de la cause (légende `voix_cause`, stress au bilan ⑤) : desséchée / gelée…
		private readonly Dictionary<string, string> _voixCause = new();
		// Voix de la soif profonde (légende `voix_soif_fond`, trois profondeurs ⑥).
		private string _voixSoifFond;
		// Voix du pourpre (légende `voix_pourpre`, nourriture et racines ⑤) : froid / pauvre.
		private readonly Dictionary<string, string> _voixPourpre = new();
		// Appris (snapshot `player.appris`), relus à chaque application de snapshot.
		private readonly HashSet<string> _signesAppris = new(), _fauneApprise = new();
		// Observations de signe déjà envoyées : "espèce|signe|saison" (dédup vue).
		private readonly HashSet<string> _signesObserves = new();

		private const string MentionTechnique =
			"affichage technique — déconseillé en première découverte";

		// Appelée par BuildPlantLabels (après l'init du pont) : label + légende.
		private void BuildInfoBulle()
		{
			_infoBulle = new Label { Visible = false };
			_infoBulle.AddThemeFontSizeOverride("font_size", 13);
			_infoBulle.AddThemeColorOverride("font_color", new Color(1f, 0.95f, 0.82f, 0.95f));
			_infoBulle.AddThemeColorOverride("font_outline_color", Colors.Black);
			_infoBulle.AddThemeConstantOverride("outline_size", 5);
			_jauges = new JaugesInfoBulle();
			_infoBulle.AddChild(_jauges);
			_plantLabels.AddChild(_infoBulle);
			ChargerLegende(_bridge?.Legende());
		}

		private void ChargerLegende(GDict lg)
		{
			if (lg == null) return;   // pont ancien / erreur : info-bulle muette, pas de crash
			if (lg.ContainsKey("signes"))
				foreach (var (k, v) in lg["signes"].AsGodotDictionary())
				{
					var d = v.AsGodotDictionary();
					_legendeSignes[k.AsString()] = (d["vu"].AsString(),
						d.ContainsKey("cause") ? d["cause"].AsString() : "");
				}
			if (lg.ContainsKey("faune"))
				foreach (var (k, v) in lg["faune"].AsGodotDictionary())
					_legendeFaune[k.AsString()] = v.AsString();
			if (lg.ContainsKey("voix_saine"))   // pont ≥ 0.5.47 ; absent → voix saine muette
				foreach (var (k, v) in lg["voix_saine"].AsGodotDictionary())
					_voixSaine[k.AsString()] = v.AsString();
			if (lg.ContainsKey("voix_bilan"))   // pont ≥ 0.6.21 ; absent → voix du bilan muette
				foreach (var (k, v) in lg["voix_bilan"].AsGodotDictionary())
					_voixBilan[k.AsString()] = v.AsString();
			if (lg.ContainsKey("voix_cause"))   // pont ≥ 0.6.24 ; absent → voix de la cause muette
				foreach (var (k, v) in lg["voix_cause"].AsGodotDictionary())
					_voixCause[k.AsString()] = v.AsString();
			if (lg.ContainsKey("voix_soif_fond"))   // pont ≥ 0.6.52 ; absent → muette
				_voixSoifFond = lg["voix_soif_fond"].AsString();
			if (lg.ContainsKey("voix_pourpre"))   // pont ≥ 0.6.55 ; absent → muette
				foreach (var (k, v) in lg["voix_pourpre"].AsGodotDictionary())
					_voixPourpre[k.AsString()] = v.AsString();
			ChargerLegendeVivant(lg);   // bêtes / carpophores (WorldView.InfoBulleVivant.cs)
		}

		// Appelée à l'application du bloc joueur (WorldView.Snapshot.cs). Tolérant à
		// un snapshot pré-0.5.46 (clé absente → rien d'appris).
		private void LireAppris(GDict pl)
		{
			_signesAppris.Clear();
			_fauneApprise.Clear();
			if (!pl.ContainsKey("appris")) return;
			var ap = pl["appris"].AsGodotDictionary();
			foreach (var s in ap["signes"].AsGodotArray()) _signesAppris.Add(s.AsString());
			foreach (var f in ap["faune"].AsGodotArray()) _fauneApprise.Add(f.AsString());
			LireChampignonsNommes(ap);   // sol qui respire ⑤ (InfoBulleVivant)
		}

		// Après un raccourci debug de maîtrise (P/V/R) : relire `appris` sans attendre
		// la semaine suivante (debug seulement — un snapshot complet, lecture pure).
		private void RelireAppris()
		{
			var snap = _bridge?.GetSnapshot();
			if (snap != null && snap.ContainsKey("player")) LireAppris(snap["player"].AsGodotDictionary());
			_cleVersion = -1;
		}

		// Maj+F3 : bascule défaut ↔ technique. Force le recalcul à la frame suivante.
		private void ToggleInfoTechnique()
		{
			_infoTechnique = !_infoTechnique;
			_cleVersion = -1;   // invalide la clé de survol (Survol.cs)
			GD.Print($"[WorldView] Maj+F3 → info-bulle {(_infoTechnique ? "TECHNIQUE" : "descriptive")}.");
		}

		// Appelée chaque frame (_Process), travail seulement si la clé de survol a changé.
		private void UpdateInfoBulle()
		{
			if (_infoBulle == null || !_survolSale) return;
			var plante = _plantNodes.Count > 0 ? FindPlant(_sourisCanvas, HoverRadiusCm) : null;
			if (plante != null && !IsInstanceValid(plante)) plante = null;
			MajRacines(plante);   // F6 « racines » : même plante survolée (WorldView.Racines.cs)
			string signe = plante != null ? SigneDominant(plante) : null;
			// Observer le signe = regarder, comme l'espèce : indépendant du mode
			// d'étiquette (on observe même étiquettes coupées).
			if (signe != null) ObserverSigne(plante, signe);

			var bete = BeteSousSouris();
			var sb = new StringBuilder();
			_jauges.Vider();
			if (_labelMode != LabelMode.Aucune)
			{
				if (_infoTechnique) sb.Append(MentionTechnique);
				if (plante != null) LignesPlante(sb, plante, signe);
				if (bete != null) LigneBete(sb, bete.Value);
				LignesVision(sb, plante, bete);   // la vision fait parler (⑧, Vision.cs)
			}
			bool rien = sb.Length == 0 || (_infoTechnique && plante == null && bete == null);
			_infoBulle.Visible = !rien;
			if (rien) return;
			_infoBulle.Text = sb.ToString();
			// Sous l'étiquette « espèce · stade » de la plante ; sinon près du curseur.
			_infoBulle.Position = plante != null
				? WorldToWindow(plante.Position) + new Vector2(-24f, 28f)
				: _sourisPx + new Vector2(18f, 14f);
		}

		// Le signe le plus intense VISIBLE au palier courant ET au-dessus de son seuil
		// mesuré (liste déjà triée par le moteur), null si aucun ne se voit. Un pourpre qui
		// laisse sa place au dessin la laisse ici aussi : on ne dit pas ce qu'on ne montre pas.
		private static string SigneDominant(PlantRenderer plante)
		{
			foreach (var (cause, it) in plante.Symptomes)
				if (PlantRenderer.SigneVisible(cause, it, CurrentZoom)
					&& !(plante.PourpreCede && cause == "pourpre")) return cause;
			return null;
		}

		// Voix saine (aucun signe visible) : couleurs d'automne si elles se voient (dès
		// ×0,5, teinte de saison) ; sinon, dès ×2 seulement (sous ×2 la santé n'est pas
		// dessinée — on ne dit pas ce qu'on ne montre pas), vert franc ou terne selon
		// la vitalité, comparée à la borne où ApplyVitality ternit un pixel.
		private string VoixSaine(PlantRenderer plante)
		{
			string cle = plante.Automne >= PlantRenderer.SeuilAutomne ? "automne"
				: !PlantRenderer.SanteVisible(CurrentZoom) ? null
				: plante.Vitalite >= PlantRenderer.VitaliteFranche ? "franc" : "terne";
			return cle != null && _voixSaine.TryGetValue(cle, out var t) ? t : null;
		}

		// Voix du bilan (plante vivante ⑥) : ce que l'œil voit du bilan carbone — moins
		// de feuilles, un vert à bout de forces, des feuilles qui repoussent. La vue ne
		// choisit que la clé (PlantRenderer.Bilan.cs), le texte vient de Python.
		private string VoixBilan(PlantRenderer plante)
		{
			string cle = plante.EtatBilan(PlantRenderer.SanteVisible(CurrentZoom));
			return cle != null && _voixBilan.TryGetValue(cle, out var t) ? t : null;
		}

		private void LignesPlante(StringBuilder sb, PlantRenderer plante, string signe)
		{
			if (_infoTechnique)
			{
				// Sens par clé (mal ∈ [0,1], 0 = bon) : vitalité → 1 − v (seuil = la
				// borne « vert franc ») ; automne → avancement de la sénescence de
				// saison (normal, mais c'est le feuillage qui s'en va) ; symptôme →
				// son intensité (seuil = seuil de visibilité mesuré, pastille = champ
				// F6 qui le cause).
				// Bilan (⑥) : la teinte suit les forces (réserves / R_CONFORT), la densité
				// le feuillage porté — deux jauges, chacune au seuil de sa phrase.
				Jauge(sb, "réserves", 1f - plante.Vitalite, 1f - PlantRenderer.SeuilEpuise,
					  plante.Reserves, null);
				Jauge(sb, "feuillage", 1f - plante.FeuillageBilan, 1f - PlantRenderer.SeuilClairseme,
					  plante.FeuillageBilan, null);
				Jauge(sb, "automne", plante.Automne, PlantRenderer.SeuilAutomne, plante.Automne, null);
				var syms = plante.Symptomes;
				if (syms.Count == 0) Ligne(sb, "symptômes : aucun");
				foreach (var (c, it) in syms)
				{
					Jauge(sb, c, it, PlantRenderer.SeuilSigne(c), it,
						  JaugesInfoBulle.PastilleDe(ChampDuSigne.GetValueOrDefault(c)));
					// Pourquoi il se tait ici : trop faible à tout palier, ou palier trop bas.
					if (!PlantRenderer.SigneVisible(c, it, CurrentZoom))
						sb.Append(PlantRenderer.SigneVisible(c, it, 32f) ? " (hors palier)" : " (sous seuil)");
					else if (plante.PourpreCede && c == "pourpre") sb.Append(" (cède la place)");
				}
				if (signe != null) Ligne(sb, $"visible ici : {signe}");
				if (plante.CauseBilan != null) Ligne(sb, $"cause_bilan : {plante.CauseBilan}");
				if (plante.CausePourpre != null) Ligne(sb, $"cause_pourpre : {plante.CausePourpre}");
				return;
			}
			string bilan = VoixBilan(plante);
			string cause = VoixCause(plante);
			string fond = VoixSoifFond(plante);
			string pourpre = VoixPourpre(plante);
			if (signe == null)
			{
				string voix = bilan ?? VoixSaine(plante);   // le bilan prime sur « vert franc/terne »
				if (voix != null) Ligne(sb, voix);
				if (cause != null) Ligne(sb, cause);
				if (fond != null) Ligne(sb, fond);
				if (pourpre != null) Ligne(sb, pourpre);
				return;
			}
			if (_legendeSignes.TryGetValue(signe, out var lg))
			{
				Ligne(sb, lg.Vu);
				if (_signesAppris.Contains(signe) && lg.Cause.Length > 0)
					sb.Append(" — ").Append(lg.Cause.ToLowerInvariant());
			}
			if (bilan != null) Ligne(sb, bilan);   // le signe dit la cause vue, le bilan l'effet
			if (cause != null) Ligne(sb, cause);   // et ce qui la mine, en mots (⑤)
			if (fond != null) Ligne(sb, fond);     // et si arroser le dessus ne suffira pas
			if (pourpre != null) Ligne(sb, pourpre);   // terre froide ou terre pauvre (DEC-28)
		}

		// Voix de la cause (stress au bilan ⑤) : ce qui mine la plante — vaisseaux rompus,
		// bourgeons gelés, racines pourries, grand âge. Clé choisie par le moteur, texte
		// de la légende Python ; la vue ne décide rien.
		private string VoixCause(PlantRenderer plante)
			=> plante.CauseBilan != null && _voixCause.TryGetValue(plante.CauseBilan, out var t) ? t : null;

		// Soif profonde (trois profondeurs ⑥) : dite à qui a appris le signe de la soif. Le
		// moteur dit quand, la légende dit quoi.
		private string VoixSoifFond(PlantRenderer plante)
			=> plante.SoifFond && _signesAppris.Contains("secheresse") ? _voixSoifFond : null;

		// Cause du pourpre (nourriture et racines ⑤) : dite à qui a appris le signe, MÊME si la
		// couleur montre autre chose (Pourpre.cs). C'est là que se lit alors le manque de phosphore.
		private string VoixPourpre(PlantRenderer plante)
			=> plante.CausePourpre != null && _signesAppris.Contains("pourpre")
				&& _voixPourpre.TryGetValue(plante.CausePourpre, out var t) ? t : null;

		private static void Ligne(StringBuilder sb, string texte)
		{
			if (sb.Length > 0) sb.Append('\n');
			sb.Append(texte);
		}

		// Champ F6 qui CAUSE le signe (pastille de la jauge = couleur de sa heatmap).
		// Signe sans champ d'origine lisible (sénescence, acclimatation, ravageurs,
		// grêle) → pas de pastille. La soif et l'étouffement lisent la MÊME carte : l'eau du
		// haut de la TERRE, vide d'un côté, gorgée de l'autre. Une flaque n'étouffe rien par
		// elle-même, c'est la terre pleine dessous qui n'a plus d'air (air qui sèche ④).
		private static readonly Dictionary<string, string> ChampDuSigne = new()
		{
			["chlorose"] = "n", ["pourpre"] = "p", ["secheresse"] = "eau_haut", ["asphyxie"] = "eau_haut",
			["maladie"] = "inoculum", ["ombre"] = "lumiere", ["gel"] = "temperature",
			["rongeur_racinaire"] = "campagnol",
		};

		// Ligne technique jaugée (D112 ②) : « clé brut · mot », jauge posée sur la
		// ligne qu'on vient d'écrire. `mal` ∈ [0,1] (0 = bon), `seuil` même échelle.
		private void Jauge(StringBuilder sb, string cle, float mal, float seuil, float brut,
						   Color? pastille)
		{
			Ligne(sb, $"{cle} ({brut:F2}) · {JaugesInfoBulle.MotDe(Mathf.Clamp(mal, 0f, 1f))}");
			int ligne = 0;
			for (int i = 0; i < sb.Length; i++) if (sb[i] == '\n') ligne++;
			_jauges.Ajouter(ligne, mal, seuil, pastille);
		}

		// Envoie l'observation du signe au pont, une fois par (espèce, signe, saison)
		// côté vue — Python déduplique aussi (relu dans le ledger) ; on lui épargne
		// le spam, comme `_especesObservees`. Saison = celle de la note Python
		// (semaine consignée = semaine moteur − 1, saisons de 13 semaines).
		private void ObserverSigne(PlantRenderer plante, string signe)
		{
			if (_bridge == null) return;
			string species = plante.GetMeta(LectureSnap.Meta("species"), "").AsString();
			int saison = SaisonObservee;
			if (species.Length == 0 || !_signesObserves.Add($"{species}|{signe}|{saison}")) return;
			// Métas de lieu posées à la création (Snapshot.cs) ; absentes → nil → note sans lieu.
			// Différé si un step est en vol (FLUIDITÉ AN 2 ④, WorldView.Observation.cs).
			Variant tile = plante.GetMeta(LectureSnap.Meta("tile"), default),
				lx = plante.GetMeta(LectureSnap.Meta("lx"), default),
				ly = plante.GetMeta(LectureSnap.Meta("ly"), default);
			AppelObservation(() => _bridge.ObserverSigne(species, signe, tile, lx, ly));
			GD.Print($"[WorldView] survol → signe observé : {signe} sur {species}.");
		}
	}
}
