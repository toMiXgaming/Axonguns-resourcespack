#version 330
// AXON Shaders: obrys bloku
in vec4 glcolor;
layout(location = 0) out vec4 outColor;
/* RENDERTARGETS: 0 */
void main() {
    if (glcolor.a < 0.004) discard;
    outColor = vec4(pow(glcolor.rgb, vec3(2.2)) * 0.8, glcolor.a);
}
