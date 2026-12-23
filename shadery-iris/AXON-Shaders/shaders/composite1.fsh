#version 330 compatibility
// AXON Shaders: promienie słońca (godrays)
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D colortex3;
uniform sampler2D depthtex1;

in vec2 uv;
layout(location = 0) out vec4 outColor;
/* RENDERTARGETS: 0 */

void main() {
    vec3 col = texture(colortex3, uv).rgb;
#if GODRAYS > 0
    if (hasSkylight && isEyeInWater == 0) {
        vec4 sc = gbufferProjection * vec4(shadowLightPosition, 1.0);
        if (sc.w > 0.0) {
            vec2 ss = sc.xy / sc.w * 0.5 + 0.5;
#if GODRAYS >= 3
            const int N = 48;
#elif GODRAYS == 2
            const int N = 32;
#else
            const int N = 16;
#endif
            vec2 delta = (ss - uv) / float(N) * 0.9;
            vec2 p = uv + delta * ax_ign(gl_FragCoord.xy);
            float acc = 0.0;
            for (int i = 0; i < N; i++) {
                vec2 q = clamp(p, 0.0, 1.0);
                acc += texture(depthtex1, q).r >= 1.0 ? 1.0 : 0.0;
                p += delta;
            }
            acc /= float(N);
            vec2 asp = vec2(viewWidth / viewHeight, 1.0);
            float fall = exp(-length((uv - ss) * asp) * 2.2);
            float sunH = ax_sunDirWorld().y;
            float eyeSky = eyeBrightnessSmooth.y / 240.0;
            vec3 rc = ax_lightColor() * vec3(1.0, 0.85, 0.65) * 0.10 * GODRAYS_STRENGTH;
            rc *= 1.0 + 1.5 * (1.0 - smoothstep(0.05, 0.4, abs(sunH)));   // mocniej przy wschodzie i zachodzie
            col += rc * acc * fall * eyeSky * (1.0 - rainStrength);
        }
    }
#endif
    outColor = vec4(col, 1.0);
}
