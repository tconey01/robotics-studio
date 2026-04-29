#!/usr/bin/env python3
# kwalk.py — lateral walk gait
# theta(t) = a + b*sin(w*t + c) + d*sin(2*w*t + e)
# legs are 90 deg apart in phase, one swings while three form a tripod
# run: sudo ~/robotenv/bin/python ~/walk.py

from pylx16a.lx16a import LX16A
import time
import math

LX16A.initialize("/dev/ttyUSB0", 0.1)

FL_YAW = 1;  FL_PITCH = 2
FR_YAW = 3;  FR_PITCH = 4
BR_YAW = 5;  BR_PITCH = 6
BL_YAW = 7;  BL_PITCH = 8

SERVOS = {}
for sid in [1, 2, 3, 4, 5, 6, 7, 8]:
    try:
        SERVOS[sid] = LX16A(sid)
    except Exception as e:
        print(f"Could not init servo {sid}: {e}")

PERIOD = 0.86
SAMPLE_DT = 0.07
MOVE_TIME = 70
DURATION = 15.0

W = 2 * math.pi / PERIOD

YAW_AMP = 30.0
PITCH_AMP = 18.0

YAW_PITCH_LEAD = 0.0

HARMONIC_AMP = 0.0
HARMONIC_PHASE = math.pi / 2

LEG_BEND = 25.0
TURN_OFFSET = -3.0

FL_YAW_C = 110.4;  FL_PITCH_C = 131.3
FR_YAW_C = 120.7;  FR_PITCH_C = 123.1
BR_YAW_C = 121.4;  BR_PITCH_C = 112.8
BL_YAW_C = 123.6;  BL_PITCH_C = 115.4

FL_YAW_TRIM = 0.0;  FL_PITCH_TRIM = 0.0
FR_YAW_TRIM = 0.0;  FR_PITCH_TRIM = 0.0
BR_YAW_TRIM = 0.0;  BR_PITCH_TRIM = 0.0
BL_YAW_TRIM = 0.0;  BL_PITCH_TRIM = 0.0

FL_YAW_DIR = +1;  FL_PITCH_DIR = -1
FR_YAW_DIR = -1;  FR_PITCH_DIR = +1
BR_YAW_DIR = -1;  BR_PITCH_DIR = -1
BL_YAW_DIR = +1;  BL_PITCH_DIR = +1

FL_TURN = +TURN_OFFSET * FL_YAW_DIR
BL_TURN = +TURN_OFFSET * BL_YAW_DIR
FR_TURN = -TURN_OFFSET * FR_YAW_DIR
BR_TURN = -TURN_OFFSET * BR_YAW_DIR

FL_BEND = LEG_BEND * FL_PITCH_DIR
FR_BEND = LEG_BEND * FR_PITCH_DIR
BR_BEND = LEG_BEND * BR_PITCH_DIR
BL_BEND = LEG_BEND * BL_PITCH_DIR

FL_PHASE = 0.0
FR_PHASE = math.pi
BR_PHASE = 3 * math.pi / 2
BL_PHASE = math.pi / 2

MOTORS = [
    (FL_YAW,   FL_YAW_C + FL_TURN,   YAW_AMP   * FL_YAW_DIR,   FL_PHASE + YAW_PITCH_LEAD, FL_YAW_TRIM,   False),
    (FL_PITCH, FL_PITCH_C + FL_BEND, PITCH_AMP * FL_PITCH_DIR, FL_PHASE,                  FL_PITCH_TRIM, True),
    (FR_YAW,   FR_YAW_C + FR_TURN,   YAW_AMP   * FR_YAW_DIR,   FR_PHASE + YAW_PITCH_LEAD, FR_YAW_TRIM,   False),
    (FR_PITCH, FR_PITCH_C + FR_BEND, PITCH_AMP * FR_PITCH_DIR, FR_PHASE,                  FR_PITCH_TRIM, True),
    (BR_YAW,   BR_YAW_C + BR_TURN,   YAW_AMP   * BR_YAW_DIR,   BR_PHASE + YAW_PITCH_LEAD, BR_YAW_TRIM,   False),
    (BR_PITCH, BR_PITCH_C + BR_BEND, PITCH_AMP * BR_PITCH_DIR, BR_PHASE,                  BR_PITCH_TRIM, True),
    (BL_YAW,   BL_YAW_C + BL_TURN,   YAW_AMP   * BL_YAW_DIR,   BL_PHASE + YAW_PITCH_LEAD, BL_YAW_TRIM,   False),
    (BL_PITCH, BL_PITCH_C + BL_BEND, PITCH_AMP * BL_PITCH_DIR, BL_PHASE,                  BL_PITCH_TRIM, True),
]

def move(servo_id, angle):
    if servo_id in SERVOS:
        try:
            SERVOS[servo_id].move(angle, MOVE_TIME)
        except Exception as e:
            print(f"Servo {servo_id} error: {e}")

def cpg_angle(t, center, amp, phase, trim, use_harmonic):
    angle = center + amp * math.sin(W * t + phase) + trim
    if use_harmonic:
        angle += HARMONIC_AMP * math.sin(2 * W * t + HARMONIC_PHASE)
    return angle

def stand():
    print("Standing...")
    for servo_id, center, _, _, trim, _ in MOTORS:
        move(servo_id, center + trim)
    time.sleep(0.5)

def run_walk():
    print(f"period={PERIOD}s, yaw={YAW_AMP}, pitch={PITCH_AMP}, "
          f"lead={YAW_PITCH_LEAD:.2f}rad, harmonic={HARMONIC_AMP}, "
          f"bend={LEG_BEND}, turn={TURN_OFFSET}")

    stand()
    start = time.time()
    while time.time() - start < DURATION:
        t = time.time() - start
        for servo_id, center, amp, phase, trim, use_harmonic in MOTORS:
            angle = cpg_angle(t, center, amp, phase, trim, use_harmonic)
            move(servo_id, angle)
        time.sleep(SAMPLE_DT)
    stand()

if __name__ == "__main__":
    run_walk()
    print("Done.")
