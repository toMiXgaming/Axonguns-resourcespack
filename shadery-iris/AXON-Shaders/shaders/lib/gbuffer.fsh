// ===================================================================== AXON Shaders: wspólny shader fragmentów

#define AX_USE_SHADOWS
#include "/lib/settings.glsl"
#include "/lib/common.glsl"
#include "/lib/forward.glsl"

uniform sampler2D gtexture;
uniform vec4 entityColor;

in vec2 texcoord;
in vec2 lmcoord;
in vec4 glcolor;
in vec3 viewPos;
in vec3 normalView;
flat in int blockId;
#ifdef G_ENTITIES
flat in vec4 axGsA;
flat in vec4 axGsB;
in vec2 axGsP;
flat in int axGsMode;
float GameTime;
#include "/lib/axon/gs_f.glsl"
#endif

layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outData;
layout(location = 2) out vec4 outLight;   // lightmap (blok, niebo) do composite
#ifdef G_ENTITIES
layout(location = 3) out vec4 outAxon;    // ikonki przedmiotów w pełnym oknie AXON
#endif

#if defined G_WEATHER || defined G_GLINT || defined G_DAMAGE || defined G_BASIC || defined G_TEXTURED || defined G_EMISSIVE
/* RENDERTARGETS: 0 */
#elif defined G_ENTITIES
/* RENDERTARGETS: 0,1,2,7 */
#else
/* RENDERTARGETS: 0,1,2 */
#endif

#ifdef G_WATER
float ax_waterHeight(vec2 p) {
    float t = frameTimeCounter;
    float h = 0.0;
    h += sin(dot(p, vec2(0.80, 0.60)) * 1.3 + t * 1.6) * 0.30;
    h += sin(dot(p, vec2(-0.55, 0.83)) * 2.1 + t * 2.1) * 0.18;
    h += (ax_noise(p * 1.7 + t * vec2(0.6, 0.3)) - 0.5) * 0.45;
    h += (ax_noise(p * 4.3 - t * vec2(0.3, 0.8)) - 0.5) * 0.18;
    return h;
}
vec3 ax_waterNormal(vec3 wp, vec3 nView) {
    vec3 nW = mat3(gbufferModelViewInverse) * nView;
    if (nW.y < 0.5) return nView;   // ściany wodospadu bez fal
    vec2 p = wp.xz;
    float e = 0.08;
    float h0 = ax_waterHeight(p);
    float hx = ax_waterHeight(p + vec2(e, 0.0));
    float hz = ax_waterHeight(p + vec2(0.0, e));
    float s = 0.12 * WATER_WAVES;
    vec3 n = normalize(vec3(-(hx - h0) / e * s, 1.0, -(hz - h0) / e * s));
    return normalize(mat3(gbufferModelView) * n);
}
#endif

void main() {
#if defined G_SKY || defined G_CLOUDS
    discard;
#else

#ifdef G_ENTITIES
    if (axGsMode != 0) {
        // okno AXON: ikonka/broń (kolor i światło z paczki) albo linia menu akcesoriów
        outColor = vec4(0.0);
        outData = vec4(0.0);
        outLight = vec4(0.0);
        if (axGsMode == 2) {
            GameTime = float(worldTime) / 24000.0;
            axonGsA = axGsA;
            axonGsB = axGsB;
            axonGsP = axGsP;
            outAxon = axonGsLink();
            if (outAxon.a < 0.004) discard;
            return;
        }
        outAxon = texture(gtexture, texcoord) * glcolor;
        if (outAxon.a < 0.1) discard;
        return;
    }
#endif
#ifdef G_BASIC
    vec4 albedo = glcolor;
#else
    vec4 albedo = texture(gtexture, texcoord) * glcolor;
#endif

#if defined G_WATER || defined G_WEATHER || defined G_TEXTURED || defined G_GLINT || defined G_BASIC
    if (albedo.a < 0.004) discard;
#else
    if (albedo.a < 0.1) discard;
#endif

#ifdef G_DAMAGE
    outColor = albedo;   // rysa niszczenia: mnożenie przez kolor (blend z vanilli)
    return;
#endif
#ifdef G_GLINT
    outColor = vec4(pow(albedo.rgb, vec3(2.2)) * 1.5, albedo.a);
    return;
#endif

    vec3 lin = pow(albedo.rgb, vec3(2.2));
#ifdef G_ENTITIES
    lin = mix(lin, pow(entityColor.rgb, vec3(2.2)), entityColor.a);
    outAxon = vec4(0.0);
    if (axonOpen) {
        // pełne okno AXON: ikonka przedmiotu idzie na warstwę okna, świat jest zasłonięty
        outColor = vec4(0.0);
        outData = vec4(0.0);
        outLight = vec4(0.0);
        outAxon = vec4(ax_uiItemShade(albedo.rgb, normalize(normalView)), 1.0);
        return;
    }
#endif

    vec3 n = normalize(normalView);
    if (!gl_FrontFacing) n = -n;
    float sunVis = 0.0;
    int mat = MAT_BLOCK;
    float emissive = 0.0;

#if defined G_EMISSIVE
    outColor = vec4(ax_fog(lin * 3.0, viewPos), albedo.a);
    return;
#elif defined G_BASIC
    outColor = vec4(ax_fog(lin, viewPos), albedo.a);
    return;
#elif defined G_WEATHER
    vec3 wc = lin * (ax_skyAmbient() * 1.5 + ax_lightColor() * 0.15) * (0.3 + 0.7 * lmcoord.y);
    outColor = vec4(wc, albedo.a * 0.55);
    return;
#elif defined G_TEXTURED
    // cząsteczki: bez kierunku światła
    vec3 pc = lin * (ax_lightColor() * 0.35 * smoothstep(0.8, 0.95, lmcoord.y) + ax_skyAmbient() * lmcoord.y * lmcoord.y
                     + vec3(1.0, 0.6, 0.3) * pow(lmcoord.x, 3.0) * 1.4 * BLOCKLIGHT_BRIGHTNESS + 0.012);
    // świecące cząsteczki (ogień, iskry, flashbang): jasne piksele świecą
    float glow = smoothstep(0.55, 0.95, ax_luma(albedo.rgb)) * step(0.5, lmcoord.x);
    pc += lin * glow * 3.0;
    outColor = vec4(ax_fog(pc, viewPos), albedo.a);
    return;
#else

#if defined G_TERRAIN
    if (blockId == 10001 || blockId == 10002 || blockId == 10011 || blockId == 10012) mat = MAT_PLANT;
    if (blockId == 10004 || blockId == 10005) {
        emissive = blockId == 10005 ? 1.0 : smoothstep(0.35, 0.85, ax_luma(albedo.rgb));
        mat = MAT_EMISSIVE;
    }
#elif defined G_ENTITIES
    mat = MAT_ENTITY;
#elif defined G_HAND
    mat = MAT_HAND;
#endif

#ifdef G_WATER
    if (blockId == 10003) {
        vec3 wp = (gbufferModelViewInverse * vec4(viewPos, 1.0)).xyz + cameraPosition;
        vec3 wn = ax_waterNormal(wp, n);
        vec3 V = normalize(viewPos);
        // kolor biomu z vanilli, przyciemniony; reszta to odbicie (composite)
        vec3 tint = pow(glcolor.rgb, vec3(2.2));
        vec3 body = tint * vec3(0.10, 0.22, 0.24) * (ax_skyAmbient() * lmcoord.y + ax_lightColor() * 0.15 + 0.02);
        float sv;
        vec3 dummy = ax_lighting(vec3(0.0), wn, lmcoord, viewPos, 0.0, sv);
        vec3 spec = ax_lightColor() * ax_specular(wn, V, 0.10) * sv * 0.9;
        vec3 wc = ax_fog(body + spec, viewPos);
        outColor = vec4(wc, WATER_ALPHA);
        outData = ax_packData(wn, lmcoord.y, MAT_WATER);
        outLight = vec4(lmcoord, 0.0, 1.0);
        return;
    }
    mat = MAT_GLASS;
#endif

    vec3 c = ax_shade(lin, n, lmcoord, viewPos, mat, emissive, sunVis);
    outColor = vec4(c, albedo.a);
    outData = ax_packData(n, sunVis, mat);
    outLight = vec4(lmcoord, 0.0, 1.0);
#endif
#endif
}
