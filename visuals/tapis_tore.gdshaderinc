// SYMBIOSE — tapis_tore.gdshaderinc (sprint RIVIÈRE & CHEMIN EN SPLATS ③)
// Le PAVAGE des matériaux de tapis (planches cuites par tools/splat/cuire_tapis.js) :
// quel texel d'une planche tombe sous un point MONDE. Code DÉPLACÉ tel quel depuis
// tapis_sol.gdshader (sol & météo ③) pour servir aussi le SOL DE LISIÈRE
// (eau_riviere.gdshader : lit de la rivière, puis le chemin au ⑤).
//
// L'appelant déclare, AVANT l'include : uniforms `orientation`, `z_mat`, `cellule`,
// `origine_px`, `variantes` et constantes `PERIODE_CM`, `PX_PAR_CM` (mêmes valeurs que
// TapisMateriaux : une seule géométrie de cellule par jeu de palier).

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
