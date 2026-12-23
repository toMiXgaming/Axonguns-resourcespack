#version 330 compatibility
// AXON Shaders: mapa cieni
uniform sampler2D gtexture;
in vec2 texcoord;
in vec4 glcolor;
layout(location = 0) out vec4 shadowOut;
/* RENDERTARGETS: 0 */
void main() {
    vec4 c = texture(gtexture, texcoord) * glcolor;
    if (c.a < 0.1) discard;
    shadowOut = c;
}
