#ifndef ESBE_TONE_H
#define ESBE_TONE_H

// ESBE 3G tone mapping (ACES curve by Krzysztof Narkowicz).
// gs.rgb is the gamma of the light, gs.a the saturation.
// A part (ESBE_TONE_MIX) of the tone mapping mix of Naresh (lib/tone.h) is blended in.

#include "tone.h"

vec3 esbeAces(vec3 x) {
  return clamp((x*(2.51*x + 0.03))/(x*(2.43*x + 0.59) + 0.14), 0.0, 1.0);
}

vec3 esbeTone(vec3 col, vec4 gs) {
  col = pow(max(col, vec3_splat(0.0)), vec3_splat(1.0)/gs.rgb);
  float lum = dot(col, vec3(0.298912, 0.586611, 0.114478));
  col = (col - lum)*gs.a + lum;
  vec3 esbe = esbeAces(col)/esbeAces(vec3_splat(1.7));
  vec3 mine = nrsGrade(nrsToneMix(col*NRS_EXPOSURE));
  return mix(esbe, mine, ESBE_TONE_MIX);
}

float esbeLinearstep(float a, float b, float x) {
  return clamp((x - a)/(b - a), 0.0, 1.0);
}

#endif
