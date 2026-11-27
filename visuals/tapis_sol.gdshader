// SYMBIOSE — tapis_sol.gdshader (sprint SOL & MÉTÉO EN SPLATS ③, eau ④)
// Le DESSUS des plots peint par un TAPIS DE MATÉRIAUX pavables (cuits par
// tools/splat/cuire_tapis.js, un jeu par palier de zoom) mêlés par la CARTE DES
// CHAMPS de la tuile (TapisSol.cs) et un SEUIL PAR HAUTEUR (conception E6).
//
// 📖 Pédagogie (analogie embarqué) : chaque matériau est une ROM de motifs
// périodiques ; la carte des champs est un petit registre par plot (combien de
// couverture, de litière, de paillis). Le shader, pixel par pixel, empile les
// couches comme on superpose des calques : terre → craquelé → marais/berge →
// tapis vert → litière fine → paillis → eau → neige (④ : tapis_eau.gdshaderinc). Une couche « gagne » le pixel quand sa quantité dépasse
// 1 − la hauteur moyenne (sa bosse et celle du dessous) : un peu de paillis ne
// paraît que sur les bosses, beaucoup couvre tout → bords organiques, jamais de
// losange. La neige, elle, remplit d'abord les CREUX (neige > hauteur du dessous).
//
// Texel d'un matériau (format des planches splat) : G = 128 | ton << 4 | orientation,
// ton 0..4 = HAUTEUR cuite (creux → bosse), orientation 0..7 = normale écran, 8 = plat.
// La sortie passe par la MÊME LUT et le MÊME soleil que les plantes
// (palette_indexee.gdshader, dont les 12 lignes de modelé sont recopiées ici).
//
// UV des sommets du DESSUS = coordonnées MONDE (cm, non tournées) ; celles d'un
// FLANC = (−1 face gauche | −2 face droite, profondeur sous l'arête en px ×1).
// Déterministe (hash ; seule horloge : les ronds de pluie ④), purement visuel : golden non concerné.

shader_type canvas_item;

// --- Partagés (posés par TapisSol sur toutes les tuiles) ----------------------
uniform sampler2D lut : filter_nearest;
uniform vec2 soleil = vec2(0.0, -1.0);
uniform int orientation = 0;          // quarts de tour D35 (WorldToScreen)
uniform float z_mat = 1.0;            // palier des matériaux résidents (texel = pixel à ce palier)
uniform vec2 cellule = vec2(78.0, 39.0);      // cellule du tore (px)
uniform vec2 origine_px = vec2(39.0, 0.0);    // monde (0, 0) dans la cellule
uniform int variantes = 1;            // variantes côte à côte
uniform vec2 flanc_taille = vec2(39.0, 32.0); // planche du flanc (2 bandes empilées)
uniform sampler2D mat_herbe : filter_nearest;
uniform sampler2D mat_litiere : filter_nearest;
uniform sampler2D mat_paille : filter_nearest;
uniform sampler2D mat_brf : filter_nearest;
uniform sampler2D mat_aiguilles : filter_nearest;
uniform sampler2D mat_neige : filter_nearest;
uniform sampler2D mat_flanc : filter_nearest;

// --- Par tuile -----------------------------------------------------------------
uniform sampler2D mat_terre : filter_nearest;   // géométrie du type de sol
uniform sampler2D carte_q : filter_linear, repeat_disable;   // R couv · G litière · B paillis
uniform sampler2D carte_c : filter_nearest, repeat_disable;  // RG palette tapis · B tissu · A nature
uniform vec2 origine_cm;
uniform vec2 taille_plots = vec2(1.0);    // colonnes, lignes
uniform int pal_terre;
uniform int pal_neige;
uniform float neige = 0.0;                // manteau de la tuile (scalaire du snapshot)
uniform int pal_litiere[6];               // par tissu dominant (TapisSol.Tissus)
uniform int pal_paillis[5];               // par nature (TapisSol.Natures)

const float SEUIL = 0.3;
const float SEUIL_ECLAT = 0.8;
const float PLOT_CM = 50.0;
const float PERIODE_CM = 100.0;
const vec2 PX_PAR_CM = vec2(0.39, 0.195);   // WorldView.PxPerCmX / PxPerCmY

varying vec4 v_mod;
varying vec2 v_ecran;   // position canvas (px ×1) : abscisse du flanc

void vertex() {
	v_mod = COLOR;
	v_ecran = VERTEX;
}

// Variante d'une case monde de 1 m (joints du pavage sur les bords du carré monde).
int variante(vec2 monde) {
	ivec2 c = ivec2(floor(monde / PERIODE_CM));
	uint h = uint(c.x) * 2654435761u ^ uint(c.y) * 2246822519u;
	h ^= h >> 15u; h *= 668265261u; h ^= h >> 12u;
	return int(h % uint(max(variantes, 1)));
}

// Texel du tore pour un point monde : quart de tour de la vue (comme WorldToScreen),
// projection iso au palier des matériaux, repli dans la cellule de la variante.
ivec2 texel_tore(vec2 monde) {
	vec2 r = monde;
	for (int i = 0; i < 3; i++) {
		if (i >= orientation) break;
		r = vec2(r.y, 2000.0 - r.x);
	}
	vec2 iso = vec2(r.x - r.y, r.x + r.y) * PX_PAR_CM * z_mat;
	vec2 p = min(mod(origine_px + iso, cellule), cellule - 1.0);
	return ivec2(floor(p)) + ivec2(variante(monde) * int(cellule.x), 0);
}

int octet_code(vec4 t) { return int(round(t.g * 255.0)); }

#include "res://visuals/tapis_eau.gdshaderinc"

void fragment() {
	int code;
	int pal;
	int decalage = 0;   // flanc : un ton plus sombre (le pas du relief reste lisible, D57)
	if (UV.x < 0.0) {
		// FLANC : bande vue de face, cisaillée (profondeur sous l'arête), colonnes
		// continues d'un plot à l'autre (abscisse écran), face droite = 2ᵉ bande.
		float bande = floor(flanc_taille.y * 0.5);
		int col = int(floor(mod(v_ecran.x * z_mat, flanc_taille.x)));
		int row = int(floor(mod(abs(UV.y) * z_mat, bande))) + (UV.x < -1.5 ? int(bande) : 0);
		code = octet_code(texelFetch(mat_flanc, ivec2(col, row), 0));
		pal = pal_terre;
		decalage = -1;
	} else {
		vec2 monde = UV;
		ivec2 t = texel_tore(monde);
		vec2 plot = (monde - origine_cm) / PLOT_CM;
		vec4 q = texture(carte_q, plot / taille_plots);
		ivec4 c = ivec4(round(texelFetch(carte_c,
			clamp(ivec2(floor(plot)), ivec2(0), ivec2(taille_plots) - 1), 0) * 255.0));
		code = octet_code(texelFetch(mat_terre, t, 0));
		pal = pal_terre;
		float h = float((code >> 4) & 7) / 4.0;
		vec4 e = texture(carte_e, plot / taille_plots);
		sous_couches(e, t, code, pal, h);   // ④ : craquelé, marais, berge
		// Couvertures, bas → haut : chaque couche mord le dessous par ses bosses.
		for (int k = 0; k < 3; k++) {
			float qq = k == 0 ? q.r : (k == 1 ? q.g : q.b);
			if (qq <= 0.004) continue;
			vec4 m;
			int p;
			if (k == 0) { m = texelFetch(mat_herbe, t, 0); p = c.r + 256 * c.g; }
			else if (k == 1) { m = texelFetch(mat_litiere, t, 0); p = pal_litiere[clamp(c.b, 0, 5)]; }
			else {
				int nat = clamp(c.a, 0, 4);
				m = nat == 1 ? texelFetch(mat_brf, t, 0) : nat == 2 ? texelFetch(mat_aiguilles, t, 0)
					: nat == 3 ? texelFetch(mat_litiere, t, 0) : texelFetch(mat_paille, t, 0);
				p = pal_paillis[nat];
			}
			int cm = octet_code(m);
			float hs = float((cm >> 4) & 7) / 4.0;
			if (qq >= 0.999 || qq > 1.0 - 0.5 * (h + hs)) { code = cm; pal = p; h = hs; }
		}
		// ④ Eau : la lame remplit les creux du dessus (liseré mesuré sur la TERRE au nord).
		if (est_eau(e.r, h)) {
			float hn = hauteur(octet_code(texelFetch(mat_terre, voisin_nord(t, cellule), 0)));
			code = code_eau(e.r, h, hn, monde, v_ecran * z_mat, TIME, z_mat);
			pal = pal_eau;
			h = e.r;
		}
		// Neige : remplit les creux d'abord (manteau mince = creux seuls).
		if (neige > 0.02 && (neige >= 0.98 || neige > h)) {
			code = octet_code(texelFetch(mat_neige, t, 0));
			pal = pal_neige;
		}
	}
	// Modelé au soleil réel + LUT (recopie de palette_indexee.gdshader).
	int ton = ((code >> 4) & 7) + decalage;
	int orient = code & 15;
	if (orient < 8) {
		float a = float(orient) * 0.78539816;
		float d = dot(vec2(cos(a), sin(a)), soleil);
		ton += d > SEUIL_ECLAT ? 2 : (d > SEUIL ? 1 : (d < -SEUIL ? -1 : 0));
	}
	ton = clamp(ton, 0, 4);
	ivec2 px = ivec2((pal % 64) * 8 + ton, pal / 64);
	COLOR = vec4(texelFetch(lut, px, 0).rgb, 1.0) * v_mod;
}
