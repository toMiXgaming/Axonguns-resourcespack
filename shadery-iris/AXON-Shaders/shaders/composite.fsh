#version 330 compatibility
// AXON Shaders: niebo, zaokrąglone krawędzie bloków, odbicia w wodzie
#include "/lib/settings.glsl"
#include "/lib/common.glsl"
#include "/lib/forward.glsl"

/*
const int colortex0Format = RGBA16F;
const int colortex1Format = RGBA16;
const int colortex2Format = RGBA8;
const int colortex3Format = RGBA16F;
const bool colortex2Clear = true;
const vec4 colortex2ClearColor = vec4(0.0, 0.0, 0.0, 0.0);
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
uniform sampler2D colortex2;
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
#if WATER_REFLECTIONS >= 3
    const int STEPS = 64;
#elif WATER_REFLECTIONS == 2
    const int STEPS = 40;
#else
    const int STEPS = 22;
#endif
    float jitter = ax_ign(gl_FragCoord.xy);
    float stepLen = 0.6 + length(p) * 0.06;
    vec3 pos = p + r * stepLen * jitter;
#if WATER_REFLECTIONS >= 3
    const float GROW = 1.11;
#else
    const float GROW = 1.18;
#endif
    for (int i = 0; i < STEPS; i++) {
        pos += r * stepLen;
        stepLen *= GROW;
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

#if SSAO > 0
// cień w zakamarkach: półkula wokół normalnej, porównanie z głębią sceny
float ax_ssao(vec3 p, vec3 n) {
#if SSAO >= 3
    const int N = 20;
#elif SSAO == 2
    const int N = 12;
#else
    const int N = 8;
#endif
    float rnd = ax_ign(gl_FragCoord.xy);
    vec3 t = normalize(cross(n, abs(n.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0)));
    vec3 b = cross(n, t);
    float radius = 0.65;
    float occ = 0.0;
    for (int i = 0; i < N; i++) {
        float fi = (float(i) + rnd) / float(N);
        float a = float(i) * 2.39996323 + rnd * 6.2831853;
        float r = sqrt(fi);
        vec3 h = (t * cos(a) * r + b * sin(a) * r + n * sqrt(max(1.0 - r * r, 0.0))) * radius * mix(0.25, 1.0, fi);
        vec3 sp = p + h;
        vec2 s = viewToScreen(sp);
        if (any(lessThan(s, vec2(0.0))) || any(greaterThan(s, vec2(1.0)))) continue;
        float d = texture(depthtex1, s).r;
        vec3 sc = viewFromDepth(s, d);
        float diff = sc.z - sp.z;   // dodatnie: geometria przed próbką
        occ += step(0.03, diff) * smoothstep(radius * 2.0, 0.0, diff);
    }
    return 1.0 - occ / float(N);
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

#if SSAO > 0
    if ((mat == MAT_BLOCK || mat == MAT_PLANT || mat == MAT_ENTITY || mat == MAT_EMISSIVE) && d0 == d1 && -p.z < 64.0) {
        float ao = ax_ssao(p, n);
        // w pełnym słońcu słabiej, w cieniu i w środku mocniej
        float k = SSAO_STRENGTH * (1.0 - data.b * 0.55) * (1.0 - smoothstep(40.0, 64.0, -p.z));
        col *= mix(1.0, ao * ao, clamp(k, 0.0, 1.0));
    }
#endif

#ifdef CLOUD_SHADOWS
    if (hasSkylight && data.b > 0.01 && mat != MAT_WATER && mat != MAT_HAND && d0 == d1 && isEyeInWater == 0) {
        // cienie chmur: plamy cienia przesuwają się po ziemi razem z wiatrem
        vec3 sunW = normalize(mat3(gbufferModelViewInverse) * shadowLightPosition);
        if (sunW.y > 0.05) {
            vec3 wp = (gbufferModelViewInverse * vec4(p, 1.0)).xyz + cameraPosition;
            vec2 cp = wp.xz + sunW.xz / sunW.y * (230.0 - wp.y);
            float cn = ax_fbm(cp * 0.0045 + vec2(frameTimeCounter * 0.010, frameTimeCounter * 0.004), 3);
            float cover = mix(0.54, 0.30, rainStrength);
            float shade = smoothstep(cover - 0.02, cover + 0.22, cn) * (1.0 - rainStrength * 0.8);
            col *= 1.0 - 0.42 * shade * data.b * smoothstep(0.05, 0.25, sunW.y);
        }
    }
#endif

#ifdef WET_SURFACES
    if (wetness > 0.01 && mat == MAT_BLOCK && d0 == d1 && isEyeInWater == 0) {
        vec3 upV = normalize(gbufferModelView[1].xyz);
        float skyL = texture(colortex2, uv).g;
        float upF = smoothstep(0.85, 0.98, dot(n, upV));
        if (upF > 0.0 && skyL > 0.8) {
            vec3 wp = (gbufferModelViewInverse * vec4(p, 1.0)).xyz + cameraPosition;
            // kałuże w zagłębieniach szumu, reszta tylko lekko mokra
            float pud = smoothstep(0.48, 0.60, ax_fbm(wp.xz * 0.18, 3)) * upF * wetness * smoothstep(0.8, 0.95, skyL);
            float wet = max(pud, 0.25 * wetness * upF);
            col *= 1.0 - 0.35 * pud;
            vec3 V = normalize(p);
            // drobne zmarszczki od kropli deszczu
            vec2 rip = vec2(ax_noise(wp.xz * 6.0 + frameTimeCounter * 3.0), ax_noise(wp.xz * 6.0 - frameTimeCounter * 2.7)) - 0.5;
            vec3 pn = normalize(n + (gbufferModelView * vec4(rip.x, 0.0, rip.y, 0.0)).xyz * 0.06 * rainStrength);
            vec3 r = reflect(V, pn);
            float fres = clamp(0.03 + 0.97 * pow(1.0 - max(dot(pn, -V), 0.0), 5.0), 0.0, 1.0);
            vec3 rW = mat3(gbufferModelViewInverse) * r;
            vec3 refl = ax_sky(normalize(vec3(rW.x, abs(rW.y), rW.z)), false);
#if WATER_REFLECTIONS > 0
            if (pud > 0.05) {
                vec4 ssr = ax_ssr(p, r);
                refl = mix(refl, ssr.rgb, ssr.a);
            }
#endif
            col = mix(col, refl, fres * wet * 0.9);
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
#ifdef WATER_PLUS
        {
            vec3 pf = viewFromDepth(uv, d1);
            float thick = d1 >= 1.0 ? 64.0 : max(length(pf) - length(p), 0.0);
            // załamanie: dno pod falującą wodą lekko się przesuwa (tylko gdy obok też jest woda)
            vec2 ro = n.xy * 0.035 * clamp(thick * 0.3, 0.0, 1.0) / max(-p.z * 0.08 + 1.0, 1.0);
            if (int(texture(colortex1, uv + ro).a * 255.0 + 0.5) == MAT_WATER) col = texture(colortex0, uv + ro).rgb;
            // głęboka woda ciemnieje i robi się turkusowa, płytka zostaje przejrzysta
            vec3 deep = vec3(0.010, 0.045, 0.055) * (ax_skyAmbient() * 1.5 + ax_lightColor() * 0.12) * (0.25 + 0.75 * data.b);
            col = mix(col, deep, (1.0 - exp(-thick * 0.18)) * 0.75);
            // piana przy brzegu
            vec3 wpw = (gbufferModelViewInverse * vec4(p, 1.0)).xyz + cameraPosition;
            float fn = ax_noise(wpw.xz * 3.0 + frameTimeCounter * vec2(0.35, 0.22)) * 0.6 + ax_noise(wpw.xz * 7.0 - frameTimeCounter * 0.5) * 0.4;
            float foam = (1.0 - smoothstep(0.0, 0.45, thick)) * smoothstep(0.35, 0.65, fn + (0.45 - thick));
            col = mix(col, vec3(0.85, 0.88, 0.86) * (ax_skyAmbient() * 1.4 + ax_lightColor() * 0.5) * (0.3 + 0.7 * data.b), foam * 0.55);
            // iskry słońca na falach
            vec3 L = normalize(shadowLightPosition);
            float glint = step(0.93, ax_noise(wpw.xz * 14.0 + frameTimeCounter * vec2(1.3, -0.9)))
                        * pow(max(dot(r, L), 0.0), 60.0) * smoothstep(0.6, 0.9, data.b);
            col += ax_lightColor() * glint * 6.0 * (1.0 - rainStrength);
        }
#endif
#if WATER_REFLECTIONS > 0
        vec4 ssr = ax_ssr(p, r);
        refl = mix(refl, ssr.rgb, ssr.a);
#endif
        col = mix(col, refl, fres * 0.95);
    }

    outColor = vec4(col, 1.0);
}
