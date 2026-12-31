// SYMBIOSE — PlantRenderer.Soif.cs (partial, DEC-68, EX-44 — le port de soif par famille)
// Quand l'eau manque, chaque plante a sa stratégie. Le signe `secheresse` du moteur n'était porté
// que par la teinte et par quelques pixels de feuille ; c'est ici le PIED ENTIER qui le dit :
//   · Tendre     feuilles qui pendent, tige qui se courbe ;
//   · Graminee   feuille roulée en aiguille et dressée, touffe grêle ; puis elle se couche ;
//   · Legumineuse folioles repliées et dressées, tapis qui se creuse ; puis il s'affaisse ;
//   · Gris       presque rien : le coussin se resserre et grisonne, en dernier ;
//   · Feuillu    feuilles enroulées, houppier plus maigre et plus pâle ;
//   · Sapin      il ternit ; ses aiguilles ne se replient pas ;
//   · Tourbe     la sphaigne blanchit et se rétracte, le rossolis aussi.
// Deux temps partout : signe faible, la plante SE PROTÈGE ; signe fort, elle CÈDE.
//
// 📖 Pédagogie : une famille est une LIGNE DE TABLE, pas une fonction. Deux réglages par famille
// (« se protège », « cède »), et l'intensité du signe interpole de l'un à l'autre, comme une
// courbe d'étalonnage à trois points. Le dessin des ports lit le résultat `_soif` à
// quatre endroits seulement, là où tout passe déjà :
//   · la mesure du port (AvecTaille, Ports.cs) : touffe plus étroite, plus basse ;
//   · la projection (Iso) : la tige se courbe, et avec elle feuilles, fleurs, fruits et clic ;
//   · la pose d'une pièce de feuille (PoserPieceSplat, Splats.cs) : tournée et pliée ;
//   · les gerbes des arbres et les brins des graminées.
//
// 📖 Coût : `_soif` n'est recalculé que lorsque les signes changent (SetSymptoms, une fois par
// semaine au plus), et le dessin est cuit dans l'image de la plante : rien par trame.
// Plante sans soif : `_soif` est neutre et chaque crochet rend exactement ce qu'il rendait avant.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		private enum FamilleSoif { Tendre, Graminee, Legumineuse, Gris, Feuillu, Sapin, Tourbe }

		/// <summary>Un port de soif. `Limbe` : largeur de feuille gardée (1 étalée → 0 fil).
		/// `Tourne` : −1 la feuille pend, +1 elle se dresse. `Rayon`, `Hauteur` : part gardée du
		/// port. `Courbe` : 0 tige droite (le bois ne ploie pas) → 1 cime retombante. `Feuillage` : part des feuilles
		/// d'arbre gardées. `Gerbe` : taille gardée des bouquets de feuilles d'un arbre.</summary>
		private readonly record struct PortSoif(float Limbe, float Tourne, float Rayon, float Hauteur,
			float Courbe = 0f, float Feuillage = 1f, float Gerbe = 1f)
		{
			internal PortSoif Vers(PortSoif b, float t) => new(Mathf.Lerp(Limbe, b.Limbe, t), Mathf.Lerp(Tourne, b.Tourne, t),
				Mathf.Lerp(Rayon, b.Rayon, t), Mathf.Lerp(Hauteur, b.Hauteur, t), Mathf.Lerp(Courbe, b.Courbe, t),
				Mathf.Lerp(Feuillage, b.Feuillage, t), Mathf.Lerp(Gerbe, b.Gerbe, t));
		}

		private static readonly PortSoif SansSoif = new(1f, 0f, 1f, 1f);

		// Les deux réglages et la teinte de chaque famille [choix, jugés en captures ×2, ×4, ×8].
		private static readonly Dictionary<FamilleSoif, (PortSoif Protege, PortSoif Cede, Color Teinte)> PortsSoif = new()
		{
			[FamilleSoif.Tendre] = (new(0.65f, -0.55f, 0.95f, 0.95f, Courbe: 0.3f),
				new(0.55f, -1f, 0.85f, 0.85f, Courbe: 0.8f), Palette16.SymSecheresse),
			[FamilleSoif.Graminee] = (new(0.45f, 0.8f, 0.7f, 1f),
				new(0.35f, 0.3f, 0.7f, 0.85f, Courbe: 0.55f), Palette16.SoifPaille),
			[FamilleSoif.Legumineuse] = (new(0.45f, 0.85f, 0.85f, 1f),
				new(0.4f, -0.8f, 0.75f, 0.6f, Courbe: 0.5f), Palette16.SoifArgent),
			[FamilleSoif.Gris] = (new(0.95f, 0f, 0.96f, 0.98f),
				new(0.7f, 0f, 0.78f, 0.85f), Palette16.SoifGris),
			[FamilleSoif.Feuillu] = (new(0.55f, -0.4f, 0.97f, 0.98f, Feuillage: 0.92f, Gerbe: 0.82f),
				new(0.45f, -0.9f, 0.9f, 0.9f, Feuillage: 0.75f, Gerbe: 0.62f), Palette16.SymSecheresse),
			[FamilleSoif.Sapin] = (new(1f, 0f, 1f, 1f, Gerbe: 0.94f),
				new(0.85f, -0.3f, 1f, 1f, Feuillage: 0.88f, Gerbe: 0.85f), Palette16.SoifSapin),
			[FamilleSoif.Tourbe] = (new(0.8f, 0f, 0.88f, 0.8f),
				new(0.6f, 0f, 0.7f, 0.5f), Palette16.SoifBlanc),
		};

		// Toute espèce du catalogue est ici, une fois. Absente (espèce à venir) : Tendre.
		private static readonly Dictionary<string, FamilleSoif> FamilleSoifDe = Ranger(
			(FamilleSoif.Tendre, "Tomato Zucchini Basil Comfrey Nettle Mint SweetViolet Sunflower Pepper Phacelia Borage Mustard Hemp Yarrow CornSalad Taraxacum BursaPastoris Carrot Strawberry PlantainLanceole"),
			(FamilleSoif.Graminee, "Wheat Rye PoaAnnua Dactyle FetuqueRouge RunningBamboo Garlic"),
			(FamilleSoif.Legumineuse, "Clover MedicagoLupulina Bean"),
			(FamilleSoif.Gris, "Lavender Thyme Mugwort Molene"),
			(FamilleSoif.Feuillu, "AppleTree CherryTree WalnutTree AshTree OakTree BeechTree BirchTree HornbeamTree HazelTree Alder Willow Fig Raspberry Vaccinium Jasmine Ivy"),
			(FamilleSoif.Sapin, "FirTree"),
			(FamilleSoif.Tourbe, "Sphagnum Drosera"));

		private static Dictionary<string, FamilleSoif> Ranger(params (FamilleSoif Famille, string Especes)[] lignes)
		{
			var d = new Dictionary<string, FamilleSoif>();
			foreach (var (famille, especes) in lignes)
				foreach (string e in especes.Split(' ')) d.Add(e, famille);   // Add : un doublon crie au lancement
			return d;
		}

		private FamilleSoif Famille =>
			_structure != null && FamilleSoifDe.TryGetValue(_structure.SpeciesName, out var f) ? f : FamilleSoif.Tendre;

		// Où tombent les deux réglages sur l'intensité du signe. Dans un été sec du monde complet, les
		// pieds assoiffés sont surtout entre 0,3 et 0,9 [graine 42, une partie] : la plante a fini de
		// se protéger à 0,4 et tout cédé à 0,85, sinon le port entier ne se verrait presque jamais.
		private const float SoifProtege = 0.4f;
		private const float SoifCede = 0.85f;

		private PortSoif _soif = SansSoif;   // le port du moment, neutre sans soif

		// Appelé quand les signes changent : l'intensité devient un port. Une plante appuyée (tuteur,
		// treillis, hôte) garde sa tige droite, elle est tenue ; ses feuilles pendent quand même.
		private void MajSoif()
		{
			if (_drought <= 0f) { _soif = SansSoif; return; }
			var (protege, cede, _) = PortsSoif[Famille];
			_soif = _drought < SoifProtege ? SansSoif.Vers(protege, _drought / SoifProtege)
				: protege.Vers(cede, Mathf.Min((_drought - SoifProtege) / (SoifCede - SoifProtege), 1f));
			if (!string.IsNullOrEmpty(_supportKind)) _soif = _soif with { Courbe = 0f };
		}

		private Color TeinteSoif => PortsSoif[Famille].Teinte;

		// ---------------------------------------------------------------------------
		// LA TIGE
		// ---------------------------------------------------------------------------

		private const float SoifPousse = 0.5f;    // écart de la cime, part de la hauteur, à Courbe 1
		private const float SoifAbaisse = 0.45f;  // hauteur perdue par la cime, à Courbe 1

		// Courbe un point du pied (cm, repère du collet) : rien au collet, de plus en plus vers la
		// cime, toujours du même côté pour un même pied. Appelé par Iso, comme la flexion du vent.
		private void CourberSoif(ref float dx, ref float dy, ref float dz)
		{
			float t = Mathf.Min(dz / Mathf.Max(_heightCm, 1f), 1.2f), k = _soif.Courbe * t * t;
			// Un côté ou l'autre de l'écran, un peu en avant ou en arrière : vu de face, il se lit.
			float a = Mathf.Lerp(-0.5f, 0.5f, Hash01(611, GraineIndividu, 0)) - Mathf.Pi * 0.25f;
			if (Hash01(613, GraineIndividu, 0) < 0.5f) a += Mathf.Pi;
			float pousse = SoifPousse * k * _heightCm;
			dx += pousse * Mathf.Cos(a);
			dy += pousse * Mathf.Sin(a);
			dz *= 1f - SoifAbaisse * k;
		}

		// ---------------------------------------------------------------------------
		// LA FEUILLE
		// ---------------------------------------------------------------------------

		private Transform2D? _poseSoif;   // pose de la feuille en cours, null = telle que cuite

		// Une pièce de feuille est cuite étalée. Assoiffée, on la plie en travers (`Limbe`) et on la
		// tourne autour de son attache, vers le bas ou vers le haut. `libre` ∈ [0, 1] : la part de
		// la chute que le sol permet (une feuille de rosette, posée par terre, ne peut pas pendre).
		// `centree` : pièce attachée en son milieu (trèfle, thym) : on la plie, on ne la tourne pas.
		private Transform2D? PoseFeuilleSoif(Vector2 ancre, Vector2 dirEcran, float libre, bool centree)
		{
			if (_soif.Limbe >= 1f && _soif.Tourne == 0f) return null;
			var plie = new Transform2D(new Vector2(_soif.Limbe, 0f), new Vector2(0f, 1f), Vector2.Zero);
			var ici = new Transform2D(0f, ancre);
			if (centree) return ici * plie * ici.AffineInverse();
			// Repère de la feuille : son axe devient la verticale, on plie en travers, puis on la
			// remet dans son axe tourné. La rotation prend toujours le plus court chemin.
			float axe = dirEcran.Angle(), but = _soif.Tourne < 0f ? Mathf.Pi * 0.5f : -Mathf.Pi * 0.5f;
			float part = _soif.Tourne < 0f ? -_soif.Tourne * libre * 0.85f : _soif.Tourne * 0.85f;
			float neuf = axe + Mathf.AngleDifference(axe, but) * part;
			return ici * new Transform2D(neuf - Mathf.Pi * 0.5f, Vector2.Zero) * plie
				* new Transform2D(Mathf.Pi * 0.5f - axe, Vector2.Zero) * ici.AffineInverse();
		}

		// La même chose pour un contour tracé point par point (pièces éteintes, Maj+F11) : le bout
		// de la feuille monte ou descend.
		private float LeveeSoif(float lg, float longueur, float baseZ) =>
			_soif.Tourne < 0f ? -Mathf.Min(-_soif.Tourne * longueur * 0.8f, baseZ) * lg * lg : _soif.Tourne * longueur * 0.6f * lg;
	}
}
