// ===================================================================== AXON Shaders: wspólne funkcje
// Uniformy, niebo, mgła, światło, cienie. Dołączane przez każdy program.

uniform mat4 gbufferModelView;
uniform mat4 gbufferModelViewInverse;
uniform mat4 gbufferProjection;
uniform mat4 gbufferProjectionInverse;
uniform mat4 shadowModelView;
uniform mat4 shadowModelViewInverse;
uniform mat4 shadowProjection;

uniform vec3 sunPosition;
uniform vec3 shadowLightPosition;
uniform vec3 cameraPosition;
uniform vec3 fogColor;

uniform float rainStrength;
uniform float wetness;
uniform float frameTimeCounter;
uniform float viewWidth;
uniform float viewHeight;
uniform float near;
uniform float far;
uniform float nightVision;
uniform float blindness;
uniform float darknessFactor;
uniform float currentPlayerHealth;

uniform int worldTime;
uniform int isEyeInWater;
uniform int heldBlockLightValue;
uniform int heldBlockLightValue2;
uniform int frameCounter;
uniform int moonPhase;
uniform int worldDay;
uniform ivec2 eyeBrightnessSmooth;
uniform bool is_hurt;
uniform bool hasSkylight;
uniform bool is_burning;
uniform float temperature;       // biom gracza (Iris)
uniform int biome_precipitation; // 0 brak, 1 deszcz, 2 śnieg
uniform vec4 lightningBoltPosition;
uniform float axonWetLens;       // 1 pod wodą, po wyjściu powoli spada (krople na ekranie)

// Własne uniformy z shaders.properties
uniform bool axonOpen;     // pełne okno AXON otwarte (pora dnia w oknie sygnału AxonMap/AxonOverlay)
uniform float axonRaid;    // 0..1, rajd (sygnał z serwera: przesunięcie dnia gracza o 1 000 000 dni)

const float AX_PI = 3.14159265;
// Zasięg elementów pełnego okna AXON przed kamerą (napisy, pudełka, ikonki przedmiotów)
const float AX_UI_RANGE = 4.0;
// Ikonka przedmiotu w oknie AXON: prosty, stały cień jak w GUI, kolory ekranu (bez efektów)
vec3 ax_uiItemShade(vec3 srgb, vec3 n) {
    vec3 L = normalize(vec3(-0.35, 0.55, 1.0));
    return srgb * (0.62 + 0.38 * max(dot(n, L), 0.0));
}

// ---------------------------------------------------------------- szum
float ax_hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}
float ax_hash13(vec3 p3) {
    p3 = fract(p3 * 0.1031);
    p3 += dot(p3, p3.zyx + 31.32);
    return fract((p3.x + p3.y) * p3.z);
}
float ax_noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(ax_hash12(i), ax_hash12(i + vec2(1.0, 0.0)), f.x),
               mix(ax_hash12(i + vec2(0.0, 1.0)), ax_hash12(i + vec2(1.0, 1.0)), f.x), f.y);
}
float ax_fbm(vec2 p, int oct) {
    float a = 0.5, s = 0.0;
    for (int i = 0; i < 8; i++) {
        if (i >= oct) break;
        s += a * ax_noise(p);
        p = p * 2.03 + vec2(17.1, 9.3);
        a *= 0.5;
    }
    return s;
}
float ax_ign(vec2 fc) { // interleaved gradient noise
    return fract(52.9829189 * fract(0.06711056 * fc.x + 0.00583715 * fc.y + 0.618034 * float(frameCounter % 64)));
}
float ax_luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

// ---------------------------------------------------------------- normalne (oktaedr)
vec2 ax_encodeNormal(vec3 n) {
    n /= abs(n.x) + abs(n.y) + abs(n.z);
    vec2 e = n.z >= 0.0 ? n.xy : (1.0 - abs(n.yx)) * vec2(n.x >= 0.0 ? 1.0 : -1.0, n.y >= 0.0 ? 1.0 : -1.0);
    return e * 0.5 + 0.5;
}
vec3 ax_decodeNormal(vec2 e) {
    e = e * 2.0 - 1.0;
    vec3 n = vec3(e, 1.0 - abs(e.x) - abs(e.y));
    float t = max(-n.z, 0.0);
    n.xy += vec2(n.x >= 0.0 ? -t : t, n.y >= 0.0 ? -t : t);
    return normalize(n);
}

// ---------------------------------------------------------------- pora dnia
vec3 ax_sunDirWorld() { return normalize(mat3(gbufferModelViewInverse) * sunPosition); }
float ax_dayFactor() { return smoothstep(-0.10, 0.10, ax_sunDirWorld().y); }
float ax_nightScale() {
#if NIGHT_DARKNESS == 0
    return 1.6;
#elif NIGHT_DARKNESS == 2
    return 0.45;
#else
    return 0.85;
#endif
}
float ax_raid() {
#if RAID_SKY == 0
    return 0.0;
#elif RAID_SKY == 2
    return 1.0;
#else
    return clamp(axonRaid, 0.0, 1.0);
#endif
}

// Kolor światła słońca/księżyca (to, co rzuca cienie)
vec3 ax_lightColor() {
    if (!hasSkylight) return vec3(0.0);
    float h = ax_sunDirWorld().y;
    vec3 golden = vec3(1.00, 0.56, 0.24);
    vec3 noon = vec3(1.00, 0.90, 0.74);
    vec3 sun = mix(golden, noon, smoothstep(0.02, 0.45, h)) * smoothstep(-0.03, 0.10, h) * 2.6 * SUN_BRIGHTNESS;
    vec3 moon = vec3(0.34, 0.45, 0.72) * 0.10 * ax_nightScale() * smoothstep(-0.03, 0.10, -h);
    vec3 c = sun + moon;
    float r = ax_raid();
    c = mix(c, vec3(1.15, 0.22, 0.10) * (h > 0.0 ? 1.2 : 0.20) * smoothstep(-0.03, 0.10, abs(h)), r * 0.85);
    c *= 1.0 - 0.80 * rainStrength;
    return c;
}

// Kolor rozproszonego światła nieba (cienie, wnętrza z otwartym niebem)
vec3 ax_skyAmbient() {
    if (!hasSkylight) return pow(fogColor, vec3(2.2)) * 0.6 + vec3(0.06, 0.05, 0.05);
    float h = ax_sunDirWorld().y;
    vec3 day = mix(vec3(0.34, 0.26, 0.22), vec3(0.30, 0.38, 0.52), smoothstep(0.0, 0.4, h));
    vec3 night = vec3(0.020, 0.028, 0.050) * ax_nightScale();
    vec3 c = mix(night, day, smoothstep(-0.12, 0.08, h)) * AMBIENT_BRIGHTNESS;
    c = mix(c, vec3(0.20, 0.06, 0.05) * mix(0.25, 1.0, smoothstep(-0.12, 0.08, h)), ax_raid() * 0.8);
    c = mix(c, vec3(ax_luma(c)) * 0.75, rainStrength * 0.6);
    return c;
}

// ---------------------------------------------------------------- niebo
vec3 ax_clouds(vec3 dir, vec3 base, bool detail);


#ifdef AURORA
// siła zorzy tej nocy: nie co noc (zależy od dnia), tylko przy pogodzie i bez rajdu
float ax_auroraK() {
    float k = 1.0 - smoothstep(-0.20, -0.04, ax_sunDirWorld().y);
    k *= (1.0 - rainStrength) * (1.0 - ax_raid());
    return k * smoothstep(0.62, 0.48, ax_hash12(vec2(float(worldDay % 4096), 3.7)));
}
vec3 ax_aurora(vec3 dir) {
    vec3 acc = vec3(0.0);
    float t = frameTimeCounter * 0.03;
    const int N = 16;
    float j = ax_hash12(dir.xz * 4096.0 + float(frameCounter % 64) * 7.1) / float(N);   // bez gl_FragCoord: plik jest też w vsh
    for (int i = 0; i < N; i++) {
        float f = float(i) / float(N) + j;
        float h = 0.75 + f * 0.65;                       // wysokość warstwy
        vec2 q = dir.xz / (dir.y + 0.04) * h * 1.6 + cameraPosition.xz * 0.0004;
        // wstęgi wzdłuż falującej linii
        float w = q.x * 0.55 + q.y * 0.20 + sin(q.y * 0.9 + t * 6.0) * 0.9 + ax_noise(q * 0.45 + vec2(t * 2.0, 0.0)) * 2.4;
        float rib = pow(1.0 - abs(sin(w)), 9.0);
        rib *= 0.35 + 0.65 * ax_noise(vec2(q.x * 3.0 - t * 18.0, q.y * 0.6));
        vec3 c = mix(vec3(0.10, 1.00, 0.45), vec3(0.55, 0.20, 1.00), smoothstep(0.25, 1.0, f));
        acc += c * rib * (1.0 - f * 0.75);
    }
    return acc / float(N) * 0.55 * smoothstep(0.02, 0.25, dir.y) * ax_nightScale();
}
#endif

vec3 ax_skyBase(vec3 dir) {
    vec3 sunW = ax_sunDirWorld();
    float h = sunW.y;
    float up = clamp(dir.y, 0.0, 1.0);
    float dayF = smoothstep(-0.12, 0.10, h);
    float golden = (1.0 - smoothstep(0.02, 0.38, h)) * smoothstep(-0.16, 0.0, h);

    vec3 zenDay = vec3(0.07, 0.18, 0.50);
    vec3 horDay = vec3(0.42, 0.55, 0.72);
    vec3 horGold = vec3(1.05, 0.60, 0.28);
    vec3 zenNight = vec3(0.004, 0.007, 0.016) * ax_nightScale();
    vec3 horNight = vec3(0.020, 0.028, 0.048) * ax_nightScale();

    float cosS = dot(dir, sunW);
    float towardSun = pow(max(cosS, 0.0) * 0.5 + 0.5, 3.0);
    vec3 hor = mix(horDay, horGold, golden * (0.45 + 0.55 * towardSun));
    vec3 zen = mix(zenDay, vec3(0.22, 0.25, 0.42), golden * 0.6);
    hor = mix(horNight, hor, dayF);
    zen = mix(zenNight, zen, dayF);

    vec3 col = mix(hor, zen, pow(up, 0.5));
    // ciepła poświata przy słońcu (nostalgiczna, żółta)
    vec3 lc = ax_lightColor();
    col += vec3(1.0, 0.72, 0.36) * (pow(max(cosS, 0.0), 6.0) * 0.35 + pow(max(cosS, 0.0), 48.0) * 0.6) * dayF * (0.6 + golden);

    // rajd: czerwone, niespokojne niebo
    float r = ax_raid();
    if (r > 0.0) {
        vec3 rz = vec3(0.030, 0.004, 0.006);
        vec3 rh = vec3(0.20, 0.018, 0.014);
        vec3 rc = mix(rh, rz, pow(up, 0.45)) * mix(0.35, 1.0, dayF);
        rc += vec3(0.9, 0.15, 0.05) * pow(max(cosS, 0.0), 8.0) * 0.45 * dayF;
        col = mix(col, rc, r);
    }
    // deszcz: szaro
    float rg = ax_luma(col);
    col = mix(col, vec3(rg) * vec3(0.95, 0.98, 1.05) * 0.8, rainStrength * 0.75);
    // pod horyzontem: ciemniejsza ziemia
    col *= mix(1.0, 0.35, smoothstep(0.0, -0.25, dir.y));
    return col;
}

vec3 ax_sky(vec3 dir, bool withBodies) {
    if (!hasSkylight) return pow(fogColor, vec3(2.2)) * 0.8;
    vec3 col = ax_skyBase(dir);
    vec3 sunW = ax_sunDirWorld();
    float dayF = smoothstep(-0.10, 0.10, sunW.y);
    if (withBodies) {
        float cosS = dot(dir, sunW);
        // tarcza słońca
        vec3 sunC = mix(vec3(1.0, 0.62, 0.28), vec3(1.0, 0.92, 0.75), smoothstep(0.0, 0.4, sunW.y));
        sunC = mix(sunC, vec3(1.0, 0.25, 0.10), ax_raid());
        col += sunC * smoothstep(0.99955, 0.99975, cosS) * 40.0 * (1.0 - rainStrength);
        // księżyc
        float cosM = dot(dir, -sunW);
        float moonDisk = smoothstep(0.99950, 0.99968, cosM);
        // faza: przesunięty dysk zasłania część tarczy
        float ph = float(moonPhase);
        float shift = (ph < 4.0 ? ph : 8.0 - ph) * 0.25;
        vec3 tang = normalize(cross(-sunW, vec3(0.0, 0.0, 1.0)));
        float shade = smoothstep(0.99950, 0.99968, dot(dir, normalize(-sunW + tang * 0.025 * shift * 1.6)));
        moonDisk *= mix(1.0, 1.0 - shade, step(0.5, ph));
        col += vec3(0.75, 0.82, 1.0) * moonDisk * 1.4 * (1.0 - rainStrength);
#ifdef STARS
        if (dir.y > 0.0) {
            vec3 sd = dir * 260.0;
            vec3 cell = floor(sd);
            float s = ax_hash13(cell);
            float star = step(0.9965, s) * smoothstep(0.55, 0.0, length(fract(sd) - 0.5));
            float tw = 0.7 + 0.3 * sin(frameTimeCounter * 3.0 + s * 100.0);
            col += vec3(0.8, 0.85, 1.0) * star * tw * 0.6 * (1.0 - dayF) * (1.0 - rainStrength) * smoothstep(0.0, 0.2, dir.y);
        }
#endif
#ifdef TWILIGHT_GLOW
        {
            // pas Wenus: różowa poświata nad horyzontem po stronie przeciwnej do słońca, pod nią niebieski cień Ziemi
            float tw = smoothstep(-0.14, -0.01, sunW.y) * (1.0 - smoothstep(0.02, 0.16, sunW.y));
            float anti = pow(max(-cosS, 0.0) * 0.5 + 0.5, 2.0);
            float belt = exp(-pow((dir.y - 0.10) / 0.07, 2.0));
            float shadowB = exp(-pow((dir.y - 0.02) / 0.035, 2.0));
            col += (vec3(0.50, 0.26, 0.36) * belt * 0.55 - vec3(0.06, 0.04, 0.0) * shadowB) * tw * anti * (1.0 - rainStrength) * (1.0 - ax_raid());
            // halo wokół księżyca
            float mh = max(cosM, 0.0);
            col += vec3(0.55, 0.65, 1.0) * (pow(mh, 900.0) * 0.35 + pow(mh, 40.0) * 0.035) * (1.0 - dayF) * (1.0 - rainStrength * 0.7);
        }
#endif
#ifdef AURORA
        if (dir.y > 0.02) {
            // zorza polarna: nie co noc (zależy od dnia), zielone wstęgi u dołu, fioletowe u góry
            float nightK = ax_auroraK();
            if (nightK > 0.0) col += ax_aurora(dir) * nightK;
        }
#endif
#ifdef SHOOTING_STARS
        if (dir.y > 0.05 && dayF < 0.5) {
            // spadające gwiazdy: co kilka sekund krótka, jasna smuga
            float cyc = frameTimeCounter / 6.5;
            float id = floor(cyc);
            float ph = fract(cyc) * 6.5;
            float hs = ax_hash12(vec2(id, 1.3));
            if (ph < 0.8 && hs < 0.55) {
                vec3 a = normalize(vec3(ax_hash12(vec2(id, 2.1)) * 2.0 - 1.0, 0.45 + 0.45 * ax_hash12(vec2(id, 3.9)), ax_hash12(vec2(id, 5.3)) * 2.0 - 1.0));
                vec3 mv = normalize(cross(a, normalize(vec3(ax_hash12(vec2(id, 7.7)) - 0.5, 0.3, ax_hash12(vec2(id, 9.1)) - 0.5))));
                float pr = ph / 0.8;
                vec3 head = normalize(a + mv * 0.30 * pr);
                vec3 tail = normalize(a + mv * 0.30 * max(pr - 0.22, 0.0));
                vec3 ba = head - tail;
                float hh = clamp(dot(dir - tail, ba) / max(dot(ba, ba), 1e-6), 0.0, 1.0);
                float ds = length(dir - tail - ba * hh);
                float streak = smoothstep(0.0022, 0.0, ds) * hh * hh * sin(pr * AX_PI);
                col += vec3(1.0, 0.92, 0.80) * streak * 2.5 * (1.0 - dayF * 2.0) * (1.0 - rainStrength);
            }
        }
#endif
#ifdef RAINBOW
        {
            // tęcza po deszczu, naprzeciw słońca: łuk 42° i słabszy, odwrócony łuk 51°
            float rb = smoothstep(0.15, 0.6, wetness) * (1.0 - smoothstep(0.02, 0.25, rainStrength)) * dayF
                     * (1.0 - smoothstep(0.55, 0.75, sunW.y)) * (1.0 - ax_raid());
            if (rb > 0.0 && dir.y > -0.02) {
                float ang = degrees(acos(clamp(dot(dir, -sunW), -1.0, 1.0)));
                float x1 = (ang - 40.4) / 2.4;          // 0 = fiolet, 1 = czerwień
                float x2 = 1.0 - (ang - 50.2) / 3.6;
                vec3 c1 = clamp(abs(fract(0.78 * (1.0 - x1) + vec3(0.0, 2.0, 1.0) / 3.0) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
                vec3 c2 = clamp(abs(fract(0.78 * (1.0 - x2) + vec3(0.0, 2.0, 1.0) / 3.0) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
                float m1 = smoothstep(0.0, 0.25, x1) * smoothstep(1.0, 0.75, x1);
                float m2 = smoothstep(0.0, 0.25, x2) * smoothstep(1.0, 0.75, x2) * 0.35;
                float bright = ang < 40.4 ? 0.06 * smoothstep(30.0, 40.4, ang) : 0.0;   // jaśniej wewnątrz łuku
                float fadeH = smoothstep(-0.02, 0.10, dir.y);
                col += (c1 * m1 + c2 * m2 + bright) * ax_lightColor() * 0.08 * rb * fadeH;
            }
        }
#endif
    }
#if CLOUDS > 0
    if (dir.y > 0.0) col = ax_clouds(dir, col, withBodies);
#endif
    return col;
}

#if CLOUDS > 0
vec3 ax_clouds(vec3 dir, vec3 base, bool detail) {
    vec2 p = dir.xz / (dir.y + 0.06) * 2.2 + cameraPosition.xz * 0.0012;
    p += vec2(frameTimeCounter * 0.004, frameTimeCounter * 0.0015);
#if CLOUDS >= 3
    int oct = detail ? 7 : 5;
#elif CLOUDS == 2
    int oct = detail ? 6 : 4;
#else
    int oct = detail ? 4 : 3;
#endif
    float n = ax_fbm(p * 1.1, oct);
    float cover = mix(0.54, 0.30, rainStrength);
    cover = mix(cover, 0.38, ax_raid());
#ifdef AURORA
    cover += 0.16 * ax_auroraK();   // noc z zorzą jest pogodna
#endif
    float d = smoothstep(cover, cover + 0.30, n);
#if CLOUDS >= 3
    if (detail) {
        // wysokie, pierzaste chmury (Ultra)
        vec2 q = dir.xz / (dir.y + 0.03) * 0.9 + cameraPosition.xz * 0.0004 + vec2(frameTimeCounter * 0.002, 0.0);
        float ci = ax_fbm(vec2(q.x * 0.6 + q.y * 0.3, q.y * 3.0) * 1.3, 5);
        ci = smoothstep(0.55, 0.85, ci) * 0.45 * smoothstep(0.0, 0.2, dir.y) * (1.0 - ax_raid() * 0.7);
        vec3 cl = ax_skyAmbient() * 1.4 + ax_lightColor() * 0.35 * (0.4 + 0.6 * pow(max(dot(dir, ax_sunDirWorld()), 0.0), 3.0));
        base = mix(base, cl, ci);
    }
#endif
    if (d <= 0.0) return base;
    vec3 sunW = ax_sunDirWorld();
    float cosS = max(dot(dir, sunW), 0.0);
    float dayF = smoothstep(-0.10, 0.10, sunW.y);
    // jasna krawędź od słońca, ciemniejszy spód
    float thick = smoothstep(cover, cover + 0.55, n);
    vec3 lit = ax_lightColor() * (0.25 + 0.75 * pow(cosS, 4.0)) * (1.0 - thick * 0.5) * 0.38;
#ifdef CLOUD_LIGHTING
    if (detail) {
        // światło przez chmurę: próbka gęstości w stronę słońca (cień własny) i srebrne brzegi pod słońce
        vec2 toSun = sunW.xz / max(sunW.y + 0.15, 0.08);
        float n2 = ax_fbm(p * 1.1 + toSun * 0.06, max(oct - 2, 2));
        float trans = exp(-max(n2 - cover, 0.0) * 6.0);
        float silver = pow(cosS, 10.0) * (1.0 - thick) * 1.6;
        lit = ax_lightColor() * (0.18 + 0.95 * trans * (0.35 + 0.65 * pow(cosS, 3.0)) + silver) * 0.40;
    }
#endif
    vec3 amb = ax_skyAmbient() * 1.3;
    vec3 cc = amb + lit;
    cc = mix(cc, vec3(ax_luma(cc)) * 0.7, rainStrength * 0.6);
    cc = mix(cc, vec3(0.035, 0.005, 0.006) + vec3(0.6, 0.10, 0.04) * pow(cosS, 5.0) * dayF, ax_raid() * 0.9);
    float fade = smoothstep(0.0, 0.12, dir.y);
    return mix(base, cc, d * fade * 0.92);
}
#endif

// ---------------------------------------------------------------- mgła
vec3 ax_fog(vec3 color, vec3 viewPos) {
    float dist = length(viewPos);
    vec3 dirW = normalize(mat3(gbufferModelViewInverse) * viewPos);
    if (isEyeInWater == 1) {
        float sky = eyeBrightnessSmooth.y / 240.0;
        vec3 wc = vec3(0.02, 0.09, 0.11) * (0.15 + 0.85 * sky) * (0.3 + 0.7 * ax_dayFactor());
        return mix(color, wc, 1.0 - exp(-dist * 0.075));
    }
    if (isEyeInWater == 2) return mix(color, vec3(1.0, 0.30, 0.05), 1.0 - exp(-dist * 0.9));
    if (isEyeInWater == 3) return mix(color, vec3(0.6, 0.7, 0.8), 1.0 - exp(-dist * 0.6));

    float dens;
    float eyeSky = eyeBrightnessSmooth.y / 240.0;
    if (!hasSkylight) {
        dens = 0.012;
    } else {
        dens = 0.0018 + 0.010 * rainStrength + 0.004 * ax_raid();
        // niska mgła przy ziemi rano i wieczorem
        float worldY = (gbufferModelViewInverse * vec4(viewPos, 1.0)).y + cameraPosition.y;
        float golden = 1.0 - smoothstep(0.0, 0.35, ax_sunDirWorld().y);
        dens += 0.006 * golden * exp(-max(worldY - 62.0, 0.0) * 0.06) * eyeSky;
    }
    dens *= FOG_DENSITY;
    float f = 1.0 - exp(-dist * dens);
    // granica wczytanego świata
    f = clamp(max(f, smoothstep(far * 0.80, far * 1.0, dist) * (hasSkylight ? 1.0 : 0.6)), 0.0, 1.0);
    vec3 c = color;
    if (f > 0.002) {
        // kolor mgły: niebo bez chmur (fbm chmur dla każdego piksela świata był najdroższą częścią gbufferów)
        vec3 fc = hasSkylight ? ax_skyBase(normalize(vec3(dirW.x, max(dirW.y, 0.0) * 0.35 + 0.03, dirW.z))) * mix(0.08, 1.0, eyeSky)
                              : pow(fogColor, vec3(2.2)) * 0.8;
        c = mix(color, fc, f);
    }
    // ślepota i ciemność
    float bl = max(blindness, darknessFactor);
    c = mix(c, vec3(0.0), clamp(bl * smoothstep(2.0, 8.0, dist), 0.0, 1.0));
    return c;
}

// ---------------------------------------------------------------- cienie
vec2 ax_distort(vec2 p) { return p / (length(p) * 0.85 + 0.15); }

#ifdef AX_USE_SHADOWS
uniform sampler2DShadow shadowtex0;

float ax_shadow(vec3 viewPos, vec3 normalView, float nl) {
    vec3 pp = (gbufferModelViewInverse * vec4(viewPos, 1.0)).xyz;
    float dist = length(pp);
    if (dist > shadowDistance * 0.98) return -1.0;
    vec3 nW = mat3(gbufferModelViewInverse) * normalView;
    pp += nW * (0.03 + dist * 0.0012) * (2.0 - clamp(nl, 0.0, 1.0));
    vec4 sp = shadowProjection * (shadowModelView * vec4(pp, 1.0));
    float f = length(sp.xy) * 0.85 + 0.15;
    sp.xy /= f;
    sp.z *= 0.2;
    vec3 s = sp.xyz * 0.5 + 0.5;
    s.z -= 0.00008 * (1.0 + f * 4.0);
    if (any(lessThan(s.xy, vec2(0.0))) || any(greaterThan(s.xy, vec2(1.0)))) return -1.0;

    float texel = 1.0 / float(shadowMapResolution);
    float radius = SHADOW_SOFTNESS * 1.6 * texel;
    float ang = ax_ign(gl_FragCoord.xy) * 6.2831853;
    float acc = 0.0;
    float sh;
#if SHADOW_SAMPLES > 8
    // najpierw 6 próbek na brzegu dysku: w pełnym słońcu albo pełnym cieniu (większość ekranu) reszta niepotrzebna
    for (int i = 0; i < 6; i++) {
        float a = float(i) * 1.04719755 + ang;
        acc += texture(shadowtex0, vec3(s.xy + vec2(cos(a), sin(a)) * radius * 0.92, s.z));
    }
    if (acc < 0.001 || acc > 5.999) {
        sh = acc / 6.0;
    } else {
        acc *= 0.5;
        for (int i = 0; i < SHADOW_SAMPLES; i++) {
            float r = sqrt((float(i) + 0.5) / float(SHADOW_SAMPLES));
            float a = float(i) * 2.39996323 + ang;
            vec2 o = vec2(cos(a), sin(a)) * r * radius;
            acc += texture(shadowtex0, vec3(s.xy + o, s.z));
        }
        sh = acc / (float(SHADOW_SAMPLES) + 3.0);
    }
#else
    for (int i = 0; i < SHADOW_SAMPLES; i++) {
        float r = sqrt((float(i) + 0.5) / float(SHADOW_SAMPLES));
        float a = float(i) * 2.39996323 + ang;
        vec2 o = vec2(cos(a), sin(a)) * r * radius;
        acc += texture(shadowtex0, vec3(s.xy + o, s.z));
    }
    sh = acc / float(SHADOW_SAMPLES);
#endif
    // płynne przejście na końcu zasięgu cieni
    float fade = smoothstep(shadowDistance * 0.80, shadowDistance * 0.98, dist);
    return mix(sh, -1.0, fade);
}
#endif

// ---------------------------------------------------------------- oświetlenie
vec2 ax_lm(vec2 raw) { return clamp((raw - 1.0 / 32.0) * 32.0 / 30.0, 0.0, 1.0); }

// sss: 0 = zwykła powierzchnia, 1 = liście/rośliny (przepuszczają światło)
// sunVis: wyjście, widoczność słońca 0..1 (do zaokrąglonych krawędzi w composite)
vec3 ax_lighting(vec3 albedo, vec3 n, vec2 lm, vec3 viewPos, float sss, out float sunVis) {
    vec3 L = normalize(shadowLightPosition);
    vec3 upV = normalize(gbufferModelView[1].xyz);
    float nl = dot(n, L);
    float diff = max(nl, 0.0);
    diff = mix(diff, 0.45 + 0.35 * abs(nl), sss);

    float sh = 1.0;
#ifdef AX_USE_SHADOWS
    if (diff > 0.0 && hasSkylight) {
        float s = ax_shadow(viewPos, n, sss > 0.5 ? 1.0 : nl);
        // poza zasięgiem mapy cieni: światło nieba z lightmapy decyduje
        sh = s < 0.0 ? smoothstep(0.80, 0.95, lm.y) : s;
    }
#else
    sh = smoothstep(0.80, 0.95, lm.y);
#endif
    sh *= smoothstep(0.0, 0.25, lm.y + 0.05);   // pod ziemią nigdy pełnego słońca
    sunVis = sh;

    vec3 direct = ax_lightColor() * diff * sh;
#ifdef LEAF_GLOW
    if (sss > 0.5) {
        // liście i trawa pod słońce: światło przechodzi przez nie i świecą ciepło
        float back = pow(max(dot(normalize(viewPos), L), 0.0), 5.0);
        direct += ax_lightColor() * back * sh * 1.6 * albedo;
    }
#endif
    vec3 amb = ax_skyAmbient() * (lm.y * lm.y) * (0.70 + 0.30 * dot(n, upV));
    vec3 blockC = vec3(1.00, 0.60, 0.30) * BLOCKLIGHT_BRIGHTNESS;
    vec3 block = blockC * (pow(lm.x, 3.2) * 1.3 + pow(lm.x, 10.0) * 1.2);
#ifdef TORCH_FLICKER
    if (lm.x > 0.05) {
        // ogień nie świeci równo: lekkie, płynne migotanie światła pochodni i lamp
        vec3 wpF = (gbufferModelViewInverse * vec4(viewPos, 1.0)).xyz + cameraPosition;
        float tf = frameTimeCounter;
        float fl = ax_noise(wpF.xz * 0.35 + wpF.y * 0.2 + vec2(tf * 4.3, tf * 3.1)) * 0.6 + ax_noise(vec2(tf * 11.0, wpF.x * 0.3)) * 0.4;
        block *= 0.90 + 0.18 * fl;
    }
#endif
#ifdef HANDHELD_LIGHT
    float hl = float(max(heldBlockLightValue, heldBlockLightValue2));
    if (hl > 0.0) {
        float d = length(viewPos);
        float fall = max(1.0 - d / (hl * 1.1), 0.0);
        block += blockC * fall * fall * (hl / 15.0) * 1.6;
    }
#endif
    vec3 minL = vec3(0.010, 0.011, 0.014) * (1.0 + nightVision * 20.0);
    return albedo * (direct + amb + block + minL);
}

// Rozbłysk słońca w wodzie / na mokrym
float ax_specular(vec3 n, vec3 viewDir, float rough) {
    vec3 L = normalize(shadowLightPosition);
    vec3 h = normalize(L - viewDir);
    float nh = max(dot(n, h), 0.0);
    float a2 = rough * rough * rough * rough;
    float d = nh * nh * (a2 - 1.0) + 1.0;
    return a2 / (AX_PI * d * d) * max(dot(n, L), 0.0);
}
