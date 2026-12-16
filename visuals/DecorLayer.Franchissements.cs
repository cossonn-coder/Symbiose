// SYMBIOSE — DecorLayer.Franchissements.cs (sprint RIVIÈRE & CHEMIN EN SPLATS ⑤, R2)
// Partial de DecorLayer : le CHEMIN de la boîte aux lettres quand son secteur n'est pas une
// prairie, une forêt ou une friche (DecorLayer.Chemin.cs) :
//   • RIVIÈRE → le chemin est peint jusqu'à la berge des deux côtés (il s'arrête dans le
//     gravier, le lit le recouvre en fondu) et une PASSERELLE en planches enjambe l'eau dans
//     son axe : `bout` (sole de pierre sur la berge) + n × `milieu_a`/`milieu_b` + `bout` au
//     lacet opposé, au pas de 100 cm des pièces cuites au ② (lisiere_passerelle) ; les berges
//     s'ouvrent au droit du chemin (DrawBerges) ;
//     D157 ③ : un LAMPION (lisiere_lampion, éteint, fixe) à chaque bout, sur la sole de berge,
//     en diagonale (côté u+ au bout jardin, côté u− au bout lointain), globe penché vers l'axe ;
//   • FALAISE → DORMANT depuis D157 (marches abandonnées au F5 du 2026-12-16 : « empilement de
//     morceaux d'escalier impraticables ») : le chemin n'arrive plus jamais côté falaise
//     (sim/boite_aux_lettres, glissement horaire). Garde-fou si malgré tout (état ancien, banc
//     forcé) : le chemin s'arrête au pied, ni marches ni chemin sur le plateau. Le code des
//     volées (PosesMarches : lisiere_marches, 4 à 6 marches par volée, une volée par ~1,1 m de
//     roche, en lacets) et du chemin de plateau est CONSERVÉ, rebranchable par `MarchesActives`.
// Les pièces vont au nœud OuvragesLisiere : celui de derrière, ou son jumeau de la couche
// « devant » quand le bord est côté caméra (sinon la face de falaise, devant, les masquerait).
//
// 📖 Pédagogie : la passerelle est COMPOSÉE, pas cuite à chaque portée — comme un plancher
// qu'on prolonge planche à planche. Un seul jeu de pièces couvre toutes les largeurs de lit
// que la ligne d'eau du moteur peut donner. Déterministe (hash du secteur), purement visuel :
// golden non concerné.

using Godot;
using System.Collections.Generic;
using PoseOuvrage = Symbiose.OuvragesLisiere.PoseOuvrage;

namespace Symbiose
{
	public partial class DecorLayer : Node2D
	{
		private const float SegmentPasserelleCm = 100f;   // pas des pièces cuites (②)
		private const float SoleRetraitCm = 25f;          // centre du bout, en retrait du bord d'eau
		private const int PasserelleMilieuA = 0, PasserelleMilieuB = 1, PasserelleBout = 2;   // poses du manifeste
		// DORMANT depuis D157 : marches abandonnées au F5 du 2026-12-16, chemin jamais côté falaise.
		private const float VoleeCm = 110f;               // hauteur de roche par volée de marches
		private const float MarchesDevantFaceCm = 75f;    // centre de la volée, devant la face
		private static readonly bool MarchesActives = false;   // D157 : interrupteur de la dormance
		// D157 ③ (placeholders F5) : lampion à côté du tablier (garde-corps à ±46 cm), un peu en
		// retrait du bout vers la terre ferme.
		private const float LampionEcartCm = 85f, LampionRetraitCm = 30f;

		private OuvragesLisiere _ouvragesDevant;
		private readonly List<PoseOuvrage> _posesDevant = new();

		/// <summary>Jumeau du nœud des ouvrages dans la couche « devant » (après CreerDevant).</summary>
		private void CreerOuvragesDevant()
		{
			_ouvragesDevant = new OuvragesLisiere { Name = "OuvragesDevant" };
			_devant.AddChild(_ouvragesDevant);   // Z de la couche devant, alpha de la touche H
		}

		// --- Rivière -------------------------------------------------------------------------

		/// <summary>Chemin d'un secteur rivière : jusqu'au lit des deux côtés (appelé AVANT le lit).</summary>
		private void DrawCheminRiviere(Secteur s, float demiEau, float demiLit)
		{
			if (s.Cote != _cheminCote || !CheminSplats) return;
			float ax = AxeLit(s, _cheminU);
			RubanChemin(s, CheminDebutCm, ax - demiLit * 0.85f);
			RubanChemin(s, ax + demiLit * 0.85f, FondCm);
			SurEau(s, () =>
			{
				BordsHerbeChemin(s, 0f, ax - demiLit, 71u);
				BordsHerbeChemin(s, ax + demiLit, BordFond(s, _cheminU), 72u);
			});
		}

		private void PosesPasserelle(Secteur s, List<PoseOuvrage> poses)
		{
			float u = _cheminU, ax = AxeLit(s, u), half = DemiEauRiviere(s);
			float dA = ax - half - SoleRetraitCm;   // bout côté jardin : la sole sur la berge
			int n = Mathf.Max(0, Mathf.CeilToInt((ax + half + SoleRetraitCm - dA) / SegmentPasserelleCm) - 1);
			float dB = dA + SegmentPasserelleCm * (n + 1);
			float versLoin = Angle(s, u, 0f, u, 1f);
			poses.Add(new(OuvragesLisiere.RPasserelle, PasserelleBout, versLoin, Monde(s, u, dA)));
			for (int k = 1; k <= n; k++)
				poses.Add(new(OuvragesLisiere.RPasserelle, (Hk(s, k, 75u) & 1u) == 0u ? PasserelleMilieuA : PasserelleMilieuB,
					versLoin, Monde(s, u, dA + SegmentPasserelleCm * k)));
			poses.Add(new(OuvragesLisiere.RPasserelle, PasserelleBout, versLoin + Mathf.Pi, Monde(s, u, dB)));
			// D157 ③ : un lampion par bout, en diagonale ; le globe pend vers +x de la pièce (= le
			// lacet), donc vers l'axe du chemin : il « éclaire » l'entrée de la passerelle.
			float uA = u + LampionEcartCm, uB = u - LampionEcartCm;
			float dLa = dA - LampionRetraitCm, dLb = dB + LampionRetraitCm;
			poses.Add(new(OuvragesLisiere.RLampion, (int)(Hk(s, 0, 76u) & 1u), Angle(s, uA, dLa, u, dLa), Monde(s, uA, dLa)));
			poses.Add(new(OuvragesLisiere.RLampion, (int)(Hk(s, 1, 76u) & 1u), Angle(s, uB, dLb, u, dLb), Monde(s, uB, dLb)));
		}

		// --- Falaise -------------------------------------------------------------------------

		/// <summary>Chemin d'un secteur falaise, du jardin au pied (le plateau : DrawCheminPlateau).</summary>
		private void DrawCheminFalaise(Secteur s)
		{
			if (s.Cote != _cheminCote || !CheminSplats) return;
			var (strates, recul) = ProfilFalaise(s);
			float pied = DFrontFalaise + WobFalaise(s, _cheminU) - OmbreFalaise(recul, strates) * 0.5f;
			RubanChemin(s, CheminDebutCm, pied);
			SurEau(s, () => BordsHerbeChemin(s, 0f, pied - 40f, 73u));
		}

		/// <summary>Le chemin sur le plateau (aplats tissés, couche du plateau, relevés de `up`) :
		/// terre battue, deux ornières, herbe au milieu — le dialecte du plateau.</summary>
		private void DrawCheminPlateau(Secteur s, float dTop, Vector2 up)
		{
			if (!MarchesActives) return;   // DORMANT D157 : sans marches, pas de chemin sur le plateau
			if (s.Cote != _cheminCote || !CheminSplats) return;
			void Voie(float g, float d, Color col)
			{
				float ug = _cheminU + g, ud = _cheminU + d, wg = WobFalaise(s, ug), wd = WobFalaise(s, ud);
				_lot.Polygone(new[] {
					EdgePoint(s.Cote, ug, dTop + wg) + up, EdgePoint(s.Cote, ud, dTop + wd) + up,
					EdgePoint(s.Cote, ud, dTop + wd + DepthCm * 0.55f) + up, EdgePoint(s.Cote, ug, dTop + wg + DepthCm * 0.55f) + up,
				}, col);
			}
			ClasseAplats(ClasseSansSaison);   // la terre ne verdit pas, la neige s'y pose
			Aplats(OrientTissage, TonB, "terre_battue");
			Voie(-CheminLargeCm / 2f, CheminLargeCm / 2f, CheminTerre);
			Aplats(OrientTissage, 1, "orniere");
			foreach (float c in new[] { -70f, 70f }) Voie(c - 11f, c + 11f, CheminOrniere);
			ClasseAplats(ClassePrairie);
			Aplats(OrientTissage, TonB);
			Voie(-25f, 25f, Palette16.DecorPrairie);
		}

		// DORMANT depuis D157 : marches abandonnées au F5 du 2026-12-16, chemin jamais côté falaise.
		// Volées de marches en lacets : chacune monte le long du bord (sens alterné), posée devant
		// la face à sa hauteur (la face recule ou avance avec la pente), relevée de k volées.
		private static void PosesMarches(Secteur s, float u, List<PoseOuvrage> poses)
		{
			float h = HauteurFaceCm(s);
			var (strates, recul) = ProfilFalaise(s);
			int volees = Mathf.Max(1, Mathf.RoundToInt(h / VoleeCm));
			int marches = Mathf.Clamp(Mathf.RoundToInt(h / (volees * 20f)), 4, 6);
			float pied = DFrontFalaise + WobFalaise(s, u);
			for (int k = 0; k < volees; k++)
			{
				float d = pied + recul * strates * (k + 0.5f) / volees - MarchesDevantFaceCm;
				float sens = (k & 1) == 0 ? 1f : -1f;
				poses.Add(new(OuvragesLisiere.RMarches, marches - 4, Angle(s, u, d, u + sens, d), Monde(s, u, d), k * h / volees));
			}
		}

		/// <summary>Pièces de franchissement du secteur du chemin (PublierOuvrages).</summary>
		private void PosesFranchissement(Secteur s)
		{
			if (s.Cote != _cheminCote) return;
			var poses = CoteCamera(s.Cote) && _ouvragesDevant != null ? _posesDevant : _posesOuvrages;
			if (s.Motif == Motif.Riviere) PosesPasserelle(s, poses);
			// DORMANT D157 : côté falaise, plus rien n'est posé (garde-fou) ; PosesMarches conservé.
			else if (s.Motif == Motif.Falaise && MarchesActives) PosesMarches(s, _cheminU, poses);
		}
	}
}
