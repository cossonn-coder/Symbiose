// SYMBIOSE — eau_mare.gdshader (sprint MARE VIVANTE ② — l'eau de la mare en DA 16 bits)
// Shader de la couche PuddleLayer (UN seul lot, UN seul draw call). Deux familles de
// triangles passent dans le MÊME envoi, distinguées par leur UV :
//   · UV.x < 1  → triangle LITTÉRAL (flaque, voile de tourbe, berge, rive) : la
//                 couleur de sommet est affichée telle quelle (texture blanche 1×1) ;
//   · UV.x ≥ 1  → triangle CODÉ de la MARE : la couleur de sommet n'est PAS une
//                 couleur mais trois paramètres lus du snapshot (interpolés d'un sommet
//                 à l'autre → le marnage est CONTINU, jamais une bascule par plot) :
//       R = lame d'eau / LAME_MAX (bloc `marais` 0.6.2, 5ᵉ champ)
//       G = glace ∈ [0,1]           (6ᵉ champ ; ≥ 0,5 = prise)
//       B = « bord » ∈ [0,1]        (1 aux coins qui touchent la terre, 0 au cœur)
//
// Le shader en tire, pixel par pixel (grille du PIXEL INTERNE, calée au monde) :
//   1. eau profonde / eau peu profonde / vase luisante / vase sèche, mêlées par un
//      tramage Bayer 4×4 (la convention SNES du dégradé : pas de demi-teinte, des
//      pixels purs de la rampe alternés) ;
//   2. le SCINTILLEMENT au repos : des reflets en courts traits (5×2 px internes)
//      placés au hash, qui s'allument et s'éteignent LENTEMENT (TIME, déphasés) ;
//   3. la GLACE : blanc-bleuté tramé, fêlures en diagonale iso, scintillement coupé ;
//      glace partielle = bords gelés d'abord (seuil abaissé par B).
// Les couleurs viennent de RampesDa.Matieres (eau_mare / vase / glace), posées en
// uniforms par PuddleLayer.Eau.cs : une seule source de vérité chromatique.
//
// ③ SIGNAUX (l'animation dit un état ; hors signal l'eau ne fait que scintiller) :
//   4. RIDES au vent : crêtes en tirets, perpendiculaires au vent, qui filent vers
//      l'aval (WindWave, comme decor_indexe) ; plus serrées et plus nombreuses au
//      vent fort ; calme → aucune ride ;
//   5. RONDS DE PLUIE : petits ronds qui naissent et s'élargissent (MeteoPlantes) ;
//   6. RONDS DE GOBAGE : un rond isolé, de temps en temps, sous la nuée de moustiques
//      ou la libellule PEINTES (MacroLife) — « quelque chose mange à la surface ».
//   Tous trois sur l'EAU LIBRE seulement : ni sur la glace, ni sur la vase.
//
// 📖 Pédagogie : c'est le registre multiplexé du décor (decor_indexe.gdshader) — les
// 4 octets « couleur » d'un sommet ont un SENS fixé par contrat (cet en-tête). Le GPU
// interpole des nombres ; c'est nous qui décidons que ce sont une lame et une glace.

shader_type canvas_item;

uniform float zoom = 1.0;      // palier affiché (1 px interne = 1/zoom_px px canvas)
uniform vec3 vase[4];          // sombre → clair (sèche)
// eau[6], glace[4], vent_force, vent_dir, pluie : dans eau_commun.gdshaderinc (RIVIÈRE ③).

// ③ Signaux — posés par PuddleLayer.Signaux.cs (n'écrit qu'au changement).
uniform int n_gobages = 0;
uniform vec4 gobages[8];                 // xy = point canvas ; z = déphasage [0,1[

const float LAME_MAX = 3.0;    // = PuddleLayer.LameMax (HUM_CAP du moteur)

// RIVIÈRE EN SPLATS ③ : le tronc commun (Bayer, reflets, fêlures, ronds, rides, gouttes,
// glace) est partagé avec la rivière de lisière — code déplacé tel quel, aspect inchangé.
#include "res://visuals/eau_commun.gdshaderinc"

varying vec4 v_mod;
varying vec2 v_pos;
varying float v_code;

void vertex() {
	v_mod = COLOR;
	v_pos = VERTEX;
	v_code = UV.x;
}

// Gobage : un rond tous les ~6 s par point (déphasés), visible 1,5 s, rayon 7 px.
int gobage(vec2 p, float zp) {
	for (int i = 0; i < n_gobages; i++) {
		vec4 g = gobages[i];
		float t = fract(TIME / 6.0 + g.z) * 6.0;
		if (t >= 1.5) continue;
		int r = rond(p, g.xy * zp, t / 1.5, 7.0);
		if (r > 0) return r;
	}
	return 0;
}

void fragment() {
	if (v_code >= 1.0) {
		float lame = v_mod.r * LAME_MAX;
		float gl = v_mod.g, bord = v_mod.b;
		float zp = clamp(zoom, 1.0, 4.0);   // grain borné : lisible de ×1 à ×32
		ivec2 ip = ivec2(floor(v_pos * zp));
		float b = bayer(ip);
		float b2 = bayer(ip + ivec2(2, 1));
		vec3 col;
		// 1. Glace : la prise abaisse son seuil près de la rive (bords gelés d'abord).
		if (lame > 0.05 && 2.0 * gl + 0.3 * (b - 0.5) > 1.0 - 0.8 * bord) {
			col = couleur_glace(ip, b2, gl);
		} else {
			// 2. Part d'eau libre : 0 sous 0,03 de lame, 1 au-delà de ~0,5.
			float m = clamp((lame - 0.03) / 0.45, 0.0, 1.0);
			if (b < m) {
				float prof = clamp((lame - 0.1) / 2.2, 0.0, 1.0);
				int ton = clamp(int(floor(mix(2.5, 0.3, prof) + b2 - 0.5)), 0, 2);
				int r = reflet(ip, lame > 0.3 ? 17u : 37u);
				col = r == 2 ? eau[5] : (r == 1 ? eau[4] : eau[ton]);
				// ③ Signaux, par-dessus le scintillement (eau libre seulement).
				// Priorité : gobage > goutte > ride (le rond se lit par-dessus les rides).
				int s = gobage(vec2(ip) + 0.5, zp);
				if (s == 0) s = goutte(ip);
				if (s == 0) s = ride(vec2(ip));
				if (s == 2) col = eau[5];
				else if (s == 1) col = eau[4];
				else if (s == 3) col = eau[0];
			} else {
				// 3. Vase : mouillée (sombre, éclats humides) → sèche (claire, grain).
				float hum = clamp(lame / 0.12, 0.0, 1.0);
				int ton = clamp(int(floor(mix(2.6, 1.0, hum) + b2 - 0.5)), 0, 3);
				col = vase[ton];
				if (hum > 0.25 && reflet(ip + ivec2(3, 0), 29u) > 0) col = eau[4];
			}
		}
		COLOR = vec4(col, 1.0);
	}
}
