// SYMBIOSE — eau_riviere.gdshader (sprint RIVIÈRE & CHEMIN EN SPLATS ③)
// La RIVIÈRE de lisière en grammaire DA 16 bits : UN lot (UN draw call) pour toute la
// rivière de la ceinture, posé AU-DESSUS du tapis de lisière (DecorLayer.Riviere.cs).
// Chaque pixel appartient à une bande, de l'axe vers la rive :
//   EAU (chenal → bord) · GRAVIER exondé · VASE de berge · tramage vers la prairie.
//   · le LIT est lu dans les matériaux de tapis DÉJÀ résidents (TapisMateriaux) :
//     géométrie `sable_gravier` palette « gravier_riviere », `terre_fine` palette
//     « vase » — même pavage (tapis_tore.gdshaderinc), même soleil, même LUT que le sol
//     du jardin ; aucune cuisson neuve ;
//   · l'EAU reprend le tronc commun de la mare (eau_commun.gdshaderinc : rampe + Bayer,
//     scintillement, rides au vent, ronds de pluie, glace) et y ajoute deux signaux :
//       – le COURANT : traits de reflet qui DÉFILENT vers l'aval (TIME), plus nombreux
//         au chenal qu'aux bords — l'eau coule, c'est son état (règle « l'animation est
//         un signal ») ;
//       – la GLACE DE BORD : sous le seuil de `t_air` (uniform `froid`, posé au
//         snapshot), les bords se prennent ; la bande gelée s'élargit avec le froid,
//         le chenal reste OUVERT (au plus 70 % de la demi-largeur d'eau) ;
//   · en eau peu profonde, le gravier du fond transparaît (tramage Bayer eau/gravier).
//
// CONTRAT DE SOMMET (multiplexé, comme eau_mare) :
//   UV      = position MONDE (cm) — pavage du lit ;
//   COLOR.r = travers ∈ [0,1] : 0 rive gauche du lit, 0,5 axe, 1 rive droite ;
//   COLOR.g = part d'eau = demi-largeur d'eau / demi-largeur du lit ;
//   COLOR.b = angle ÉCRAN de l'aval / 2π (sens au hash du secteur, C#) ;
//   COLOR.a = 1 eau COURANTE (rivière, rigole), 0 eau DORMANTE (mare de lisière, ④ : pas de courant),
//             0,5 CHEMIN de terre (⑤ : r = travers, g = échelle ; chemin_lisiere.gdshaderinc).
// ⑤ (R3) : la NEIGE de la lisière (`neige`) se pose aussi sur le lit hors de l'eau.
// Déterministe (hash entier ; seule horloge : TIME), purement visuel : golden non concerné.

shader_type canvas_item;

uniform float zoom = 1.0;             // palier de densité (grille des pixels internes)
uniform float froid = 0.0;            // 0 = eau libre ; 1 = grand froid (glace de bord max)

// Lit : matériaux de tapis + LUT (posés par DecorLayer.RiviereShader.cs).
uniform sampler2D lut : filter_nearest;
uniform vec2 soleil = vec2(0.0, -1.0);
uniform int orientation = 0;
uniform float z_mat = 1.0;
uniform vec2 cellule = vec2(78.0, 39.0);
uniform vec2 origine_px = vec2(39.0, 0.0);
uniform int variantes = 1;
uniform bool mat_ok = false;          // planches résidentes (sinon : ton de base plat)
uniform sampler2D mat_gravier : filter_nearest;
uniform sampler2D mat_vase : filter_nearest;
uniform int pal_gravier;
uniform int pal_vase;

const float PERIODE_CM = 100.0;
const vec2 PX_PAR_CM = vec2(0.39, 0.195);
const float SEUIL = 0.3;
const float SEUIL_ECLAT = 0.8;
// Vitesse du courant (px internes / s) — placeholder F5.
const float VITESSE_COURANT = 6.0;
// Bandes du lit (en fraction de la demi-largeur hors eau) et fondu vers la prairie.
const float PART_GRAVIER = 0.35;
const float DEBUT_FONDU = 0.82;
// Glace : part maximale de la demi-largeur d'eau prise par le gel (chenal ouvert).
const float GLACE_MAX = 0.7;

#include "res://visuals/eau_commun.gdshaderinc"
#include "res://visuals/tapis_tore.gdshaderinc"

varying vec4 v_mod;
varying vec2 v_pos;
varying vec2 v_monde;

void vertex() {
	v_mod = COLOR;
	v_pos = VERTEX;
	v_monde = UV;
}

// Code de texel → couleur : modelé au soleil, LUT (⑤ : partagé par le lit et le chemin).
vec3 ombrer(int code, int pal) {
	int ton = (code >> 4) & 7;
	int orient = code & 15;
	if (orient < 8) {
		float a = float(orient) * 0.78539816;
		float d = dot(vec2(cos(a), sin(a)), soleil);
		ton += d > SEUIL_ECLAT ? 2 : (d > SEUIL ? 1 : (d < -SEUIL ? -1 : 0));
	}
	ton = clamp(ton, 0, 4);
	return texelFetch(lut, ivec2((pal % 64) * 8 + ton, pal / 64), 0).rgb;
}

#include "res://visuals/chemin_lisiere.gdshaderinc"

// Pixel du LIT (gravier ou vase) : texel du tore, modelé au soleil, LUT. `sec` : hors de
// l'eau, la neige de la lisière s'y pose (⑤, creux d'abord).
vec3 sol_lit(vec2 monde, bool vase, bool sec) {
	int code = 128 | (2 << 4) | 8;   // repli : ton de base, plat
	ivec2 t = texel_tore(monde);
	if (mat_ok) code = octet_code(vase ? texelFetch(mat_vase, t, 0) : texelFetch(mat_gravier, t, 0));
	int pal = vase ? pal_vase : pal_gravier;
	if (sec && neige > 0.02 && (neige >= 0.98 || neige > haut_code(code))) {
		pal = pal_neige;
		if (mat_ok) code = octet_code(texelFetch(mat_neige, t, 0));
	}
	return ombrer(code, pal);
}

// COURANT : traits de 3-6 px couchés DANS le sens du courant, rangs espacés de 3 px,
// qui glissent vers l'aval. Le hash porte (case, rang) → chaque trait voyage avec sa
// case, jamais un clignotement. `chenal` ∈ [0,1] : 1 au fil de l'eau, 0 au bord.
// Rend 2 (tête claire), 1 (trait), 0.
int courant(vec2 p, vec2 dir, float chenal) {
	vec2 n = vec2(-dir.y, dir.x);
	float t = dot(p, n);
	float rang = floor(t / 3.0);
	if (abs(t - rang * 3.0 - 1.0) >= 0.5) return 0;
	float s = dot(p, dir) - VITESSE_COURANT * TIME + rang * 7.0;
	float cs = floor(s / 11.0);
	uint h = hache(int(cs), int(rang) + 7717);
	if (float(h & 255u) / 256.0 >= 0.03 + 0.14 * chenal) return 0;
	float ls = s - cs * 11.0;
	if (ls >= 3.0 + float((h >> 8u) & 3u)) return 0;
	return ls >= 2.0 + float((h >> 8u) & 3u) ? 2 : 1;
}

void fragment() {
	float zp = clamp(zoom, 1.0, 4.0);   // même grain que la mare : lisible de ×1 à ×32
	ivec2 ip = ivec2(floor(v_pos * zp));
	float b = bayer(ip);
	float b2 = bayer(ip + ivec2(2, 1));
	vec3 col;
	if (v_mod.a > 0.25 && v_mod.a < 0.75) {   // ⑤ : le chemin de terre (pas de `return` en fragment)
		bool garde;
		col = sol_chemin(v_monde, ip, b, b2, v_mod.r, v_mod.g, garde);
		if (!garde) discard;
	} else {
		float a = abs(v_mod.r * 2.0 - 1.0);           // 0 axe → 1 rive du lit
		float e = max(v_mod.g, 0.01);                 // part d'eau
		if (a < e) {
			float ae = a / e;                         // 0 chenal → 1 bord de l'eau
			float bande = GLACE_MAX * clamp(froid, 0.0, 1.0);
			if (bande > 0.0 && ae + 0.3 * (b - 0.5) > 1.0 - bande) {
				col = couleur_glace(ip, b2, 0.4 + 0.6 * froid);
			} else if (b < clamp((ae - 0.78) / 0.22, 0.0, 1.0)) {
				col = sol_lit(v_monde, false, false); // eau peu profonde : le fond transparaît
			} else {
				float prof = 1.0 - ae;
				int ton = clamp(int(floor(mix(2.5, 0.3, prof) + b2 - 0.5)), 0, 2);
				col = eau[ton];
				int r = reflet(ip, 41u);
				if (r == 2) col = eau[5]; else if (r == 1) col = eau[4];
				float ang = v_mod.b * 6.28318531;
				vec2 p = vec2(ip) + 0.5;
				// Signaux, du plus rare au plus courant : goutte > ride > courant.
				int s = goutte(ip);
				if (s == 0) s = ride(p);
				if (s == 0 && v_mod.a > 0.5) s = courant(p, vec2(cos(ang), sin(ang)), prof);
				if (s == 2) col = eau[5];
				else if (s == 1) col = eau[4];
				else if (s == 3) col = eau[0];
			}
		} else {
			float ah = (a - e) / max(1.0 - e, 0.01);  // 0 bord de l'eau → 1 haut de berge
			if (ah > DEBUT_FONDU && (ah - DEBUT_FONDU) / (1.0 - DEBUT_FONDU) > b) discard;
			col = sol_lit(v_monde, ah >= PART_GRAVIER + 0.2 * (b2 - 0.5), true);
		}
	}
	COLOR = vec4(col, 1.0);
}
