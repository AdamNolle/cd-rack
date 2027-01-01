"""Render the 28-second score with an FM piano, muted bass and short seating sounds."""
import wave
from pathlib import Path

import numpy as np

rate = 48000
mix = np.zeros((28 * rate, 2))
rng = np.random.default_rng(51)


def add(start, sound, pan):
    first = round(start * rate)
    out = mix[first:first + len(sound)]
    out += sound[:len(out), None] * np.sqrt([1 - pan, 1 + pan])


def piano(start, note, gain, pan=0.0, decay=1.05):
    t = np.arange(3 * rate) / rate
    phase = 2 * np.pi * 440 * 2 ** ((note - 69) / 12) * t
    tone = np.sin(phase + .92 * np.exp(-6*t) * np.sin(2.004 * phase))
    tone += .22 * np.sin(phase * 1.003) + .13 * np.sin(phase * 2.001)
    sound = gain * tone * np.exp(-t/decay) * (1 - np.exp(-180*t))
    add(start, sound, pan)
    add(start + .375, sound * .13, -pan)


chords = [(38,57,60,64,65), (43,59,62,65,69), (40,55,59,62,67), (36,55,59,62,64),
          (41,57,60,64,67), (38,57,60,64,67), (36,55,59,62,64)]
for i, (bass, *notes) in enumerate(chords):
    bar = i * 4
    piano(bar, bass, .32, decay=.9)
    for j, note in enumerate(notes):
        piano(bar+.018*j, note, .116, (j-1.5)*.22, 1.3)
    if i < 6:
        piano(bar+1.25, notes[2]+12, .078, -.18, .44)
        piano(bar+1.75, notes[1]+12, .09, .2, .43)
        piano(bar+2, bass+7, .19, decay=.62)
        piano(bar+2.75, notes[0]+12, .12, .08, .61)
        piano(bar+3.5, notes[1], .08, -.22, .49)

for i, at in enumerate([6.16, 9.1, 9.6, 10.1, 10.6, 11.1, 11.6, 13.29, 13.9, 15.12,
                        17.3, 17.88, 19.04, 19.62]):
    t = np.arange(rate//8)/rate
    impact = np.sin((1250 + i*80)*t) + rng.normal(0, .5, len(t))
    add(at + (4 if at>7 else 0), .24 * impact * np.exp(-t*65), .15 * (-1)**i)

for at in (9.64, 10.01, 10.38, 10.75):
    t = np.arange(rate//8)/rate
    add(at, .2*np.sin(1700*t)*np.exp(-t*60), 0)

mix[-rate:] *= np.linspace(1, 0, rate)[:, None]
with wave.open(str(Path('build/score.wav')), 'wb') as f:
    f.setparams((2, 2, rate, 0, 'NONE', ''))
    f.writeframes((mix * (30500 / abs(mix).max())).astype('<i2').tobytes())
