// SYMBIOSE — objets_sol.gdshader (sprint SOL & MÉTÉO EN SPLATS ⑤)
// Shader des OBJETS ÉPARS AU SOL en pièces splat (feuilles mortes, tiges couchées, bois
// mort, traces de gestes : visuals/PiecesSol.cs). Même LECTURE de la palette indexée que
// palette_indexee.gdshader (encodage : visuals/PaletteIndexee.cs), mais en UNE passe :
//   TEXEL de l'atlas de la couche = la planche cuite telle quelle → G = code
//     `128 | ton << 4 | orientation`, A = posé (R, le niveau du kit, ne sert pas ici) ;
//   COULEUR DE SOMMET = R/G n° de palette (octets bas/haut), B = filtre de couche (MAISON ⑤,
//     0 = aucun), A = opacité
//     (estompage d'une trace qui vieillit ; STRUCTURES ④ : voile ∝ dose — l'alpha GLOBAL
//     d'un lot passe par là, le code A = posé/vide du texel reste intact).
// Une même pièce sert donc toutes les teintes (stade frais → gris → moussu, paille,
// terre) : la palette voyage dans le sommet, la forme dans la texture. Le soleil réel
// monte ou descend le ton comme sur les plantes (uniform `soleil`, PaletteIndexee).
//
// 📖 Pédagogie : la couleur de sommet n'est pas une couleur ici, c'est un PARAMÈTRE (un
// n° de palette) — 4 octets interpolés par le GPU, identiques sur les 4 coins d'une
// pièce, donc lus exacts. Même astuce que decor_indexe.gdshader.

shader_type canvas_item;

uniform sampler2D lut : filter_nearest;
uniform vec2 soleil = vec2(0.0, -1.0);   // direction ÉCRAN vers le soleil (normalisée)
// RETOURS F5 SPLATS ③ (R7) : LISERÉ DU VIVANT (visuals/Lisere.cs : palier + Maj+O). Ne touche
// que les pièces dont le SOMMET porte le drapeau « vivant » (B ≥ 128, PiecesSol.CodeVivant :
// couche 0 d'une bête ou d'un champignon) — sol, maison, météo jamais.
uniform bool lisere = false;

const float SEUIL = 0.3;
const float SEUIL_ECLAT = 0.8;
const int PALETTES_PAR_LIGNE = 64;
const int TEXELS_PAR_PALETTE = 8;

varying vec4 v_mod;

// Texel posé d'une pièce ? Hors de l'atlas = vide (pas de repli modulo : le voisin d'un bord
// d'atlas n'est pas l'autre bord). Les pièces sont séparées d'un jour de 1 px (PiecesSol.Jour).
bool plein(sampler2D tex, ivec2 p, ivec2 n) {
	if (p.x < 0 || p.y < 0 || p.x >= n.x || p.y >= n.y) return false;
	vec4 t = texelFetch(tex, p, 0);
	return t.a >= 0.5 && int(round(t.g * 255.0)) >= 128;
}

// Bord de silhouette (même règle que palette_indexee.gdshader : un voisin vide, deux pleins
// à l'opposé — les pattes, antennes et pieds fins gardent leur couleur).
bool bord(sampler2D tex, ivec2 p, ivec2 n) {
	ivec2 d[4] = ivec2[4](ivec2(1, 0), ivec2(-1, 0), ivec2(0, 1), ivec2(0, -1));
	for (int k = 0; k < 4; k++)
		if (!plein(tex, p + d[k], n) && plein(tex, p - d[k], n) && plein(tex, p - 2 * d[k], n)) return true;
	return false;
}

void vertex() {
	v_mod = COLOR;
}

void fragment() {
	// texelFetch : un code est un ENTIER, lu tel quel (aucun filtrage, cf. palette_indexee).
	// STRUCTURES ④ : texel REPLIÉ dans la texture (modulo positif) → un matériau pavable
	// (voile, filet, compost d'un bac) se pose en UV continus > 1 ; sans effet sur une pièce
	// (UV dans son rectangle).
	ivec2 taille = textureSize(TEXTURE, 0);
	ivec2 p = ivec2(floor(UV * vec2(taille)));
	p -= taille * ivec2(floor(vec2(p) / vec2(taille)));
	vec4 t = texelFetch(TEXTURE, p, 0);
	int code = int(round(t.g * 255.0));
	// MAISON ⑤ : un matériau pavé de la maison porte sa COUCHE en B (granite, chaux…) ; le sommet
	// dit laquelle il peint (B = couche + 1, 0 = toutes) → un polygone posé une fois par couche.
	int filtre = int(round(v_mod.b * 255.0));
	bool vivant = filtre >= 128;   // R7 : drapeau du liseré (bit 7), la couche garde les bits bas
	filtre = filtre & 127;
	bool autre = filtre > 0 && int(round(t.b * 255.0)) != filtre - 1;
	if (t.a < 0.5 || code < 128 || autre) {
		COLOR = vec4(0.0);
	} else {
		int id = int(round(v_mod.r * 255.0)) + 256 * int(round(v_mod.g * 255.0));
		int ton = (code >> 4) & 7;
		int orient = code & 15;
		if (orient < 8) {
			float a = float(orient) * 0.78539816;
			float d = dot(vec2(cos(a), sin(a)), soleil);
			ton += d > SEUIL_ECLAT ? 2 : (d > SEUIL ? 1 : (d < -SEUIL ? -1 : 0));
		}
		ton = clamp(ton, 0, 4);
		if (lisere && vivant && bord(TEXTURE, p, taille)) ton = 0;   // R7 : ton le plus sombre de SA palette
		ivec2 px = ivec2((id % PALETTES_PAR_LIGNE) * TEXELS_PAR_PALETTE + ton, id / PALETTES_PAR_LIGNE);
		COLOR = vec4(texelFetch(lut, px, 0).rgb, v_mod.a);
	}
}
