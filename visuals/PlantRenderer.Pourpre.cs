// SYMBIOSE — PlantRenderer.Pourpre.cs (partial, sprint NOURRITURE ET RACINES ⑤)
// Les FEUILLES POURPRES : la plante n'a pas son phosphore, parce que la terre est froide ou
// parce qu'elle en manque (`sim/semiologie.pourpre`, pont 0.6.55). Sa teinte est dans la table
// des signes, comme les autres (ColorantTints, PlantRenderer.cs). Ce fichier dit QUAND elle se
// montre, et c'est le seul endroit qui le dise (DEC-45).
//
// Une plante n'a qu'une couleur, celle du signe le plus fort. Or l'hiver tout ce qui garde ses
// feuilles est pourpre : seul, le pourpre effacerait des signes que le joueur lisait avant.
// Il cède donc la place :
//   · toute l'année, à un DÉGÂT : soif, étouffement, chlorose, pied rongé, maladie, brûlure ;
//   · en automne et en hiver, à l'endurcissement (`acclimatation`).
// Au printemps et l'été, face à l'endurcissement seul, le plus fort gagne : c'est là que le
// pourpre a quelque chose à dire, puisqu'il doit s'en aller avec la terre qui se réchauffe.
//
// 📖 Pédagogie — « céder » demande un signe qui SE VOIT. Un pied à peine rongé (0,05) ne change
// pas un pixel : si le pourpre s'effaçait devant lui, la plante aurait l'air saine alors qu'elle
// manque de phosphore, et l'info-bulle dirait « vert franc ». On compare donc au seuil de
// visibilité mesuré (SeuilTeinte), comme un comparateur à seuil devant une entrée bruitée.
//
// 📖 FEUILLE PAR FEUILLE, LES VIEILLES D'ABORD — la plante reprend le phosphore de ses vieilles
// feuilles pour nourrir les jeunes : le pourpre commence en bas, ou au bord de la rosette. Et une
// teinte mélangée sur tout le pied mentait : à mi-chemin du vert et du pourpre, l'œil voit du
// KAKI (les deux couleurs s'annulent, capture ×8 du banc `phosphore`, semaine 2). L'intensité
// règle donc le NOMBRE de feuilles pourpres. Au printemps, le pied reverdit feuille après feuille.
//
// 📖 JAMAIS TOUT LE PIED (recette du 2026-12-31) — la part de feuilles pourpres suit l'intensité,
// puis SATURE, comme un condensateur qui se charge : une petite faim se voit tout de suite, une
// grande s'arrête à un gros tiers du pied. Au-delà, ce sont les jeunes feuilles, et la plante les
// sert les premières : elles restent vertes. Avant, l'hiver, des massifs entiers viraient au violet.
//
// Chaque port dit où sont ses VIEILLES feuilles : le bas des tiges et des houppiers, le bord des
// rosettes, des tapis et des touffes d'herbe, le bas des coussins ligneux. Aucun ne les tire au sort.
//
// Rien n'est retiré : le pont envoie tous les signes, Maj+F3 les liste tous, et qui a appris
// le pourpre lit sa cause dans l'info-bulle même quand la couleur montre autre chose.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		private static readonly HashSet<string> DegatsAvantPourpre = new()
			{ "secheresse", "asphyxie", "chlorose", "rongeur_racinaire", "maladie", "brulure" };

		/// <summary>D'où vient le pourpre (`cause_pourpre`, pont 0.6.55) : « froid » ou « pauvre »,
		/// clé de la légende `voix_pourpre` ; null si elle n'est pas pourpre.</summary>
		public string CausePourpre { get; set; }

		/// <summary>Elle est pourpre, mais sa couleur montre un autre signe.</summary>
		public bool PourpreCede { get; private set; }

		/// <summary>Relit la règle pour les signes de la semaine. Vrai si la réponse a changé : au
		/// passage de l'automne au printemps, les mêmes signes ne donnent plus la même couleur.</summary>
		private bool MajPourpre(IReadOnlyList<(string Cause, float Intensite)> signes, bool saisonFroide)
		{
			bool pourpre = false, devant = false;
			for (int i = 0; signes != null && i < signes.Count; i++)
			{
				var (cause, it) = signes[i];
				pourpre |= cause == "pourpre";
				devant |= it >= SeuilSigne(cause)
					&& (DegatsAvantPourpre.Contains(cause) || (saisonFroide && cause == "acclimatation"));
			}
			bool avant = PourpreCede;
			PourpreCede = pourpre && devant;
			return PourpreCede != avant;
		}

		// Ce qu'une jeune feuille encore verte garde de la teinte : le « vert sombre » de la fiche.
		private const float PourpreJeune = 0.12f;

		// La part de feuilles pourpres : son plafond, son plancher (une plante qui a faim doit toujours
		// se distinguer d'une saine), et la vitesse de la montée. À 0,3 d'intensité, 0,3 des feuilles,
		// comme avant ; à 1, 0,36 au lieu de toutes [choix, jugé en captures ×4 et ×8].
		private const float PourpreMax = 0.36f, PourpreMin = 0.06f, PourpreMontee = 6f;

		// Part des feuilles pourpres. 0 : la couleur montre autre chose, ou le palier est trop loin.
		private float PartPourpre => _colorAmount > 0f && _colorTint == Palette16.SymPourpre
			&& WorldView.CurrentZoom >= PalierSanteZoom && string.IsNullOrEmpty(_deadStade)
			? Mathf.Max(PourpreMin, PourpreMax * (1f - Mathf.Exp(-PourpreMontee * _colorAmount / SymptomTintMax))) : 0f;

		// Dose de pourpre d'une feuille de cet âge : 0 = la plus vieille, 1 = la plus jeune.
		private float DosePourpre(float age) => age <= PartPourpre ? SymptomTintMax : PourpreJeune * PartPourpre;

		// Dose de la teinte du pied entier (SymptomTint) : souche, sous-couche, tout ce qui n'est pas
		// une feuille. Pourpre, c'est celle d'une feuille d'âge moyen, donc verte : la masse du pied ne
		// vire jamais. Les autres signes gardent leur mélange, à leur intensité.
		private float DoseTeinte => PartPourpre > 0f ? DosePourpre(0.5f) : _colorAmount;

		/// <summary>Couleur d'UNE feuille, d'après `col`, la teinte du pied entier (SymptomTint), et
		/// son âge. Identité si le pied n'est pas pourpre.</summary>
		private Color FeuillePourpre(Color col, float age)
		{
			if (PartPourpre <= 0f) return col;
			// `col` = vert·(1−a) + pourpre·a. Changer la dose `a` revient à avancer vers le pourpre,
			// ou à reculer (poids négatif) : inutile de recalculer le vert de l'espèce.
			Color c = col.Lerp(Palette16.SymPourpre, 1f - (1f - DosePourpre(age)) / (1f - DoseTeinte)).Clamp();
			c.A = col.A;
			return c;
		}

		// Un peu de désordre dans l'âge, sinon la limite du pourpre est un trait net. La suite du
		// nombre d'or répartit sans paquet ni rangée.
		private const float DesordreAge = 0.2f;
		private static float Brouiller(float age, int k) => Mathf.Lerp(age, Mathf.PosMod(k * 0.618034f, 1f), DesordreAge);

		// Tapis posés en tournesol, du cœur (k = 0) vers le bord : les vieilles sont au bord, au ras
		// du sol. La dernière vire toujours la première.
		private static float AgeDuBord(int k, int n) => k == n - 1 ? 0f : Brouiller(1f - (k + 1f) / n, k);

		// Coussins (thym, lavande) : les vieilles sont en bas. `y` = hauteur à l'écran sur le disque,
		// de 1 (bas) à −1 (haut). 📖 L'âge est la part du disque située plus bas que ce grain : un
		// disque est étroit en bas, et la hauteur seule y mettrait trop peu de feuilles pourpres.
		private static float AgeCoussin(float y, int k)
			=> Brouiller(0.5f - (y * Mathf.Sqrt(1f - y * y) + Mathf.Asin(y)) / Mathf.Pi, k);

		// Ports à tiges, rameaux vrais (tomate, jeunes arbres) et houppier : les vieilles sont en bas.
		// Hauteurs de tout ce qui porte une feuille, de la plus basse à la plus haute ; vide si le
		// pied n'est pas pourpre. Ici, celles de `_feuillesPort`, déjà remplie.
		private List<float> HauteursFeuilles()
		{
			_hauteurs.Clear();
			if (PartPourpre <= 0f) return _hauteurs;
			foreach (var (_, fe) in _feuillesPort) _hauteurs.Add(fe.BaseZ);
			_hauteurs.Sort();
			return _hauteurs;
		}
		private readonly List<float> _hauteurs = new();

		// Les mêmes hauteurs, lues sur le bois.
		private List<float> HauteursBois()
		{
			_hauteurs.Clear();
			if (PartPourpre <= 0f) return _hauteurs;
			if (Houppier) foreach (var e in BoisDuHouppier()) _hauteurs.Add(e.B.Z);
			else foreach (var s in _structure.Segments)
				for (int j = 0, n = IsLeafy(s) ? NbFeuilles(s) : 0; j < n; j++)
					_hauteurs.Add(s.Base.Z + s.Dir.Z * s.LengthCm * j / n);
			_hauteurs.Sort();
			return _hauteurs;
		}

		// 📖 L'âge est un RANG (la part des feuilles plus basses que celle-ci), pas une hauteur : un
		// seul rameau qui pend suffisait à faire passer tout le reste pour jeune, et un pommier de
		// 70 cm affamé restait vert. À hauteur égale, le nombre d'or départage.
		private static float AgeAuRang(List<float> hauteurs, float z, int k)
		{
			int n = hauteurs.Count;
			if (n == 0) return 0f;
			int sous = 0, fin = n;
			while (sous < fin) { int m = (sous + fin) / 2; if (hauteurs[m] < z - 1e-3f) sous = m + 1; else fin = m; }
			int egales = sous;
			while (egales < n && hauteurs[egales] <= z + 1e-3f) egales++;
			if (sous == 0 && egales <= 1) return 0f;   // la plus basse vire toujours
			return Brouiller((sous + (egales - sous) * Mathf.PosMod(k * 0.618034f, 1f)) / n, k);
		}

		// Arbres : la teinte `t`, tirée au hash, ou celle de l'âge si l'arbre est pourpre.
		private int TonArbre(int t, int nb, List<float> hauteurs, float z, int k)
			=> PartPourpre <= 0f ? t : Mathf.Min(nb - 1, (int)(AgeAuRang(hauteurs, z, k) * nb));

		// Arbres : quelques teintes par gerbe. Pourpre, il en faut assez pour un dosage.
		private int NbTonsArbre(float automne) => PartPourpre > 0f ? 8 : automne > 0f ? 3 : 1;

		// Les mêmes teintes aux paliers bas, où l'arbre n'en a qu'une (×2).
		private Color[] TonsPourpres(Color c)
		{
			var tons = new Color[NbTonsArbre(0f)];
			for (int t = 0; t < tons.Length; t++) tons[t] = FeuillePourpre(c, t / (float)tons.Length);
			return tons;
		}
	}
}
