#version 330

// Ta sama pozycja co w innych shaderach, bit w bit (inaczej napis z daleka przeplata się z deską tabliczki).
invariant gl_Position;

#moj_import <minecraft:light.glsl>
#moj_import <minecraft:fog.glsl>
#moj_import <minecraft:dynamictransforms.glsl>
#moj_import <minecraft:projection.glsl>
#moj_import <minecraft:globals.glsl>
#moj_import <minecraft:axon_freeze.glsl>
#moj_import <minecraft:axon_gs.glsl>

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;

uniform sampler2D Sampler1;
uniform sampler2D Sampler2;

out float sphericalVertexDistance;
out float cylindricalVertexDistance;
#ifdef PER_FACE_LIGHTING
out vec4 vertexPerFaceColorBack;
out vec4 vertexPerFaceColorFront;
#else
out vec4 vertexColor;
#endif
out vec4 lightMapColor;
out vec4 overlayColor;
out vec2 texCoord0;

// Czy wierzchołek należy do ikony okna, a nie do przedmiotu w ręce albo moba w świecie.
bool axonEntityIcon() {
    mat3 view = mat3(ModelViewMat);
    float rotationDelta = length(view[0] - vec3(1.0, 0.0, 0.0))
                        + length(view[1] - vec3(0.0, 1.0, 0.0))
                        + length(view[2] - vec3(0.0, 0.0, 1.0));
    if (rotationDelta < 0.0001 && dot(Position, Position) < 9.0) return false;
    bool tile = Position.z > -13.5 && Position.z < -6.5;
    bool list = Position.z > -23.5 && Position.z < -16.5;
    if (!tile && !list) return false;
    vec2 canvas = vec2(320.0 + Position.x / AXON_GS_UNIT, 192.0 - Position.y / AXON_GS_UNIT);
    return canvas.x > -32.0 && canvas.x < 672.0 && canvas.y > -32.0 && canvas.y < 416.0;
}

void main() {
    gl_Position = axonWorldProj(ProjMat) * axonWorldView(ModelViewMat, ProjMat) * vec4(Position, 1.0);

    sphericalVertexDistance = fog_spherical_distance(Position);
    cylindricalVertexDistance = fog_cylindrical_distance(Position);

#ifdef PER_FACE_LIGHTING
    vec2 light = minecraft_compute_light(Light0_Direction, Light1_Direction, Normal);
    vertexPerFaceColorBack = minecraft_mix_light_separate(-light, Color);
    vertexPerFaceColorFront = minecraft_mix_light_separate(light, Color);
#elif defined(NO_CARDINAL_LIGHTING)
    vertexColor = Color;
#else
    vertexColor = minecraft_mix_light(Light0_Direction, Light1_Direction, Normal, Color);
#endif
#ifndef EMISSIVE
    lightMapColor = texelFetch(Sampler2, UV2 / 16, 0);
#endif
    overlayColor = texelFetch(Sampler1, UV1, 0);

    // ikona przedmiotu-bloku na kaflu okna (ItemDisplay ze znacznikiem światła, jak ikony w axon_gs_item.glsl):
    // bloki (furtki, deski, skrzynie…) rysują się shaderem encji, nie przedmiotu, więc tu też kładziemy je na płótno.
    // Strażnicy jak w axon_gs_item.glsl plus wąskie pasma głębokości: ikona kafla stoi na z = -10, ikona listy
    // na z = -20 (oko gracza), a model ma do ±2 bloków grubości. Przedmiot w ręce (widok bez obrotu tuż przy
    // kamerze) i zwykłe moby z tym samym światłem w świecie zostają w świecie.
    if (ProjMat[2][3] != 0.0 && UV2 == AXON_GS_ICON_LIGHT && axonGsTime() && axonEntityIcon()) {
        vec3 p = Position / AXON_GS_UNIT;
        bool list = Position.z < -15.0;
        float z = (list ? -0.99500 : -0.99330) - clamp(p.z + (list ? 80.0 : 40.0), -8.0, 8.0) * 0.000005;
        gl_Position = axonGsClip(vec2(320.0 + p.x, 192.0 - p.y), z);
        sphericalVertexDistance = 0.0;
        cylindricalVertexDistance = 0.0;
        // światło studia jak w axon_gs_item.glsl, żeby bloki i płaskie przedmioty wyglądały tak samo
        vec3 n = normalize(Normal);
        vec3 key = normalize(vec3(-0.45, 0.80, 0.55));
        vec3 fill = normalize(vec3(0.70, 0.15, 0.45));
        float l = 0.36 + 0.60 * max(dot(n, key), 0.0) + 0.20 * max(dot(n, fill), 0.0);
        float rim = pow(1.0 - abs(n.z), 2.0) * max(n.y, 0.0) * 0.18;
        vec4 lit = vec4(Color.rgb * l + vec3(0.55, 0.85, 0.78) * rim, Color.a);
#ifdef PER_FACE_LIGHTING
        vertexPerFaceColorBack = lit;
        vertexPerFaceColorFront = lit;
#else
        vertexColor = lit;
#endif
#ifndef EMISSIVE
        lightMapColor = vec4(1.0);
#endif
    }

    texCoord0 = UV0;
#ifdef APPLY_TEXTURE_MATRIX
    texCoord0 = (TextureMat * vec4(UV0, 0.0, 1.0)).xy;
#endif
}
