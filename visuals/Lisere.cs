// SYMBIOSE — Lisere.cs (sprint RETOURS F5 SPLATS ③, conception R7)
// Le LISERÉ DU VIVANT : 1 pixel de dessin sur le bord de la SILHOUETTE affichée d'une
// plante (image cuite entière), d'une bête ou d'un champignon (pièce de couche 0), teinte
// = ton le plus sombre de la palette du pixel bordé (jamais du noir). Nico : « j'aime bien
// le liseré » — chaque élément doit se détacher du sol.
//
// Posé À L'AFFICHAGE, dans les shaders de lecture (palette_indexee.gdshader pour les
// plantes, objets_sol.gdshader pour les pièces vivantes), JAMAIS cuit : la leçon de la passe
// pixel-art ③ (un contour cuit PAR PIÈCE se perdait à ×8) et zéro recuisson.
// Cette classe ne tient que l'INTERRUPTEUR : uniform `lisere` des matériaux inscrits, allumé
// si la bascule est ON et la densité affichée ≥ DensiteMin (sous ce palier, une plante tient
// en quelques texels : le liseré la noircirait toute).
//
// Bascule : Maj+O (comparaison avant/après, comme O pour les ombres) ; banc :
// SYMBIOSE_LISERE=0 au lancement.
//
// 📖 Pédagogie : un registre de matériaux plutôt qu'un uniform GLOBAL de Godot — un global
// doit être déclaré dans project.godot avant la compilation du shader ; ici, deux matériaux
// partagés, un booléen chacun, écrit au seul changement (pas par image).
//
// Déterministe, purement visuel : golden non concerné.

using System.Collections.Generic;
using Godot;

namespace Symbiose
{
	internal static class Lisere
	{
		/// <summary>Densité affichée (WorldView.ZoomDensite) dès laquelle le liseré se pose
		/// (calée sur planche : ×2 et au-delà).</summary>
		public const float DensiteMin = 2f;

		/// <summary>Bascule Maj+O (défaut ON ; SYMBIOSE_LISERE=0 la coupe au lancement).</summary>
		public static bool Actif { get; private set; } = OS.GetEnvironment("SYMBIOSE_LISERE") != "0";

		private static readonly List<ShaderMaterial> _materiaux = new();
		private static int _etat;   // 0 = éteint (valeur par défaut de l'uniform), 1 = allumé

		/// <summary>Un matériau de lecture qui porte l'uniform `lisere` (créé une fois).</summary>
		public static void Inscrire(ShaderMaterial m)
		{
			_materiaux.Add(m);
			m.SetShaderParameter("lisere", _etat == 1);
		}

		/// <summary>Chaque image (WorldView.UpdateSun) : n'écrit qu'au changement d'état.</summary>
		public static void Maj()
		{
			int e = Actif && WorldView.ZoomDensite >= DensiteMin ? 1 : 0;
			if (e == _etat) return;
			_etat = e;
			foreach (var m in _materiaux) m.SetShaderParameter("lisere", e == 1);
		}

		/// <summary>Maj+O : liseré ON/OFF (aucune recuisson : c'est un uniform).</summary>
		public static void Basculer()
		{
			Actif = !Actif;
			GD.Print($"[Lisere] Maj+O → liseré du vivant {(Actif ? "ON" : "OFF")}.");
		}
	}
}
