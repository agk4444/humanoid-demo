"""Servo controller for the humanoid demo robot.

Wraps Adafruit ServoKit (PCA9685 over I2C) with two safety nets:

* every angle is clamped to the per-servo min/max in config.py, so a bad
  move can never drive a servo into the frame;
* if ServoKit is not installed (or --dry-run is given) the controller runs
  in "dummy" mode: it tracks angles and prints what it *would* do, so the
  whole demo can be tested on any machine without hardware attached.

Angles are ServoKit degrees (0-180, 90 = centre). Moves are smooth:
``move()`` interpolates from the current angle to the target in small steps
instead of snapping, which keeps the little biped upright.
"""

import time

try:
    from adafruit_servokit import ServoKit

    _HAVE_SERVOKIT = True
except Exception:  # pragma: no cover - no hardware on the dev machine
    _HAVE_SERVOKIT = False


class _DummyServo:
    """Stand-in for one ServoKit servo channel."""

    def __init__(self):
        self.angle = None


class _DummyKit:
    """Stand-in for ServoKit when the library (or hardware) is missing."""

    def __init__(self, channels=16):
        self.servo = [_DummyServo() for _ in range(channels)]


class ServoController:
    """Owns all 8 servos. All motion goes through here."""

    def __init__(self, servos, dry_run=False, address=0x40, verbose=True):
        self.servos = servos
        self.verbose = verbose
        # Dummy mode if asked, or if ServoKit is not installed.
        self.dry_run = bool(dry_run or not _HAVE_SERVOKIT)
        if self.dry_run:
            self.kit = _DummyKit()
            if verbose:
                print("[servo] dummy mode (no ServoKit / --dry-run) -- "
                      "moves are printed, not driven")
        else:
            self.kit = ServoKit(channels=16, address=address)
        # Track where we think each servo is; start at home.
        self.current = {name: spec["home"] for name, spec in servos.items()}

    # -- low level -----------------------------------------------------------
    def _target(self, name, offset):
        """Home + offset, mirrored if the servo is inverted, then clamped."""
        spec = self.servos[name]
        angle = spec["home"] + (-offset if spec["invert"] else offset)
        return max(spec["min"], min(spec["max"], angle))

    def _apply(self, name, angle):
        spec = self.servos[name]
        angle = max(spec["min"], min(spec["max"], angle))
        self.current[name] = angle
        if self.verbose:
            print(f"  {name:10s} -> {angle:5.1f} deg (ch {spec['channel']})")
        if not self.dry_run:
            self.kit.servo[spec["channel"]].angle = angle

    # -- public moves ---------------------------------------------------------
    def move(self, name, offset, duration=0.35, steps=12):
        """Smoothly move a servo to home + offset (logical degrees).

        Positive offset is "forward / up / out" in logical space; the
        config's invert flag mirrors it for right-side servos.
        """
        target = self._target(name, offset)
        self.move_to(name, target, duration=duration, steps=steps)

    def move_to(self, name, angle, duration=0.35, steps=12):
        """Smoothly move a servo to an absolute angle."""
        start = self.current[name]
        if steps <= 1 or duration <= 0:
            self._apply(name, angle)
            return
        for i in range(1, steps + 1):
            a = start + (angle - start) * i / steps
            self._apply(name, a)
            time.sleep(duration / steps)

    def home(self, duration=0.6):
        """Return every servo to its home (standing) pose."""
        if self.verbose:
            print("[servo] home pose")
        for name in self.servos:
            self.move_to(name, self.servos[name]["home"],
                         duration=duration, steps=10)

    def relax(self):
        """Stop driving the servos (lets them go limp). Call at the end."""
        for name, spec in self.servos.items():
            if not self.dry_run:
                self.kit.servo[spec["channel"]].angle = None
        if self.verbose:
            print("[servo] relaxed")
