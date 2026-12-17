# Walking + Talking Humanoid Demo — Muse + Raspberry Pi

A small Otto-style biped that **walks, turns, waves, nods, dances, and talks** —
with Meta's Muse as its brain, running on a Raspberry Pi.

Muse drives it through the **Muse Linux Device SDK**: you talk to Muse in the
app, Muse runs a command on the Pi, the Pi moves the servos and speaks out
loud. No Pico, no Arduino, no co-processor — the Pi drives the servos
directly through a PCA9685 PWM board over I2C.

## What the demo does

Say (or type) in the Muse app: *"Make the robot do its demo."* The robot:

1. stands up and says hello,
2. walks forward 4 steps (slow Otto waddle),
3. turns right, waves at you, nods,
4. dances, then stands at attention and says goodbye.

You can also drive each move on its own: walk, turn, wave, nod, say any line,
dance. See [Using it](#using-it).

## How it works

```
Muse app (your phone)
   │  paired over Bluetooth + internet (Muse Linux Device SDK)
   ▼
musegadget service on the Pi  ── system.run ──► python3 robot/robot.py walk --steps 4
   │                                  └─► robot.say / robot.wave / robot.demo ...
   │  or, cleaner: custom commands (robot.walk, robot.say, ...)
   ▼
PCA9685 (I2C) ──► 8 servos (legs, head, arms)
Pi speaker    ──► Piper / espeak-ng speaks the line
```

### The conversation loop, honestly

* **Muse → robot** is the main path. Muse calls a command on the Pi
  (`system.run`, or the custom `robot.*` commands in `robot/muse_commands/`).
  That is how "make it walk" works.
* **Robot → Muse** also exists. A program on the Pi can send Muse a message
  with `musegadget send-user-msg "text"` and wait for the reply
  (`--wait SECONDS`, 1–600). So the robot can *ask* Muse something, get the
  text answer back, and speak it with TTS. That is a chat message, not a live
  voice call.
* **Live voice calls** exist in the SDK (`musegadget voice-call --live`), but
  they need an exact leased VM ID and are a separate one-shot voice client —
  they are *not* used in this demo. The demo's "talking" is Muse's words
  spoken by local TTS on the Pi.
* There is **no** "Pi chats with Muse" API endpoint that streams a
  conversation into the robot. Do not expect the robot to hold an unscripted
  spoken conversation by itself; Muse decides what it says, the Pi says it.

## Parts list

Approximate US online prices, December 2026 — check before buying, prices move.

| Part | Spec | Approx. |
|---|---|---|
| Raspberry Pi 5, 4 GB | the brain | ~$60 |
| microSD card, 32 GB+ | Pi OS | ~$10 |
| PCA9685 16-ch PWM driver | servo board, I2C | ~$12 |
| Servo MG996R × 4 | legs (hip + foot per leg), metal gear, high torque | ~$22 |
| Servo SG90 × 4 | head pan/tilt + 2 arm shoulders | ~$10 |
| Raspberry Pi Camera Module 3 | optional eyes / face tracking | ~$25 |
| USB microphone | for future listening | ~$12 |
| Mini speaker (USB or 3.5 mm) | the robot's voice | ~$12 |
| Servo power: 5 V 3 A UBEC | **servos' own supply — see Power rule** | ~$8 |
| USB-C power supply 5 V 3 A | Pi's own supply | ~$10 |
| Otto-style frame | 3D-printed, or an Otto DIY kit | ~$5 filament / ~$40 kit |
| Jumper wires, M2/M3 screws, standoffs | | ~$10 |
| **Total** | | **~$165–215** (without camera ~$140–190) |

Servo choice matters: legs carry the whole robot, so they get the strong
MG996R (or SG5010). Head and arms are light, so cheap SG90s are fine.
Do not use SG90s for legs — they will stall and the robot will fall over.

### Frame

* **3D print:** Otto is open source — search "Otto robot 3D print" for the
  STL files (head, body, legs, feet). Print in PLA, 20–30% infill.
* **Kit:** an Otto DIY kit (AliExpress/Amazon) ships the printed parts +
  servos + screws; you still need the Pi, PCA9685 and power.
* Either way, the frame needs 8 servo mounts: 2 hips, 2 feet, head pan,
  head tilt, 2 shoulders.

## Wiring

### Power rule — read this first

**Servos get their OWN 5 V supply. The Pi gets its OWN supply. The two
supplies share a common ground. Never power servos from the Pi's 5 V pin.**
Eight servos can pull 2–3 A together when they move; the Pi's 5 V pin cannot
supply that and the Pi will brown out and reboot mid-step.

```
Servo battery / UBEC (5 V, 3 A+)
   + (red) ──► PCA9685 screw terminal V+
   − (black) ─► PCA9685 screw terminal GND
                 AND ─► Pi GND pin (common ground — this wire is mandatory)

Pi USB-C power (5 V 3 A)
   ──► Pi USB-C port
```

### I2C + servos

| PCA9685 pin | Pi pin | Notes |
|---|---|---|
| SDA | GPIO 2 (physical pin 3) | I2C data |
| SCL | GPIO 3 (physical pin 5) | I2C clock |
| VCC | 3.3 V (physical pin 1) | logic power only, not servo power |
| GND | GND (physical pin 6) | logic ground |
| V+ / GND (screw terminal) | servo supply | see Power rule |
| Channels 0–7 | servos | signal (yellow/orange) to the channel's S pin, red to +, brown/black to − |

Servo channels (also in `robot/config.py`):

| Channel | Servo | Role |
|---|---|---|
| 0 | hip_l | left hip |
| 1 | foot_l | left foot |
| 2 | hip_r | right hip |
| 3 | foot_r | right foot |
| 4 | head_pan | head left/right |
| 5 | head_tilt | head nod |
| 6 | arm_l | left shoulder |
| 7 | arm_r | right shoulder |

Optional: Pi Camera → CSI ribbon port. USB mic + speaker → USB ports.

## Assembly

1. Print/buy the Otto frame. Fit each servo into its mount **before** wiring
   — check the servo horn is tight and the joint moves freely by hand.
2. Mount the PCA9685 and Pi on the body (standoffs or double-sided tape).
   Keep the Pi's USB-C port reachable.
3. Wire I2C (SDA/SCL/VCC/GND) and the servo supply as above. **Do not
   connect servo power yet.**
4. Plug servos into channels 0–7 in the table order. Double-check signal /
   power / ground orientation — reversed power kills a servo.
5. Connect the servo supply, then Pi power. Servos will twitch once on
   power-up; that is normal.
6. Put the robot on a flat, smooth floor with space around it. Keep fingers
   clear of the joints while it moves.

## Software setup

### 1. Pi OS + I2C

Install Raspberry Pi OS (64-bit, Bullseye or later) on the microSD and boot.
Then enable I2C:

```sh
sudo raspi-config
# Interface Options → I2C → Yes, then reboot
```

Check the PCA9685 is visible (default address `0x40`):

```sh
sudo apt install -y i2c-tools
i2cdetect -y 1
# expect a device at 0x40
```

### 2. Python + robot code

```sh
sudo apt update && sudo apt install -y python3-pip espeak-ng alsa-utils
# TTS engines: espeak-ng is the fallback; Piper (better voice) is step 4.

git clone <this-repo> ~/humanoid-demo
cd ~/humanoid-demo
pip install -r robot/requirements.txt --break-system-packages
# (On older Pi OS without the externally-managed check, drop the flag.
#  A venv works too: python3 -m venv .venv && .venv/bin/pip install -r robot/requirements.txt)
```

### 3. Muse Linux Device SDK — install + pair

This is quoted from the SDK repo's `linux/README.md`
([facebookincubator/muse-gadget-sdk](https://github.com/facebookincubator/muse-gadget-sdk),
Apache 2.0, published 2 October 2026). Verified against the live repo on
2026-12-07. If the repo has changed, its README wins over this guide.

**What you need** (from the README): a Raspberry Pi with Bluetooth —
3B+, 4, 5 or Zero 2 W; Raspberry Pi OS Bullseye or later, Debian 11 or
later, or Ubuntu 22.04 or later; Python 3.9 or later; an account with sudo;
an SDK token; the Muse app on your phone.

**Get a token first:** from
[gadgets.muse.ai/settings/sdk-tokens](https://gadgets.muse.ai/settings/sdk-tokens)
(Account → SDK tokens). Every gadget needs one to pair, including ones you
build for yourself. Read the
[Gadget SDK Terms](https://gadgets.muse.ai/sdk-terms) before you use it.

**Install** — on the Pi, as the account Muse should use:

```sh
curl -fsSL https://raw.githubusercontent.com/facebookincubator/muse-gadget-sdk/main/linux/install.sh -o install.sh
less install.sh     # read it first
bash install.sh --sdk-token mgst_…
```

> "The installer checks your system, installs what it needs into
> `/opt/musegadget`, and starts the `musegadget` service. Before it gives
> Muse your account, it asks, and tells you if that account can use sudo.
> Then it opens Bluetooth pairing."

**Pair** — when the installer says pairing is open, in the Muse app:

1. Turn on **Settings → Devices → Developer mode**.
2. Add a device (**Settings → Devices → Add Device**, the **+** icon top
   right). It shows up as `MuseGadgetXXXXXX`, with the name the installer
   printed.
3. Muse warns that this is a community device. Continue if it's yours.
4. When asked for Wi-Fi, pick the network shown. The machine is already
   online, so no password is needed.

> "That's it: the device connects to Muse and stays connected, across
> reboots. Pairing is open for 10 minutes. To pair again later, run
> `sudo musegadget pair`."

**What Muse can do on the Pi** (from the README):

| Command | What it does |
|---|---|
| `system.run` | Runs a shell command, returns output + exit code |
| `file.read` | Reads a file, 64 KB at a time |
| `file.write` | Writes a file, 64 KB at a time |
| `device.health` | Uptime, load, memory, disk, temperature |

> "Commands run as the account you installed for, with exactly that
> account's permissions. If it can use sudo, so can Muse."

The service runs at most four commands at once. Manage it with:

```sh
sudo musegadget info                     # name, node id, token, pairing state
sudo musegadget doctor                   # read-only setup + connectivity checks
sudo systemctl status musegadget
sudo journalctl -u musegadget -f
```

### 4. Voice (Piper, optional but recommended)

espeak-ng already works out of the box and is enough for a demo, but it
sounds robotic. Piper sounds much more human and runs offline:

```sh
pip install piper-tts --break-system-packages
mkdir -p ~/piper
cd ~/piper
# Voice model (example — pick any from the Piper voices list):
curl -fsSL -o en_US-lessac-medium.onnx \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
curl -fsSL -o en_US-lessac-medium.onnx.json \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json
```

`robot/config.py` points at `~/piper/en_US-lessac-medium.onnx`. If the model
is missing, `say.py` falls back to espeak-ng, then to printing the line.

Test the speaker: `python3 robot/robot.py say "Hello, I am a robot."`

### 5. First test — no walking yet

```sh
cd ~/humanoid-demo
python3 robot/robot.py --dry-run test    # prints moves, drives nothing
python3 robot/robot.py test              # moves each servo a little
```

`test` moves every servo ±10° and back, then speaks. Watch each joint:
if a servo moves the **wrong way** (e.g. the left leg swings back when it
should swing forward), flip that servo's `invert` flag in
`robot/config.py` and re-run `test`. Do this **before** the first walk —
wrong directions are the #1 reason a first walk falls over.

Then, holding the robot lightly so it cannot fall:

```sh
python3 robot/robot.py home
python3 robot/robot.py walk --steps 2
```

If it stands and steps without toppling, put it down and run the demo.

## Connecting Muse to the robot

### Option A — custom commands (recommended)

Muse gets named commands with typed parameters (`robot.walk`, `robot.say`,
...). This is the SDK's own "Add your own commands" mechanism: drop a JSON
file in `/etc/musegadget/commands.d/` and restart the service. The JSON
files in `robot/muse_commands/` and the wrapper `robot/muse_command.py`
are already written for you.

```sh
cd ~/humanoid-demo
sudo bash robot/install-muse-commands.sh
```

That copies `muse_command.py` to `/usr/local/bin/robot-cmd`, the seven
`robot.*.json` files to `/etc/musegadget/commands.d/` (root-owned, not
group/world-writable, as the SDK's trust check requires), restarts
`musegadget`, and prints the log lines confirming the commands loaded.

Muse then sees:

| Command | Parameters | What it does |
|---|---|---|
| `robot.walk` | `steps` (1–10) | walk forward |
| `robot.turn` | `direction` left/right, `steps` (1–4) | turn in place |
| `robot.wave` | — | raise arm, wave |
| `robot.nod` | — | nod twice |
| `robot.say` | `text` | speak a line |
| `robot.dance` | — | short dance |
| `robot.demo` | — | full demo routine |

### Option B — system.run (no install step)

If you skip the custom commands, Muse can run the CLI directly:

```
python3 ~/humanoid-demo/robot/robot.py walk --steps 4
python3 ~/humanoid-demo/robot/robot.py say "Hello!"
python3 ~/humanoid-demo/robot/robot.py demo
```

Use absolute paths — Muse's working directory is not the project folder.
Option A is better because Muse sees typed commands with descriptions and
cannot mistype a shell line.

### Robot → Muse (asking Muse things)

The robot can also send Muse a message and wait for the answer:

```sh
musegadget send-user-msg "What is a good joke about robots?" --wait 30
```

That prints Muse's reply (exit 3 if no answer in time). A script could
speak the reply with `robot.py say`. This is a chat message, not a live
voice conversation.

## Using it

### CLI

```sh
python3 robot/robot.py home                          # stand at attention
python3 robot/robot.py walk --steps 4                # walk forward
python3 robot/robot.py turn --direction left --steps 2
python3 robot/robot.py wave
python3 robot/robot.py nod
python3 robot/robot.py say "Hello, I am a robot."
python3 robot/robot.py dance
python3 robot/robot.py demo                          # the full routine
python3 robot/robot.py test                          # hardware check
python3 robot/robot.py --dry-run demo                # print only, no hardware
```

### What to tell Muse

Once the custom commands are installed, plain language works:

* "Make the robot do its demo."
* "Make the robot walk forward 4 steps, then wave."
* "Ask the robot to say 'Welcome to the party' and dance."
* "Turn the robot left and make it nod."

If Muse asks *how* to do it, tell it the command names: `robot.demo`,
`robot.walk` with `steps`, `robot.say` with `text`. If you use Option B,
give it the exact `python3 ~/humanoid-demo/robot/robot.py ...` lines.

### The demo routine

`robot.py demo` (and `robot.demo`) runs: home → greet → walk 4 → turn
right 2 → wave → introduce itself → nod → dance → home → goodbye. About
40 seconds. Run it on a flat, smooth floor with ~1 m of clear space in
front of the robot.

## Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| `i2cdetect` shows nothing at 0x40 | I2C not enabled (`raspi-config`), or SDA/SCL swapped, or PCA9685 has no power (check the 3.3 V VCC wire) |
| `ModuleNotFoundError: adafruit_servokit` | `pip install -r robot/requirements.txt` (with `--break-system-packages` or in a venv on Bookworm+) |
| Servos twitch / Pi reboots when walking | Servo power problem — servos must have their own 5 V 3 A+ supply with a common ground to the Pi. Never power servos from the Pi's 5 V pin. |
| A leg moves backwards | Flip that servo's `invert` in `robot/config.py`, re-run `test` |
| Robot falls on the first step | Reduce `WALK["hip_swing"]` / `WALK["foot_lift"]` in config.py; check servo horns are tight; make sure the battery is charged; floor must be flat and smooth |
| Muse doesn't see `robot.*` commands | `sudo systemctl restart musegadget`, then `sudo journalctl -u musegadget \| grep commands` — the log names the commands it loaded. Check the JSON files are root-owned, mode 644, in `/etc/musegadget/commands.d/` |
| `musegadget` not connected | `sudo musegadget doctor`, then `sudo musegadget pair` (pairing is open 10 minutes) |
| No sound | Check the speaker is the default output (`alsamixer` / Pi audio settings); `aplay` must exist (`alsa-utils`). Piper needs its voice model in `~/piper/` or it falls back to espeak-ng. |
| `robot.py say` only prints | No TTS engine found — install espeak-ng or piper-tts + a voice model |

## Safety

* **Power:** servos on their own supply, Pi on its own supply, common
  ground. Never power servos from the Pi. If you use a LiPo for the servos,
  use a proper charger and never leave it charging unattended.
* **Pinch points:** keep fingers, hair and loose clothing away from the
  joints while it moves. It is small, but MG996R servos are strong enough
  to pinch.
* **Access:** Muse gets the install account's permissions on the Pi. The
  SDK README is explicit: *"If it can use sudo, so can Muse."* If that
  worries you, install the SDK with `bash install.sh --run-as someone`
  for a non-sudo account.
* **Supervision:** don't run it near stairs, table edges, pets, or small
  children unattended. It walks slowly, but it can still topple off an edge.
* **Trust:** pairing has no manufacturer verification and cannot prevent an
  active man-in-the-middle attack — set it up on a network you trust (per
  the SDK README).

## Honest limits

* **Hobbyist SDK.** Meta's words: *"Built by hackers, for hackers, just
  for fun."* The Gadget SDK is *"not a supported product and not a
  developer platform."* It is personal, non-commercial, and things may
  change or break. The Muse app pairing is US-only.
* **Walking is a slow waddle.** Flat, smooth floor only. No carpet, no
  slopes, no stairs, no uneven ground, no carrying anything. The gait is a
  simple alternating step with small angles; it is a demo, not a mobility
  platform.
* **Talking is TTS, not a conversation.** Muse decides what the robot says
  (via a command); the Pi speaks it. The robot does not listen and reply
  on its own — adding a microphone loop (record → send to Muse → speak the
  reply) is possible with `musegadget send-user-msg --wait`, but it is not
  part of this demo.
* **No camera vision in this build.** The Camera Module is listed as
  optional hardware; face tracking is a future step, not included here.
* **Servo angles are starting points.** Every Otto build is slightly
  different (horn position, frame geometry). Expect to calibrate `home`,
  `invert`, and the gait angles in `robot/config.py` on your hardware.

## Files

```
humanoid-demo/
  README.md                  this guide
  robot/
    config.py                servo map, angle limits, gait + TTS settings
    servo.py                 ServoController (ServoKit + dummy fallback)
    moves.py                 walk / turn / wave / nod / dance / demo
    say.py                   Piper → espeak-ng → print
    robot.py                 CLI entry point
    muse_command.py          stdin-JSON wrapper for Muse custom commands
    muse_commands/           robot.walk/turn/wave/nod/say/dance/demo.json
    install-muse-commands.sh install the custom commands (sudo)
    requirements.txt
```

## Sources

* Muse Gadgets SDK — <https://github.com/facebookincubator/muse-gadget-sdk>
  (Apache 2.0). Linux Device SDK README: `linux/README.md` — install,
  pairing, commands, custom commands, `send-user-msg`. Quoted above.
* Otto robot (open-source biped this build is modelled on) —
  search "Otto robot DIY" for STL files and kits.

## Owner / License

Built by Gopi (AGK Fire Inc). Copyright (c) 2026 AGK FIRE INC — see [LICENSE](LICENSE) (Elastic License 2.0).
