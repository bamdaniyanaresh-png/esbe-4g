#ifndef ESBE_ENTITY_H
#define ESBE_ENTITY_H

// ESBE 3G entity (mobs and items in hand), MIT License, Copyright (c) 2020 McbeEringi

// direction light of the mob
// tile is TileLightColor (w is the direction of the light)
float esbeEntityLight(highp vec3 N, vec4 tile) {
  const float AMBIENT = 0.45;
  const float XFAC = -0.1;
  const float ZFAC = 0.1;
  N.y *= tile.w;
  float yLight = (1.0 + N.y)*0.5;
  yLight = yLight*(1.0 - AMBIENT) + N.x*N.x*XFAC + N.z*N.z*ZFAC + AMBIENT;
  return mix(yLight, dot(N, vec3(0.0, 0.8, 0.6))*0.4 + 0.6, smoothstep(0.6, 0.8, tile.b));
}

// gamma and saturation for the tone curve: normal air, or the colour of the fog under water and in the Nether
vec4 esbeEntityGrade(vec3 fogCol, float fogStart, float fogEnd) {
  float uw = step(fogStart, 0.0);
  float nether = fogStart/fogEnd;
  nether = step(0.1, nether) - step(0.12, nether);
  return mix(vec4(1.0, 0.98, 0.96, 1.1), vec4((fogCol + 2.0)*0.4, 1.0), max(uw, nether));
}

vec3 esbeEntityFinish(vec3 color, vec4 grade, vec3 fogCol, float fogAmt) {
  return mix(esbeTone(color, grade), fogCol, fogAmt);
}

#endif
