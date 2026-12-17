// Okna UI v2, fragment (axonHud == 24, dane z axonUi2Vertex w axon_ui2.glsl).
// Motyw: grafit, bursztynowy akcent, zieleń = gotowe / włączone, czerwień = brak / niebezpieczne.
// Podświetlenie pod kursorem liczy shader w każdej klatce, serwer go nie wysyła.
// Motywy (0 = grafit z bursztynem): akcent i tło; reszta kolorów ramek wynika z nich.
// Kolejność musi się zgadzać z pl.axonitems.gui.ui.Ui2Themes.
// Dawna tablica AXON_UI2_THEME_ACCENT: odczyt o zmiennym indeksie kompilator AMD potrafi kopiować do pamięci scratch
// (setki KB na falę dla całego shadera), co dławi wszystkie okna; switch tego nie robi.
vec3 axonUi2ThemeAccentAt(int i) {
    switch (i) {
        case 0: return vec3(217.0, 179.0, 90.0) / 255.0;
        case 1: return vec3(122.0, 166.0, 214.0) / 255.0;
        case 2: return vec3(110.0, 196.0, 160.0) / 255.0;
        case 3: return vec3(232.0, 104.0, 124.0) / 255.0;
        case 4: return vec3(176.0, 136.0, 236.0) / 255.0;
        case 5: return vec3(72.0, 188.0, 226.0) / 255.0;
        case 6: return vec3(255.0, 204.0, 77.0) / 255.0;
        case 7: return vec3(255.0, 92.0, 214.0) / 255.0;
        case 8: return vec3(186.0, 232.0, 255.0) / 255.0;
        default: return vec3(0.0);
    }
}
// drugi kolor akcentu: motywy VIP i Elity mienią się między akcentem a tym kolorem
// Dawna tablica AXON_UI2_THEME_ACCENT2: odczyt o zmiennym indeksie kompilator AMD potrafi kopiować do pamięci scratch
// (setki KB na falę dla całego shadera), co dławi wszystkie okna; switch tego nie robi.
vec3 axonUi2ThemeAccent2At(int i) {
    switch (i) {
        case 0: return vec3(217.0, 179.0, 90.0) / 255.0;
        case 1: return vec3(122.0, 166.0, 214.0) / 255.0;
        case 2: return vec3(110.0, 196.0, 160.0) / 255.0;
        case 3: return vec3(255.0, 168.0, 112.0) / 255.0;
        case 4: return vec3(236.0, 120.0, 200.0) / 255.0;
        case 5: return vec3(110.0, 232.0, 172.0) / 255.0;
        case 6: return vec3(255.0, 132.0, 40.0) / 255.0;
        case 7: return vec3(96.0, 200.0, 255.0) / 255.0;
        case 8: return vec3(150.0, 160.0, 255.0) / 255.0;
        default: return vec3(0.0);
    }
}
// Dawna tablica AXON_UI2_THEME_BG: odczyt o zmiennym indeksie kompilator AMD potrafi kopiować do pamięci scratch
// (setki KB na falę dla całego shadera), co dławi wszystkie okna; switch tego nie robi.
vec3 axonUi2ThemeBgAt(int i) {
    switch (i) {
        case 0: return vec3(16.0, 17.0, 19.0) / 255.0;
        case 1: return vec3(14.0, 16.0, 20.0) / 255.0;
        case 2: return vec3(13.0, 18.0, 16.0) / 255.0;
        case 3: return vec3(21.0, 14.0, 16.0) / 255.0;
        case 4: return vec3(17.0, 14.0, 22.0) / 255.0;
        case 5: return vec3(11.0, 17.0, 22.0) / 255.0;
        case 6: return vec3(22.0, 18.0, 10.0) / 255.0;
        case 7: return vec3(16.0, 10.0, 22.0) / 255.0;
        case 8: return vec3(12.0, 18.0, 24.0) / 255.0;
        default: return vec3(0.0);
    }
}
vec3 AXON_UI2_BG = vec3(16.0, 17.0, 19.0) / 255.0;
vec3 AXON_UI2_AMBER = vec3(217.0, 179.0, 90.0) / 255.0;
vec3 AXON_UI2_AMBER_DIM = vec3(107.0, 90.0, 48.0) / 255.0;
const vec3 AXON_UI2_GREEN = vec3(147.0, 197.0, 107.0) / 255.0;
const vec3 AXON_UI2_RED = vec3(224.0, 97.0, 79.0) / 255.0;
vec3 AXON_UI2_EDGE = vec3(47.0, 48.0, 43.0) / 255.0;
vec3 AXON_UI2_EDGE2 = vec3(69.0, 70.0, 62.0) / 255.0;
// złoty gradient zapalonych przycisków i przełączników, w motywach z akcentu
vec3 AXON_UI2_LIT_HI = vec3(0.89, 0.753, 0.416);
vec3 AXON_UI2_LIT_LO = vec3(0.788, 0.635, 0.29);
// przesunięcie ciemnych powierzchni (panele, wiersze) w stronę tła motywu
vec3 AXON_UI2_TINT = vec3(0.0);
vec3 AXON_UI2_ACC_A = vec3(217.0, 179.0, 90.0) / 255.0;
vec3 AXON_UI2_ACC_B = vec3(217.0, 179.0, 90.0) / 255.0;
int axonUi2ThemeId = 0;

void axonUi2Theme(int t) {
    axonUi2ThemeId = t;
    if (t <= 0 || t > 8) return;
    vec3 acc = axonUi2ThemeAccentAt(t);
    vec3 bg = axonUi2ThemeBgAt(t);
    AXON_UI2_AMBER = acc;
    AXON_UI2_AMBER_DIM = acc * 0.49;
    AXON_UI2_BG = bg;
    AXON_UI2_EDGE = bg * 2.6 + acc * 0.06;
    AXON_UI2_EDGE2 = bg * 3.8 + acc * 0.08;
    AXON_UI2_LIT_HI = min(acc * 1.05 + 0.02, vec3(1.0));
    AXON_UI2_LIT_LO = acc * 0.86;
    AXON_UI2_TINT = (bg - axonUi2ThemeBgAt(0)) * 1.4;
    AXON_UI2_ACC_A = acc;
    AXON_UI2_ACC_B = axonUi2ThemeAccent2At(t);
}

// VIP i Elita: akcent zależy od miejsca na ekranie i czasu (wolna fala między dwoma kolorami)
void axonUi2ThemeAt(vec2 q, float t) {
    if (axonUi2ThemeId < 3) return;
    float s = 0.5 + 0.5 * sin(q.x / 95.0 + q.y / 170.0 - t * (axonUi2ThemeId >= 6 ? 1.1 : 0.7));
    vec3 acc = mix(AXON_UI2_ACC_A, AXON_UI2_ACC_B, s);
    AXON_UI2_AMBER = acc;
    AXON_UI2_AMBER_DIM = acc * 0.55;
    AXON_UI2_LIT_HI = min(acc * 1.05 + 0.02, vec3(1.0));
    AXON_UI2_LIT_LO = acc * 0.86;
}

// Elita: światło biegnące po obwodzie pudełka (0..1 przy krawędzi w miejscu świateł)
float axonUi2Runner(vec2 p, vec2 size, float t) {
    vec2 c = p - size * 0.5;
    float per = 2.0 * (size.x + size.y);
    // pozycja na obwodzie liczona od lewego górnego rogu zgodnie z ruchem wskazówek
    float u;
    vec2 a = abs(c) / max(size * 0.5, vec2(1.0));
    if (a.y >= a.x) u = c.y < 0.0 ? p.x : size.x + size.y + (size.x - p.x);
    else u = c.x > 0.0 ? size.x + p.y : 2.0 * size.x + size.y + (size.y - p.y);
    float head = fract(t * 0.09) * per;
    float dist = mod(head - u + per, per);
    float tail = 1.0 - smoothstep(0.0, 140.0, dist);
    float dist2 = mod(head + per * 0.5 - u + per, per);
    return max(tail, 1.0 - smoothstep(0.0, 140.0, dist2));
}
const vec3 AXON_UI2_TEXT = vec3(201.0, 199.0, 192.0) / 255.0;

// prostokąt ze ściętymi rogami (lewy górny i prawy dolny), odległość ze znakiem
float axonUi2Clip(vec2 p, vec2 size, float cut) {
    vec2 q = p - size * 0.5;
    float box = max(abs(q.x) - size.x * 0.5, abs(q.y) - size.y * 0.5);
    float c1 = (cut - (p.x + p.y)) * 0.70710678;
    float c2 = ((p.x + p.y) - (size.x + size.y - cut)) * 0.70710678;
    return max(box, max(c1, c2));
}

// prostokąt bez zaokrągleń
float axonUi2Box(vec2 p, vec2 size) {
    vec2 q = abs(p - size * 0.5) - size * 0.5;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
}

// ramka 1 px po wewnętrznej stronie krawędzi (d = odległość od krawędzi kształtu)
float axonUi2Rim(float d, float aa) {
    return (1.0 - smoothstep(-aa, aa, d)) * (1.0 - smoothstep(1.0 - aa, 1.0 + aa, -d));
}

// narożniki „celownika” wokół pudełka: krótkie L odsunięte o gap
float axonUi2Brackets(vec2 p, vec2 size, float gap, float len, float aa) {
    vec2 lo = vec2(-gap), hi = size + gap;
    vec2 q = min(p - lo, hi - p);
    if (q.x < -1.0 || q.y < -1.0) return 0.0;
    float onEdge = 1.0 - smoothstep(1.2 - aa, 1.2 + aa, min(q.x, q.y));
    float inCorner = step(max(q.x, q.y), len);
    float out_ = step(min(q.x, q.y), 1.2);
    return onEdge * inCorner * out_;
}

// paleta pikseli (rodzaje 21..31 × 4 stany); musi się zgadzać z Ui2.PIXEL_PALETTE w AxonItems
// Dawna tablica AXON_UI2_PIXEL: odczyt o zmiennym indeksie kompilator AMD potrafi kopiować do pamięci scratch
// (setki KB na falę dla całego shadera), co dławi wszystkie okna; switch tego nie robi.
vec3 axonUi2PixelAt(int i) {
    switch (i) {
        case 0: return vec3(34.0, 58.0, 120.0) / 255.0;
        case 1: return vec3(52.0, 86.0, 170.0) / 255.0;
        case 2: return vec3(74.0, 118.0, 200.0) / 255.0;
        case 3: return vec3(150.0, 180.0, 230.0) / 255.0;
        case 4: return vec3(70.0, 110.0, 40.0) / 255.0;
        case 5: return vec3(98.0, 148.0, 52.0) / 255.0;
        case 6: return vec3(124.0, 178.0, 66.0) / 255.0;
        case 7: return vec3(150.0, 170.0, 80.0) / 255.0;
        case 8: return vec3(40.0, 80.0, 30.0) / 255.0;
        case 9: return vec3(56.0, 100.0, 40.0) / 255.0;
        case 10: return vec3(80.0, 130.0, 60.0) / 255.0;
        case 11: return vec3(70.0, 90.0, 50.0) / 255.0;
        case 12: return vec3(200.0, 190.0, 130.0) / 255.0;
        case 13: return vec3(225.0, 215.0, 160.0) / 255.0;
        case 14: return vec3(180.0, 160.0, 100.0) / 255.0;
        case 15: return vec3(180.0, 100.0, 50.0) / 255.0;
        case 16: return vec3(90.0, 65.0, 40.0) / 255.0;
        case 17: return vec3(120.0, 90.0, 60.0) / 255.0;
        case 18: return vec3(150.0, 115.0, 80.0) / 255.0;
        case 19: return vec3(160.0, 110.0, 90.0) / 255.0;
        case 20: return vec3(70.0, 70.0, 70.0) / 255.0;
        case 21: return vec3(110.0, 110.0, 110.0) / 255.0;
        case 22: return vec3(145.0, 145.0, 145.0) / 255.0;
        case 23: return vec3(130.0, 125.0, 120.0) / 255.0;
        case 24: return vec3(240.0, 240.0, 245.0) / 255.0;
        case 25: return vec3(200.0, 205.0, 215.0) / 255.0;
        case 26: return vec3(225.0, 225.0, 220.0) / 255.0;
        case 27: return vec3(25.0, 25.0, 25.0) / 255.0;
        case 28: return vec3(55.0, 55.0, 60.0) / 255.0;
        case 29: return vec3(80.0, 55.0, 30.0) / 255.0;
        case 30: return vec3(130.0, 95.0, 55.0) / 255.0;
        case 31: return vec3(175.0, 140.0, 90.0) / 255.0;
        case 32: return vec3(170.0, 50.0, 45.0) / 255.0;
        case 33: return vec3(210.0, 120.0, 40.0) / 255.0;
        case 34: return vec3(220.0, 190.0, 60.0) / 255.0;
        case 35: return vec3(130.0, 200.0, 60.0) / 255.0;
        case 36: return vec3(60.0, 140.0, 150.0) / 255.0;
        case 37: return vec3(100.0, 150.0, 210.0) / 255.0;
        case 38: return vec3(50.0, 70.0, 160.0) / 255.0;
        case 39: return vec3(120.0, 60.0, 150.0) / 255.0;
        case 40: return vec3(190.0, 90.0, 150.0) / 255.0;
        case 41: return vec3(100.0, 70.0, 45.0) / 255.0;
        case 42: return vec3(230.0, 100.0, 20.0) / 255.0;
        case 43: return vec3(110.0, 40.0, 40.0) / 255.0;
        default: return vec3(0.0);
    }
}

vec4 axonUi2BoxColorBase();

vec4 axonUi2BoxColor() {
    axonUi2Theme(int(axonHudExtra.z + 0.5));
    axonUi2ThemeAt(axonHudExtra.xy + axonHudLocal, GameTime * 24000.0 / 20.0);
    vec4 c = axonUi2BoxColorBase();
    if (axonUi2ThemeId > 0) {
        // tylko ciemne powierzchnie: akcenty, zieleń i czerwień zostają czyste
        float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
        c.rgb = max(c.rgb + AXON_UI2_TINT * (1.0 - smoothstep(0.08, 0.22, lum)), vec3(0.0));
    }
    return c;
}

vec4 axonUi2BoxColorBase() {
    vec2 size = axonHudBox.xy;
    int kind = int(axonHudBox.z + 0.5);
    int state = int(axonHudBox.w + 0.5);
    vec2 p = axonHudLocal;
    vec2 cur = axonCursor * vec2(640.0, 384.0) - axonHudExtra.xy;
    float aa = max(fwidth(p.x), 1e-3);
    float t = GameTime * 24000.0 / 20.0;
    float v = clamp(p.y / max(size.y, 1.0), 0.0, 1.0);
    bool hot = cur.x >= 0.0 && cur.y >= 0.0 && cur.x < size.x && cur.y < size.y;
    float inBox = 1.0 - smoothstep(-aa, aa, axonUi2Box(p, size));

    if (kind >= 21) {
        // piksel obrazka (teren mapy): pełny kolor z palety, bez ramki i poświaty
        int idx = clamp((kind - 21) * 4 + state, 0, 43);
        return vec4(axonUi2PixelAt(idx), 1.0);
    }

    if (kind == 0) {
        // tło okna: nieprzezroczysty grafit, delikatna siatka co 20 px, ukośne paski i winieta;
        // świat za oknem jest zasłonięty, więc ruch głową rusza tylko kursor
        vec2 q = axonHudExtra.xy + p;
        vec3 col = AXON_UI2_BG;
        vec2 g = abs(fract(q / 20.0 + 0.5) - 0.5) * 20.0;
        float grid = 1.0 - smoothstep(0.0, 0.8, min(g.x, g.y));
        col = mix(col, AXON_UI2_AMBER, 0.035 * grid);
        float hatch = step(fract((q.x + q.y) / 3.5), 0.3);
        col += vec3(0.006) * hatch;
        vec2 e = q / vec2(640.0, 384.0) - vec2(0.45, 0.4);
        col *= 1.0 - 0.55 * smoothstep(0.15, 0.85, length(e * vec2(1.1, 1.0)));
        // narożniki ekranu (dół): bursztynowe L
        vec2 bl = vec2(q.x - 4.0, 380.0 - q.y);
        vec2 br = vec2(636.0 - q.x, 380.0 - q.y);
        float lc = 0.0;
        lc = max(lc, step(0.0, bl.x) * step(0.0, bl.y) * step(min(bl.x, bl.y), 1.0) * step(max(bl.x, bl.y), 13.0));
        lc = max(lc, step(0.0, br.x) * step(0.0, br.y) * step(min(br.x, br.y), 1.0) * step(max(br.x, br.y), 13.0));
        col = mix(col, AXON_UI2_AMBER, 0.6 * lc);
        col += (axonHash(dot(floor(q * 2.0), vec2(1.0, 1291.0))) - 0.5) * 0.008;
        if (axonUi2ThemeId >= 3) {
            // VIP: delikatna poświata akcentu od góry okna
            col += AXON_UI2_AMBER * 0.05 * (1.0 - smoothstep(0.0, 160.0, q.y));
        }
        if (axonUi2ThemeId >= 6) {
            // Elita: zorza (dwie wolne plamy w kolorach akcentu), ukośny połysk i migoczące iskry
            vec2 c1 = vec2(320.0 + 220.0 * sin(t * 0.13), 120.0 + 70.0 * cos(t * 0.17));
            vec2 c2 = vec2(320.0 + 240.0 * cos(t * 0.11 + 1.7), 270.0 + 60.0 * sin(t * 0.15 + 0.6));
            col += AXON_UI2_ACC_A * 0.10 * exp(-dot(q - c1, q - c1) / 26000.0);
            col += AXON_UI2_ACC_B * 0.09 * exp(-dot(q - c2, q - c2) / 30000.0);
            float band = fract((q.x * 0.6 + q.y) / 900.0 - t * 0.02);
            col += AXON_UI2_AMBER * 0.06 * smoothstep(0.0, 0.08, band) * (1.0 - smoothstep(0.08, 0.2, band));
            vec2 cell = floor(q / 14.0);
            float h = axonHash(dot(cell, vec2(1.0, 517.0)));
            if (h > 0.93) {
                vec2 sp = (cell + 0.5 + 0.3 * vec2(axonHash(h * 91.0) - 0.5, axonHash(h * 37.0) - 0.5)) * 14.0;
                float tw = pow(0.5 + 0.5 * sin(t * (1.5 + 2.0 * h) + h * 60.0), 6.0);
                float sd = length(q - sp);
                col += mix(AXON_UI2_ACC_A, vec3(1.0), 0.4) * tw * (0.5 * (1.0 - smoothstep(0.0, 1.3, sd)) + 0.12 * exp(-sd * sd / 10.0));
            }
        }
        return vec4(col, 1.0);
    }

    if (kind == 16) {
        // zaciemnienie całego okna pod okienkiem (np. wybór ilości)
        return vec4(vec3(0.024, 0.027, 0.031), 0.62);
    }

    if (kind == 11) {
        // ikona wektorowa (style 12..31 okna v1); stan 1 = akcent, 2 = przygaszona
        float gd = axonUiIcon(12 + int(axonHudAcc2.x + 0.5), p - (size - 16.0) * 0.5);
        float glyph = 1.0 - smoothstep(-aa * 0.75, aa * 0.75, gd);
        vec3 ic = state == 1 ? AXON_UI2_AMBER : (state == 3 ? AXON_UI2_GREEN : AXON_UI2_TEXT);
        return vec4(ic, glyph * (state == 2 ? 0.45 : 1.0));
    }

    if (kind == 10) {
        // linia oddzielająca: 1 px w środku wysokości pudełka; stan 1 = akcent
        float m = 1.0 - smoothstep(0.5 - aa, 0.5 + aa, abs(p.y - size.y * 0.5));
        float span = step(0.0, p.x) * step(p.x, size.x);
        return vec4(state == 1 ? AXON_UI2_AMBER : AXON_UI2_EDGE, m * span * (state == 1 ? 0.8 : 1.0));
    }

    if (kind == 12) {
        // ramka zaznaczenia: narożniki celownika wokół pudełka (stan 2 = czerwone)
        float b = axonUi2Brackets(p, size, 3.0, 6.0, aa);
        return vec4(state == 2 ? AXON_UI2_RED : AXON_UI2_AMBER, b);
    }

    if (kind == 17) {
        // zablokowane: ukośne paski na wierzchu
        float s = step(fract((p.x + p.y) / 6.0), 0.5);
        return vec4(vec3(0.03), inBox * (0.35 + 0.25 * s));
    }

    if (kind == 15) {
        // kropka stanu: 0 zielona, 1 bursztynowa, 2 czerwona, 3 szara
        vec3 dc = state == 0 ? AXON_UI2_GREEN : state == 1 ? AXON_UI2_AMBER : state == 2 ? AXON_UI2_RED : vec3(0.42);
        float d = length(p - size * 0.5) - min(size.x, size.y) * 0.5 + 0.5;
        vec4 o = vec4(dc, 1.0 - smoothstep(-aa, aa, d));
        float pulse = state == 0 || state == 1 ? 0.5 + 0.5 * sin(t * 3.5) : 0.0;
        vec4 glow = vec4(dc, (0.25 + 0.25 * pulse) * (1.0 - smoothstep(0.0, 4.0 + 2.0 * pulse, d)));
        return axonUiOver(o, glow);
    }

    if (kind == 13) {
        // tor paska postępu
        float d = axonUi2Box(p, size);
        vec4 o = vec4(vec3(0.047, 0.051, 0.055), 1.0 - smoothstep(-aa, aa, d));
        o.rgb = mix(o.rgb, vec3(0.165, 0.17, 0.157), axonUi2Rim(d, aa));
        return o;
    }

    if (kind == 14) {
        // wypełnienie paska: 0 bursztyn w paski, 1 zielone, 2 czerwone, 3 szare
        vec3 fc = state == 1 ? AXON_UI2_GREEN : state == 2 ? AXON_UI2_RED : state == 3 ? vec3(0.55) : AXON_UI2_AMBER;
        float stripe = step(fract(p.x / 3.5), 0.72);
        return vec4(mix(fc * 0.82, fc, stripe), inBox);
    }

    if (kind == 1 || kind == 19) {
        // panel (1) ze ściętymi rogami i wnęka (19): ciemniejsza, bez cienia
        float d = axonUi2Clip(p, size, kind == 1 ? 5.0 : 0.0);
        if (kind == 19) d = axonUi2Box(p, size);
        float inside = 1.0 - smoothstep(-aa, aa, d);
        vec3 col = kind == 1 ? mix(vec3(0.102, 0.106, 0.114), vec3(0.078, 0.082, 0.09), v)
                             : vec3(0.047, 0.051, 0.055);
        if (kind == 1) col += vec3(0.04) * (1.0 - smoothstep(0.0, 1.5, p.y));
        if (state == 1) col = mix(col, AXON_UI2_AMBER, 0.06);
        vec3 edge = state == 1 ? AXON_UI2_AMBER_DIM : (state == 2 ? vec3(0.48, 0.23, 0.19) : AXON_UI2_EDGE);
        float rimK = axonUi2Rim(d, aa);
        col = mix(col, edge, rimK);
        vec4 under = vec4(0.0, 0.0, 0.0, kind == 1 ? 0.45 * (1.0 - smoothstep(-2.0, 8.0, d - 2.0)) : 0.0);
        if (kind == 1 && axonUi2ThemeId >= 3) {
            // VIP: górna krawędź panelu w kolorze akcentu
            float top = (1.0 - smoothstep(0.0, 1.2, p.y)) * inside;
            col = mix(col, AXON_UI2_AMBER, 0.55 * top);
        }
        if (kind == 1 && axonUi2ThemeId >= 6) {
            // Elita: świetlne smugi biegną po ramce panelu i lekko świecą na zewnątrz
            float run = axonUi2Runner(p, size, t);
            col = mix(col, min(AXON_UI2_AMBER * 1.25, vec3(1.0)), rimK * run);
            float halo = (1.0 - smoothstep(0.0, 6.0, d)) * step(0.0, d) * run;
            under = axonUiOver(vec4(AXON_UI2_AMBER, 0.35 * halo), under);
        }
        return axonUiOver(vec4(col, inside), under);
    }

    bool off = state == 2 && kind != 18;
    bool lit = state == 1;
    bool hov = hot && !off;
    float d = axonUi2Box(p, size);
    float inside = 1.0 - smoothstep(-aa, aa, d);
    float rim = axonUi2Rim(d, aa);
    vec3 col = vec3(0.0);
    float alpha = 0.0;
    vec4 under = vec4(0.0);

    if (kind == 2) {
        // wiersz ustawienia: ciemna belka z ramką; najechany / aktywny = bursztynowa ramka, pasek z lewej
        // (bez światła pod kursorem); stan 3 = niebezpieczny (czerwony przy najechaniu)
        vec3 hl = state == 3 ? AXON_UI2_RED : AXON_UI2_AMBER;
        col = mix(vec3(0.094, 0.098, 0.106), vec3(0.075, 0.078, 0.086), v);
        alpha = 1.0;
        vec3 edge = vec3(0.165, 0.17, 0.157);
        if (hov || lit) {
            col = mix(col, hl, 0.07);
            edge = hl;
            under = vec4(hl, 0.16 * (1.0 - smoothstep(0.0, 7.0, d)));
            float bar = step(0.0, p.x) * step(p.x, 2.0) * step(0.0, p.y) * step(p.y, size.y);
            col = mix(col, hl, bar);
        }
        col = mix(col, edge, rim);
        // wyłączony: przygaszony kolor zamiast przezroczystości (inaczej prześwituje świat)
        if (off) col = mix(col, AXON_UI2_BG, 0.45);
    } else if (kind == 3) {
        // karta w szynie: aktywna = bursztynowy gradient od lewej, ramka i pasek; najechana = jaśniejsze tło
        float sep = (1.0 - smoothstep(0.5 - aa, 0.5 + aa, abs(p.y - (size.y - 0.5)))) * step(0.0, p.x) * step(p.x, size.x);
        col = vec3(0.133, 0.137, 0.125);
        // stan 3: lista bez kresek między wierszami (np. szyna warsztatu)
        alpha = state == 3 ? 0.0 : sep * 0.9;
        if (hov && !lit) {
            col = vec3(0.16, 0.165, 0.17);
            alpha = max(alpha, 0.6 * inside);
            col = mix(col, AXON_UI2_EDGE2, rim);
        }
        if (lit) {
            float g = 1.0 - clamp(p.x / size.x, 0.0, 1.0);
            col = mix(vec3(0.09, 0.09, 0.08), AXON_UI2_AMBER, 0.04 + 0.13 * g);
            alpha = inside;
            col = mix(col, AXON_UI2_AMBER_DIM, rim);
            float bar = step(0.0, p.x) * step(p.x, 2.0) * step(0.0, p.y) * step(p.y, size.y);
            col = mix(col, AXON_UI2_AMBER, bar);
        }
    } else if (kind == 4) {
        // zakładka (chip): aktywna = bursztynowa ramka, tło i podkreślenie
        col = vec3(0.067, 0.071, 0.078);
        alpha = inside;
        vec3 edge = vec3(0.2, 0.204, 0.184);
        if (hov) edge = vec3(0.42, 0.416, 0.376);
        if (lit) {
            col = mix(col, AXON_UI2_AMBER, 0.08);
            edge = AXON_UI2_AMBER;
            float ul = step(size.y - 1.5, p.y) * step(p.y, size.y) * step(0.0, p.x) * step(p.x, size.x);
            col = mix(col, AXON_UI2_AMBER, ul);
        }
        col = mix(col, edge, rim);
    } else if (kind == 5) {
        // komórka przełącznika z wartościami: wybrana = bursztynowe wypełnienie, najechana = obrys
        col = vec3(0.047, 0.051, 0.055);
        alpha = inside;
        if (lit) col = mix(AXON_UI2_LIT_HI, AXON_UI2_LIT_LO, v);
        vec3 edge = vec3(0.227, 0.231, 0.208);
        col = mix(col, edge, rim * (lit ? 0.0 : 1.0));
        if (hov) {
            float in2 = axonUi2Rim(d + 1.0, aa) + rim;
            col = mix(col, lit ? vec3(1.0, 0.95, 0.78) : AXON_UI2_AMBER, clamp(in2, 0.0, 1.0));
            if (!lit) col = mix(col, AXON_UI2_AMBER, 0.12 * (1.0 - clamp(in2, 0.0, 1.0)));
        }
        if (off) col = mix(col, AXON_UI2_BG, 0.5);
    } else if (kind == 6) {
        // przełącznik tak/nie: tor z gałką (stan 1 = włączony, zielony, gałka z prawej)
        float k = clamp(axonHudAcc2.z, 0.0, 1.0);
        bool on = k > 0.5;
        col = mix(vec3(0.047, 0.051, 0.055), vec3(0.06, 0.08, 0.05), k);
        alpha = inside;
        vec3 edge = mix(vec3(0.227, 0.231, 0.208), vec3(0.373, 0.498, 0.267), k);
        if (hov) edge = on ? AXON_UI2_GREEN : AXON_UI2_AMBER;
        col = mix(col, edge, rim);
        float kw = size.y - 6.0;
        float kx = mix(3.0, size.x - 3.0 - kw * 1.3, k);
        float kd = axonUi2Box(p - vec2(kx, 3.0), vec2(kw * 1.3, kw));
        float knob = 1.0 - smoothstep(-aa, aa, kd);
        // ślad za gałką, gdy jedzie
        float moving = 4.0 * k * (1.0 - k);
        col = mix(col, AXON_UI2_GREEN, 0.25 * moving * step(p.x, kx) * inside);
        col = mix(col, mix(vec3(0.29, 0.294, 0.27), AXON_UI2_GREEN, k), knob);
        if (off) col = mix(col, AXON_UI2_BG, 0.5);
    } else if (kind == 7) {
        // przycisk: 0 obrys, 1 główny (bursztynowy), 2 wyłączony, 3 niebezpieczny
        float dc = axonUi2Clip(p, size, 4.0);
        inside = 1.0 - smoothstep(-aa, aa, dc);
        rim = axonUi2Rim(dc, aa);
        if (lit) {
            col = mix(AXON_UI2_LIT_HI, AXON_UI2_LIT_LO, v);
            if (hov) {
                // najechany: tylko jaśniejszy, bez poświaty i smugi pod kursorem
                col += vec3(0.07);
            } else if (axonUi2ThemeId >= 3) {
                // VIP i Elita: główny przycisk co kilka sekund błyska smugą i lekko świeci
                float sweep = fract(t * 0.28) * (size.x * 3.0 + 80.0) - 40.0;
                col += vec3(0.16) * (1.0 - smoothstep(0.0, 9.0, abs(p.x - sweep - (p.y - size.y * 0.5) * 0.8)));
                under = vec4(AXON_UI2_AMBER, 0.16 * (1.0 - smoothstep(0.0, 7.0, dc)));
            }
        } else {
            col = state == 2 ? vec3(0.067, 0.071, 0.078) : vec3(0.086, 0.09, 0.102);
            vec3 edge = state == 3 ? vec3(0.48, 0.23, 0.19) : state == 2 ? vec3(0.165, 0.17, 0.157) : AXON_UI2_EDGE2;
            if (hov) {
                edge = state == 3 ? AXON_UI2_RED : AXON_UI2_AMBER;
                col = mix(col, edge, 0.12);
                under = vec4(edge, (0.17 + 0.07 * sin(t * 5.0)) * (1.0 - smoothstep(0.0, 7.0, dc)));
            }
            col = mix(col, edge, rim);
        }
        alpha = inside;
    } else if (kind == 8) {
        // klawisz (podpowiedź): ciemna nakładka z jaśniejszą ramką
        col = vec3(0.118, 0.122, 0.11);
        alpha = inside;
        col = mix(col, vec3(0.27, 0.275, 0.243), rim);
    } else if (kind == 9) {
        // zamknij: ramka z krzyżykiem, najechany czerwony
        col = hov ? vec3(0.2, 0.08, 0.07) : vec3(0.075, 0.078, 0.086);
        alpha = inside;
        vec3 edge = hov ? AXON_UI2_RED : vec3(0.227, 0.231, 0.208);
        col = mix(col, edge, rim);
        vec2 c = size * 0.5;
        float s = min(size.x, size.y) * 0.2;
        float x = min(axonSegment(p, c - vec2(s), c + vec2(s)), axonSegment(p, c + vec2(-s, s), c + vec2(s, -s)));
        float m = 1.0 - smoothstep(0.7 - aa, 0.7 + aa, x);
        col = mix(col, hov ? vec3(1.0, 0.75, 0.7) : AXON_UI2_TEXT, m);
    } else if (kind == 18) {
        // kafel przedmiotu: 0 zwykły, 1 gotowy (zielony pasek), 2 brakuje (czerwony pasek), 3 zablokowany
        col = mix(vec3(0.09, 0.094, 0.106), vec3(0.067, 0.071, 0.078), v);
        alpha = inside;
        vec3 edge = vec3(0.165, 0.169, 0.157);
        if (state == 1) col += AXON_UI2_GREEN * 0.10 * (1.0 - smoothstep(0.0, size.y, length(p - vec2(size.x * 0.5, size.y * 1.2))));
        if (state == 2) col += AXON_UI2_RED * 0.07 * (1.0 - smoothstep(0.0, size.y, length(p - vec2(size.x * 0.5, size.y * 1.2))));
        if (state == 3) {
            float s = step(fract((p.x + p.y) / 5.0), 0.5);
            col = mix(vec3(0.071, 0.075, 0.082), vec3(0.055, 0.059, 0.063), s);
        }
        if (hot) {
            col = mix(col, AXON_UI2_AMBER, 0.16 * (1.0 - smoothstep(0.0, size.x, length(p - size * 0.5))));
            edge = state == 2 ? AXON_UI2_RED : AXON_UI2_AMBER;
            under = vec4(edge, 0.3 * (1.0 - smoothstep(0.0, 8.0, d)));
        }
        col = mix(col, edge, rim);
        float bar = step(size.y - 1.5, p.y) * step(p.y, size.y) * step(0.0, p.x) * step(p.x, size.x);
        if (state == 1) col = mix(col, AXON_UI2_GREEN, bar);
        if (state == 2) col = mix(col, AXON_UI2_RED, bar);
        if (hot) {
            float b = axonUi2Brackets(p, size, 2.5, 5.0, aa);
            vec4 o = axonUiOver(vec4(col, alpha), under);
            return axonUiOver(vec4(edge, b), o);
        }
    } else if (kind == 20) {
        // plakietka pod krótki napis: 0 bursztynowa, 1 obrys, 2 czerwona, 3 zielona
        if (state == 1) {
            col = vec3(0.067, 0.071, 0.078);
            col = mix(col, AXON_UI2_EDGE2, rim);
        } else {
            col = state == 2 ? AXON_UI2_RED : state == 3 ? AXON_UI2_GREEN : AXON_UI2_AMBER;
        }
        alpha = inside;
    }
    return axonUiOver(vec4(col, alpha * inside), under);
}
