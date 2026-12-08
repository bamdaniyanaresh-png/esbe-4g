vec4 a_color0     : COLOR0;
vec4 a_normal     : NORMAL;
vec3 a_position   : POSITION;
vec2 a_texcoord0  : TEXCOORD0;

#if BGFX_SHADER_LANGUAGE_HLSL
int a_indices : BLENDINDICES;
#else
float a_indices : BLENDINDICES;
#endif

vec4 i_data0      : TEXCOORD7;
vec4 i_data1      : TEXCOORD6;
vec4 i_data2      : TEXCOORD5;

vec4 v_vcol       : COLOR0;
vec4 v_lit        : COLOR1;
vec4 v_atten      : COLOR2;
centroid vec2 v_uv : TEXCOORD0;
vec4 v_grade      : COLOR3;
