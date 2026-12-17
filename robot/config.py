"""Configuration for the Muse humanoid demo robot.

Servo map (PCA9685 channels 0-7, 8 servos total):

    channel  servo       role
    -------  ----------  --------------------------------
    0        hip_l       left hip  (swings left leg fwd/back)
    1        foot_l      left foot (lifts left foot)
    2        hip_r       right hip (swings right leg fwd/back)
    3        foot_r      right foot (lifts right foot)
    4        head_pan    head left/right
    5        head_tilt   head nod up/down
    6        arm_l       left shoulder (raises left arm)
    7        arm_r       right shoulder (raises right arm)

Angles are ServoKit degrees, 0-180, 90 = centre. ``home`` is the standing
pose. ``min``/``max`` are hard limits -- the controller clamps to these so a
bad move can never drive a servo into the frame.

``invert`` mirrors a servo. The right-side servos are mounted facing the
opposite way to the left side (standard Otto build), so the same logical
"forward" needs the opposite angle direction -- that is what invert=True
does. If a servo moves backwards on YOUR build, flip its invert flag and
re-run ``robot.py test``. Calibrate before the first walk.
"""

import os

# --- PCA9685 ---------------------------------------------------------------
PCA9685_ADDRESS = 0x40          # default I2C address; change if you bridged A0-A5
PCA9685_CHANNELS = 16

# --- Servos ----------------------------------------------------------------
# name: channel, home angle, min, max, invert
SERVOS = {
    "hip_l":     {"channel": 0, "home": 90, "min": 55, "max": 125, "invert": False},
    "foot_l":    {"channel": 1, "home": 90, "min": 60, "max": 120, "invert": False},
    "hip_r":     {"channel": 2, "home": 90, "min": 55, "max": 125, "invert": True},
    "foot_r":    {"channel": 3, "home": 90, "min": 60, "max": 120, "invert": True},
    "head_pan":  {"channel": 4, "home": 90, "min": 30, "max": 150, "invert": False},
    "head_tilt": {"channel": 5, "home": 90, "min": 55, "max": 125, "invert": False},
    "arm_l":     {"channel": 6, "home": 90, "min": 20, "max": 160, "invert": False},
    "arm_r":     {"channel": 7, "home": 90, "min": 20, "max": 160, "invert": True},
}

# --- Gait / moves -----------------------------------------------------------
# All angles are small on purpose. This is a slow, stable demo waddle, not a
# speed build. Increase a little at a time AFTER the default gait works.
WALK = {
    "hip_swing": 18,    # deg the hip swings forward each step
    "foot_lift": 25,    # deg the foot rotates to lift off the floor
    "step_time": 0.45,  # seconds per move phase
    "settle_time": 0.15,
}

TURN = {
    "hip_swing": 15,
    "foot_lift": 25,
    "step_time": 0.45,
    "settle_time": 0.15,
}

WAVE = {
    "arm_up": 65,       # deg the waving arm rises from home
    "waggles": 3,       # head shakes while waving
    "waggle_angle": 25,
}

NOD = {
    "tilt": 20,         # deg the head dips per nod
    "count": 2,
}

DANCE = {
    "beats": 4,
    "sway": 15,         # deg hip sway per beat
    "arm_up": 55,
}

# --- Speech -----------------------------------------------------------------
# Piper (preferred): install with `pip install piper-tts` and download a voice
# model, e.g. en_US-lessac-medium, into ~/piper/. If the model file is not
# found, say.py falls back to espeak-ng, then to printing the text.
PIPER_MODEL = os.path.expanduser("~/piper/en_US-lessac-medium.onnx")
PIPER_CONFIG = os.path.expanduser("~/piper/en_US-lessac-medium.onnx.json")

# --- Project ----------------------------------------------------------------
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
