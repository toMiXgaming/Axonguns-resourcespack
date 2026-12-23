#version 330 compatibility
// AXON Shaders: mapa cieni (zniekształcona, rośliny falują jak w świecie)
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

in vec4 mc_Entity;
in vec2 mc_midTexCoord;

out vec2 texcoord;
out vec4 glcolor;

void main() {
    texcoord = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    glcolor = gl_Color;
    int id = int(mc_Entity.x + 0.5);
    vec4 vp = gl_ModelViewMatrix * gl_Vertex;

#if defined WAVING_PLANTS || defined WAVING_LEAVES
    if (id >= 10001 && id <= 10012 && id != 10003) {
        vec3 pp = (shadowModelViewInverse * vp).xyz;
        vec3 wp = pp + cameraPosition;
        bool top = gl_MultiTexCoord0.t < mc_midTexCoord.t;
        float s = 0.0;
#ifdef WAVING_PLANTS
        if ((id == 10001 || id == 10012) && top) s = 0.10;
        if (id == 10011) s = top ? 0.16 : 0.10;
#endif
#ifdef WAVING_LEAVES
        if (id == 10002) s = 0.035;
#endif
        if (s > 0.0) {
            float t = frameTimeCounter * 1.6;
            float gust = (0.6 + 0.4 * sin(t * 0.37 + wp.x * 0.05 + wp.z * 0.03)) * (1.0 + rainStrength * 1.2);
            vec3 o = vec3(sin(t * 1.3 + wp.x * 0.8 + wp.z * 0.4) * 0.6 + sin(t * 2.7 + wp.z * 1.3) * 0.25, 0.0,
                          sin(t * 1.1 + wp.z * 0.7 + wp.x * 0.5) * 0.5 + sin(t * 3.1 + wp.x * 1.7) * 0.2);
            pp += o * s * gust * WIND_STRENGTH;
            vp = shadowModelView * vec4(pp, 1.0);
        }
    }
#endif

    gl_Position = gl_ProjectionMatrix * vp;
    gl_Position.xy = ax_distort(gl_Position.xy);
    gl_Position.z *= 0.2;
    // woda nie rzuca cienia
    if (id == 10003 || axonOpen) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}
