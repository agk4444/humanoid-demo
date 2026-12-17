#!/usr/bin/env python3
"""Wrapper so Muse's custom commands can drive the robot.

The Muse Linux Device SDK lets you add your own commands by dropping a JSON
file in /etc/musegadget/commands.d/ (see README.md in the Linux SDK:
"Add your own commands"). Each JSON file names an executable and the
parameters Muse may pass. This script is that executable.

Contract (from the SDK README):
* the action is argv[1], e.g. ``robot-cmd walk``
* parameters arrive as a JSON object on stdin, e.g. ``{"steps": 4}``
* print a JSON object to return it to Muse; exit non-zero to report an
  error (the last line on stderr is the reason).

Install: copy this file to /usr/local/bin/robot-cmd and the *.json files in
muse_commands/ to /etc/musegadget/commands.d/, then restart musegadget.
`install-muse-commands.sh` in this directory does all of that.

ROBOT_HOME env var overrides where the robot code lives
(default ~/humanoid-demo).
"""

import json
import os
import sys

ROBOT_HOME = os.environ.get("ROBOT_HOME",
                            os.path.expanduser("~/humanoid-demo"))
sys.path.insert(0, os.path.join(ROBOT_HOME, "robot"))

import config
import say as say_mod
from moves import Moves
from servo import ServoController


def _controller():
    return ServoController(config.SERVOS, dry_run=False,
                           address=config.PCA9685_ADDRESS, verbose=False)


def _ok(action, **extra):
    result = {"ok": True, "action": action}
    result.update(extra)
    print(json.dumps(result))


def main():
    if len(sys.argv) < 2:
        print("usage: robot-cmd <walk|turn|wave|nod|say|dance|demo|home>",
              file=sys.stderr)
        return 2
    action = sys.argv[1]
    try:
        params = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    except Exception:
        params = {}
    if not isinstance(params, dict):
        params = {}

    try:
        if action == "say":
            text = str(params.get("text", ""))
            if not text:
                raise ValueError("say needs a 'text' parameter")
            spoke = say_mod.speak(text)
            _ok("say", text=text, spoke=spoke)
            return 0

        ctl = _controller()
        try:
            moves = Moves(ctl, say=lambda t: say_mod.speak(t))
            if action == "walk":
                steps = int(params.get("steps", 4))
                moves.walk(steps=max(1, min(steps, 10)))
                _ok("walk", steps=steps)
            elif action == "turn":
                direction = str(params.get("direction", "right"))
                steps = int(params.get("steps", 2))
                moves.turn(direction=direction, steps=max(1, min(steps, 4)))
                _ok("turn", direction=direction, steps=steps)
            elif action == "wave":
                moves.wave()
                _ok("wave")
            elif action == "nod":
                moves.nod()
                _ok("nod")
            elif action == "dance":
                moves.dance()
                _ok("dance")
            elif action == "demo":
                moves.demo()
                _ok("demo")
            elif action == "home":
                moves.home()
                _ok("home")
            else:
                raise ValueError(f"unknown action: {action}")
        finally:
            ctl.relax()
        return 0
    except Exception as exc:  # noqa: BLE001 - last stderr line is the reason
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
