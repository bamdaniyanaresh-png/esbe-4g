#ifndef NRS_MATH_H
#define NRS_MATH_H

// Colour helpers for the torch light and the tone mapping mix.

#include "settings.h"

float nrsLuma(vec3 c) {
  return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

vec3 nrsToLinear(vec3 c) {
  return pow(max(c, vec3_splat(0.0)), vec3_splat(NRS_GAMMA));
}

vec3 nrsToGamma(vec3 c) {
  float g = 1.0/NRS_GAMMA;
  return pow(max(c, vec3_splat(0.0)), vec3_splat(g));
}

#endif
