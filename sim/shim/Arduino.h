// Minimal host shim so the club's StateMachine.cpp compiles unmodified on a desktop.
#pragma once
#include <cstdint>
#include <cmath>
#include <cstdlib>
#include <cstddef>
#include <algorithm>
using std::max; using std::min;
#ifndef PI
#define PI 3.1415926535897932384626433832795
#endif
#define IRAM_ATTR
extern unsigned long g_ms;
inline unsigned long millis() { return g_ms; }
#define constrain(v, lo, hi) ((v) < (lo) ? (lo) : ((v) > (hi) ? (hi) : (v)))
