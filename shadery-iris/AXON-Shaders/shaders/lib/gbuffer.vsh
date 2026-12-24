// ===================================================================== AXON Shaders: wspólny shader wierzchołków
// Program definiuje jedno z: G_TERRAIN G_WATER G_ENTITIES G_HAND G_BASIC G_TEXTURED G_SKY G_CLOUDS
// G_WEATHER G_EMISSIVE G_GLINT G_DAMAGE

#include "/lib/settings.glsl"
#include "/lib/common.glsl"

in vec4 mc_Entity;
in vec2 mc_midTexCoord;

out vec2 texcoord;
out vec2 lmcoord;
out vec4 glcolor;
out vec3 viewPos;
out vec3 normalView;
flat out int blockId;

#ifdef G_ENTITIES
// ikonki, broń i linie okien AXON (ItemDisplay w oku gracza): logika paczki z axon_gs_item.glsl
flat out vec4 axGsA;
flat out vec4 axGsB;
out vec2 axGsP;
flat out int axGsMode;
vec3 Position;
vec4 Color;
ivec2 UV2;
vec3 Normal;
float GameTime;
vec4 vertexColor;
#define ModelViewMat gl_ModelViewMatrix
#include "/lib/axon/gs_v.glsl"
#endif

#if defined G_TERRAIN && (defined WAVING_PLANTS || defined WAVING_LEAVES)
vec3 ax_wind(vec3 wp, float strength) {
    float t = frameTimeCounter * 1.6;
    float gust = 0.6 + 0.4 * sin(t * 0.37 + wp.x * 0.05 + wp.z * 0.03);
    gust *= 1.0 + rainStrength * 1.2;
    vec3 o;
    o.x = sin(t * 1.3 + wp.x * 0.8 + wp.z * 0.4) * 0.6 + sin(t * 2.7 + wp.z * 1.3) * 0.25;
    o.z = sin(t * 1.1 + wp.z * 0.7 + wp.x * 0.5) * 0.5 + sin(t * 3.1 + wp.x * 1.7) * 0.2;
    o.y = 0.0;
    return o * strength * gust * WIND_STRENGTH;
}
#endif

void main() {
    texcoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    lmcoord = ax_lm((gl_TextureMatrix[1] * gl_MultiTexCoord1).xy);
    glcolor = gl_Color;
    blockId = int(mc_Entity.x + 0.5);

    vec4 vp = gl_ModelViewMatrix * gl_Vertex;

#if defined G_TERRAIN && (defined WAVING_PLANTS || defined WAVING_LEAVES)
    if (blockId >= 10001 && blockId <= 10012 && blockId != 10003) {
        vec3 wp = (gbufferModelViewInverse * vp).xyz + cameraPosition;
        bool top = gl_MultiTexCoord0.t < mc_midTexCoord.t;
        float s = 0.0;
#ifdef WAVING_PLANTS
        if ((blockId == 10001 || blockId == 10012) && top) s = 0.10;
        if (blockId == 10011) s = top ? 0.16 : 0.10;
#endif
#ifdef WAVING_LEAVES
        if (blockId == 10002) s = 0.035;
#endif
        s *= smoothstep(0.2, 0.7, lmcoord.y);   // pod dachem bez wiatru
        if (s > 0.0) vp.xyz += mat3(gbufferModelView) * ax_wind(wp, s);
    }
#endif

    viewPos = vp.xyz;
    normalView = normalize(gl_NormalMatrix * gl_Normal);
    gl_Position = gl_ProjectionMatrix * vp;

#if defined G_SKY || defined G_CLOUDS
    gl_Position = vec4(2.0, 2.0, 2.0, 1.0);   // niebo i chmury rysuje composite
#endif
#ifdef G_ENTITIES
    axGsMode = 0;
    axGsA = vec4(0.0);
    axGsB = vec4(0.0);
    axGsP = vec2(0.0);
    Position = gl_Vertex.xyz;
    Color = gl_Color;
    UV2 = ivec2(gl_MultiTexCoord1.xy + 0.5);
    Normal = gl_Normal;
    GameTime = float(worldTime) / 24000.0;
    vertexColor = gl_Color;
    if (axonGsItem(gl_ProjectionMatrix)) {
        axGsMode = axonGsA.x > 0.5 ? 2 : 1;
        glcolor = vertexColor;
        axGsA = axonGsA;
        axGsB = axonGsB;
        axGsP = axonGsP;
        return;
    }
    // pełne okno AXON: przedmioty-ikonki stoją tuż przed kamerą, zostają (rysowane na warstwie okna)
    if (axonOpen && length(vp.xyz) > AX_UI_RANGE) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
#else
    if (axonOpen) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
#endif
}
