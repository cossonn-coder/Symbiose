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

		// Part des feuilles pourpres. 0 : la couleur montre autre chose, ou le palier est trop loin.
		private float PartPourpre => _colorTint == Palette16.SymPourpre && WorldView.CurrentZoom >= PalierSanteZoom
			&& string.IsNullOrEmpty(_deadStade) ? _colorAmount / SymptomTintMax : 0f;

		// Dose de pourpre d'une feuille de cet âge : 0 = la plus vieille, 1 = la plus jeune.
		private float DosePourpre(float age) => age <= PartPourpre ? SymptomTintMax : PourpreJeune * PartPourpre;

		// Dose de la teinte du pied entier (SymptomTint) : souche, sous-couche, tout ce qui n'est pas
		// une feuille. Pourpre, c'est celle d'une feuille d'âge moyen : jamais de mélange, donc jamais
		// de kaki. Les autres signes gardent leur mélange, à leur intensité.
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

		// Ports sans ordre d'âge (tapis, touffes, masses) : la suite du nombre d'or répartit les
		// feuilles pourpres sans paquet ni rangée, et la feuille 0 vire toujours la première.
		private static float AgeEpars(int k) => Mathf.PosMod(k * 0.618034f, 1f);

		// Ports à tiges : l'âge se lit à la hauteur, du bas vers le haut (`_feuillesPort` remplie).
		private (float Bas, float Etendue) HauteursFeuilles()
		{
			if (PartPourpre <= 0f) return (0f, 1f);
			float bas = float.MaxValue, haut = 0f;
			foreach (var (_, fe) in _feuillesPort) { bas = Mathf.Min(bas, fe.BaseZ); haut = Mathf.Max(haut, fe.BaseZ); }
			return (bas, Mathf.Max(haut - bas, 0.01f));
		}

		// Arbres : quelques teintes tirées au hash par gerbe. Pourpre, il en faut assez pour un dosage.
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
