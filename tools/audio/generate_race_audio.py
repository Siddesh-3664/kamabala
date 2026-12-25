"""Generate original, synthetic prototype race audio. No external samples or packages."""
import argparse
import math
import random
import struct
import wave
from pathlib import Path

RATE = 22050


def write_wave(path, channels, samples):
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(channels)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, x)) * 32760)) for x in samples))


def hoof(path, seed):
    rng = random.Random(seed)
    low = 0.0
    samples = []
    for n in range(int(RATE * .48)):
        t = n / RATE
        noise = rng.uniform(-1, 1)
        low += .22 * (noise - low)
        attack = min(1.0, t / .003)
        thud = .48 * math.sin(2 * math.pi * (83 * t - 48 * t * t)) * math.exp(-t * 34)
        splash = (.65 * (noise - low) + .5 * low) * math.exp(-t * 13)
        droplets = .10 * math.sin(2 * math.pi * (950 * t + 700 * t * t)) * math.exp(-t * 20)
        samples.append(attack * (thud + splash + droplets))
    write_wave(path, 1, samples)


def ambience(path):
    rng = random.Random(7421)
    duration = 12
    frames = int(RATE * duration)
    left, right = [], []
    for side in range(2):
        low = mid = 0.0
        channel = []
        for n in range(frames):
            t = n / RATE
            noise = rng.uniform(-1, 1)
            low += .012 * (noise - low)
            mid += .17 * (noise - mid)
            swell = .70 + .18 * math.sin(2 * math.pi * t / 4) + .12 * math.sin(2 * math.pi * t / 3)
            channel.append(swell * (1.8 * low + .42 * mid + .10 * noise))
        # Crossfade the last quarter second into the beginning for a smooth loop.
        fade = RATE // 4
        for i in range(fade):
            a = i / fade
            channel[i] = channel[frames - fade + i] * (1 - a) + channel[i] * a
        (left if side == 0 else right).extend(channel)
    write_wave(path, 2, (sample for pair in zip(left, right) for sample in pair))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for i in range(3):
        hoof(args.output / f'HoofWet{i}.wav', 917 + i)
    ambience(args.output / 'CourseWindWater.wav')
