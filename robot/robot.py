#!/usr/bin/env python3
"""Command line for the Muse humanoid demo robot.

Usage (run from the project root, or anywhere -- paths are resolved
relative to this file):

    python3 robot/robot.py home
    python3 robot/robot.py walk --steps 4
    python3 robot/robot.py turn --direction right --steps 2
    python3 robot/robot.py wave
    python3 robot/robot.py nod
    python3 robot/robot.py say "Hello, I am a robot."
    python3 robot/robot.py dance
    python3 robot/robot.py demo
    python3 robot/robot.py test        # hardware check, no walking

    python3 robot/robot.py --dry-run demo    # print moves, drive nothing

Muse drives the same commands over the Linux Device SDK, either with
``system.run`` or with the custom commands in muse_commands/ (see README).
"""

import argparse
import os
import sys

# Let this file run from anywhere: imports resolve to this directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
import say as say_mod
from moves import Moves
from servo import ServoController


def build_controller(args):
    return ServoController(
        config.SERVOS,
        dry_run=args.dry_run,
        address=args.address,
        verbose=not args.quiet,
    )


def cmd_home(args):
    ctl = build_controller(args)
    try:
        Moves(ctl).home()
    finally:
        ctl.relax()


def cmd_walk(args):
    ctl = build_controller(args)
    try:
        Moves(ctl).walk(steps=args.steps)
    finally:
        ctl.relax()


def cmd_turn(args):
    ctl = build_controller(args)
    try:
        Moves(ctl).turn(direction=args.direction, steps=args.steps)
    finally:
        ctl.relax()


def cmd_wave(args):
    ctl = build_controller(args)
    try:
        Moves(ctl).wave()
    finally:
        ctl.relax()


def cmd_nod(args):
    ctl = build_controller(args)
    try:
        Moves(ctl).nod()
    finally:
        ctl.relax()


def cmd_say(args):
    say_mod.speak(args.text, dry_run=args.dry_run)


def cmd_dance(args):
    ctl = build_controller(args)
    try:
        Moves(ctl).dance()
    finally:
        ctl.relax()


def cmd_demo(args):
    ctl = build_controller(args)
    try:
        moves = Moves(ctl, say=lambda t: say_mod.speak(t, dry_run=args.dry_run))
        moves.demo()
    finally:
        ctl.relax()


def cmd_test(args):
    """Hardware check: does every servo move a little, and can we speak?"""
    print("[test] servo + TTS check")
    print(f"[test] TTS engines: {say_mod.tts_status()}")
    ctl = build_controller(args)
    ok = True
    try:
        for name in config.SERVOS:
            try:
                ctl.move(name, 10, duration=0.3)
                ctl.move(name, -10, duration=0.3)
                ctl.move(name, 0, duration=0.3)
                print(f"[test] {name:10s} OK")
            except Exception as exc:  # noqa: BLE001 - report, don't crash
                ok = False
                print(f"[test] {name:10s} FAIL: {exc}")
        ctl.home()
        say_mod.speak("Test complete.", dry_run=args.dry_run)
    finally:
        ctl.relax()
    print("[test] " + ("ALL OK" if ok else "FAILURES -- see above"))
    return 0 if ok else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Muse humanoid demo robot (Otto-style biped, PCA9685)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print moves instead of driving servos")
    parser.add_argument("--address", type=lambda x: int(x, 0),
                        default=config.PCA9685_ADDRESS,
                        help="PCA9685 I2C address (default 0x40)")
    parser.add_argument("--quiet", action="store_true",
                        help="only print move names, not every servo angle")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("home", help="stand in the home pose")

    p = sub.add_parser("walk", help="walk forward")
    p.add_argument("--steps", type=int, default=4)
    p.set_defaults(func=cmd_walk)

    p = sub.add_parser("turn", help="turn in place")
    p.add_argument("--direction", choices=["left", "right"], default="right")
    p.add_argument("--steps", type=int, default=2)
    p.set_defaults(func=cmd_turn)

    sub.add_parser("wave", help="raise an arm and wave").set_defaults(func=cmd_wave)
    sub.add_parser("nod", help="nod the head").set_defaults(func=cmd_nod)

    p = sub.add_parser("say", help="speak a line out loud")
    p.add_argument("text")
    p.set_defaults(func=cmd_say)

    sub.add_parser("dance", help="short dance").set_defaults(func=cmd_dance)
    sub.add_parser("demo", help="full demo routine").set_defaults(func=cmd_demo)
    sub.add_parser("test", help="hardware check").set_defaults(func=cmd_test)

    # home has no arguments; wire it up here (set_defaults above covers the rest)
    args = parser.parse_args(argv)
    if args.command == "home":
        cmd_home(args)
        return 0
    result = args.func(args)
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    sys.exit(main())
