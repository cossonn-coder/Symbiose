// SYMBIOSE — PlantRenderer.Vivaces.cs (partial, sprint RELÈVE DES VIVACES ⑥)
// Ce que la vie d'une vivace change à son port : elle s'étoffe avec l'âge, et elle repart de sa
// souche après un gel. La vue ne décide rien : l'âge (collet), le cycle, la part de feuilles et
// le palier thermique viennent du pont. Zéro écologie, zéro Random (philo #3).
//
// 📖 Pédagogie : deux facteurs entre 0 et 1, appliqués là où un port se MESURE (CroissancePort,
// AvecTaille), jamais là où il se dessine. L'ombre, le clic et la boîte de cuisson lisent la même
// mesure, ils suivent donc sans rien savoir du gel ni de l'âge.

using Godot;

namespace Symbiose
{
	public partial class PlantRenderer
	{
		// Une vivace s'étoffe deux ans [choix] (RELÈVE DES VIVACES ⑥). Le moteur la dit à pleine
		// hauteur dès six mois, et une fille de touffe ou de rosette naît au stade de sa mère : sans
		// l'âge, rien ne distingue une jeune d'une vieille. Âge du collet, qu'une plante morte garde.
		private const float SemainesVivaceFaite = 104f;
		private const float PartVivaceNeuve = 0.5f;

		private float PartAge() => _structure.Vivace && _structure.Segments.Count > 0
			? Mathf.Lerp(PartVivaceNeuve, 1f, Mathf.Min(_structure.Segments[0].AgeWeeks / SemainesVivaceFaite, 1f))
			: 1f;

		// Hauteur montrée d'une herbe de prairie. Le trèfle a son propre âge, EtablissementTrefle.
		private float HauteurPrairie(PortPrairie port) =>
			_structure.HeightCm * (port == PortPrairie.Trefle ? 1f : PartAge());

		// Ce qui reste du port d'une herbe dont le gel a tout brûlé : une touffe au ras du sol,
		// qui regrandit avec ses feuilles [choix].
		private const float RayonSouche = 0.6f, HauteurSouche = 0.25f;

		// Le bois reste debout quand les feuilles gèlent : buissons et cannes de bambou.
		private bool PortEnBois =>
			FicheDeLaPlante is { } f && (f.Forme == FormePort.Buisson || f.Chaume is { Noeuds: > 0 });

		// Parts du rayon et de la hauteur du port en place après un gel ; (1, 1) hors gel.
		private (float R, float H) PartRepoussee()
		{
			float part = PortEnBois ? 1f : _structure.Repousse;
			return (Mathf.Lerp(RayonSouche, 1f, part), Mathf.Lerp(HauteurSouche, 1f, part));
		}

		// La marque du gel tient jusqu'à vingt semaines, les feuilles sont refaites bien avant : noir
		// et affaissement ne valent que pour la part brûlée, les neuves sont vertes et dressées
		// (RELÈVE DES VIVACES ⑥). 1 hors gel : les autres paliers gardent leur teinte entière.
		private float PartGelee =>
			_palierTh is "gel" or "effondre" && _structure != null ? 1f - _structure.FeuillageBilan : 1f;
	}
}
