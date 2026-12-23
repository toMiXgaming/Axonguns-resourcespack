// ===================================================================== AXON Shaders: cieniowanie powierzchni
// Materiały w colortex1.a (id / 255):
#define MAT_NONE 0
#define MAT_BLOCK 1      // zwykły blok: zaokrąglane krawędzie
#define MAT_PLANT 2      // rośliny, liście
#define MAT_WATER 3
#define MAT_GLASS 4
#define MAT_ENTITY 5
#define MAT_HAND 6
#define MAT_EMISSIVE 7

// albedo w przestrzeni liniowej; zwraca kolor HDR i dane do composite
vec3 ax_shade(vec3 albedo, vec3 n, vec2 lm, vec3 vPos, int mat, float emissive, out float sunVis) {
    float sss = mat == MAT_PLANT ? 1.0 : 0.0;
    vec3 c = ax_lighting(albedo, n, lm, vPos, sss, sunVis);
    // mokre powierzchnie w deszczu: ciemniejsze
    if (wetness > 0.0 && mat != MAT_WATER) c *= 1.0 - 0.25 * wetness * smoothstep(0.85, 0.95, lm.y);
    c += albedo * emissive * 3.5 * BLOCKLIGHT_BRIGHTNESS;
    return ax_fog(c, vPos);
}

vec4 ax_packData(vec3 n, float b, int mat) {
    return vec4(ax_encodeNormal(n), b, float(mat) / 255.0);
}
