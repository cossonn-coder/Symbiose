// SYMBIOSE — eau_commun.gdshaderinc (sprint RIVIÈRE & CHEMIN EN SPLATS ③)
// Le TRONC COMMUN de l'eau DA 16 bits, partagé par la mare (`eau_mare.gdshader`,
// PuddleLayer) et la rivière de lisière (`eau_riviere.gdshader`, DecorLayer) :
// rampes posées depuis RampesDa, tramage Bayer 4×4, scintillement, fêlures et teinte
// de la glace, rides au vent, ronds de pluie. Code DÉPLACÉ tel quel depuis
// eau_mare.gdshader (mare vivante ②③) : la mare garde son aspect au pixel près.
//
// 📖 Pédagogie (analogie embarqué) : c'est un fichier d'en-tête + sa bibliothèque
// statique. Les deux shaders « linkent » le même code ; corriger une ride ici la
// corrige dans les deux eaux. L'include ne déclare que ce dont ses fonctions ont
// besoin ; l'appelant garde ses propres uniforms (gobages pour la mare, courant et
// lit pour la rivière).
//
// Unités : `ip` / `p` = position au PIXEL INTERNE (grille du palier, calée au monde).
// Seule horloge : TIME (vue seule). Déterministe (hash entier), golden non concerné.

uniform vec3 eau[6];           // creux → éclat isolé (RampesDa « eau_mare »)
uniform vec3 glace[4];         // ombre → blanc (RampesDa « glace »)

// Signaux — posés par le C# (n'écrit qu'au changement).
uniform float vent_force = 0.0;          // 0 = calme ; sinon WindWave.Force
uniform vec2 vent_dir = vec2(1.0, 0.0);  // gradient écran (unitaire) de l'aval MONDE
uniform float pluie = 0.0;               // 0 = sec ; charge de l'averse ∈ [0,25 ; 1]

const float VIF = 0.9;         // pulsation du scintillement (rad/s → ~7 s par cycle)

uint hache(int x, int y) {
	uint h = uint(x) * 0x9e3779b1u ^ uint(y) * 0x85ebca77u;
	h ^= h >> 15u; h *= 0x2c1b3c6du; h ^= h >> 12u;
	return h;
}

// Seuil de Bayer 4×4 ∈ ]0,1[ : comparer une proportion à ce seuil = tramage ordonné.
float bayer(ivec2 p) {
	int m[16] = { 0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5 };
	return (float(m[(p.y & 3) * 4 + (p.x & 3)]) + 0.5) / 16.0;
}

// Reflet scintillant : cellules 6×2 px (rangs décalés de 3), 1 sur `rarete` porte un
// trait (rang haut 5 px, rang bas 3 px). Rend 0 (rien), 1 (clair) ou 2 (éclat).
int reflet(ivec2 ip, uint rarete) {
	int row = ip.y >> 1;
	int x = ip.x + (row & 1) * 3;
	int col = int(floor(float(x) / 6.0));
	int lx = x - col * 6, ly = ip.y - row * 2;
	uint h = hache(col, row);
	if (h % rarete != 0u) return 0;
	bool dans = ly == 0 ? (lx >= 0 && lx <= 4) : (lx >= 1 && lx <= 3);
	if (!dans) return 0;
	float s = 0.5 + 0.5 * sin(TIME * VIF + float((h >> 8u) & 255u) * 0.0246);
	if (s > 0.78) return (ly == 0 && lx >= 1 && lx <= 3) ? 2 : 1;
	return s > 0.45 ? 1 : 0;
}

// Fêlure : dans des cellules 16×8 px, 1 sur 3 porte une diagonale iso (pente 1/2).
bool felure(ivec2 ip) {
	int cx = int(floor(float(ip.x) / 16.0)), cy = int(floor(float(ip.y) / 8.0));
	uint h = hache(cx + 7919, cy);
	if (h % 3u != 0u) return false;
	int lx = ip.x - cx * 16, ly = ip.y - cy * 8;
	int sens = (h & 8u) == 0u ? 1 : -1;
	int d = sens > 0 ? lx - 2 * ly : (15 - lx) - 2 * ly;
	return d == int((h >> 4u) & 3u) - 1 && ly >= 1 && ly <= 6;
}

// Rond qui s'élargit (ellipse iso 2:1) : centre c, âge a ∈ [0,1[, rayon max R
// (px internes). Rend 2 (impact : le point central au tout début), 1 (anneau), 0.
int rond(vec2 p, vec2 c, float a, float R) {
	vec2 q = p - c;
	q.y *= 2.0;
	float d = length(q);
	if (a < 0.12) return d < 0.8 ? 2 : 0;
	return abs(d - (0.8 + a * R)) < 0.65 ? 1 : 0;
}

// Rides : u = distance écran ACROSS les crêtes (croît vers l'aval, moins la dérive),
// v = le long d'une crête (une crête = ligne de niveau de l'aval monde, cf. C#).
// Une vaguelette (creux + crête, 2 px) tous les `lam` px de u, coupée en tirets au
// hash (le hash porte le N° de crête → chaque tiret voyage AVEC sa crête).
int ride(vec2 p) {
	if (vent_force <= 0.0) return 0;
	float f = clamp(vent_force, 0.0, 1.0);
	vec2 n = vec2(-vent_dir.y, vent_dir.x);
	float lam = mix(14.0, 7.0, f);
	float u = dot(p, vent_dir) - (5.0 + 16.0 * f) * TIME;
	float rang = floor(u / lam);
	float lu = u - rang * lam;
	if (lu >= 2.0) return 0;
	float v = dot(p, n) + rang * 5.0;
	float cs = floor(v / 10.0);
	uint h = hache(int(rang), int(cs) + 3301);
	if (float(h & 255u) / 256.0 >= 0.25 + 0.45 * f) return 0;
	float lv = v - cs * 10.0;
	if (lv < 1.0 || lv > 4.0 + 4.0 * f) return 0;
	// Une vaguelette = crête claire (aval) adossée à son creux sombre (amont) :
	// deux pixels qui donnent un relief, là où un trait seul se lit comme une goutte.
	return lu >= 1.0 ? 1 : 3;
}

// Pluie : une cellule 14×9 px (rangs décalés d'une demi-cellule) porte, ou non (∝
// pluie), une goutte qui retombe toutes les ~1,1-2 s ; l'anneau ne vit que 0,6 s
// de ce cycle (sinon l'eau n'est plus qu'un treillis d'anneaux). Centre au hash, à
// distance du bord : l'anneau ne déborde pas de sa cellule.
int goutte(ivec2 ip) {
	if (pluie <= 0.0) return 0;
	int cy = int(floor(float(ip.y) / 9.0));
	int dx = (cy & 1) * 7;
	int cx = int(floor(float(ip.x + dx) / 14.0));
	uint h = hache(cx + 911, cy + 577);
	if (float(h & 255u) / 256.0 >= 0.15 + 0.45 * pluie) return 0;
	float per = 1.1 + float((h >> 8u) & 7u) * 0.13;
	float a = fract(TIME / per + float((h >> 12u) & 255u) / 256.0) * per / 0.6;
	if (a >= 1.0) return 0;
	vec2 c = vec2(float(cx * 14 - dx + 4 + int((h >> 20u) & 7u) % 6),
				  float(cy * 9 + 3 + int((h >> 24u) & 3u) % 3));
	return rond(vec2(ip) + 0.5, c + 0.5, a, 3.2);
}

vec3 couleur_glace(ivec2 ip, float b, float g) {
	if (felure(ip)) return glace[0];
	// Glace mince (g proche de la prise) plus grise, épaisse plus blanche ; de
	// larges bandes diagonales (le ciel qui se mire, ~40 px) tramées entre 2 tons
	// cassent l'aplat — immobiles : la glace ne scintille pas.
	float bande = sin(float(ip.x + 2 * ip.y) * 0.075) + 0.5 * sin(float(ip.x - ip.y) * 0.031);
	float t = 1.4 + 0.9 * clamp(g, 0.0, 1.0) + 0.45 * bande;
	int ton = int(floor(t + b - 0.5));
	return glace[clamp(ton, 0, 3)];
}
