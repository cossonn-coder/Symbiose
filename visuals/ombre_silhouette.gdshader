// SYMBIOSE — ombre_silhouette.gdshader (sprint STYLISATION PIXEL-ART ⑤, conception §3.3)
// Ombre au sol en SILHOUETTE : l'image cuite de la plante, projetée au sol par la
// transformation du lot (PlantShadow), n'en garde que la FORME — chaque pixel opaque
// devient le ton d'ombre translucide vert-noir (`teinte`, jamais noir), les autres
// disparaissent. Le maillage des capsules (plantes sans image) passe par le même
// matériau : sans texture, Godot lui donne un blanc opaque → capsule pleine.
//
// 📖 Pédagogie : le seuil 0,5 sur l'alpha est celui de palette_indexee.gdshader
// (« t.a < 0.5 → transparent ») : la silhouette a exactement le contour de la plante.
// Une seule couleur par pixel : deux pixels d'UNE plante ne se superposent jamais
// (une image = un quad), seules deux ombres de plantes voisines se cumulent.

shader_type canvas_item;

uniform vec4 teinte = vec4(0.027, 0.063, 0.063, 0.2);

void fragment() {
	vec4 t = texelFetch(TEXTURE, ivec2(floor(UV * vec2(textureSize(TEXTURE, 0)))), 0);
	COLOR = vec4(teinte.rgb, teinte.a * step(0.5, t.a));
}
