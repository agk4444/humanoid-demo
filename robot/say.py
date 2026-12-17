"""Text-to-speech for the humanoid demo robot.

Priority order:
1. Piper (best quality, offline) -- `pip install piper-tts` and a voice
   model, e.g. en_US-lessac-medium, in ~/piper/. See README for the
   download link. Synthesises to a WAV and plays it with aplay.
2. espeak-ng -- `sudo apt install espeak-ng`. Robotic, but always works.
3. Nothing installed -- prints the line instead of speaking, so the demo
   still runs (and --dry-run uses this path too).

``speak()`` returns True if audio was actually played, False otherwise.
"""

import os
import shutil
import subprocess

import config


def _play_wav(path):
    """Play a WAV file with whatever player is installed."""
    for player in ("aplay", "paplay", "ffplay"):
        exe = shutil.which(player)
        if not exe:
            continue
        args = [exe, path]
        if player == "ffplay":
            args = [exe, "-nodisp", "-autoexit", "-loglevel", "quiet", path]
        result = subprocess.run(args, capture_output=True)
        return result.returncode == 0
    return False


def _speak_piper(text):
    """Piper TTS. Returns True if it spoke, False if not set up."""
    piper = shutil.which("piper")
    if not piper:
        return False
    if not (config.PIPER_MODEL and os.path.exists(config.PIPER_MODEL)):
        return False
    wav = "/tmp/robot_say.wav"
    cmd = [piper, "--model", config.PIPER_MODEL, "--output_file", wav]
    if config.PIPER_CONFIG and os.path.exists(config.PIPER_CONFIG):
        cmd += ["--config", config.PIPER_CONFIG]
    result = subprocess.run(cmd, input=text.encode(),
                            capture_output=True)
    if result.returncode != 0 or not os.path.exists(wav):
        return False
    return _play_wav(wav)


def _speak_espeak(text):
    """espeak-ng fallback. Returns True if it spoke."""
    espeak = shutil.which("espeak-ng") or shutil.which("espeak")
    if not espeak:
        return False
    result = subprocess.run([espeak, text], capture_output=True)
    return result.returncode == 0


def speak(text, dry_run=False):
    """Say ``text`` out loud on the Pi's speaker."""
    print(f'[say] "{text}"')
    if dry_run:
        return False
    if _speak_piper(text):
        return True
    if _speak_espeak(text):
        return True
    print("[say] no TTS engine found (install piper-tts or espeak-ng) "
          "-- printed only")
    return False


def tts_status():
    """One-line report of which TTS engines are available."""
    engines = []
    if shutil.which("piper") and os.path.exists(config.PIPER_MODEL):
        engines.append("piper")
    elif shutil.which("piper"):
        engines.append("piper (no voice model -- see README)")
    if shutil.which("espeak-ng") or shutil.which("espeak"):
        engines.append("espeak-ng")
    return ", ".join(engines) if engines else "none (will print only)"
