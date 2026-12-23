// Okna UI v2 (AxonItems, pl.axonitems.gui.ui.Ui2): grafitowy motyw z bursztynowym akcentem, pełne tło.
// Encje jak w axonUiVertex (UiDisplays), ale alfa tekstu 250..242 (250 - motyw) i czcionka axon:ui2.
// Jeden znak = jedno pudełko o dowolnym rozmiarze (co 4 px):
//   kolor znaku: R = x / 2 (młodsze 8 bitów), G = y / 2, B = rodzaj 5 bitów | stan 2 bity << 5 | najstarszy bit x / 2 << 7
//   glif czcionki axon:ui2 to 1 × 1 px, a jego teksel niesie rozmiar:
//     R = szerokość / 4 - 1 (0..159), G = wysokość / 4 - 1 (0..95), B = 90, A = 245 (znacznik)
//   ikona (rodzaj 11) ma zawsze 22 × 22, a R tekselu to numer ikony (0..19, jak style 12..31 okna v1)
//   rodzaje 21..31 to piksele (np. teren mapy): kolor z palety AXON_UI2_PIXEL[(rodzaj - 21) * 4 + stan]
// Rodzaje i stany: pl.axonitems.gui.ui.Ui2 (muszą się zgadzać).
#define AXON_UI2_ALPHA 250.0
#define AXON_UI2_MARK_A 245.0
#define AXON_UI2_MARK_B 90.0
#define AXON_UI2_ICON 11

float axonUi2Z(int kind) {
    // kolejność w głąb: tło, panele, wiersze i przyciski, ich wnętrze, ikony i ramki zaznaczenia;
    // napisy okna mają -0,9960, więc zawsze leżą nad pudełkami
    if (kind == 0) return -0.98900;
    if (kind == 16) return -0.99450;                        // zaciemnienie pod okienkiem
    if (kind == 1 || kind == 19) return -0.99050;
    if (kind == 5 || kind == 6 || kind == 14 || kind == 15 || kind == 20) return -0.99250;
    if (kind == 11 || kind == 12 || kind == 17) return -0.99300;
    return -0.99200;
}

bool axonUi2Vertex() {
    if (ProjMat[2][3] == 0.0 || !axonMapOpen(GameTime)) {
        return false;
    }
    float a = floor(Color.a * 255.0 + 0.5);
    // alfa 250 = motyw 0, 249 = motyw 1 … 242 = motyw 8 (Ui2Themes w AxonItems)
    if (a < AXON_UI2_ALPHA - 8.5 || a > AXON_UI2_ALPHA + 0.5) {
        return false;
    }
    float theme = AXON_UI2_ALPHA - a;
    vec4 view = vec4(-Position.x, Position.y, -Position.z, 1.0);
    float az = abs(view.z);
    if (az > AXON_UI_FAR) {
        return false;
    }
    int vc = gl_VertexID % 4;
    vec2 cv = vec2(vc == 2 || vc == 3 ? 1.0 : 0.0, vc == 1 || vc == 2 ? 1.0 : 0.0);
    vec2 atlas = vec2(textureSize(Sampler0, 0));
    vec4 tx = texelFetch(Sampler0, ivec2(floor(UV0 * atlas - cv + 0.5)), 0);
    if (abs(tx.a * 255.0 - AXON_UI2_MARK_A) > 0.5 || abs(tx.b * 255.0 - AXON_UI2_MARK_B) > 0.5) {
        // znak spoza czcionki axon:ui2 (np. stara paczka): nie rysujemy go wcale
        gl_Position = vec4(-10.0, -10.0, -10.0, 1.0);
        return true;
    }
    float lvl = axonUiLayer(az);
    float prog = clamp((az - lvl) / AXON_UI_ANIM, 0.0, 1.0);
    ivec3 c = ivec3(floor(Color.rgb * 255.0 + 0.5));
    int kind = c.b & 31;
    int state = (c.b >> 5) & 3;
    vec2 org = vec2(float(c.r | ((c.b >> 7) << 8)), float(c.g)) * 2.0;
    int tr = int(tx.r * 255.0 + 0.5);
    int tg = int(tx.g * 255.0 + 0.5);
    vec2 size = kind == AXON_UI2_ICON ? vec2(22.0) : vec2(float(tr + 1), float(tg + 1)) * 4.0;
    // Animacje:
    //  - przełącznik w warstwie 200 (osobna encja): odsunięcie to położenie gałki (0 = wył., 1 = wł.);
    //  - rama okna (tło, panele, szyna, zamknij, linie, klawisze) stoi w miejscu;
    //  - treść wjeżdża kaskadą od góry: każde pudełko rusza z opóźnieniem zależnym od y.
    float knob = state == 1 ? 1.0 : 0.0;
    float show = 1.0;
    if (kind == 6 && lvl > 150.0 && lvl < 350.0) {
        knob = prog;
        knob = knob * knob * (3.0 - 2.0 * knob);
    } else if (!(kind == 0 || kind == 1 || kind == 3 || kind == 8 || kind == 9 || kind == 10 || kind == 16 || org.x < 130.0)) {
        float delay = 0.45 * clamp((org.y - 50.0) / 300.0, 0.0, 1.0);
        show = clamp((1.0 - prog - delay) / 0.55, 0.0, 1.0);
        show = show * show * (3.0 - 2.0 * show);
        org.y += 8.0 * (1.0 - show);
    }
    axonCursor = axonCursorAt(AXON_ITEMS_CURSOR_RANGE);
    // margines na poświatę i cień poza pudełkiem
    float pad = kind == 0 || kind == 16 || kind >= 21 ? 0.0 : 8.0;
    vec2 local = mix(vec2(-pad), size + pad, cv);
    // Wierzch (np. dymek warsztatu nad kaflami): osobna encja w warstwie 200 bez przełączników. Głębia idzie
    // według rodzaju, więc bez tego panel dymka leżałby pod kaflami (-0,9920) i robił w nich dziurę. Przesunięcie
    // trzyma panel (-0,99305) przed kaflami i ramkami spodu (-0,9930), a całą warstwę za napisami (-0,9960).
    float z = axonUi2Z(kind);
    if (kind != 6 && lvl > 150.0 && lvl < 350.0) z -= 0.00255;
    gl_Position = axonUiClip(org + local, z);
    axonHud = 24;
    axonHudLocal = local;
    axonHudBox = vec4(size, float(kind), float(state));
    axonHudExtra = vec4(org, theme, show);
    axonHudAcc2 = vec4(float(tr), float(tg), knob, 0.0);
    vertexColor = vec4(1.0);
    texCoord0 = UV0;
    return true;
}
