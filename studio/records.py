"""Bounce Neko FM from notation and oscillators. Use --append for tracks 8–19 only."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
import random
import subprocess
from typing import NamedTuple

import numpy as np
from scipy import signal

from project import ASSETS


SR = 32000
OUT = ASSETS / "music"
TAU = 2 * np.pi

# The first voice goes to the bass, the rest to the keys. Numbers are MIDI pitches.
VOICINGS = {
    "C": (36, 52, 55, 59, 62, 67),   # Cmaj9
    "D": (38, 53, 57, 60, 64, 69),   # Dm9
    "E": (40, 55, 59, 62, 67, 71),
    "F": (41, 53, 57, 60, 64, 67),
    "G": (43, 53, 57, 59, 62, 64),
    "A": (33, 52, 55, 59, 60, 64),
    "B": (35, 53, 57, 59, 62, 65),
    "S": (31, 53, 55, 60, 62, 69),   # G9sus
    "H": (34, 53, 57, 62, 65, 69),   # borrowed Bbmaj7
}

# tempo, key offset, lead, rhythm, verse, bridge, two original 4-bar motifs.
# A period lets the preceding note ring. Each step is half a beat.
SCORES = [
    (78, 0, "string", "dust", "FEEADFSC", "FAECDGCA",
     "5..6.3.. 2.3.5... .6.5..3. 2..1....", ".3.5.6.. 8..7.5.. 6.5..3.2 .1..2..."),
    (83, 3, "tine", "swing", "AFCEAFDG", "DEFADEGS",
     "3..2.1.. .5..3... 2.13.5.. .7.5....", "6...8.7. .5.32... 1..2..3. 5..6...."),
    (72, -2, "felt", "swing", "DEFADGCE", "AFDEAFSG",
     ".2..3.4. 5...3... .6..5.3. 1..2....", "5.3..2.. .1.2..3. 4..3.2.. 1....5.."),
    (69, 1, "glass", "dust", "AEFCAEFD", "DGCEFDGS",
     "6...5..3 .2...7.. .1..3.5. 3.......", "8..9..7. .5..3... 5...2.3. 6......."),
    (62, 5, "glass", "haze", "CFEADAGC", "FAFCEASG",
     "3.....5. 6...8... .7..5... 3.......", ".2..3... 5..6.... 8.....9. 5......."),
    (66, -3, "string", "haze", "FCAEFDAC", "AGFDCEFG",
     "1.2..3.. .5...... 7...5... ..3..2..", "6.5..3.. 2..3.5.. 3..2.... 1......."),
    (91, 2, "felt", "breeze", "CFDEAFSG", "FECADGCA",
     "5..3.2.1 .3...6.. 5..2.3.. .5.7..8.", ".8.6..5. 3..23... 6.5..2.. 3......."),
    (86, -1, "wood", "breeze", "FCGAFEDG", "CDEAFHCG",
     "6.5.3..2 3..5.... 2.35..7. .6..3...", "1.3..5.. 6..8.7.. .5..3..2 5...6..."),
]


class Piece(NamedTuple):
    title: str
    bpm: int
    key: int
    style: str
    lead: str
    form: str
    a: str
    b: str
    c: str

    def measures(self):
        phrases = dict(A=self.a.split(), B=self.b.split(), C=self.c.split())
        bars = [bar for section in self.form for bar in phrases[section]]
        width = len(bars[0]) - 1
        if (width not in (6, 8) or any(len(p) != 8 for p in phrases.values())
                or any(len(bar) != width+1 for bar in bars)):
            raise ValueError(f"Inconsistent meter or phrase length: {self.title}")
        return bars, width//2


# Each bar starts with its chord. The remaining six or eight eighth notes
# give the melody in C major (1 = C4, 8 = C5); transpose the whole band once.
NEW_SCORES = [
    Piece("Abyssal", 62, 2, "tide", "flute", "ABCA",
          "A..6...5. F3....... C....2.3. S2....... D4...3.2. A1....3.. G..2...5. C3.......",
          "F..5.6... E7.....5. A3...1... C..2..... F6...8... D..6.4... S5.....2. G7.......",
          "D2....... F....1.4. A3.....5. E7....... F8...6... C5....3.. D..4...3. S2......."),
    Piece("Blue Post", 61, -2, "ripple", "drop", "ABCAB",
          "F6..5.3 C..2.3. E5...7. A6..... D.4.6.. F8..6.5 G2...7. C5.....",
          "A3..5.6 E7..5.. F.6..8. C9...8. D6.4..3 S2...5. G.2.3.2 C1.....",
          "C..1.3. G2....5 A3.1... F..4.6. D8..9.8 E7..3.. F6...5. S4.2..."),
    Piece("Moon Mart", 77, 3, "lunar", "tine", "ABCAB",
          "C..3.5..2 E..3...7. A6..5..3. F..1.3... D.2.4..6. S..5.4.2. G..7..5.. C3.......",
          "F8..6..5. E.3..5... D4..2..3. A..1..... F.6.5..8. C7..5.3.. G2....7.. C..8.....",
          "A..6.3... D.4..3..2 E5..3..7. F6....... C.5.2..3. D4...6.8. S.9..8.6. G5...2..."),
    Piece("Earthrise", 60, -3, "orbit", "halo", "ABCA",
          "C3....... F..5...6. A8.....7. E5....... D..6...4. C3.....2. S..5..... C8.......",
          "A..8.9... E7....... F....6.5. C3....... D2...4... F..6...8. S9....... G..7...5.",
          "F4.....6. G5....... E..3...7. A8....... D6.....4. A..3..... F1...3... S..2....."),
    Piece("Snowfall", 62, 5, "snow", "piano", "ABCBA",
          "C8.7.5. E3...2. F1..3.6 G5..... A..6.5. D4..3.2 G..5.7. C8.....",
          "F6...8. C9.8..7 A6..5.3 E2..... D4.3.4. F6..8.6 S5..4.2 G5.....",
          "A3...1. E..2.3. D4..6.4 C3.2... F.1.4.. A6...8. D9.8..6 G7....."),
    Piece("Hot Spring", 65, 0, "spring", "cedar", "ABCA",
          "D.2..3.6. A5..3.... C.1.2.3.. F6....... A..8.6..5 E3...2... S.5..2... C1.......",
          "F..6.8... C.9..8..5 D6..3.2.. A..3..... F1...3.5. D..6.3..2 G5...6.5. C3.......",
          "A6.....3. C..2...1. F3..5.... S..2.5... D6..8..9. A8....6.. F..5..3.. S2......."),
    Piece("Night Rail", 94, -1, "rail", "saw", "ABACBA",
          "A6..3.5.. F..6.8... C7..5..3. G2...5... D4..2.4.. A..3..6.. S5...2.4. G2.......",
          "F8...6.5. G7..5..2. E..3.5.7. A8.....6. D9..8.6.. F..5..3.. G2..5..7. C8.......",
          "C..1...3. F5.....6. E..7.5... D4...2... A3..5.6.. F..8...5. S4..6.5.. G7......."),
    Piece("Neon Code", 98, 2, "neon", "pulse", "ABACAB",
          "E.3.7..5. A..6.35.. D.4.6..2. G..5...7. C8..75..3 F..6..5.3 D2..4.6.. G..5.....",
          "C5..2.3.5 A.6..8... E7..5.32. F.1..3... D6..9..8. S.5..46.. G7.5..2.. C.3..1...",
          "A..1.3..5 F.6..3..1 C2...3..5 E..7..... D4.6..8.. F.6.5..3. S..2...4. G5..7...."),
    Piece("Folklore", 78, 1, "folk", "nylon", "ABCBA",
          "C1..3.5.. F6.5..3.1 D2..4..3. G5.....2. A3.5..6.. F8..6.5.. G.2.3.2.. C1.......",
          "F4..6.8.. C..7.5..3 A6.5..3.1 E2...3... D4..2.4.6 C5.3..2.. S..1.2.4. G5.......",
          "A6...8.6. E.7.5..3. F4...1.3. C5.....3. D..2.4..6 A8..7.6.. F5.3..1.. S2......."),
    Piece("Booklight", 92, -2, "jazz", "marimba", "ABCABA",
          "D.4.6..8. G..7.5..2 C.3..5.7. A8....3.. D..4.36.. G.5..4..2 C3..2...5 C..1.....",
          "F.6.8..5. E..7..5.3 D4..6..9. G..7.5... E.3..57.. A.8..6..3 D4.2..3.4 G..5.....",
          "A..3..5.6 C7.5..2.. F.1.3..6. E..5..7.. D8..6..4. G..2.4..5 C7..9.8.. A..6....."),
    Piece("Cloud Nine", 73, 4, "cloud", "glass", "ABACBA",
          "F.3.5.6 C8...9. A8.6... E..7.5. D6..4.2 F3...1. S..2.5. C3.....",
          "C5..7.8 G9..7.. A.6.8.. F5..... D4.6..8 E..7.3. F6.5..3 S2.....",
          "A1...3. F..4..6 C5...3. D.2.4.. F6.8... C..9.8. D6..4.6 G7....."),
    Piece("Pillow Talk", 63, 0, "sleep", "velvet", "ABCA",
          "C3...2.1. A..3...5. F6....5.. C3....... D2..3.4.. F..3...1. G2.....5. C1.......",
          "F1.....4. C3...5... A..6.5.3. E2....... D4...2.3. A1.....3. S..5.4... G2.......",
          "A..3...6. E5...3... F..1...3. D4....... C5..3..2. A1...3... D..4...6. S5......."),
]


def spectrum(samples, mode, cutoff):
    sos = signal.butter(2, cutoff, btype=mode, fs=SR, output="sos")
    return signal.sosfilt(sos, samples, axis=0).astype("f")


def time(seconds):
    return np.arange(int(seconds * SR), dtype="f") / SR


@lru_cache(maxsize=240)
def note(kind, midi):
    length = {"pad": 5.4, "swell": 7, "flute": 5, "halo": 6, "piano": 5.5, "velvet": 6}
    t = time(length.get(kind, 3.7))
    freq = 440 * 2**((midi-69)/12)
    phase = TAU*freq*t
    # Mechanical drift is deliberately shared by partials of the same note.
    phase += .15*np.sin(t*4+midi) + .021*np.sin(t*22+midi)
    sine, exp = np.sin, np.exp
    if kind == "bass":
        p = phase-.3*exp(-35*t)
        sound = (.8*sine(p)+.35*sine(2*p)*exp(-1.1*t)+.14*sine(3*p)*exp(-3*t)
                 +.09*sine(5*p)*exp(-8*t))
        return np.tanh(1.35*sound)*(1-exp(-105*t))*exp(-1.16*t)
    if kind == "pad":
        sound = (sine(phase*.997)+.8*sine(phase*1.0031)+.55*sine(phase*2.002)
                 + .35*sine(phase*1.499)+.13*sine(phase*3.008))
        return .44*sound*(1-exp(-2.6*t))*exp(-.34*t)
    if kind == "tine":
        sound = (sine(phase + (.08+.57*exp(-5*t))*sine(phase*2.001))
                 + .22*sine(phase*1.0024)+.15*sine(phase*4.01)*exp(-9*t))
        return .78*sound*(1-exp(-135*t))*exp(-1.42*t)
    if kind == "glass":
        sound = sine(phase) + .39*sine(phase*1.003)+.2*sine(phase*2.003)*exp(-t)
        sound += .17*sine(phase*3.98)*exp(-3*t)+.038*sine(phase*5.45)*exp(-8*t)
        return .54*sound*(1-exp(-48*t))*exp(-1.28*t)
    if kind == "wood":
        sound = sine(phase)+.25*sine(phase*4.005)*exp(-6*t)+.13*sine(phase*7.82)*exp(-23*t)
        return .97*sound*(1-exp(-360*t))*exp(-4.2*t)
    if kind == "swell":
        p = phase+.33*sine(t*1.7+midi)
        sound = .67*sine(p)+.33*sine(.9983*p)+.21*sine(2.001*p)+.09*sine(3.003*p)
        return sound*(1-exp(-1.8*t))*exp(-.21*t)
    if kind == "flute":
        p = phase-.46*exp(-13*t)+.16*sine(28*t)*(1-exp(-3*t))
        sound = sine(p)+.22*sine(2*p)+.091*sine(3*p)*exp(-1.7*t)
        return .8*sound*(1-exp(-11*t))*exp(-.47*t)
    if kind in ("drop", "halo"):
        # A quick upward pitch scoop for droplets; a slowly opening FM bell in orbit.
        drop = kind == "drop"
        p = phase-(.83*exp(-24*t) if drop else 0)
        mod = .31*exp(-4*t) if drop else .18*(1-exp(-2*t))
        sound = sine(p+mod*sine(3.001*p))+.24*sine(1.0018*p)+.13*sine(2.004*p)
        return .78*sound*(1-exp((-79 if drop else -8)*t))*exp((-1.3 if drop else -.49)*t)
    if kind in ("saw", "pulse"):
        # Damped, detuned saw pair / odd-only, short pulse pluck.
        pulse = kind == "pulse"
        sound = np.zeros_like(phase)
        for k in range(1, 10, 2 if pulse else 1):
            partial = .58*sine(phase*k)+.42*sine(phase*k*1.0021)
            sound += partial*exp(-t*(k-1)*(.98 if pulse else .38))/k**1.33
        return sound*(1-exp((-133 if pulse else -46)*t))*exp((-2.4 if pulse else -.71)*t)
    if kind in ("piano", "velvet"):
        # Stretched unison strings with a short hammer tone and longer pedal resonance.
        soft = kind == "velvet"
        sound = np.zeros_like(phase)
        for k, weight in enumerate((1, .51, .23, .14, .10, .064, .042, .028), 1):
            p = phase*k*(1+.000049*k*k)
            strings = sine(p)+.54*sine(p*1.0014)+.29*sine(p*.99924)
            sound += weight*strings*exp(-(k-1)*((1.2*t+.29) if soft else .69*t))
        body = .69*exp(-1.84*t)+.31*exp(-.46*t)
        return .53*sound*(1-exp((-73 if soft else -153)*t))*body
    if kind in ("nylon", "cedar"):
        # Pick position sets the nulls in the harmonic series of the plucked string.
        nylon = kind == "nylon"
        sound = np.zeros_like(phase)
        for k in range(1, 12):
            amplitude = np.sin(np.pi*k*(.213 if nylon else .36))/k
            sound += amplitude*sine(phase*k*(1+.000018*k*k))*exp(-.43*k*t)
        sound += .12*sine(TAU*184*t)*exp(-42*t)
        return sound*(1-exp(-254*t))*exp((-.77 if nylon else -1.43)*t)
    if kind == "marimba":
        sound = sine(phase)+.32*sine(phase*4.004)*exp(-7*t)+.085*sine(phase*9.3)*exp(-28*t)
        return sound*(1-exp(-237*t))*exp(-2.63*t)
    sound = np.zeros_like(phase)
    bright = kind == "string"
    for k, energy in enumerate([1, .44, .21, .134, .11, .083, .06, .048], 1):
        p = phase*k*(1+.000067*k*k)
        decay = k*(1.18 if bright else .84)
        partial = sine(p) + .61*sine(p*(1.00086 if bright else 1.00171))
        sound += energy*partial*exp(-(decay+.69)*t)
    attack = 208 if bright else 97
    return .53*sound*(1-exp(-attack*t))


def drums(gen):
    t = time(.6)
    noise = gen.standard_normal(len(t)).astype("f")
    kick = np.sin(TAU*(45*t+2.84*(1-np.exp(-36*t))))*np.exp(-11*t)
    kick += noise*.07*np.exp(-224*t)
    skin = np.sin(TAU*(171*t+.48*(1-np.exp(-48*t))))*np.exp(-24*t)
    snare = spectrum(noise, "bandpass", [440, 5800])*.68*np.exp(-21*t)+skin*.48
    hat = spectrum(noise, "bandpass", [5200, 11500])*np.exp(-52*t)
    brush = spectrum(noise, "bandpass", [2400, 8600])*t*29*np.exp(-21*t)
    click = .44*snare + np.sin(TAU*689*t)*np.exp(-85*t)
    return {"kick": kick, "snare": snare, "hat": hat, "brush": brush, "click": click}


def master(dry, wet, beat, ambient, gen, echo=1):
    # Stereo tape echoes and a synthetic diffuse room response.
    for n, amount in enumerate([.16, .119, .061, .034], 1):
        lag = int(SR*beat*.75*n)
        dry[lag:] += wet[:-lag, ::-1 if n % 2 else 1]*(amount*echo)
    t = time(3.6 if ambient else 1.65)
    for side in range(2):
        ir = gen.standard_normal(len(t)).astype("f")*np.exp((-1.92 if ambient else -4.3)*t)
        ir *= (1-np.exp(-49*t)) * (t > .023)
        ir = spectrum(ir, "bandpass", [180, 5520])
        ir /= np.linalg.norm(ir)
        reverb = signal.oaconvolve(wet[:, side], ir)[:len(dry)]
        dry[:, side] += reverb*(.56 if ambient else .31)
    mix = spectrum(dry+wet, "bandpass", [34, 10800])
    # Keep headroom for the live sea, rain, fire and wind layers.
    gain = .112 / np.sqrt(np.mean(mix*mix))
    mix = .85*np.tanh(mix*gain/.85)
    mix[:SR//40] *= np.linspace(0, 1, SR//40)[:, None]
    mix[-SR*5:] *= np.linspace(1, 0, SR*5)[:, None]**1.42
    return mix.astype("<f4")


def original(index, bars, play, rng):
    _, _, lead, style, verse, bridge, motif_a, motif_b = SCORES[index]
    scale = [0, 2, 4, 5, 7, 9, 11, 12, 14]
    for bar in range(bars):
        part, phrase = divmod(bar, 8)
        section = bridge if part == 2 or (part == 3 and phrase < 4) else verse
        chord = VOICINGS[section[phrase]]
        b = bar*4
        quiet = bar < 3 or (part == 3 and phrase < 4) or bar >= bars-3
        if bar == bars-1:
            chord = VOICINGS["A" if index in (1, 3, 5) else "C"]
        piano = "felt" if index in (1, 3, 4, 5) else "tine"
        for j, pitch in enumerate(chord[1:]):
            pan = (j-2)*.16
            if style == "haze" or part in (1, 2, 4) or phrase % 2 == 0:
                play("pad", pitch, b+j*.023, 5.44, .136 if style == "haze" else .063, pan)
            play(piano, pitch, b+j*.018, 2.95, .19, pan)
            if j not in (0, 4) and not quiet and bar%4 != 3:
                off = [2.5, 1.5, 2, 2.5][(bar+index)%4]
                play(piano, pitch, b+off, 1.02, .097, pan)
        play("bass", chord[0], b, 3.46, .38 if quiet else .47)
        if not quiet:
            play("bass", chord[0]+rng.choice([0, 7, 12]), b+2.5, .88, .28)
            if phrase in (1, 3, 6, 7):
                play("bass", chord[0]+12, b+3.5, .39, .22)
        if style in ("haze", "breeze") or bar%4 == 3:
            seq = [1, 3, 5, 4, 2, 3] if index%2 else [2, 3, 4, 5, 3, 4]
            for j, p in enumerate(seq):
                play("string", chord[p], b+.5+j*.5, 1.8, .143, .34)
        if bar < bars-2:
            motif = motif_b if (phrase >= 4) != (part in (2, 4)) else motif_a
            phrase_notes = motif.split()[bar%4]
            for j, step in enumerate(phrase_notes):
                if step == "." or (part == 3 and j%2 and bar%2 == 1):
                    continue
                pitch = 60+scale[int(step)-1]
                if part == 2:
                    pitch = chord[1+(int(step)+phrase)%5]+12
                when = b+j*.5
                if (bar+j)%7 == 0:
                    play(lead, pitch+2, when-.102, .21, .081, -.14)
                play(lead, pitch, when, 2.39, .29 if quiet else .336, -.12)
                if part in (1, 4) and j == 0:
                    play("glass", pitch+12, when+.012, 1.61, .085, .19)
        if style == "haze":
            if phrase in (0, 3, 5):
                play("glass", chord[-1]+12, b+3.5, 4, .15, .48)
            continue
        if not quiet:
            for off in [[0, 2.5], [0, 1.5, 2], [0, 2, 2.5], [0, 1.5, 3.5]][bar%4]:
                play("kick", 0, b+off, .78, .56 if style != "breeze" else .41)
            for off in [1, 3]:
                play("click" if style == "breeze" else "snare", 0, b+off+.019, .59, .29, .04)
            if phrase%2 == 1:
                play("snare", 0, b+3.75, .33, .084, .1)
        if not quiet or (bar == 2 or phrase == 3):
            for j in range(8):
                if j % 2 == 1 and rng.random() < .19:
                    continue
                instrument = "brush" if j == 7 and bar%2 else "hat"
                play(instrument, 0, b+j*.5, .59, .089 if j%2 == 0 else .056, .29)


def arrange(piece, bars, meter, play):
    style, lead = piece.style, piece.lead
    scale = (60, 62, 64, 65, 67, 69, 71, 72, 74)
    for i, bar in enumerate(bars):
        b = i*meter
        section, line = divmod(i, 8)
        theme = piece.form[section]
        reprise = theme in piece.form[:section]
        quiet = i < 2 or i >= len(bars)-2 or (theme == "C" and line < 4)
        chord, melody = VOICINGS[bar[0]], bar[1:]
        root = chord[0]

        def roll(kind, voices, at, spacing, duration, level):
            for j, voice in enumerate(voices):
                play(kind, chord[voice], b+at+j*spacing, duration, level, (voice-3)*.2)

        def hits(kind, offsets, level, pan=0):
            for offset in offsets:
                play(kind, 0, b+offset, .7, level, pan)

        if style in ("tide", "ripple", "orbit", "cloud"):
            play("swell", root, b, meter+1.22, .36)
            voices = (1, 3, 4) if quiet else (1, 2, 4, 5)
            veil = "swell" if style in ("tide", "ripple") else "pad"
            roll(veil, voices, 0, .096, meter+1, .175)
            if style == "tide":
                if not quiet and line % 2 == 0:
                    roll("drop", (2, 4, 5), .75, .75, 2.5, .132)
                if line in (1, 5):
                    play("drop", chord[4]+12, b+2.5, 3, .085, .58)
            elif style == "ripple":
                roll("tine", (1, 3, 2) if quiet else (1, 3, 4, 2, 3), 0, .5, 1.65, .15)
                if not quiet:
                    play("glass", chord[3]+12, b+2.5, 1.7, .098, .4)
            elif style == "orbit":
                roll("glass", (5, 4, 2) if line % 2 else (1, 3, 5), .25, 1.25, 3, .146)
                if theme == "B" or reprise:
                    play("flute", chord[2], b+1.5, 3, .107, .36)
            else:
                # A rising harp in triplets, answering the straight waltz melody.
                roll("nylon", (1, 2, 3, 5), 0, 1/3, 1.8, .169)
                if not quiet:
                    roll("halo", (4, 2), 1.5, .5, 2.8, .103)
        elif style in ("lunar", "rail", "neon"):
            roll("pad", (1, 2, 3, 4), 0, .028, 4.52, .12 if style == "rail" else .076)
            if quiet:
                play("bass", root, b, 3.8, .35)
                roll("tine", (1, 2, 4), 0, .07, 2.6, .16)
            elif style == "lunar":
                # Half-time, with the second bass note anticipating the backbeat.
                play("bass", root, b, 1.4, .41)
                play("bass", root+7, b+1.5, .85, .25)
                play("bass", root+12, b+2.75, 1, .29)
                for off in (.5, 2.5 if line % 2 else 3):
                    roll("pulse", (1, 2, 3, 4), off, .008, .88, .151)
                hits("kick", (0, 1.5, 3.25) if line % 2 else (0, 2.75), .43)
                hits("click", (2,), .205, -.05)
                hits("brush", (.5, 1.5, 2.5, 3.5), .115, .36)
            elif style == "rail":
                for j, interval in enumerate((0, 12, 0, 7, 0, 12, 7, 12)):
                    play("bass", root+interval, b+j*.5, .48, .31 if j % 2 == 0 else .197)
                if theme == "B" or reprise:
                    roll("pulse", (1, 2, 3, 4, 2, 3, 5), .5, .5, .59, .125)
                hits("kick", (0, 2, 2.5) if line % 2 else (0, 2), .435)
                hits("snare", (1, 3), .238, .035)
                hits("hat", (.5, 1.5, 2.5, 3.5), .082, .26)
            else:
                for off, interval in ((0, 0), (.75, 12), (2, 0), (3.5, 7)):
                    play("saw", root+interval, b+off, .68, .33)
                for off in (.5, 1.5, 2.75):
                    roll("tine", (1, 2, 4), off, .005, .51, .156)
                hits("kick", (0, 1.75, 2.5), .409)
                hits("click", (1, 3), .194, .12)
                hits("hat", (.5, 1.5, 2.25, 2.5, 3.5, 3.75), .059, -.31)
        elif style in ("snow", "sleep"):
            # Let the piano itself carry the bass and leave room for the pedal to ring.
            play(lead, root, b, meter+.6, .31, -.26)
            if style == "snow":
                play(lead, root+7, b+.5, 2.44, .173, -.17)
                roll(lead, (1, 3, 4), 1, .042, 2.15, .14)
                if not quiet:
                    play("glass", chord[3]+12, b+2.5, 2, .084, .48)
                    roll("swell", (2, 4), 0, .1, 4, .105)
            else:
                play(lead, root+12, b+.78, 3.43, .139, -.2)
                roll(lead, (2, 3) if quiet else (2, 4, 3), 1.5, .75, 2.5, .146)
        elif style == "spring":
            play("nylon", root+12, b, 3, .304, -.21)
            roll("cedar", (1, 2, 4, 3), 0, .75, 1.68, .169)
            roll("swell", (2, 3), 0, .08, 5, .109)
            if not quiet:
                play("wood", chord[4], b+2.5, 1, .154, .38)
                play("nylon", root+7, b+3, 1.4, .168, -.18)
        elif style == "folk":
            # Alternating thumb notes below the fingerpicked guitar.
            play("nylon", root+12 if root < 40 else root, b, 2.3, .352, -.17)
            play("nylon", root+7, b+2, 2, .265, -.17)
            roll("nylon", (1, 3, 2) if line % 2 else (2, 3, 4), .5, .5, 1.86, .199)
            if not quiet:
                roll("nylon", (1, 2, 3, 4), 2.5, .029, 1.64, .13)
                play("nylon", chord[2], b+3.5, 1.33, .17, .27)
                if theme == "B":
                    play("flute", chord[4], b+1.5, 2.64, .11, .44)
        elif style == "jazz":
            play("bass", root, b, 1.89, .396)
            play("bass", root+7, b+2, 1.47, .316)
            for off in ((0,) if quiet else (.5, 2 if line % 2 else 2.5)):
                roll("tine", (1, 2, 3, 4), off, .013, 1.41, .167)
            if not quiet:
                play("bass", root+12, b+3.5, .42, .192)
                hits("kick", (0, 2), .226)
                hits("brush", (1, 3), .237, .24)
                hits("hat", (0, 1, 1.5, 2, 3, 3.5), .054, -.31)
        else:
            raise ValueError(f"Unknown arrangement: {style}")

        # Phrase the lead according to the written space between attacks.
        starts = [j for j, symbol in enumerate(melody) if symbol != "."]
        for j, end in zip(starts, starts[1:]+[len(melody)]):
            pitch = scale[int(melody[j])-1]
            hold = (end-j)*.5 + (.12 if lead in ("flute", "saw") else .57)
            level = .31 if quiet else .367
            play(lead, pitch, b+j*.5, hold, level*(.86 if j % 2 else 1), .094)
            if reprise and j == 0 and line % 2 == 0 and not quiet:
                play(lead, pitch+12, b+.024, min(hold, 2.2), .059, -.37)


def record(index):
    piece = NEW_SCORES[index-len(SCORES)] if index >= len(SCORES) else None
    if piece:
        bars, meter = piece.measures()
        count = len(bars)
        bpm, key, style = piece.bpm, piece.key, piece.style
    else:
        bpm, key, _, style, *_ = SCORES[index]
        count, meter = (40 if style == "haze" else 48), 4
    beat = 60/bpm
    rng = random.Random(342+index)
    gen = np.random.default_rng(814+index)
    dry = np.zeros((round(count*meter*beat*SR), 2), dtype="f")
    wet = np.zeros_like(dry)
    drum = drums(gen)
    swing = {"dust": .055, "swing": .097, "breeze": .024, "haze": .007,
             "lunar": .071, "jazz": .137, "folk": .033, "spring": .028}.get(style, 0)
    releases = {"pad": .84, "swell": 1.33, "flute": .28, "halo": .45, "velvet": .35}

    def play(kind, pitch, when, duration, strength, pan=0):
        stereo = dry if kind in drum or kind == "bass" else wet
        if piece:
            # Warp the whole beat so rolled chords move together on swung eighths.
            offset = swing*(1-abs(2*(when%1)-1))
        else:
            offset = swing if when%1 == .5 else 0
        start = max(0, int(((when+offset)*beat+rng.gauss(.008, .009))*SR))
        if start >= len(stereo):
            return
        wave = drum[kind] if kind in drum else note(kind, pitch+key)
        n = min(int(duration*beat*SR), len(wave), len(stereo)-start)
        release = min(n, int(releases.get(kind, .125)*SR))
        samples = wave[:n]*(strength*rng.uniform(.89, 1.03))
        samples[-release:] *= np.linspace(1, 0, release)
        stereo[start:start+n, 0] += samples*np.sqrt(1-pan)
        stereo[start:start+n, 1] += samples*np.sqrt(1+pan)

    if piece:
        arrange(piece, bars, meter, play)
    else:
        original(index, count, play, rng)
    ambient = style in ("haze", "tide", "ripple", "orbit", "cloud")
    echo = .24 if style in ("folk", "jazz", "snow", "sleep", "spring") else 1
    samples = master(dry, wet, beat, ambient, gen, echo)
    target = OUT / f"{index}.mp3"
    tags = ["-metadata", f"title={piece.title}"] if piece else []
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "f32le",
                    "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "libmp3lame",
                    "-b:a", "96k" if piece else "112k", "-joint_stereo", "1", *tags, str(target)],
                   input=samples.tobytes(), check=True)
    # A prime number of bins keeps downsampling from locking onto the 4/4 beat.
    bins = 257
    size = len(samples)//bins
    rms = np.sqrt(np.mean(samples[:size*bins].reshape(bins, -1)**2, axis=1))
    floor, peak = np.percentile(rms, [7, 97])
    wave = np.clip(14+(rms-floor)/(peak-floor)*83, 7, 100).astype(int).tolist()
    print(f"{index}: {len(samples)/SR:.1f} s, peak {np.max(np.abs(samples)):.3f}", flush=True)
    return {"seconds": round(len(samples)/SR, 3), "wave": wave}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--append", action="store_true", help="Keep MP3s and waveforms 0–7; bounce 8–19")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True, parents=True)
    waves = OUT / "waves.js"
    prefix = "const RECORDS = "
    records = []
    if args.append:
        if not waves.is_file() or any(not (OUT / f"{i}.mp3").is_file() for i in range(len(SCORES))):
            parser.error("--append needs the original MP3s and waves.js")
        data = waves.read_text().strip().removeprefix(prefix).removesuffix(";")
        records = json.loads(data)[:len(SCORES)]
        if len(records) != len(SCORES):
            parser.error("--append needs all eight original waveforms")
    with ProcessPoolExecutor(max_workers=3) as pool:
        records.extend(pool.map(record, range(len(records), len(SCORES)+len(NEW_SCORES))))
    waves.write_text(prefix + json.dumps(records) + ";\n")
