#version 330 compatibility
// AXON Shaders: promienie słońca (godrays)
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

uniform sampler2D colortex3;
uniform sampler2D depthtex1;
#if VOLUMETRIC_LIGHT > 0 || defined AMBIENT_PARTICLES
uniform sampler2D depthtex0;
#endif
#if VOLUMETRIC_LIGHT > 0
uniform sampler2DShadow shadowtex0;

// Światło wolumetryczne: marsz od kamery przez mapę cieni; widać snopy światła między drzewami,
// w porannej mgle i z otworów jaskiń. Zastępuje promienie z ekranu.
vec3 ax_volumetric(vec2 tc) {
    float d = texture(depthtex0, tc).r;
    vec4 vp = gbufferProjectionInverse * vec4(vec3(tc, d) * 2.0 - 1.0, 1.0);
    vec3 v = vp.xyz / vp.w;
    vec3 pw = mat3(gbufferModelViewInverse) * v;
    float dist = length(pw);
    vec3 dirW = pw / max(dist, 1e-4);
    float maxD = min(dist, shadowDistance * 0.92);
#if VOLUMETRIC_LIGHT >= 2
    const int N = 16;
#else
    const int N = 10;
#endif
    // kroki gęściej przy kamerze
    vec3 lightW = normalize(mat3(gbufferModelViewInverse) * shadowLightPosition);
    float cosT = dot(dirW, lightW);
    float phase = 0.05 + 0.9 * pow(max(cosT, 0.0), 6.0) + 0.6 * pow(max(cosT, 0.0), 40.0);
    float sunH = ax_sunDirWorld().y;
    float golden = 1.0 - smoothstep(0.05, 0.40, abs(sunH));
    float dens = (0.0025 + 0.005 * golden + 0.006 * rainStrength) * FOG_DENSITY;
    vec4 s0 = shadowProjection * (shadowModelView * vec4(gbufferModelViewInverse[3].xyz, 1.0));
    vec4 s1 = shadowProjection * (shadowModelView * vec4(gbufferModelViewInverse[3].xyz + dirW * maxD, 1.0));
    float j = ax_ign(gl_FragCoord.xy);
    float acc = 0.0;
    float prevT = 0.0;
    for (int i = 0; i < N; i++) {
        float f = (float(i) + j) / float(N);
        f *= f;
        vec4 sp = mix(s0, s1, f);
        float df = length(sp.xy) * 0.85 + 0.15;
        vec3 s = vec3(sp.xy / df, sp.z * 0.2) * 0.5 + 0.5;
        float t = f * maxD;
        float lit = texture(shadowtex0, vec3(s.xy, s.z - 0.0002));
        acc += lit * (t - prevT) * exp(-dens * t);
        prevT = t;
    }
    // za zasięgiem mapy cieni: oświetlone
    if (dist > maxD) acc += (exp(-dens * maxD) - exp(-dens * min(dist, far))) / max(dens, 1e-5) * 0.6;
    float eyeSky = eyeBrightnessSmooth.y / 240.0;
    vec3 lc = ax_lightColor() * vec3(1.0, 0.90, 0.75);
    // niebo ma już własne rozpraszanie: tam słabiej
    float skyK = d >= 1.0 ? 0.35 : 1.0;
    return lc * acc * dens * phase * VL_STRENGTH * 0.55 * skyK * mix(0.15, 1.0, eyeSky);
}
#endif

in vec2 uv;
layout(location = 0) out vec4 outColor;
/* RENDERTARGETS: 0 */

#ifdef AMBIENT_PARTICLES
// Cząsteczki w powietrzu (prawdziwe 3D, przy kamerze): kurz i pyłki z wiatrem w dzień, świetliki w nocy,
// żar w Netherze i gorących biomach, lodowy pył na mrozie, zawiesina pod wodą.
vec3 ax_particles(vec2 tc) {
    float d = texture(depthtex0, tc).r;
    vec4 vp = gbufferProjectionInverse * vec4(vec3(tc, d) * 2.0 - 1.0, 1.0);
    vec3 pw = mat3(gbufferModelViewInverse) * (vp.xyz / vp.w);
    float sceneD = d >= 1.0 ? 1e4 : length(pw);
    vec3 dirW = normalize(pw);
    vec3 cam = cameraPosition + gbufferModelViewInverse[3].xyz;
    float t = frameTimeCounter;
    float dayF = ax_dayFactor();
    float eyeSky = eyeBrightnessSmooth.y / 240.0;
    vec3 sunW = ax_sunDirWorld();

    // rodzaj i kolor cząsteczek
    int kind;                 // 0 kurz, 1 świetliki, 2 żar, 3 lodowy pył, 4 woda
    float dens;
    if (isEyeInWater == 1)           { kind = 4; dens = 0.35; }
    else if (!hasSkylight)           { kind = 2; dens = temperature > 1.5 ? 0.30 : 0.0; }
    else if (temperature > 1.6)      { kind = 2; dens = 0.06 * dayF; }
    else if (temperature < 0.15)     { kind = 3; dens = 0.28 * (1.0 - rainStrength); }
    else if (dayF > 0.3)             { kind = 0; dens = 0.45 * (1.0 - rainStrength) * eyeSky; }
    else                             { kind = 1; dens = 0.10 * (1.0 - rainStrength) * smoothstep(0.3, 0.8, eyeSky) * smoothstep(0.3, 1.2, temperature); }
    dens *= 1.0 - ax_raid() * 0.5;
    if (dens <= 0.0) return vec3(0.0);

    // wiatr: kierunek obraca się powoli, porywy
    float wa = t * 0.013;
    vec3 wind = vec3(cos(wa), 0.0, sin(wa)) * (0.5 + 0.4 * sin(t * 0.21)) * (1.0 + rainStrength * 2.0);
    const float CS = 1.7;
    vec3 acc = vec3(0.0);
    for (int k = 0; k < 14; k++) {
        float tr = 0.8 + float(k) * 1.05;
        if (tr > sceneD) break;
        vec3 cell = floor((cam + dirW * tr) / CS);
        float h = ax_hash13(cell + 17.0);
        if (h > dens) continue;
        vec3 seed = vec3(ax_hash13(cell + 1.3), ax_hash13(cell + 5.1), ax_hash13(cell + 9.7));
        vec3 drift;
        if (kind == 2)      drift = vec3(sin(t * 0.9 + h * 40.0) * 0.15, t * 0.55, cos(t * 0.7 + h * 30.0) * 0.15);
        else if (kind == 1) drift = vec3(sin(t * 0.6 + h * 50.0), sin(t * 0.9 + h * 20.0) * 0.6, cos(t * 0.5 + h * 70.0)) * 0.35;
        else if (kind == 4) drift = vec3(sin(t * 0.3 + h * 50.0), -t * 0.04, cos(t * 0.25 + h * 20.0)) * 0.3;
        else                drift = wind * t * 0.35 + vec3(sin(t * 0.8 + h * 60.0) * 0.12, sin(t * 0.5 + h * 25.0) * 0.10 - t * 0.02, cos(t * 0.7 + h * 33.0) * 0.12);
        vec3 pp = (cell + 0.2 + 0.6 * fract(seed + drift / CS)) * CS;
        vec3 rel = pp - cam;
        float along = dot(rel, dirW);
        if (along < 0.3 || along > sceneD) continue;
        float perp = length(rel - dirW * along);
        float r = (kind == 1 ? 0.020 : (kind == 2 ? 0.014 : 0.012)) * (0.6 + 0.8 * seed.x) * (1.0 + along * 0.04);
        float core = smoothstep(r, r * 0.3, perp);
        float halo = exp(-perp / (r * 2.5)) * 0.25;
        float near = smoothstep(0.3, 1.2, along) * (1.0 - smoothstep(9.0, 15.0, along));
        vec3 c;
        if (kind == 0) {
            // kurz świeci tylko pod światło
            float ph = pow(max(dot(dirW, sunW), 0.0), 4.0) * 3.0 + 0.25;
            c = ax_lightColor() * vec3(1.0, 0.85, 0.6) * ph * 0.5;
        } else if (kind == 1) {
            float blink = smoothstep(0.2, 0.9, sin(t * (1.5 + seed.y) + h * 90.0) * 0.5 + 0.5);
            c = vec3(0.75, 1.0, 0.25) * blink * 1.6;
            halo *= 2.5;
        } else if (kind == 2) {
            c = vec3(1.0, 0.38, 0.08) * (0.8 + 0.6 * sin(t * 6.0 + h * 50.0)) * 1.4;
            halo *= 2.0;
        } else if (kind == 3) {
            float tw = pow(max(sin(t * 3.0 + h * 80.0), 0.0), 8.0);
            c = (ax_lightColor() * 0.6 + ax_skyAmbient()) * vec3(0.85, 0.92, 1.0) * (0.2 + 2.0 * tw);
        } else {
            c = (ax_skyAmbient() + ax_lightColor() * 0.2) * vec3(0.6, 0.85, 0.8) * 0.5;
        }
        acc += c * (core + halo) * near;
    }
    return acc;
}
#endif

void main() {
    vec3 col = texture(colortex3, uv).rgb;
#if VOLUMETRIC_LIGHT > 0
    if (hasSkylight && isEyeInWater == 0) col += ax_volumetric(uv);
#endif
#ifdef AMBIENT_PARTICLES
    if (!axonOpen) col += ax_particles(uv);
#endif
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
            vec2 asp = vec2(viewWidth / viewHeight, 1.0);
            float fall = exp(-length((uv - ss) * asp) * 2.2);
            float sunH = ax_sunDirWorld().y;
            float eyeSky = eyeBrightnessSmooth.y / 240.0;
            vec3 rc = ax_lightColor() * vec3(1.0, 0.85, 0.65) * 0.10 * GODRAYS_STRENGTH;
            rc *= 1.0 + 1.5 * (1.0 - smoothstep(0.05, 0.4, abs(sunH)));   // mocniej przy wschodzie i zachodzie
            rc *= fall * eyeSky * (1.0 - rainStrength);
            float acc = 0.0;
            // daleko od słońca, w nocy i w deszczu promieni nie widać: bez pętli
            if (ax_luma(rc) > 0.0015) {
                vec2 delta = (ss - uv) / float(N) * 0.9;
                vec2 p = uv + delta * ax_ign(gl_FragCoord.xy);
                for (int i = 0; i < N; i++) {
                    vec2 q = clamp(p, 0.0, 1.0);
                    acc += texture(depthtex1, q).r >= 1.0 ? 1.0 : 0.0;
                    p += delta;
                }
                acc /= float(N);
            }
            col += rc * acc;
        }
    }
#endif
    outColor = vec4(col, 1.0);
}
