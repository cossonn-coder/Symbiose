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
// FLANC = (−1 − face − 2 × (64 × rang + colonne), profondeur sous l'arête en px ×1),
// face 0 = gauche, 1 = droite.
// COULEUR de sommet = consigne (WorldView.TerreRemuee.cs), blanc = rien : G = tons d'ombre en
// quarts ; B = 0,5 terre nue (fond d'un trou), 0 terre en mottes (tas), sans herbe, litière, paillis
// ni fentes ; R et A = alors la ligne et la colonne de la parcelle, dont on lit l'eau.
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
// Les matériaux pavables, UN PAR ÉTAGE d'une seule texture : une seule prise. La carte graphique
// n'en a parfois que 16, Godot en réserve en partant de la fin : rester à 6 ici, include compris.
uniform sampler2DArray tores : filter_nearest;
uniform sampler2D mat_flanc : filter_nearest;

// --- Par tuile -----------------------------------------------------------------
uniform int couche_terre = 0;             // étage de la géométrie du type de sol
uniform sampler2D carte_q : filter_linear, repeat_disable;   // R couv · G litière · B paillis · A terre mouillée
uniform sampler2D carte_c : filter_nearest, repeat_disable;  // RG palette tapis · B tissu · A nature
uniform vec2 origine_cm;
uniform vec2 taille_plots = vec2(1.0);    // colonnes, lignes
uniform int pal_terre;
uniform int pal_neige;
uniform float neige = 0.0;                // manteau de la tuile (scalaire du snapshot)
uniform int pal_litiere[6];               // par tissu dominant (TapisSol.Tissus)
uniform int pal_litiere_mouillee[6];      // la même, sur une terre mouillée
uniform int pal_paillis[5];               // par nature (TapisSol.Natures)

// Étages de `tores` : même ordre que TapisMateriaux.OrdreTores.
const int COUCHE_HERBE = 2;
const int COUCHE_LITIERE = 3;
const int COUCHE_PAILLE = 4;
const int COUCHE_BRF = 5;
const int COUCHE_AIGUILLES = 6;
const int COUCHE_NEIGE = 7;
const int COUCHE_CRAQUELE = 8;
const int COUCHE_SABLE = 9;
const int COUCHE_MOTTES = 10;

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

// Pavage du tore (variante, texel_tore, octet_code) : partagé avec le sol de lisière
// (eau_riviere.gdshader, RIVIÈRE EN SPLATS ③) — code déplacé tel quel.
#include "res://visuals/tapis_tore.gdshaderinc"
#include "res://visuals/tapis_eau.gdshaderinc"

void fragment() {
	int code;
	int pal;
	int decalage = -int(round((1.0 - v_mod.g) * 4.0));   // ombre demandée par le sommet
	if (UV.x < 0.0) {
		// FLANC : bande vue de face, cisaillée (profondeur sous l'arête), colonnes
		// continues d'un plot à l'autre (abscisse écran), face droite = 2ᵉ bande.
		int id = int(round(-UV.x)) - 1;
		float bande = floor(flanc_taille.y * 0.5);
		int col = int(floor(mod(v_ecran.x * z_mat, flanc_taille.x)));
		int row = int(floor(mod(abs(UV.y) * z_mat, bande))) + (id % 2 == 1 ? int(bande) : 0);
		code = octet_code(texelFetch(mat_flanc, ivec2(col, row), 0));
		ivec2 plot = ivec2(id / 2 % 64, id / 128);
		pal = texelFetch(carte_q, plot, 0).a > 0.5 ? pal_mouille : pal_terre;   // fonce avec son dessus
		// Le flanc du sable sec pâlit aussi (DEC-66) : brun, il encadrait chaque parcelle comme une dalle.
		if (couche_terre == COUCHE_SABLE && texelFetch(carte_e, plot, 0).b > SEUIL_FENTE) pal = pal_sec;
		decalage -= 1;   // flanc : un ton plus sombre (le pas du relief reste lisible, D57)
	} else {
		bool nue = v_mod.b < 0.75;
		vec2 monde = UV;
		ivec2 t = texel_tore(monde);
		vec2 plot = nue ? round(v_mod.ar * 255.0) + 0.5 : (monde - origine_cm) / PLOT_CM;
		vec4 q = texture(carte_q, plot / taille_plots);
		ivec4 c = ivec4(round(texelFetch(carte_c,
			clamp(ivec2(floor(plot)), ivec2(0), ivec2(taille_plots) - 1), 0) * 255.0));
		code = octet_code(texelFetch(tores, ivec3(t, v_mod.b < 0.25 ? COUCHE_MOTTES : couche_terre), 0));
		pal = pal_terre;
		float h = float((code >> 4) & 7) / 4.0;
		vec4 e = texture(carte_e, plot / taille_plots);
		if (nue && couche_terre != COUCHE_SABLE) e.b = 0.0;   // une terre remuée ne se fend pas
		if (nue && v_mod.b > 0.25 && e.r > 0.004) e.r = 1.0;   // au fond d'un trou, l'eau s'étale d'un bord à l'autre
		sous_couches(e, q.a, t, code, pal, h);   // ④ : terre mouillée, craquelé, marais, berge
		// Couvertures, bas → haut : chaque couche mord le dessous par ses bosses.
		for (int k = 0; k < 3 && !nue; k++) {
			float qq = k == 0 ? q.r : (k == 1 ? q.g : q.b);
			if (qq <= 0.004) continue;
			vec4 m;
			int p;
			if (k == 0) { m = texelFetch(tores, ivec3(t, COUCHE_HERBE), 0); p = c.r + 256 * c.g; }
			else if (k == 1) {
				m = texelFetch(tores, ivec3(t, COUCHE_LITIERE), 0);
				int tis = clamp(c.b, 0, 5);
				p = q.a > 0.5 ? pal_litiere_mouillee[tis] : pal_litiere[tis];   // fonce avec sa terre
			}
			else {
				int nat = clamp(c.a, 0, 4);
				m = nat == 1 ? texelFetch(tores, ivec3(t, COUCHE_BRF), 0) : nat == 2 ? texelFetch(tores, ivec3(t, COUCHE_AIGUILLES), 0)
					: nat == 3 ? texelFetch(tores, ivec3(t, COUCHE_LITIERE), 0) : texelFetch(tores, ivec3(t, COUCHE_PAILLE), 0);
				p = pal_paillis[nat];
			}
			int cm = octet_code(m);
			float hs = float((cm >> 4) & 7) / 4.0;
			if (qq >= 0.999 || qq > 1.0 - 0.5 * (h + hs)) { code = cm; pal = p; h = hs; }
		}
		// ④ Eau : la lame remplit les creux du dessus (liseré mesuré sur la TERRE au nord).
		if (est_eau(e.r, h)) {
			float hn = hauteur(octet_code(texelFetch(tores, ivec3(voisin_nord(t, cellule), couche_terre), 0)));
			code = code_eau(e.r, h, hn, monde, v_ecran * z_mat, TIME, z_mat);
			pal = pal_eau;
			h = e.r;
		}
		// Neige : remplit les creux d'abord (manteau mince = creux seuls).
		if (neige > 0.02 && (neige >= 0.98 || neige > h)) {
			code = octet_code(texelFetch(tores, ivec3(t, COUCHE_NEIGE), 0));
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
	COLOR = vec4(texelFetch(lut, px, 0).rgb, 1.0);
}
