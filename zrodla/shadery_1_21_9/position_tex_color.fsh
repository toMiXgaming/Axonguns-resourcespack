#version 330

// Nie ma moj_import: ten shader jest używany przy starcie, gdy paczki zasobów jeszcze nie istnieją.
layout(std140) uniform DynamicTransforms {
    mat4 ModelViewMat;
    vec4 ColorModulator;
    vec3 ModelOffset;
    mat4 TextureMat;
    float LineWidth;
};
layout(std140) uniform Projection {
    mat4 ProjMat;
};

uniform sampler2D Sampler0;

in vec2 texCoord0;
in vec4 vertexColor;
in vec2 axonGui;
flat in int axonHide;

out vec4 fragColor;

// AxonMap: przy otwartej mapie plugin ustawia graczowi czas gry, którego reszta z 24000 jest
// w [AXON_HUD_TIME, AXON_HUD_TIME + AXON_HUD_WINDOW) (OverlayLayout.HUD_TIME). Wtedy GUI chowa
// hotbar, serduszka, pasek doświadczenia i celownik.
#define AXON_HUD_TIME 12000.0
#define AXON_HUD_WINDOW 140.0

bool axonMapOpen(float gameTime) {
    float t = gameTime * 24000.0;
    return t >= AXON_HUD_TIME && t < AXON_HUD_TIME + AXON_HUD_WINDOW;
}

// Pozycja w pikselach GUI (0,0 w lewym górnym rogu) i rozmiar GUI, z rzutu ortogonalnego.
vec2 axonGuiSize(mat4 proj) {
    return vec2(2.0 / proj[0][0], -2.0 / proj[1][1]);
}

vec2 axonGuiPos(vec4 clip, mat4 proj) {
    return vec2(clip.x + 1.0, 1.0 - clip.y) * 0.5 * axonGuiSize(proj);
}

// Hotbar ze wszystkim nad nim (serduszka, głód, pancerz, doświadczenie) i celownik na środku.
bool axonInHud(vec2 pos, vec2 size, float hudHeight) {
    vec2 center = size * 0.5;
    bool hotbar = abs(pos.x - center.x) <= 92.0 && pos.y >= size.y - hudHeight;
    // Celownik i pod nim wskaźnik cooldownu ataku (pasek 16x4 pod celownikiem, pojawia się po kliknięciu LPM).
    bool crosshair = abs(pos.x - center.x) <= 10.0 && pos.y >= center.y - 10.0 && pos.y <= center.y + 22.0;
    return hotbar || crosshair;
}

void main() {
    if (axonHide == 1 && axonInHud(axonGui, axonGuiSize(ProjMat), 70.0)) {
        discard;
    }
    // AxonGuns: celowanie chowa tylko celownik i wskaźnik ataku pod nim
    if (axonHide == 2) {
        vec2 c = axonGuiSize(ProjMat) * 0.5;
        if (abs(axonGui.x - c.x) <= 10.0 && axonGui.y >= c.y - 10.0 && axonGui.y <= c.y + 22.0) {
            discard;
        }
    }
    vec4 color = texture(Sampler0, texCoord0) * vertexColor;
    if (color.a == 0.0) {
        discard;
    }
    fragColor = color * ColorModulator;
}
