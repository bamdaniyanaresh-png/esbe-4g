#ifndef ESBE_TERRAIN_H
#define ESBE_TERRAIN_H

// ESBE 3G terrain (RenderChunk), MIT License, Copyright (c) 2020 McbeEringi

// random wave strength in time (vertex)
highp float esbeHash11(highp float p) {
  p = fract(p*0.1031);
  p *= p + 33.33;
  return fract((p + p)*p);
}

highp float esbeRandom(highp float p, highp float t) {
  p = p*0.3 + t;
  return mix(esbeHash11(floor(p)), esbeHash11(ceil(p)), smoothstep(0.0, 1.0, fract(p)))*2.0;
}

// cloud shape seen in the water
highp float esbeCmapWater(highp vec2 p, highp float t) {
  highp vec2 tt = vec2(-t, 64.0);
  return dot(vec2(esbeSnoise(p*4.0 + tt*0.01), esbeSnoise(p*16.0 + tt*0.1)), vec2(1.0, 0.1));
}

float esbePow5(float x) {
  return x*x*x*x*x;
}

// water surface: moving brightness, and the sky seen in it
// col     colour of the water, n normal that faces the camera
// weather 0 rain to 1 clear, uw 1 under water, sun sky light, day 0 night to 1 day
vec4 esbeWater(
  vec4 col, float weather, float uw, float sun, float day, highp vec3 n,
  vec3 fogCol, highp vec3 wpos, highp vec3 cpos, highp float t
) {
  highp vec2 p = cpos.xz + smoothstep(0.0, 8.0, abs(cpos.y - 8.0))*0.5;
  p.x *= 2.0;
  float h = esbePnoise(p + t*vec2(-0.8, 0.8), 16.0, 0.0625) + esbePnoise(p*1.25 + t*vec2(-0.8, -1.6), 20.0, 0.05);
  float cost = dot(normalize(-wpos), n);
  vec4 col_ = col*mix(1.0, mix(1.4, 1.6, uw), pow(1.0 - abs(h)*0.5, mix(1.5, 2.5, uw)));
  if (uw < 0.5) {
    highp vec3 rpos = reflect(wpos, n);
    highp vec2 spos = (rpos.xz + h*rpos.xz/max(rpos.y, 1.0)*1.5)*pow(abs(rpos.y), -0.8);
    highp vec2 srad = normalize(vec2(length(spos), 1.0));
    vec4 scol = mix(
      mix(vec4(fogCol, 1.0), col, srad.y),
      vec4((vec3_splat(mix(0.2, 1.0, day)) + fogCol)*0.5, 1.0),
      smoothstep(mix(-0.6, 0.3, weather), 0.9, esbeCmapWater(spos*0.04, t))*step(0.0, rpos.y)
    );
    #if ESBE_FANCY
      scol.a = mix(0.0, scol.a, step(0.0, cost));
    #endif
    col_ = mix(col_, mix(scol, col, clamp(cost, 0.0, 0.7)), sun);
  }
  return col_;
}

#endif
