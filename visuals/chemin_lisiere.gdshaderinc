// SYMBIOSE — chemin_lisiere.gdshaderinc (sprint RIVIÈRE & CHEMIN EN SPLATS ⑤, R2/R3)
// Le CHEMIN DE TERRE de la lisière, branche du shader de la rivière (eau_riviere.gdshader,
// sommets à COLOR.a = 0,5, ruban posé par DecorLayer.Chemin.cs). Même pavage, même soleil,
// même LUT que le lit (tapis_tore.gdshaderinc, `ombrer`) — un sol de lisière, pas un aplat :
//   · TERRE BATTUE : géométrie `terre_fine`, palette « terre_battue » ;
//   · ORNIÈRES : la même terre, palette « orniere », un ton plus BAS (le creux des roues) ;
//   · HERBE RASE au milieu : géométrie `herbe_rase`, palette de la prairie de lisière ;
//   · bords effilochés (tramage Bayer) sur les 12 % extérieurs du ruban ;
//   · FLAQUES (R3) : la lame d'eau (`flaque`, MeteoPlantes.Wet : 1 sous l'averse, puis elle
//     baisse par paliers → les flaques SÈCHENT) remplit les creux d'abord — ornières, puis, à
//     forte lame, les creux de la terre battue (même règle que tapis_eau.gdshaderinc) ;
//     gouttes pendant la pluie ;
//   · NEIGE (R3) : le manteau de la lisière (`neige`) comble les creux puis couvre tout.
// Contrat : COLOR.r = travers (0 bord u−, 1 bord u+), COLOR.g = demi-largeur nominale /
// demi-largeur locale (les ornières gardent leur place quand le chemin s'évase au jardin).
// L'appelant déclare uniforms et `ombrer` avant l'include. Purement visuel : golden non concerné.

uniform sampler2D mat_herbe : filter_nearest;
uniform sampler2D mat_neige : filter_nearest;
uniform int pal_battue;
uniform int pal_orniere;
uniform int pal_herbe;
uniform int pal_neige;
uniform float neige = 0.0;       // manteau de la lisière (DecorLayer.Saison : SetManteau)
uniform float flaque = 0.0;      // lame des flaques (MeteoPlantes.Wet)

// Bandes du chemin, en demi-largeur NOMINALE (110 cm) : herbe 25 cm, ornières à 70 ± 11 cm.
const float CH_HERBE = 0.23;
const float CH_ORNIERE = 0.64;
const float CH_ORNIERE_DEMI = 0.10;
const float CH_EFFILOCHE = 0.88;

const float CH_FLAQUE_CM = 45.0;   // taille des cuvettes où l'eau s'attarde

float haut_code(int code) { return float((code >> 4) & 7) / 4.0; }

// Cuvettes du chemin : bruit de valeur MONDE (hash entier, lissé) ∈ [0,1] — l'eau tient
// d'abord dans les cuvettes basses, pas sur toute la longueur de l'ornière.
float cuvette(vec2 monde) {
	vec2 p = monde / CH_FLAQUE_CM;
	ivec2 i = ivec2(floor(p));
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float v00 = float(hache(i.x, i.y) & 255u), v10 = float(hache(i.x + 1, i.y) & 255u);
	float v01 = float(hache(i.x, i.y + 1) & 255u), v11 = float(hache(i.x + 1, i.y + 1) & 255u);
	return mix(mix(v00, v10, f.x), mix(v01, v11, f.x), f.y) / 255.0;
}

// Pixel du chemin. `garde` = false : pixel effiloché (à jeter par l'appelant).
vec3 sol_chemin(vec2 monde, ivec2 ip, float b, float b2, float travers, float echelle, out bool garde) {
	float a = abs(travers * 2.0 - 1.0);              // 0 milieu → 1 bord du ruban
	garde = !(a > CH_EFFILOCHE && (a - CH_EFFILOCHE) / (1.0 - CH_EFFILOCHE) > b);
	float an = a / max(echelle, 0.05);               // en demi-largeur nominale
	float j = 0.05 * (b2 - 0.5);                     // bords des bandes tramés, jamais droits
	ivec2 t = texel_tore(monde);
	int code = 128 | (2 << 4) | 8;
	int pal = pal_battue;
	bool orniere = abs(an - CH_ORNIERE) < CH_ORNIERE_DEMI + j;
	if (an < CH_HERBE + j) {
		pal = pal_herbe;
		if (mat_ok) code = octet_code(texelFetch(mat_herbe, t, 0));
	} else {
		if (mat_ok) code = octet_code(texelFetch(mat_vase, t, 0));   // géométrie terre_fine
		if (orniere) {
			pal = pal_orniere;
			code = (code & ~(7 << 4)) | (max(((code >> 4) & 7) - 1, 0) << 4);   // le creux des roues
		}
	}
	float h = haut_code(code);
	// Flaques : creux d'abord — cuvettes basses des ornières, puis (forte lame) de la terre
	// battue ; jamais l'herbe. Le relief du texel tranche le bord de la flaque au pixel.
	float lame = an < CH_HERBE ? 0.0 : flaque * (orniere ? 0.38 : 0.1);
	if (lame > 0.004 && lame > 0.6 * cuvette(monde) + 0.4 * h) {
		int s = goutte(ip);
		int ton = (lame - h) > 0.4 ? 1 : 2;
		return s == 1 || s == 2 ? eau[4] : eau[ton + (reflet(ip, 43u) > 0 ? 1 : 0)];
	}
	if (neige > 0.02 && (neige >= 0.98 || neige > h)) {
		pal = pal_neige;
		if (mat_ok) code = octet_code(texelFetch(mat_neige, t, 0));
	}
	return ombrer(code, pal);
}
