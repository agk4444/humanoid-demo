"""Moves for the humanoid demo robot: walk, turn, wave, nod, dance, demo.

The gait is a simple Otto-style waddle, deliberately slow and small:

* one step = lift one foot, swing that hip forward, put the foot down,
  then re-centre the hip. With the foot planted, re-centring the hip
  pushes the body forward over the foot -- that is the propulsion.
* the other leg then does the same. Alternate legs, small angles, pauses
  between phases. It walks on a flat, smooth floor only.

Nothing here is tuned for speed, slopes, carpet, or carrying a load. If the
robot topples, reduce WALK["hip_swing"] / WALK["foot_lift"] in config.py and
check the servo horns are tight and the battery is charged.
"""

import time

import config


class Moves:
    def __init__(self, servo, say=None):
        self.servo = servo
        self.say = say  # callable(text) or None; used by demo()

    # -- basics ---------------------------------------------------------------
    def home(self):
        self.servo.home()

    # -- walking --------------------------------------------------------------
    def walk(self, steps=4):
        """Walk forward ``steps`` steps (one step = one leg)."""
        if steps < 1:
            return
        print(f"[move] walk forward, {steps} steps")
        w = config.WALK
        for i in range(steps):
            for leg in ("l", "r"):
                hip = f"hip_{leg}"
                foot = f"foot_{leg}"
                # 1. lift the foot
                self.servo.move(foot, w["foot_lift"], duration=w["step_time"])
                # 2. swing the hip forward while the foot is in the air
                self.servo.move(hip, w["hip_swing"], duration=w["step_time"])
                # 3. put the foot down
                self.servo.move(foot, 0, duration=w["step_time"])
                # 4. re-centre the hip -- body moves forward over the foot
                self.servo.move(hip, 0, duration=w["step_time"])
                time.sleep(w["settle_time"])
            print(f"[move] step {i + 1}/{steps} done")
        print("[move] walk done")

    def turn(self, direction="right", steps=2):
        """Turn in place, ``steps`` pivot steps. direction: left | right."""
        direction = direction.lower()
        if direction not in ("left", "right"):
            raise ValueError("direction must be 'left' or 'right'")
        print(f"[move] turn {direction}, {steps} steps")
        t = config.TURN
        # Turning right: left leg steps forward, right leg steps back.
        # Turning left: the mirror image.
        fwd_leg, back_leg = ("l", "r") if direction == "right" else ("r", "l")
        for i in range(steps):
            for leg, swing in ((fwd_leg, t["hip_swing"]),
                               (back_leg, -t["hip_swing"])):
                hip = f"hip_{leg}"
                foot = f"foot_{leg}"
                self.servo.move(foot, t["foot_lift"], duration=t["step_time"])
                self.servo.move(hip, swing, duration=t["step_time"])
                self.servo.move(foot, 0, duration=t["step_time"])
                self.servo.move(hip, 0, duration=t["step_time"])
                time.sleep(t["settle_time"])
            print(f"[move] turn step {i + 1}/{steps} done")
        print("[move] turn done")

    # -- gestures ---------------------------------------------------------------
    def wave(self):
        """Raise the right arm and waggle the head. The classic hello."""
        print("[move] wave")
        w = config.WAVE
        self.servo.move("arm_r", w["arm_up"], duration=0.4)
        for _ in range(w["waggles"]):
            self.servo.move("head_pan", w["waggle_angle"], duration=0.25)
            self.servo.move("head_pan", -w["waggle_angle"], duration=0.25)
        self.servo.move("head_pan", 0, duration=0.25)
        self.servo.move("arm_r", 0, duration=0.4)
        print("[move] wave done")

    def nod(self):
        """Nod the head twice."""
        print("[move] nod")
        n = config.NOD
        for _ in range(n["count"]):
            self.servo.move("head_tilt", n["tilt"], duration=0.3)
            self.servo.move("head_tilt", 0, duration=0.3)
        print("[move] nod done")

    def dance(self):
        """A short side-to-side dance. Arms up, hips sway, head bobs."""
        print("[move] dance")
        d = config.DANCE
        self.servo.move("arm_l", d["arm_up"], duration=0.4)
        self.servo.move("arm_r", d["arm_up"], duration=0.4)
        for beat in range(d["beats"]):
            side = d["sway"] if beat % 2 == 0 else -d["sway"]
            self.servo.move("hip_l", side, duration=0.3)
            self.servo.move("hip_r", side, duration=0.3)
            self.servo.move("head_pan", -side, duration=0.3)
        self.servo.move("head_pan", 0, duration=0.3)
        self.servo.move("arm_l", 0, duration=0.4)
        self.servo.move("arm_r", 0, duration=0.4)
        self.home()
        print("[move] dance done")

    # -- the full demo ----------------------------------------------------------
    def demo(self):
        """The headline routine: greet, walk, turn, wave, nod, dance."""
        print("[demo] starting")
        self.home()
        if self.say:
            self.say("Hello! I am a little humanoid robot, and Muse is my brain.")
        self.walk(steps=4)
        self.turn("right", steps=2)
        self.wave()
        if self.say:
            self.say("Nice to meet you. I can walk, wave, nod, and dance.")
        self.nod()
        self.dance()
        self.home()
        if self.say:
            self.say("Demo complete. Thank you!")
        print("[demo] done")
