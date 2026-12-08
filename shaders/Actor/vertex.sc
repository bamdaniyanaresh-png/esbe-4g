$input a_position, a_color0, a_texcoord0, a_indices, a_normal
#ifdef INSTANCING
  $input i_data0, i_data1, i_data2
#endif
$output v_vcol, v_lit, v_atten, v_grade, v_uv

#include <bgfx_shader.sh>
#include <MinecraftRenderer.Materials/DynamicUtil.dragonh>
#include <MinecraftRenderer.Materials/TAAUtil.dragonh>
#include <MinecraftRenderer.Materials/FogUtil.dragonh>
#include <naresh.sh>

uniform vec4 TileLightColor;
uniform vec4 UVAnimation;
uniform mat4 Bones[8];
uniform vec4 FogColor;
uniform vec4 FogAndDistanceControl;

void main() {
  mat4 world = mul(u_model[0], Bones[int(a_indices)]);

  vec3 wpos;
  #ifdef INSTANCING
    mat4 inst = mtxFromCols(i_data0, i_data1, i_data2, vec4(0.0, 0.0, 0.0, 1.0));
    wpos = instMul(inst, vec4(a_position, 1.0)).xyz;
  #else
    wpos = mul(world, vec4(a_position, 1.0)).xyz;
  #endif

  vec4 clip = jitterVertexPosition(wpos);

  #if !(defined(DEPTH_ONLY_OPAQUE) || defined(DEPTH_ONLY) || defined(INSTANCING))
    vec3 normal = normalize(mul(world, a_normal)).xyz;

    // ESBE 3G entity light
    #ifdef FANCY
      float L = esbeEntityLight(normal, TileLightColor);
    #else
      float L = 0.9;
    #endif

    v_vcol = a_color0;
    v_lit = vec4(vec3_splat(L)*TileLightColor.rgb, 1.0);
    float fogAmt = calculateFogIntensity(clip.z, FogAndDistanceControl.z, FogAndDistanceControl.x, FogAndDistanceControl.y);
    v_atten = vec4(FogColor.rgb, fogAmt);
    v_grade = esbeEntityGrade(FogColor.rgb, FogAndDistanceControl.x, FogAndDistanceControl.y);
    v_uv = applyUvAnimation(a_texcoord0, UVAnimation);
  #endif

  gl_Position = clip;
}
