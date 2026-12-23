#version 330 compatibility
// AXON Shaders: niebo, zaokrąglone krawędzie bloków, odbicia w wodzie
#include "/lib/settings.glsl"
#include "/lib/common.glsl"
#include "/lib/forward.glsl"

/*
const int colortex0Format = RGBA16F;
const int colortex1Format = RGBA16;
const int colortex3Format = RGBA16F;
const int colortex7Format = RGBA8;
const bool colortex0Clear = true;
const vec4 colortex0ClearColor = vec4(0.0, 0.0, 0.0, 0.0);
const bool colortex1Clear = true;
const vec4 colortex1ClearColor = vec4(0.0, 0.0, 0.0, 0.0);
const bool colortex7Clear = true;
const vec4 colortex7ClearColor = vec4(0.0, 0.0, 0.0, 0.0);
*/

uniform sampler2D colortex0;
uniform sampler2D colortex1;
uniform sampler2D depthtex0;
uniform sampler2D depthtex1;

in vec2 uv;
layout(location = 0) out vec4 outColor;
/* RENDERTARGETS: 3 */

vec3 viewFromDepth(vec2 p, float d) {
    vec4 v = gbufferProjectionInverse * vec4(vec3(p, d) * 2.0 - 1.0, 1.0);
    return v.xyz / v.w;
}
vec2 viewToScreen(vec3 v) {
    vec4 c = gbufferProjection * vec4(v, 1.0);
    return c.xy / c.w * 0.5 + 0.5;
}

#if WATER_REFLECTIONS > 0
// odbicie w przestrzeni ekranu; zwraca kolor i (w a) czy trafiło
vec4 ax_ssr(vec3 p, vec3 r) {
#if WATER_REFLECTIONS == 2
    const int STEPS = 40;
#else
    const int STEPS = 22;
#endif
    float jitter = ax_ign(gl_FragCoord.xy);
    float stepLen = 0.6 + length(p) * 0.06;
    vec3 pos = p + r * stepLen * jitter;
    for (int i = 0; i < STEPS; i++) {
        pos += r * stepLen;
        stepLen *= 1.18;
        if (pos.z > -near) break;
        vec2 s = viewToScreen(pos);
        if (any(lessThan(s, vec2(0.0))) || any(greaterThan(s, vec2(1.0)))) break;
        float d = texture(depthtex1, s).r;
        if (d >= 1.0) continue;
        vec3 hp = viewFromDepth(s, d);
        float diff = hp.z - pos.z;   // dodatnie: próbka za powierzchnią sceny
        if (diff > 0.0 && diff < stepLen * 2.5 + 0.5) {
            // dokładniej: kilka kroków bisekcji
            vec3 a = pos - r * stepLen, b = pos;
            for (int k = 0; k < 5; k++) {
                vec3 m = (a + b) * 0.5;
                vec2 ms = viewToScreen(m);
                vec3 mh = viewFromDepth(ms, texture(depthtex1, ms).r);
                if (mh.z - m.z > 0.0) b = m; else a = m;
            }
            vec2 hs = viewToScreen(b);
            vec2 edge = smoothstep(vec2(0.0), vec2(0.08), hs) * smoothstep(vec2(0.0), vec2(0.08), 1.0 - hs);
            return vec4(texture(colortex0, hs).rgb, edge.x * edge.y);
        }
    }
    return vec4(0.0);
}
#endif

void main() {
    vec4 c0 = texture(colortex0, uv);
    float d0 = texture(depthtex0, uv).r;
    float d1 = texture(depthtex1, uv).r;
    vec3 col = c0.rgb;

    if (d1 >= 1.0 && d0 >= 1.0) {
        // niebo pod przezroczystymi rzeczami (deszcz, cząsteczki)
        vec3 vp = viewFromDepth(uv, 1.0);
        vec3 dirW = normalize(mat3(gbufferModelViewInverse) * vp);
        vec3 sky = ax_sky(dirW, true);
        if (isEyeInWater == 1) sky = ax_fog(sky, normalize(vp) * 64.0);
        sky *= 1.0 - max(blindness, darknessFactor);
        col = c0.rgb + sky * (1.0 - clamp(c0.a, 0.0, 1.0));
        outColor = vec4(col, 1.0);
        return;
    }

    vec4 data = texture(colortex1, uv);
    int mat = int(data.a * 255.0 + 0.5);
    vec3 n = ax_decodeNormal(data.rg);
    vec3 p = viewFromDepth(uv, d0);

#ifdef ROUNDED_EDGES
    if (mat == MAT_BLOCK && d0 == d1 && -p.z < 48.0) {
        // Zaokrąglenie: normalna pochyla się ku sąsiedniej ścianie na wypukłych krawędziach,
        // a wklęsłe narożniki lekko ciemnieją. Kształt bloków się nie zmienia.
        float rad = EDGE_ROUNDNESS * gbufferProjection[1][1] * 0.5 * viewHeight / max(-p.z, 0.1);
        if (rad > 0.8) {
            rad = min(rad, 70.0);
            vec3 bent = n;
            float concave = 0.0;
            vec2 px = 1.0 / vec2(viewWidth, viewHeight);
            for (int i = 0; i < 4; i++) {
                vec2 dir = i == 0 ? vec2(1.0, 0.0) : (i == 1 ? vec2(-1.0, 0.0) : (i == 2 ? vec2(0.0, 1.0) : vec2(0.0, -1.0)));
                for (int k = 1; k <= 3; k++) {
                    float f = float(k) / 3.0;
                    vec2 s = uv + dir * rad * f * px;
                    float ds = texture(depthtex1, s).r;
                    vec3 ps = viewFromDepth(s, ds);
                    vec3 dp = ps - p;
                    float w = (1.0 - f * 0.55) * 0.55;
                    float off = dot(dp, n);
                    if (ds >= 1.0 || off < -EDGE_ROUNDNESS * 1.5) {
                        // brzeg sylwetki albo stopień w dół: ściana schowana za krawędzią
                        vec3 t = viewFromDepth(s, d0) - p;
                        t -= n * dot(t, n);
                        if (dot(t, t) > 1e-8) bent += normalize(t) * w;
                        break;
                    }
                    vec3 ns = ax_decodeNormal(texture(colortex1, s).rg);
                    if (dot(ns, n) < 0.7) {
                        if (off < 0.0) bent += ns * w;          // wypukła krawędź
                        else concave += w;                       // wklęsły narożnik
                        break;
                    }
                }
            }
            bent = normalize(bent);
            vec3 L = normalize(shadowLightPosition);
            vec3 upV = normalize(gbufferModelView[1].xyz);
            float sunI = data.b * ax_luma(ax_lightColor());
            float ambI = ax_luma(ax_skyAmbient()) + 0.05;
            float before = ambI * (0.70 + 0.30 * dot(n, upV)) + sunI * max(dot(n, L), 0.0);
            float after = ambI * (0.70 + 0.30 * dot(bent, upV)) + sunI * max(dot(bent, L), 0.0);
            float ratio = clamp(after / max(before, 1e-4), 0.55, 1.8);
            float fade = 1.0 - smoothstep(32.0, 48.0, -p.z);
            col *= mix(1.0, ratio, fade);
#ifdef EDGE_SHADING
            col *= 1.0 - clamp(concave, 0.0, 1.2) * 0.22 * fade;
#endif
        }
    }
#endif

    if (mat == MAT_WATER && isEyeInWater == 0) {
        vec3 V = normalize(p);
        vec3 r = reflect(V, n);
        float fres = clamp(0.02 + 0.98 * pow(1.0 - max(dot(n, -V), 0.0), 5.0), 0.0, 1.0);
        vec3 rW = mat3(gbufferModelViewInverse) * r;
        rW.y = abs(rW.y);
        float skyL = smoothstep(0.3, 0.9, data.b);
        vec3 refl = ax_sky(normalize(rW), false) * skyL + ax_skyAmbient() * 0.05 * (1.0 - skyL);
#if WATER_REFLECTIONS > 0
        vec4 ssr = ax_ssr(p, r);
        refl = mix(refl, ssr.rgb, ssr.a);
#endif
        col = mix(col, refl, fres * 0.95);
    }

    outColor = vec4(col, 1.0);
}
