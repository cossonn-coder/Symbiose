// SYMBIOSE — palette_indexee.gdshader (sprint CASSÉ À L'ÉCRAN ③)
// Shader de LECTURE de la palette indexée (cf. visuals/PaletteIndexee.cs pour
// l'encodage). Chaque pixel de l'image cuite porte un n° de palette, un ton et
// une orientation de face ; on monte/descend le ton selon le soleil, puis on lit
// la couleur dans la LUT. Le modulate du nœud (fondu d'apparition, flash d'action,
// teinte de debug LOD) s'applique PAR-DESSUS, comme avant.
//
// STYLISATION ② (soleil cuit, conception §3.2) : les pièces recuites portent leur ton
// ÉCLAIRÉ et l'orientation 8 (plat) → ton → LUT seulement, sans modelé. La branche
// `orient < 8` reste active pour l'ANCIEN format (familles pas encore recuites ③④) et
// pour les tracés procéduraux qui codent encore une normale (tubes, flancs du houppier) :
// à retirer quand plus rien n'écrit d'orientation 0..7. ⑤ : branche GARDÉE (la retirer
// aplatirait troncs, murs, tapis) mais `soleil` = le soleil CUIT fixe au sud
// (WorldView.Soleil.cs PoserSoleilCuit), tourné par la vue — plus le soleil mobile.
//
// 📖 Pédagogie : texelFetch lit UN texel par coordonnées ENTIÈRES, sans filtrage
// ni normalisation — l'équivalent d'un accès tableau `lut[y][x]` en C.

shader_type canvas_item;

uniform sampler2D lut : filter_nearest;
// Direction ÉCRAN vers le soleil (normalisée), posée par PaletteIndexee.MajSoleil.
uniform vec2 soleil = vec2(0.0, -1.0);
// RETOURS F5 SPLATS ③ (R7) : LISERÉ DU VIVANT, posé à l'AFFICHAGE (jamais cuit) — seul le
// matériau des plantes (PaletteIndexee.MateriauPlantes) l'allume, selon le palier et Maj+O
// (visuals/Lisere.cs). Un pixel opaque au BORD de la silhouette prend le ton 0 (le plus sombre)
// de SA palette : liseré INTÉRIEUR, la silhouette ne grossit pas et le quad suffit.
uniform bool lisere = false;

// Seuils du modelé sur cos(face, soleil) : au-delà de 0,3 la face est « au soleil »
// (+1 ton), au-delà de 0,8 franchement en face (+2 = éclat), sous −0,3 à l'ombre.
// Avec 8 orientations à 45°, ~3 directions montent, 1 passe à l'éclat, 3 descendent.
const float SEUIL = 0.3;
const float SEUIL_ECLAT = 0.8;
const int PALETTES_PAR_LIGNE = 64;
const int TEXELS_PAR_PALETTE = 8;

varying vec4 v_mod;

// Texel opaque ? Hors de la texture = transparent (jamais de repli : la garde de 1 px des
// rectangles d'atlas, AtlasPages.Garde, sépare déjà deux plantes voisines dans une page).
bool plein(sampler2D tex, ivec2 p, ivec2 n) {
	if (p.x < 0 || p.y < 0 || p.x >= n.x || p.y >= n.y) return false;
	return texelFetch(tex, p, 0).a >= 0.5;
}

// Bord de silhouette : un voisin (4-connexe) vide ET, à l'opposé, deux pixels pleins.
// 📖 La condition « deux pleins derrière » épargne les PIÈCES FINES : une tige de 1-2 px
// garderait sinon toute sa longueur en ton sombre ; dès 3 px, seuls ses bords s'assombrissent.
bool bord(sampler2D tex, ivec2 p, ivec2 n) {
	ivec2 d[4] = ivec2[4](ivec2(1, 0), ivec2(-1, 0), ivec2(0, 1), ivec2(0, -1));
	for (int k = 0; k < 4; k++)
		if (!plein(tex, p + d[k], n) && plein(tex, p - d[k], n) && plein(tex, p - 2 * d[k], n)) return true;
	return false;
}

void vertex() {
	// COLOR (sommet) = couleur de dessin × modulate × self_modulate du nœud.
	v_mod = COLOR;
}

void fragment() {
	// ⑦ : texelFetch et non texture() — un code est un ENTIER, lu tel quel. Avec
	// texture(), les quads de l'atlas de faune (⑤, dans un DrawMesh) lisaient au bord
	// des cellules le texel voisin : contour 1 px perdu, yeux d'une autre palette
	// (mesuré ⑦ : 2 480 px changés à ×4, tous sur la faune ; plantes 0 px). Même
	// leçon que decor_indexe.gdshader (⑥).
	ivec2 n = textureSize(TEXTURE, 0);
	// LAMES BORNÉES ③ : un tracé SANS texture (DrawLine/DrawPolyline de la surbrillance de branche,
	// jaune au survol, rouge au refus de borne) reçoit la petite texture blanche par défaut de Godot, que la
	// branche indexée lisait comme un indice de palette (→ trait sombre). Couleur du tracé, telle quelle.
	// (Pas de `return` dans fragment() : interdit par Godot — d'où la chaîne de else.)
	ivec2 p = ivec2(floor(UV * vec2(n)));
	vec4 t = texelFetch(TEXTURE, p, 0);
	if (max(n.x, n.y) <= 4) {   // texture blanche par défaut de Godot (petite, ≠ image cuite)
		COLOR = v_mod;
	} else if (t.a < 0.5) {
		COLOR = vec4(0.0);
	} else if (int(round(t.b * 255.0)) < 128) {
		// ④ filet : pixel sans drapeau « indexé » (tracé resté littéral) → sa couleur
		// telle quelle (image prémultipliée, remise en alpha droit).
		COLOR = vec4(t.rgb / t.a, 1.0) * v_mod;
	} else {
		ivec3 o = ivec3(round(t.rgb * 255.0));
		int id = o.r + 256 * o.g;
		int ton = (o.b >> 4) & 7;
		int orient = o.b & 15;
		if (orient < 8) {
			float a = float(orient) * 0.78539816;
			float d = dot(vec2(cos(a), sin(a)), soleil);
			ton += d > SEUIL_ECLAT ? 2 : (d > SEUIL ? 1 : (d < -SEUIL ? -1 : 0));
		}
		ton = clamp(ton, 0, 4);
		if (lisere && bord(TEXTURE, p, n)) ton = 0;   // R7 : ton le plus sombre de SA palette
		ivec2 px = ivec2((id % PALETTES_PAR_LIGNE) * TEXELS_PAR_PALETTE + ton, id / PALETTES_PAR_LIGNE);
		COLOR = vec4(texelFetch(lut, px, 0).rgb, 1.0) * v_mod;
	}
}
