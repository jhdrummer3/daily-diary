# SPDX-License-Identifier: AGPL-3.0-or-later
# Keeper Keyring. Copyright (C) 2026 Carol and Josh (jhdrummer3).
"""Makes sounds/welcome.wav and sounds/reminder.wav (24-bit, 48,000 Hz, stereo).

Usage: make_sounds.py PIPER KRISTIN_MODEL.onnx   (ffmpeg must be on PATH)
Each recording comes out a little different: listen to it, and make it again if a word is not clear.
The voice is Piper's Kristin voice (LibriVox recordings, public domain).
"""
import math
import os
import subprocess
import sys
import tempfile
import wave

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sounds")
RATE = 48000


def welcome(piper, model):
    with tempfile.TemporaryDirectory() as t:
        raw = os.path.join(t, "raw.wav")
        subprocess.run([piper, "-m", model, "-f", raw, "--length-scale", "1.05"],
                       input=b"Welcome! I'm your keeper of secrets, ideas, and anything else you need kept.\n", check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-18:TP=-2,adelay=60:all=1,apad=pad_dur=0.15",
                        "-ar", str(RATE), "-ac", "2", "-c:a", "pcm_s24le", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                        os.path.join(OUT, "welcome.wav")], check=True)


def chime():
    n = int(RATE * 1.8)
    left, right = [0.0] * n, [0.0] * n
    for start, freq, pan in ((0.0, 659.26, 0.35), (0.22, 783.99, 0.5), (0.44, 1046.5, 0.65)):
        s = int(start * RATE)
        for i in range(s, n):
            t = (i - s) / RATE
            v = sum(a * math.sin(2 * math.pi * freq * m * t) * math.exp(-t * d)
                    for m, a, d in ((1, 0.2, 3.2), (2, 0.06, 5), (3.01, 0.025, 8)))
            v *= min(1, t / 0.004) * min(1, (n - i) / 2400)
            left[i] += v * (1 - pan) * 1.4
            right[i] += v * pan * 1.4
    data = bytearray()
    for l, r in zip(left, right):
        for v in (l, r):
            data += int(max(-1, min(1, v)) * 8388607).to_bytes(3, "little", signed=True)
    with wave.open(os.path.join(OUT, "reminder.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(RATE)
        w.writeframes(bytes(data))


welcome(sys.argv[1], sys.argv[2])
chime()
