#version 330

#moj_import <minecraft:fog.glsl>
#moj_import <minecraft:dynamictransforms.glsl>

uniform sampler2D Sampler0;

in float sphericalVertexDistance;
in float cylindricalVertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;

out vec4 fragColor;

// Napis okna UI (Inter, TTF; znacznik: odległość -1 z rendertype_text_intensity.vsh). Piksel jest albo
// pełną literą, albo go nie ma. Napisy i pudełka okna gra rysuje w osobnych partiach w nieustalonej
// kolejności: gdy napis szedł pierwszy, półprzezroczysty brzeg litery mieszał się z tym, co było pod oknem,
// a pudełko rysowane potem nie przykrywało go (głębia), więc brzegi liter prześwitywały (fioletowe piksele).
// Pokrycie liczone dwuliniowo z 4 tekseli (atlas ma ok. 0,7 piksela ekranu na teksel), próg w połowie.
bool axonUiLabelColor(out vec4 outColor) {
    ivec2 sz = textureSize(Sampler0, 0);
    vec2 p = texCoord0 * vec2(sz) - 0.5;
    ivec2 i = ivec2(floor(p));
    vec2 w = fract(p);
    ivec2 hi = sz - ivec2(1);
    float c00 = texelFetch(Sampler0, clamp(i, ivec2(0), hi), 0).r;
    float c10 = texelFetch(Sampler0, clamp(i + ivec2(1, 0), ivec2(0), hi), 0).r;
    float c01 = texelFetch(Sampler0, clamp(i + ivec2(0, 1), ivec2(0), hi), 0).r;
    float c11 = texelFetch(Sampler0, clamp(i + ivec2(1, 1), ivec2(0), hi), 0).r;
    float a = mix(mix(c00, c10, w.x), mix(c01, c11, w.x), w.y);
    if (a < 0.5) {
        return false;
    }
    // wjazd napisu (alfa koloru = postęp): rzadkie sito 4 × 4 zamiast przezroczystości
    float show = vertexColor.a * ColorModulator.a;
    if (show < 0.999) {
        ivec2 fp = ivec2(gl_FragCoord.xy);
        int b0 = ((fp.x ^ fp.y) & 1) * 2 + (fp.y & 1);
        int b1 = (((fp.x >> 1) ^ (fp.y >> 1)) & 1) * 2 + ((fp.y >> 1) & 1);
        if (show < (float(b0 * 4 + b1) + 0.5) / 16.0) {
            return false;
        }
    }
    outColor = vec4(vertexColor.rgb * ColorModulator.rgb, 1.0);
    return true;
}

void main() {
    if (sphericalVertexDistance < -0.5) {
        vec4 ui;
        if (!axonUiLabelColor(ui)) {
            discard;
        }
        fragColor = ui;
        return;
    }
    // reszta jak w vanilli 1.21.11
    vec4 color = texture(Sampler0, texCoord0).rrrr * vertexColor * ColorModulator;
    if (color.a < 0.1) {
        discard;
    }
    fragColor = apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart, FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, FogColor);
}
