#ifndef NRS_SETTINGS_H
#define NRS_SETTINGS_H

// Settings. Change a value and build the pack again.
//
// This pack is a port of ESBE 3G (McbeEringi, MIT license) to RenderDragon.
// The only parts that are not from ESBE are the torch light (lib/torch.h) and the tone mapping mix (lib/tone.h).

// ---- colour (used by the torch light and the tone mapping mix) ----
#define NRS_GAMMA 2.2
#define NRS_EXPOSURE 1.0

// tone mapping mix of Naresh, four curves, the weights are added up so they do not have to sum to 1
#define NRS_TM_SOFT 0.50           // soft exponential curve, deep shadows and a smooth shoulder
#define NRS_TM_FILMIC 0.25         // filmic curve, contrast
#define NRS_TM_ACES 0.15           // cinematic curve, bright highlights
#define NRS_TM_REINHARD 0.10       // lifted shadows
#define NRS_TM_CONTRAST 0.22       // S curve after the mix, 0 to 1
#define NRS_TM_SATURATION 1.12
#define NRS_TM_WARMTH 0.03         // red up and blue down

// torch light of Naresh
#define NRS_TORCH_POWER 3.4        // strength of torch, lantern and fire light
#define NRS_TORCH_COLOR vec3(1.0, 0.52, 0.20)

// ---- ESBE 3G ----
#define ESBE_TONE_MIX 0.35         // how much of the tone mapping mix of Naresh goes into the ESBE tone curve, 0 is pure ESBE, 1 is only the mix
#define ESBE_TORCH_SCALE 0.06      // strength of the torch light of Naresh on top of the ESBE world light, 0 switches it off
#define ESBE_FANCY 1               // ESBE "fancy" part: waving plants and water, wet ground, flat shading. 0 is a little faster
#define ESBE_SKY_WEATHER 1         // sky follows the rain, set 0 if a build error mentions FogAndDistanceControl in the Sky material

#endif
