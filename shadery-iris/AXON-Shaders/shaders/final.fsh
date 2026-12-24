#version 330 compatibility
// AXON Shaders: bloom, flara słońca, ekspozycja, kolory, winieta, niskie HP, warstwa okien AXON
#include "/lib/settings.glsl"
#include "/lib/common.glsl"

const bool colortex0MipmapEnabled = true;

uniform sampler2D colortex0;
uniform sampler2D colortex7;   // warstwa AXON: okna, mapa, minimapa (premultiplied)
uniform sampler2D depthtex1;

in vec2 uv;
layout(location = 0) out vec4 outColor;

vec3 ax_aces(vec3 x) {
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

#ifdef LENS_FLARE
// p: piksel, s: słońce (współrzędne wyśrodkowane, skala wysokości ekranu)
vec3 ax_flare(vec2 p, vec2 s) {
    vec3 c = vec3(0.0);
    vec2 d = p - s;
    float r = length(d);
    c += vec3(1.0, 0.74, 0.34) * 0.08 / (r * r * 70.0 + 1.0);
    float ang = atan(d.y, d.x);
    c += vec3(1.0, 0.80, 0.45) * pow(abs(cos(ang * 6.0)), 60.0) * exp(-r * 9.0) * 0.30;
    c += vec3(1.0, 0.72, 0.35) * exp(-abs(d.y) * 110.0) * exp(-abs(d.x) * 2.0) * 0.22;
    for (int i = 0; i < 6; i++) {
        float k = i == 0 ? -0.25 : (i == 1 ? -0.55 : (i == 2 ? -0.9 : (i == 3 ? 0.45 : (i == 4 ? -1.25 : -0.7))));
        float sz = i == 0 ? 0.05 : (i == 1 ? 0.09 : (i == 2 ? 0.035 : (i == 3 ? 0.03 : (i == 4 ? 0.16 : 0.02))));
        vec3 gc = i == 1 ? vec3(0.9, 0.55, 0.15) : (i == 4 ? vec3(0.45, 0.6, 0.35) : (i == 2 ? vec3(1.0, 0.85, 0.4) : vec3(0.95, 0.7, 0.3)));
        float gr = length(p - s * k);
        float disk = smoothstep(sz, sz * 0.7, gr);
        float ring = smoothstep(sz * 0.08, 0.0, abs(gr - sz)) * 0.6;
        c += gc * (disk + ring) * 0.10;
    }
    float hr = length(p - s * -0.4);
    c += vec3(1.0, 0.6, 0.2) * smoothstep(0.015, 0.0, abs(hr - 0.42)) * 0.03;
    return c;
}
#endif

void main() {
    vec4 axon = texture(colortex7, uv);
    if (axonOpen) {
        // pełne okno AXON: świat zasłonięty
        outColor = vec4(axon.rgb, 1.0);
        return;
    }

    float dayF = ax_dayFactor();
    vec2 suv = uv;
    float dropRim = 0.0;
    float dropSpec = 0.0;
#ifdef HEAT_HAZE
    {
        // drgające powietrze: pustynia i sawanna w dzień, Nether zawsze, mocno gdy gracz się pali
        float heat = hasSkylight ? smoothstep(1.0, 1.7, temperature) * dayF * (1.0 - rainStrength) * 0.8
                                 : smoothstep(1.6, 2.0, temperature);
        float dz = texture(depthtex1, uv).r;
        vec4 hv = gbufferProjectionInverse * vec4(vec3(uv, dz) * 2.0 - 1.0, 1.0);
        float distF = smoothstep(8.0, 48.0, length(hv.xyz / hv.w)) * smoothstep(0.75, 0.35, uv.y);
        float burn = is_burning ? 1.0 : 0.0;
        float k = heat * distF + burn * smoothstep(0.55, 0.0, uv.y) * 1.6;
        if (k > 0.001) {
            float t = frameTimeCounter;
            vec2 q = uv * vec2(viewWidth / viewHeight, 1.0);
            vec2 o = vec2(ax_noise(q * vec2(28.0, 14.0) + vec2(0.0, -t * 2.6)), ax_noise(q * vec2(22.0, 11.0) + vec2(9.1, -t * 2.1))) - 0.5;
            suv += o * 0.0045 * k;
        }
    }
#endif
#ifdef STATUS_FX
    if (isEyeInWater == 1) {
        // pod wodą obraz lekko faluje
        float t = frameTimeCounter;
        suv += vec2(sin(uv.y * 22.0 + t * 1.9), cos(uv.x * 18.0 + t * 1.6)) * 0.0016;
    }
#endif
#ifdef RAIN_DROPS
    {
        // krople na obiektywie: w deszczu pod gołym niebem i chwilę po wyjściu z wody (spływają w dół)
        float eyeSkyD = smoothstep(0.75, 0.95, eyeBrightnessSmooth.y / 240.0);
        float rainK = rainStrength * eyeSkyD * (isEyeInWater == 0 ? 1.0 : 0.0) * (biome_precipitation == 1 ? 1.0 : 0.0);
        float wetK = isEyeInWater == 0 ? axonWetLens : 0.0;
        if (rainK + wetK > 0.01) {
            float asp = viewWidth / viewHeight;
            vec2 off = vec2(0.0);
            for (int layer = 0; layer < 2; layer++) {
                float sc = layer == 0 ? 9.0 : 15.0;
                vec2 g = vec2(uv.x * asp, uv.y) * sc;
                // po wodzie krople zjeżdżają
                g.y += frameTimeCounter * (0.35 + 0.3 * float(layer)) * wetK;
                vec2 cell = floor(g);
                vec2 f = fract(g) - 0.5;
                float h = ax_hash12(cell + float(layer) * 37.0);
                float life = fract(frameTimeCounter * (0.10 + 0.15 * h) + h * 7.0);   // kropla pojawia się i znika
                float show = step(0.45, h) * smoothstep(0.0, 0.05, life) * smoothstep(1.0, 0.6, life);
                vec2 c = (vec2(ax_hash12(cell + 3.1), ax_hash12(cell + 8.7)) - 0.5) * 0.5;
                float r = (0.12 + 0.16 * ax_hash12(cell + 5.5)) * (layer == 0 ? 1.0 : 0.7);
                vec2 d = (f - c) * vec2(1.0, 1.0 + 0.4 * wetK);
                float dl = length(d);
                float m = smoothstep(r, r * 0.8, dl) * show * max(rainK, wetK);
                off += d / r * m * 0.022 * (layer == 0 ? 1.0 : 0.6);
                dropRim = max(dropRim, smoothstep(0.55, 1.0, dl / r) * m);
                dropSpec = max(dropSpec, smoothstep(0.30, 0.0, length(d / r - vec2(-0.3, 0.35))) * m);
            }
            suv -= off;   // kropla jak soczewka: odwraca i powiększa kawałek obrazu
        }
    }
#endif
    suv = clamp(suv, vec2(0.001), vec2(0.999));
    vec3 col = texture(colortex0, suv).rgb;
#ifdef RAIN_DROPS
    // ciemniejszy brzeg kropli i mały odblask u góry
    col = col * (1.0 - dropRim * 0.30) + (ax_skyAmbient() + ax_lightColor() * 0.3) * dropSpec * 0.6;
#endif
#ifdef CHROMATIC_ABERRATION
    {
        // stary obiektyw: kolory lekko rozjeżdżają się przy brzegach
        vec2 off = (uv - 0.5) * 0.0028 * NOSTALGIA * length(uv - 0.5) * 2.0;
        col.r = texture(colortex0, suv + off).r;
        col.b = texture(colortex0, suv - off).b;
    }
#endif
    if (SHARPEN > 0.0) {
        // wyostrzenie zależne od kontrastu (jak CAS): mniej rozmyte tekstury w oddali
        vec2 tx = 1.0 / vec2(viewWidth, viewHeight);
        vec3 a = texture(colortex0, suv + vec2(tx.x, 0.0)).rgb;
        vec3 b = texture(colortex0, suv - vec2(tx.x, 0.0)).rgb;
        vec3 c = texture(colortex0, suv + vec2(0.0, tx.y)).rgb;
        vec3 d = texture(colortex0, suv - vec2(0.0, tx.y)).rgb;
        vec3 mn = min(min(min(a, b), min(c, d)), col);
        vec3 mx = max(max(max(a, b), max(c, d)), col);
        vec3 amp = sqrt(clamp(min(mn, 2.0 - mx) / max(mx, 1e-4), 0.0, 1.0));
        vec3 w = -amp * (SHARPEN * 0.2);
        col = max((col + (a + b + c + d) * w) / (1.0 + 4.0 * w), 0.0);
    }
#ifdef NIGHT_TINT
    {
        // noc: oko słabiej widzi kolory, ciemne miejsca chłodnieją
        float l = ax_luma(col);
        float k = (1.0 - dayF) * smoothstep(0.25, 0.0, l) * 0.55;
        col = mix(col, l * vec3(0.55, 0.72, 1.0), k);
    }
#endif

#ifdef BLOOM
    vec2 px = 1.0 / vec2(viewWidth, viewHeight);
    vec3 bl = vec3(0.0);
    float wsum = 0.0;
    for (int i = 2; i <= 6; i++) {
        float lod = float(i);
        float o = exp2(lod) * 0.75;
        vec3 s = textureLod(colortex0, uv + vec2(o, o) * px, lod).rgb + textureLod(colortex0, uv + vec2(-o, o) * px, lod).rgb
               + textureLod(colortex0, uv + vec2(o, -o) * px, lod).rgb + textureLod(colortex0, uv + vec2(-o, -o) * px, lod).rgb;
        float w = 1.0 / (1.0 + float(i - 2) * 0.6);
        bl += s * 0.25 * w;
        wsum += w;
    }
    bl /= wsum;
    float bt = smoothstep(0.6, 4.0, ax_luma(bl));
    col += bl * (0.04 + 0.20 * bt) * BLOOM_STRENGTH;
    // halacja kliszy: ciepła, pomarańczowa poświata wokół jasnych miejsc
    col += bl * vec3(1.0, 0.48, 0.22) * smoothstep(0.3, 2.5, ax_luma(bl)) * 0.10 * NOSTALGIA;
#endif

#ifdef LENS_FLARE
    if (hasSkylight && isEyeInWater == 0) {
        vec3 sunP = sunPosition;
        vec4 sc = gbufferProjection * vec4(sunP, 1.0);
        float sunH = ax_sunDirWorld().y;
        if (sc.w > 0.0 && sunH > -0.02 && rainStrength < 0.999) {
            vec2 ss = sc.xy / sc.w * 0.5 + 0.5;
            float vis = 0.0;
            // 9 próbek zamiast 25 (liczone w każdym pikselu ekranu)
            for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) {
                vec2 q = ss + vec2(x, y) * 0.010 * vec2(viewHeight / viewWidth, 1.0);
                if (q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) vis += texture(depthtex1, q).r >= 1.0 ? 1.0 : 0.0;
            }
            vis /= 9.0;
            vis *= smoothstep(-0.02, 0.06, sunH) * (1.0 - rainStrength);
            if (vis > 0.0) {
                float asp = viewWidth / viewHeight;
                vec2 p = (uv - 0.5) * vec2(asp, 1.0);
                vec2 s = (ss - 0.5) * vec2(asp, 1.0);
                vec3 tint = mix(vec3(1.0), vec3(1.0, 0.35, 0.25), ax_raid());
                float edge = 1.0 - smoothstep(0.6, 1.1, length(s));
                col += ax_flare(p, s) * tint * vis * edge * FLARE_STRENGTH * 2.5;
            }
        }
    }
#endif

#ifdef LIGHTNING_FLASH
    if (lightningBoltPosition.w > 0.5 && hasSkylight) {
        // błysk pioruna: krótkie, migoczące rozświetlenie całego świata
        float fl = 0.6 + 0.4 * step(0.5, fract(frameTimeCounter * 9.0));
        float eyeSkyL = eyeBrightnessSmooth.y / 240.0;
        col = col * (1.0 + 2.2 * fl * eyeSkyL) + vec3(0.05, 0.055, 0.075) * fl * eyeSkyL;
    }
#endif

    // ekspozycja od jasności otoczenia (wolno zmienia się w grze)
    float eyeSky = eyeBrightnessSmooth.y / 240.0;
    float eyeBlock = eyeBrightnessSmooth.x / 240.0;
    float env = max(eyeSky * mix(0.25, 1.0, dayF), eyeBlock * 0.6);
    float exposure = EXPOSURE * mix(2.4, 1.0, smoothstep(0.0, 0.8, env));
    col *= exposure * 0.95;

    col = ax_aces(col);
    col = pow(col, vec3(1.0 / 2.2));

    // kolory: ciepłe, lekko nostalgiczne światła
    float l = ax_luma(col);
    col = mix(col, col * vec3(1.06, 1.0, 0.86), smoothstep(0.30, 1.0, l) * WARM_GRADE * dayF * (1.0 - ax_raid()));
    col = mix(vec3(l), col, SATURATION * 1.02);
    col = col * 0.97 + vec3(0.020, 0.016, 0.012) * WARM_GRADE;
    col = mix(col, col * vec3(1.08, 0.80, 0.76), ax_raid() * 0.45);

    // ---- nostalgia: wyblakła, ciepła klisza
    if (NOSTALGIA > 0.0) {
        float N = NOSTALGIA;
        float lum = ax_luma(col);
        // łagodniejszy kontrast i uniesione czernie (stare zdjęcie)
        col = mix(col, 0.5 + (col - 0.5) * 0.88, 0.5 * N);
        col = col * (1.0 - 0.07 * N) + vec3(0.060, 0.045, 0.030) * N;
        // ciepłe cienie (brąz), kremowe światła, mniej nasycona zieleń i błękit
        vec3 shadowT = vec3(1.05, 0.97, 0.86);
        vec3 lightT = vec3(1.06, 1.01, 0.88);
        col *= mix(mix(vec3(1.0), shadowT, N * 0.6), mix(vec3(1.0), lightT, N * 0.6), smoothstep(0.2, 0.8, lum));
        float l2 = ax_luma(col);
        float greenBlue = clamp((col.g + col.b) * 0.5 - col.r, 0.0, 1.0);
        col = mix(col, vec3(l2), clamp(greenBlue * 0.9 + 0.08, 0.0, 1.0) * 0.45 * N);
#ifdef LIGHT_LEAKS
        // prześwit światła na kliszy: miękka, wolno płynąca pomarańczowa plama w rogu
        float t = frameTimeCounter * 0.05;
        vec2 lp = vec2(-0.15 + 0.08 * sin(t), 1.10 + 0.06 * cos(t * 0.7));
        float leak = exp(-length((uv - lp) * vec2(1.4, 1.0)) * 3.2);
        col += vec3(1.0, 0.45, 0.15) * leak * 0.22 * N * mix(0.5, 1.0, dayF);
#endif
    }

#ifdef LOW_HP_EFFECT
    // mało życia: wyblakły obraz i pulsujące, czerwone brzegi
    float hp = currentPlayerHealth;
    float low = hp >= 0.0 ? smoothstep(0.40, 0.10, hp) : 0.0;
    if (low > 0.0) {
        float pulse = 0.75 + 0.25 * sin(frameTimeCounter * mix(3.0, 7.0, low));
        float e = length((uv - 0.5) * vec2(1.3, 1.0));
        float veins = smoothstep(0.50, 0.95, e + (ax_fbm(uv * 12.0 + frameTimeCounter * 0.05, 3) - 0.5) * 0.25);
        float lg = ax_luma(col);
        col = mix(col, vec3(lg) * vec3(1.0, 0.92, 0.92), low * 0.55);
        col = mix(col, vec3(0.40, 0.0, 0.02), clamp(veins * low * pulse * 1.15, 0.0, 0.92));
    }
#endif
#ifdef HURT_FLASH
    if (is_hurt && currentPlayerHealth >= 0.0) {
        float e = length((uv - 0.5) * vec2(1.2, 1.0));
        col = mix(col, vec3(0.55, 0.02, 0.02), smoothstep(0.45, 0.95, e) * 0.45);
    }
#endif

#ifdef STATUS_FX
    if (is_burning) {
        // płonący gracz: pomarańczowy żar od dołu ekranu
        float t = frameTimeCounter;
        float fl = ax_fbm(vec2(uv.x * 6.0, uv.y * 3.0 - t * 1.8), 3);
        float e = smoothstep(0.45, 0.0, uv.y - (fl - 0.5) * 0.25) * 0.55 + smoothstep(0.35, 0.8, length(uv - 0.5)) * 0.35;
        col = mix(col, vec3(1.0, 0.42, 0.08), clamp(e, 0.0, 0.7) * 0.55);
    }
    if (isEyeInWater == 3) {
        // proszkowy śnieg: szron od brzegów ekranu
        float fr = ax_fbm(uv * vec2(9.0, 6.0), 4);
        float e = smoothstep(0.30, 0.75, length((uv - 0.5) * vec2(1.2, 1.0)) + (fr - 0.5) * 0.35);
        col = mix(col, vec3(0.80, 0.90, 1.0), e * 0.8);
    }
#endif

#ifdef VIGNETTE
    float v = length((uv - 0.5) * vec2(1.0, 0.9));
    // ciepła winieta: brzegi ciemnieją, niebieski najbardziej
    col *= max(1.0 - vec3(1.0, 1.0 + 0.10 * NOSTALGIA, 1.0 + 0.25 * NOSTALGIA) * smoothstep(0.35, 0.85, v) * VIGNETTE_STRENGTH, 0.0);
#endif
#ifdef FILM_GRAIN
    {
        // ziarno kliszy: grubsze, mocniejsze w ciemnych miejscach
        vec2 gp = floor(gl_FragCoord.xy / (1.0 + NOSTALGIA * 0.6));
        float g = ax_hash12(gp + float(frameCounter % 97) * 13.7) - 0.5;
        col += g * (0.022 + 0.02 * NOSTALGIA) * (1.2 - ax_luma(col) * 0.6);
    }
#endif
    col += (ax_hash12(gl_FragCoord.xy * 1.37) - 0.5) / 255.0;   // dithering

    // warstwa AXON (napisy, okna, minimapa) na gotowym obrazie, bez efektów
    col = col * (1.0 - axon.a) + axon.rgb;
    outColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
