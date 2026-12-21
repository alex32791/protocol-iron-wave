"""Generate original, deterministic arcade sound effects using the standard library."""

import math
import random
import struct
import wave
from pathlib import Path

RATE = 22050
OUTPUT = Path(__file__).resolve().parents[1] / "game" / "sounds" / "effects"


def tone(t, duration, start, end):
    phase = 2 * math.pi * (start * t + (end - start) * t * t / (2 * duration))
    return math.sin(phase)


def generate(name, duration, notes, noise=0.0):
    rng = random.Random(42)
    samples = []
    low = 0.0
    for i in range(int(RATE * duration)):
        t = i / RATE
        value = 0.0
        for offset, length, start, end, volume in notes:
            local = t - offset
            if 0 <= local < length:
                envelope = min(1.0, local / 0.008) * (1 - local / length) ** 2
                value += volume * envelope * tone(local, length, start, end)
        low = 0.82 * low + 0.18 * rng.uniform(-1, 1)
        value += noise * low * (1 - t / duration) ** 2
        samples.append(round(max(-1, min(1, value)) * 30000))
    with wave.open(str(OUTPUT / f"{name}.wav"), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    generate("select", 0.12, [(0, 0.12, 680, 950, 0.35)])
    generate("deploy", 0.35, [(0, 0.2, 330, 520, 0.4), (0.12, 0.23, 660, 880, 0.4)])
    generate("attack", 0.16, [(0, 0.12, 470, 95, 0.45)], 0.7)
    generate("impact", 0.42, [(0, 0.32, 110, 38, 0.55)], 1.4)
    generate("wave", 0.8, [(0, 0.24, 440, 440, 0.4), (0.25, 0.24, 554, 554, 0.4),
                           (0.5, 0.3, 659, 659, 0.4)])
    generate("defeat", 0.9, [(0, 0.3, 440, 330, 0.4), (0.28, 0.3, 330, 220, 0.4),
                            (0.56, 0.34, 220, 110, 0.4)])


if __name__ == "__main__":
    main()
