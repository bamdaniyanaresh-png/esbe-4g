#ifndef ESBE_NOISE_H
#define ESBE_NOISE_H

// ESBE 3G, MIT License, Copyright (c) 2020 McbeEringi

// snoise: simplex noise
// (C) Ashima Arts and Stefan Gustavson, MIT License
// https://github.com/ashima/webgl-noise
highp vec3 esbeMod289(highp vec3 x) { return x - floor(x*(1.0/289.0))*289.0; }
highp vec2 esbeMod289v2(highp vec2 x) { return x - floor(x*(1.0/289.0))*289.0; }
highp vec3 esbePermute(highp vec3 x) { return esbeMod289(((x*34.0) + 10.0)*x); }

highp float esbeSnoise(highp vec2 v) {
  const highp vec4 C = vec4(0.211324865405187, 0.366025403784439, -0.577350269189626, 0.024390243902439);
  highp vec2 i = floor(v + dot(v, C.yy));
  highp vec2 x0 = v - i + dot(i, C.xx);
  float gt = step(x0.y, x0.x);
  highp vec2 i1 = vec2(gt, 1.0 - gt);
  highp vec4 x12 = x0.xyxy + C.xxzz;
  x12.xy -= i1;
  i = esbeMod289v2(i);
  highp vec3 p = esbePermute(esbePermute(i.y + vec3(0.0, i1.y, 1.0)) + i.x + vec3(0.0, i1.x, 1.0));
  highp vec3 m = max(0.5 - vec3(dot(x0, x0), dot(x12.xy, x12.xy), dot(x12.zw, x12.zw)), 0.0);
  m = m*m;
  m = m*m;
  highp vec3 x = 2.0*fract(p*C.www) - 1.0;
  highp vec3 h = abs(x) - 0.5;
  highp vec3 ox = floor(x + 0.5);
  highp vec3 a0 = x - ox;
  m *= 1.79284291400159 - 0.85373472095314*(a0*a0 + h*h);
  highp vec3 g;
  g.x = a0.x*x0.x + h.x*x0.y;
  g.yz = a0.yz*x12.xz + h.yz*x12.yw;
  return 130.0*dot(m, g);
}

// pnoise: periodic perlin noise (ESBE 3G)
highp vec2 esbeHash22(highp vec2 p) {
  highp vec3 p3 = fract(vec3(p.x, p.y, p.x)*vec3(0.1031, 0.1030, 0.0973));
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.xx + p3.yz)*p3.zy)*2.0 - 1.0;
}

highp float esbePnoise(highp vec2 p, highp float a, highp float oda) {
  highp vec2 fl = floor(p);
  highp vec2 fr = fract(p);
  highp vec2 sfr = fr*fr*fr*(fr*(fr*6.0 - 15.0) + 10.0);
  return mix(
    mix(dot(esbeHash22(fract((fl + vec2(0.0, 0.0))*oda)*a), fr - vec2(0.0, 0.0)),
        dot(esbeHash22(fract((fl + vec2(1.0, 0.0))*oda)*a), fr - vec2(1.0, 0.0)), sfr.x),
    mix(dot(esbeHash22(fract((fl + vec2(0.0, 1.0))*oda)*a), fr - vec2(0.0, 1.0)),
        dot(esbeHash22(fract((fl + vec2(1.0, 1.0))*oda)*a), fr - vec2(1.0, 1.0)), sfr.x),
    sfr.y);
}

#endif
