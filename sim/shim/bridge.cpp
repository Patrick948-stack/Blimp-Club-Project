// C ABI around StateMachine. The error scaling and output clamp repeat blimp.ino loop() lines.
#include "StateMachine.h"
unsigned long g_ms = 0;
#ifndef V_DIV
#define V_DIV MAX_W   // as delivered: the vertical scale divides by image WIDTH
#endif
extern "C" {
void *sm_new() { return new StateMachine(); }
void sm_free(void *p) { delete (StateMachine *)p; }
int sm_step(void *p, unsigned long ms, int cx, int cy, int w, int h, unsigned pixels, float tz, int *out) {
  g_ms = ms;
  VisionData v{}; v.cx = cx; v.cy = cy; v.w = w; v.h = h; v.pixels = pixels;
  IMUData i{}; i.tz = tz;
  float yawError = ((float)v.cx - MAX_W / 2.0f) * (57.4f / MAX_W);
  float pitchError = ((float)v.cy - MAX_H / 2.0f) * (44.6f / V_DIV);
  auto *s = (StateMachine *)p;
  MotorData m = s->update(v, i, yawError, pitchError);
  int raw[4] = {m.m1, m.m2, m.m3, m.m4};
  for (int k = 0; k < 4; k++) out[k] = std::min(255, std::max(0, raw[k]));
  return s->currentState();
}
}
