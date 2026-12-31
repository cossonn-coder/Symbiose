// SYMBIOSE — tapis_eau.gdshaderinc (sprint SOL & MÉTÉO EN SPLATS ④)
// L'EAU du tapis du sol, incluse par tapis_sol.gdshader (après octet_code) :
//   · SOUS-COUCHES (sous le tapis vert) : terre mouillée (même grain, palette plus sombre,
//     creux d'abord), craquelé (plots secs, sa géométrie remplace la terre ; le sable, lui,
//     pâlit sans se fendre), marais
//     (palette TOURBE, creux d'abord), berge de mare (palette VASE) ;
//   · EAU (au-dessus du paillis, sous la neige) : la lame remplit les CREUX du dessus
//     (lame mince = creux seuls, puis les creux se rejoignent) ; pixel d'eau = palette
//     eau, plus sombre au profond, reflet du ciel dégagé (tons + traits horizontaux),
//     liseré clair sur la rive nord, ronds d'impact pendant la pluie.
//
// 📖 Le pixel d'eau est PLAT (orientation 8) : le soleil ne le modèle pas, son ton est
// choisi ici. Les ronds de pluie sont posés au hash d'une grille MONDE de 12 cm (aucun
// Random) et animés par TIME (vue seule) ; leur nombre suit l'intensité de la pluie.
// La mare n'est PAS ici : eau_mare.gdshader la peint au-dessus (PuddleLayer).

uniform sampler2D carte_e : hint_default_black, filter_linear, repeat_disable;   // R flaque · G marais · B sec · A berge
uniform int pal_mouille;
uniform int pal_sec;
uniform int pal_tourbe;
uniform int pal_vase;
uniform int pal_eau;
uniform float ciel_clair = 0.5;   // 1 − nébulosité
uniform float pluie = 0.0;        // MeteoPlantes.Pluie

const float SEUIL_FENTE = 0.2;    // sous PlancherSec (TapisSol.Eau.cs) : tout plot sec est fendu
const float RONDS_CM = 12.0;      // grille des points d'impact

float hash_eau(vec2 p) {
	uvec2 u = uvec2(ivec2(floor(p)));
	uint h = u.x * 2654435761u ^ u.y * 2246822519u ^ 2654435769u;
	h ^= h >> 15u; h *= 668265261u; h ^= h >> 12u;
	return float(h & 65535u) / 65535.0;
}

float hauteur(int code) { return float((code >> 4) & 7) / 4.0; }

int code_plat(int ton) { return 128 | (clamp(ton, 0, 4) << 4) | 8; }

// Terre mouillée, craquelé, marais, berge : sous le tapis vert (seuil E6 du ③ pour les
// plaques craquelées, creux d'abord pour les sols mouillés ou gorgés d'eau).
void sous_couches(vec4 e, float mouille, ivec2 t, inout int code, inout int pal, inout float h) {
	if (mouille > 0.004 && (mouille >= 0.98 || mouille > h)) pal = pal_mouille;
	if (couche_terre == COUCHE_SABLE) {
		// Le sable ne se fend pas (DEC-66) : sans argile, ses grains secs ne se collent plus. Il garde
		// son relief et pâlit, les bosses d'abord : au bord d'un plot sec, la limite suit les rides.
		// 0,45 : dès PlancherSec tout le plot est pâle, sinon ses creux bruns ont l'air de miettes.
		if (e.b > 0.45 * (1.0 - h)) pal = pal_sec;
	} else if (e.b > 0.004) {
		int cs = octet_code(texelFetch(tores, ivec3(t, COUCHE_CRAQUELE), 0));
		float hs = hauteur(cs);
		// Les FENTES d'abord, dès qu'un plot est sec ; ses plaques ne pâlissent qu'ensuite, avec
		// la sécheresse. L'inverse (plaques d'abord) couvrait la terre de taches claires sans une
		// seule fente : EX-44, « aucune terre craquelée ».
		if (e.b > 1.0 - 0.5 * (h + hs)) pal = pal_sec;
		if (e.b > SEUIL_FENTE) { code = cs; h = hs; }
	}
	if (e.g > 0.004 && (e.g >= 0.98 || e.g > h)) pal = pal_tourbe;
	if (e.a > 0.004 && (e.a >= 0.98 || e.a > h)) pal = pal_vase;
}

bool est_eau(float lame, float h) { return lame > 0.004 && (lame >= 0.98 || lame > h); }

// Texel du dessus de t dans la cellule (rive nord du liseré ; la cellule est périodique).
ivec2 voisin_nord(ivec2 t, vec2 cell) { return ivec2(t.x, t.y > 0 ? t.y - 1 : int(cell.y) - 1); }

// Rond d'impact : un cercle MONDE qui s'élargit (0 → 4 cm) puis s'efface.
bool rond_pluie(vec2 monde, float tps, float z) {
	vec2 cell = floor(monde / RONDS_CM);
	if (hash_eau(cell + vec2(41.0, 7.0)) > pluie) return false;
	vec2 c = (cell + 0.2 + 0.6 * vec2(hash_eau(cell), hash_eau(cell + vec2(17.0, 3.0)))) * RONDS_CM;
	float ph = fract(tps * 0.8 + hash_eau(cell + vec2(5.0, 29.0)));
	if (ph > 0.6) return false;
	float largeur = max(0.5, 0.8 / (0.39 * z));   // ≥ ~1 px natif
	return abs(length(monde - c) - ph / 0.6 * 4.0) < largeur;
}

// Code du pixel d'eau. `natif` = position écran au pixel natif du palier.
int code_eau(float lame, float h, float h_nord, vec2 monde, vec2 natif, float tps, float z) {
	int ton = (lame - h) > 0.45 ? 1 : 2;   // eau profonde plus sombre
	if (ciel_clair > 0.5) ton += 1;        // ciel dégagé : l'eau le reflète
	if (lame < 0.98 && h_nord >= lame) return code_plat(4);   // liseré de la rive nord
	if (pluie > 0.02 && rond_pluie(monde, tps, z)) return code_plat(4);
	// Reflets : traits horizontaux fixes (convention 16 bits de l'eau calme), plus
	// nombreux sous un ciel clair, absents sous un ciel couvert.
	float k = max(1.0, floor(z / 4.0));
	vec2 trait = floor(natif / vec2(4.0 * k, k));
	if (hash_eau(trait) < 0.06 * ciel_clair) ton += 1;
	return code_plat(ton);
}
