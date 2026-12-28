#ifndef STATE_MACHINE_H
#define STATE_MACHINE_H

#include <Arduino.h>
#include <Vision.h>
#define sensor_t adafruit_sensor_t
#include <IMU.h>
#undef sensor_t
#include "Motor.h"

// === Autonomous Sub-State (reported in telemetry) ===========================
// STATE_MANUAL is set by the caller whenever the blimp is under direct
// (MODE_MANUAL) control; the StateMachine class below only ever produces
// STATE_TRACKING, STATE_TURNING, or STATE_SEARCHING.
#define STATE_MANUAL    0
#define STATE_TRACKING  1
#define STATE_TURNING   2
#define STATE_SEARCHING 3

// === State Machine Configuration ============================================
// REV D PROPOSAL: blimp.ino needs one matching change that is not made yet:
//   VERTICAL_DEG_PER_PIXEL = VERTICAL_FOV_DEG / MAX_H   (it divides by MAX_W today)
namespace StateMachineConfig {

  // Base thrust while in proportional/autonomous mode
  #ifndef FWD_VALUE
  #define FWD_VALUE 30
  #endif
  const int DEFAULT_FORWARD_POWER = FWD_VALUE;    // REV D PROPOSAL: was 40
  #ifndef UPWARD_VALUE
  #define UPWARD_VALUE 0
  #endif
  const int DEFAULT_UPWARD_POWER = UPWARD_VALUE;   // REV D PROPOSAL: was 20, a constant 2 gf climb. Trim on the real craft.

  // Camera-derived tracking parameters, in degrees
  const float YAW_DEADZONE_HALF_DEG = 1;
  const float YAW_GAIN_PER_DEG = 10;                    // motor power per degree of error
  const float PITCH_DEADZONE_HALF_DEG = 1;
  const float PITCH_GAIN_PER_DEG = 5;
  const uint32_t TURNING_AREA = 29500;                  // bounding box size to trigger a waypoint turn, more reliable compared to raw masked pixel count
  // REV D PROPOSAL: vData.w/h carry the ROI padded by 30 px per side, so TURNING_AREA fires roughly
  // 0.6 to 0.9 m before contact (level approach). Keep tracking for this long after the trigger, then turn.
  #ifndef COMMIT_MS_VALUE
  #define COMMIT_MS_VALUE 2000
  #endif
  const unsigned long COMMIT_MS = COMMIT_MS_VALUE;
  const int CLOSE_ENOUGH_FRAME_CONFIRM = 5;             // consecutive frames above TURNING_AREA required before a turn is actually initiated (debounces a single noisy/oversized detection)
  // IMU-derived turning parameters, in radians
  #ifndef KD_VALUE
  #define KD_VALUE 100
  #endif
  const float STRAIGHT_KD = KD_VALUE;   // REV D PROPOSAL: was 5, badly underdamped in simulation
  #ifndef TKD_VALUE
  #define TKD_VALUE 40
  #endif
  const float TURN_KD = TKD_VALUE;      // REV D PROPOSAL: was 5
  const float TURN_KP = 180;
  const float TURN_RATE_SETTLE = PI / 10;
  #ifndef DB_VALUE
  #define DB_VALUE 0.08
  #endif
  const float TURN_DEADBAND_RAD = DB_VALUE;       // REV D PROPOSAL: was PI/10, which stops turns 18 deg short
  #ifndef TURN_CAP_VALUE
  #define TURN_CAP_VALUE 120
  #endif
  const int TURN_CORRECTION_CAP = TURN_CAP_VALUE;  // REV D PROPOSAL: limits the forward surge in a turn
  #ifndef TURN_BASE_VALUE
  #define TURN_BASE_VALUE 0
  #endif
  const int TURN_BASE_POWER = TURN_BASE_VALUE;     // REV D PROPOSAL: was the 40 PWM forward power
  const float TURN_MAX_POWER = 255;                     // mirrors MOTOR_MAX in blimp.ino
  const float GYRO_BIAS_RAD_PER_SEC = 0;

  // Waypoint turn sequence (radians to turn at each successive waypoint)
  // REV D PROPOSAL: build with -DCOURSE_FIGURE8 for course 2 (1 > 3 > 4 > 2 > 1).
  #ifdef COURSE_FIGURE8
  const float WAYPOINT_LIST[] = {PI / 2, 2.678f, 2.678f, -2.678f};  // first entry unused on this course start
  #else
  const float WAYPOINT_LIST[] = {PI / 2, PI / 2, PI / 2, PI / 2};
  #endif
  const int WAYPOINT_COUNT = sizeof(WAYPOINT_LIST) / sizeof(WAYPOINT_LIST[0]);

  // Wiggle-search tuning (currently unused — see StateMachine.cpp)
  const unsigned long WIGGLE_RAMP_MS = 5000;      // ms of searching to reach full amplitude
  const unsigned long WIGGLE_PERIOD_MS = 2000;    // ms per full left-right sweep cycle
  const int WIGGLE_MIN_AMPLITUDE = 10;            // starting sweep amplitude (PWM units)
  const int WIGGLE_MAX_AMPLITUDE = 255;           // amplitude stops growing past this (mirrors MOTOR_MAX)

}  // namespace StateMachineConfig

// Encapsulates the blimp's autonomous (MODE_AUTONOMOUS) behavior: tracking
// a vision target, turning to the next waypoint once close enough, and
// (eventually) searching when the target is lost. Call update() once per
// loop() iteration while in proportional mode; the caller is responsible for
// only invoking it when the control link is fresh (not stale) and for
// falling back to STATE_MANUAL handling itself.
class StateMachine {
public:
  // Runs one step of the autonomy state machine.
  //   vData:    latest vision blob data (cx, cy, w, h)
  //   iData:    latest IMU data
  //   yawError: degrees of yaw needed to center the target
  //             (+ => target is right of center)
  //   pitchError: degrees of pitch needed to center the target
  //             (+ => target is down of center)
  // Returns the motor outputs for this step (pre-constrain values; the
  // caller is expected to clamp to [0, MOTOR_MAX]) and updates currentState().
  MotorData update(const VisionData &vData, const IMUData &iData, float yawError, float pitchError);

  // The sub-state resulting from the most recent update() call.
  uint8_t currentState() const { return state_; }
  float getTurnYawErrorDeg() const;
  
private:
  uint8_t state_ = STATE_SEARCHING;

  // Waypoint turn state (persists across update() calls)
  int waypointIndex_ = 0;
  float turnedSoFar_ = 0;
  bool turnInProgress_ = false;
  unsigned long lastTurnStepMs_ = 0;
  bool committed_ = false;          // REV D PROPOSAL: area trigger seen, still flying to contact
  unsigned long commitStartMs_ = 0; // REV D PROPOSAL
  int closeEnoughFrameCount_ = 0;  // consecutive frames seen with w*h > TURNING_AREA

  // Wiggle-search state (persists across update() calls; currently unused)
  bool wiggleSearchActive_ = false;
  unsigned long wiggleSearchStartMs_ = 0;
  unsigned long wigglePhaseOffsetMs_ = 0;
};

#endif  // STATE_MACHINE_H
