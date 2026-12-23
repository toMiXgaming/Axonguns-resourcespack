#version 330
// AXON Shaders: obrys bloku i linie (profil core, jak rendertype_lines z vanilli)
in vec3 vaPosition;
in vec3 vaNormal;
in vec4 vaColor;
uniform mat4 projectionMatrix;
uniform mat4 modelViewMatrix;
uniform float viewWidth;
uniform float viewHeight;
uniform bool axonOpen;
out vec4 glcolor;

void main() {
    glcolor = vaColor;
    const float shrink = 1.0 - 1.0 / 256.0;
    mat4 scale = mat4(shrink, 0.0, 0.0, 0.0, 0.0, shrink, 0.0, 0.0, 0.0, 0.0, shrink, 0.0, 0.0, 0.0, 0.0, 1.0);
    vec4 a = projectionMatrix * scale * modelViewMatrix * vec4(vaPosition, 1.0);
    vec4 b = projectionMatrix * scale * modelViewMatrix * vec4(vaPosition + vaNormal, 1.0);
    vec3 n1 = a.xyz / a.w;
    vec3 n2 = b.xyz / b.w;
    vec2 res = vec2(viewWidth, viewHeight);
    vec2 dir = normalize((n2.xy - n1.xy) * res);
    vec2 off = vec2(-dir.y, dir.x) / res * 2.0;
    if (off.x < 0.0) off = -off;
    gl_Position = (gl_VertexID & 1) == 0 ? vec4((n1 + vec3(off, 0.0)) * a.w, a.w) : vec4((n1 - vec3(off, 0.0)) * a.w, a.w);
    if (axonOpen) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}
