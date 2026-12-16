// SYMBIOSE — chemin_lisiere.gdshaderinc (sprint RIVIÈRE & CHEMIN EN SPLATS ⑤, R2/R3)
// Le CHEMIN DE TERRE de la lisière, branche du shader de la rivière (eau_riviere.gdshader,
// sommets à COLOR.a = 0,5, ruban posé par DecorLayer.Chemin.cs). Même pavage, même soleil,
// même LUT que le lit (tapis_tore.gdshaderinc, `ombrer`) — un sol de lisière, pas un aplat :
//   · TERRE BATTUE : géométrie `terre_fine`, palette « terre_battue » ;
//   · ORNIÈRES : la même terre, un ton plus BAS (le creux des roues) ; palette « orniere »
//     (uniform `pal_orniere`) plus lue depuis D157 ③ — contraste faible ;
//   · HERBE RASE au milieu : géométrie `herbe_rase`, palette de la prairie de lisière ;
//   · bords effilochés (tramage Bayer) sur les 12 % extérieurs du ruban ;
//   · D157 ③ — PISTE EFFACÉE : l'herbe rase couvre TOUT le ruban ; la terre n'affleure que dans
//     les deux traces de roues, faiblement (terre battue claire, le creux « orniere » au seul
//     cœur de la trace) et par intermittence : un bruit de valeur MONDE (`trace_vive`) les
//     interrompt — motif stable, fonction de la seule position (ni RNG, ni scintillement) ;
//     le bord de chaque trace se fond dans l'herbe au tramage Bayer. Bords du ruban plus flous ;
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
uniform int pal_orniere;       // plus lue depuis D157 ③ (gardée : RiviereEau la pose)
uniform int pal_herbe;
uniform int pal_neige;
uniform float neige = 0.0;       // manteau de la lisière (DecorLayer.Saison : SetManteau)
uniform float flaque = 0.0;      // lame des flaques (MeteoPlantes.Wet)

// Bandes du chemin, en demi-largeur NOMINALE (90 cm depuis D157 ③, 110 avant).
// HISTORIQUE (plus lu depuis D157 ③) : herbe au milieu seulement, sur 25 cm.
const float CH_HERBE = 0.23;
// D157 ③ (placeholders F5) : traces à 59 ± 7 cm de l'axe (entraxe ~1,2 m, hors effilochure),
// cœur creusé sur 40 % de la demi-trace ; traces vives sur ~la moitié de leur longueur, par
// plaques de ~0,8 m.
const float CH_ORNIERE = 0.66;
const float CH_ORNIERE_DEMI = 0.08;
const float CH_COEUR = 0.4;
const float CH_TRACE_CM = 80.0;
const float CH_TRACE_SEUIL = 0.5;
const float CH_EFFILOCHE = 0.82;   // D157 ③ : bords plus flous (0,88 avant)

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

// Bruit de valeur MONDE (même recette que `cuvette`, autre sel, autre échelle) ∈ [0,1].
float bruit_monde(vec2 monde, float echelle, int sel) {
	vec2 p = monde / echelle;
	ivec2 i = ivec2(floor(p)) + ivec2(sel, -sel);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float v00 = float(hache(i.x, i.y) & 255u), v10 = float(hache(i.x + 1, i.y) & 255u);
	float v01 = float(hache(i.x, i.y + 1) & 255u), v11 = float(hache(i.x + 1, i.y + 1) & 255u);
	return mix(mix(v00, v10, f.x), mix(v01, v11, f.x), f.y) / 255.0;
}

// D157 ③ : présence de la terre dans une trace ∈ [0,1] — 0 hors trace ou trace interrompue,
// 1 au cœur d'une trace vive. Rampes douces : l'appelant la compare au Bayer (fondu tramé).
float trace_vive(vec2 monde, float an) {
	float ecart = abs(an - CH_ORNIERE) / CH_ORNIERE_DEMI;                 // 0 cœur → 1 bord de trace
	float profil = 1.0 - smoothstep(0.35, 1.0, ecart);
	float vive = smoothstep(CH_TRACE_SEUIL, CH_TRACE_SEUIL + 0.12, bruit_monde(monde, CH_TRACE_CM, 3911));
	return profil * vive;
}

// Pixel du chemin. `garde` = false : pixel effiloché (à jeter par l'appelant).
vec3 sol_chemin(vec2 monde, ivec2 ip, float b, float b2, float travers, float echelle, out bool garde) {
	float a = abs(travers * 2.0 - 1.0);              // 0 milieu → 1 bord du ruban
	garde = !(a > CH_EFFILOCHE && (a - CH_EFFILOCHE) / (1.0 - CH_EFFILOCHE) > b);
	float an = a / max(echelle, 0.05);               // en demi-largeur nominale
	float j = 0.05 * (b2 - 0.5);                     // bords des bandes tramés, jamais droits
	ivec2 t = texel_tore(monde);
	int code = 128 | (2 << 4) | 8;
	// D157 ③ : herbe rase partout ; la terre seulement là où une trace vive l'emporte au tramage.
	bool trace = abs(an - CH_ORNIERE) < CH_ORNIERE_DEMI + j;   // le creux des roues, herbu ou non
	bool terre = trace_vive(monde, an) > b2;
	int pal = pal_herbe;
	if (mat_ok) code = octet_code(texelFetch(mat_herbe, t, 0));
	if (terre) {
		// Contraste faible : la terre battue partout, même au cœur ; le creux des roues n'y est
		// plus qu'un relief abaissé d'un cran (ton plus bas au soleil), plus la palette « orniere ».
		pal = pal_battue;
		if (mat_ok) code = octet_code(texelFetch(mat_vase, t, 0));   // géométrie terre_fine
		if (abs(an - CH_ORNIERE) < CH_ORNIERE_DEMI * CH_COEUR)
			code = (code & ~(7 << 4)) | (max(((code >> 4) & 7) - 1, 0) << 4);
	}
	float h = haut_code(code);
	// Flaques : creux d'abord — cuvettes basses des traces où la terre est nue (l'herbe qui a
	// repris la trace boit l'eau : les flaques restent intermittentes comme les traces), puis
	// à forte lame la terre claire de la trace ; jamais l'herbe.
	bool creux = trace && abs(an - CH_ORNIERE) < CH_ORNIERE_DEMI * CH_COEUR;
	float lame = terre ? flaque * (creux ? 0.38 : 0.1) : 0.0;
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
