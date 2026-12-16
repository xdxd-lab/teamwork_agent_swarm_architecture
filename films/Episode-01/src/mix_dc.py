"""S7 • Data centre. Original stereo score, effects and dialogue assembly.

Run with .venv/bin/python src/mix_dc.py after rendering audio/01.caf … 28.caf.
An optional work/steps.json contains [seconds, actor index, pan, impact] rows.
No synthesizer, sample pack, Internet connection or external plug-ins required.
"""
import json
import math
from pathlib import Path
import re
import subprocess

import numpy as np
import soundfile as sf
from scipy import signal


ROOT = Path(__file__).resolve().parents[1]
SRC, WORK, AUDIO = (ROOT / name for name in ('src', 'work', 'audio'))
SR, SECONDS = 48000, 108
N = SR * SECONDS
RNG = np.random.default_rng(73014)


def stereo():
    return np.zeros((N, 2), np.float32)


def clock(seconds):
    return np.arange(round(SR * seconds)) / SR


def put(track, t, wave, pan=0.):
    """Constant-power panner. 'pan' can also be a sample-by-sample flight path."""
    offset = round(SR * t)
    start, stop = max(0, -offset), min(len(wave), len(track) - offset)
    if start >= stop:
        return
    if np.ndim(pan):
        pan = pan[start:stop]
    out = track[offset + start:offset + stop]
    out[:, 0] += wave[start:stop] * np.sqrt(1 - pan)
    out[:, 1] += wave[start:stop] * np.sqrt(1 + pan)


def rms(a):
    return max(1e-12, np.sqrt(np.mean(a ** 2)))


def band(a, edges, kind='bandpass', order=2):
    return signal.sosfilt(signal.butter(order, edges, kind, fs=SR, output='sos'), a)


def smooth(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def srt_time(t):
    seconds, ms = divmod(round(t * 1000), 1000)
    minutes, sec = divmod(seconds, 60)
    return f'00:{minutes:02}:{sec:02},{ms:03}'


def read_line(key, text):
    """Keep original pitch and phrasing. Ease just the fastest lines below 4.5 cps."""
    y, sr = sf.read(AUDIO / f'{key}.caf')
    if y.ndim == 2:
        y = y.mean(axis=1)
    y = signal.resample_poly(y, SR, sr)
    chars = len(re.findall(r'[一-鿿]', text))
    duration = (np.flatnonzero(abs(y) > .002)[-1] + 1) / SR
    if chars / duration > 4.5:
        # WSOLA changes tempo alone. Pad both sides so the analysis window never
        # starts in a consonant or cuts off the last breath.
        tempo = 4.36 * duration / chars
        pad = round(.09 * SR)
        raw = np.pad(y, (pad, pad)).astype('<f4').tobytes()
        fmt = ['-f', 'f32le', '-ar', str(SR), '-ac', '1']
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', *fmt, '-i', 'pipe:0',
               '-af', f'atempo={tempo:.7f}', *fmt, 'pipe:1']
        y = np.frombuffer(subprocess.run(cmd, input=raw, stdout=subprocess.PIPE,
                                         check=True).stdout, dtype='<f4')
        first = np.flatnonzero(abs(y) > .002)[0]
        y = y[max(0, first - round(.007 * SR)):]
        print(f'{key}  pitch-preserving tempo {tempo:.3f}x')
    end = np.flatnonzero(abs(y) > .002)[-1] + 1
    y = y[:end + round(.050 * SR)].copy()
    y[:100] *= np.linspace(0., 1., 100)
    y[-720:] *= np.linspace(1., 0., 720)
    return y, end / SR


def first_pause(wave):
    # The first phrase break is the first sustained quiet interval. Short gaps
    # between individual Mandarin syllables are substantially shorter.
    n = SR // 200
    quiet = np.max(abs(wave[:len(wave) // n * n].reshape(-1, n)), axis=1) < .008
    edges = np.flatnonzero(np.diff(np.r_[0, quiet, 0])).reshape(-1, 2) / 200
    for a, b in edges:
        if a > .4 and b - a > .125 and b < len(wave) / SR - .40:
            return (a + b) / 2
    raise ValueError('Subtitle phrase break missing, check source CAF.')


def dialogue():
    voice = stereo()
    duck = np.zeros(N, np.float32)
    speech, cues = [], []
    rows = [row.split('|') for row in (SRC / 'dialogue.txt').read_text().splitlines() if row]
    actors = {7: 1, 8: 1, 10: 2, 11: 3, 12: 3, 14: 2, 15: 3, 16: 1, 17: 1,
              19: 1, 20: 1, 26: 3, 27: 1, 28: 0}
    # Narrator close to the listener, PM/DEV left/right, assistants further out.
    # Short, quiet early reflections give each character a place in the aisle.
    rooms = {-1: (0., .00, .00), 0: (-.095, .017, .043), 1: (.095, .019, .038),
             2: (-.17, .023, .054), 3: (.17, .027, .050)}
    for idx, (key, t, _rate, _pitch, text) in enumerate(rows):
        start = float(t)
        next_start = float(rows[idx + 1][1]) if idx + 1 < len(rows) else SECONDS
        role = actors.get(int(key), -1)
        pan, delay, wet = rooms[role]
        if key in ('19', '27', '28'):  # Reverse angles at the writer and handoff.
            pan = -pan
        wave, length = read_line(key, text)
        end = start + length
        # Speech intervals exclude room tails and caption handles.
        if end > next_start - .11:
            raise ValueError(f'{key} overlaps the next voice, check timing.')
        speech.append([start, round(end, 5), role, text])
        a, b = round(start - .068, 3), round(min(end + .22, next_start - .125), 3)
        if len(text) > 16:
            cut = re.search('[，。]', text).end()
            split = round(start + first_pause(wave), 3)
            cues.extend([[a, split, text[:cut]], [split, b, text[cut:]]])
        else:
            cues.append([a, b, text])
        # Preserve the formants of the original CAF, trim subsonics and soften
        # only the loudest hiss. Avoid compression on the exposed phrase tails.
        y = band(wave, 77, 'highpass')
        hiss = band(y, 5400, 'highpass')
        env = np.sqrt(np.maximum(0., band(hiss * hiss, 40, 'lowpass', 1)))
        y -= .25 * smooth((env - .041) / .095) * hiss
        # Character colour sits below the consonants. Keep narration neutral.
        if role >= 0:
            low, high, amount = [(290,730,.15),(150,410,.23),(2100,3900,.11),(950,2150,.13)][role]
            y += amount * band(y,(low,high))
            if role==1: y += .052 * band(y,(1800,3200))
            if role==2: y -= .085 * band(y,(4400,7200))
        y *= [.096,.104,.088,.097,.100][role] / rms(y)
        if role>=0:
            # Look ahead across the plosive. Only attenuate peaks, leaving the
            # individual attack and pitch contour intact. No hard clipping.
            from scipy.ndimage import maximum_filter1d, uniform_filter1d
            envelope=maximum_filter1d(abs(y),size=1921)
            gain=uniform_filter1d(np.minimum(1.,.65/np.maximum(1.e-8,envelope)),size=865)
            y *= gain
            print(key,'post gain',round(rms(y),3),'peak',round(float(np.max(abs(y))),3))
        put(voice, start, y, pan)
        if wet:
            early = band(y, (300, 4050))
            for j, level in enumerate([1., .63, .41, .19, .115]):
                put(voice, start + delay * (1., 1.56, 2.45, 3.72, 5.08)[j],
                    early * (wet * level), (-1) ** j * pan * 3.5)
        # Pre-duck on word groups, not syllables, to avoid a pumping music bed.
        left, right = max(0, round(SR * (start - .19))), min(N, round(SR * (end + .54)))
        u = np.arange(left, right) / SR
        shape = smooth((u - start + .19) / .17) * smooth((end + .54 - u) / .52)
        np.maximum(duck[left:right], shape, out=duck[left:right])
    if any(len(c[2]) > 16 for c in cues):
        raise ValueError('Revisit caption phrasing.')
    for name, data in [('speech', speech), ('cues', cues)]:
        (SRC / f'{name}.json').write_text(json.dumps(data, ensure_ascii=False) + '\n')
    blocks = [f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{line}\n'
              for i, (a, b, line) in enumerate(cues, 1)]
    (ROOT / 'Teamwork.zh-TW.srt').write_text('\n'.join(blocks))
    print(f'{len(speech)} lines, {len(cues)} caption cues')
    return voice, duck


def pitch(note):
    return 440. * 2 ** ((note - 69.) / 12.)


def sin(cycles):
    return np.sin((2. * np.pi) * cycles)


def noise(x, low, high, rng=RNG):
    wave = band(rng.standard_normal(len(x)), (low, high))
    return wave / rms(wave)


def room(track, delays):
    """Directional reflections. Feed later taps from the dry signal only."""
    dry = track.copy()
    for delay, gain in delays:
        frames = round(delay * SR)
        track[frames:] += gain * dry[:-frames, ::-1]


def keys(track, t, note, amp, pan=0., duration=2., felt=.5):
    """A soft electric tine with a short inharmonic attack and a beating tail."""
    x = clock(duration)
    ph = x * pitch(note)
    transient = np.exp(-9.2 * x)
    body = sin(ph + (.10 + .08 * felt) * transient * sin(2.01 * ph))
    body += .27 * sin(ph * 1.0021) + .13 * sin(ph * 2.001) * np.exp(-2.8 * x)
    body += (.15 * sin(3.026 * ph) + .08 * sin(6.08 * ph)) * transient * felt
    env = (1 - np.exp(-225 * x)) * np.exp(-3.8 * x / duration)
    put(track, t, body * env * amp * smooth((duration - x) / .14), pan)


def pad(track, t, note, amp, pan, duration):
    x = clock(duration)
    ph = x * pitch(note)
    # A slow drift in opposite directions gives the high notes some movement.
    first = sin(.9987 * ph + .039 * sin(.43 * x))
    second = sin(1.0016 * ph - .054 * sin(.32 * x))
    env = smooth(x / .49) * smooth((duration - x) / (duration * .49))
    put(track, t, amp * env * (.65 * first + .105 * sin(ph * 2.004)), pan)
    put(track, t, amp * env * second * .59, -.45 * pan)


def bass(track, t, note, amp, length):
    x = clock(length)
    ph = x * pitch(note) + .031 * (1. - np.exp(-30 * x))
    y = sin(ph) + .34 * sin(2. * ph) + .17 * sin(3. * ph) * np.exp(-3 * x)
    env = smooth(x / .043) * np.exp(-1.18 * x / length) * smooth((length - x) / .38)
    put(track, t, amp * y * env)


def groove(track, t, strength):
    beat = .625
    # A muted membrane and two unaccented off-beats. Dialogue remains in front.
    x = clock(.38)
    head = sin(53 * x + 1.46 * (1 - np.exp(-63 * x))) + .28 * sin(111 * x)
    kick = strength * head * np.exp(-12 * x) * smooth(x / .004) * smooth((.38 - x) / .07)
    put(track, t, kick * .056)
    put(track, t + 2.48 * beat, kick * .039)
    x = clock(.135)
    for u, side in [(1.012, -.33), (3.014, .34)]:
        cross = noise(x, 1240, 5800) * .0038 + sin(237 * x) * .012
        put(track, t + beat * u, cross * np.exp(-44 * x) * smooth(x / .003) * strength, side)
    for u, side in [(.52, .24), (1.78, -.48), (3.52, .46)]:
        sh = noise(x, 6000, 11100) * np.exp(-48 * x) * smooth(x / .012)
        put(track, t + beat * u, sh * .0048 * strength, side)


def music_bed(duck):
    music = stereo()
    # 96 bpm. Four bars per ten seconds. Keep the home bass D in reserve.
    # The two missing characters are a pair of pitches, E and F#. Their answer
    # stays suspended over A on the first Join, and settles over D at 95s.
    harmony = {
        'B': (35, 54, 57, 62, 64),       # Bm11
        'G': (31, 50, 57, 59, 66),       # Gmaj9
        'F': (42, 52, 57, 61, 66),       # F#m7
        'E': (40, 55, 59, 62, 66),       # Em9
        'A': (33, 52, 57, 62, 64),       # Asus
        'C': (37, 52, 57, 59, 64),       # Aadd9/C#
        'X': (34, 50, 55, 57, 65),       # borrowed Bbmaj13
        'D': (38, 54, 57, 62, 64),       # Dadd9
        'T': (38, 54, 59, 64, 69),       # D6/9
    }
    # (harmony, bed weight, intensity of pulse). A dash is intentional silence.
    sections = [
        # The question, then the hand-off.
        ('B', .60, 0), ('G', .75, 0), ('C', .90, .52), ('A', .81, .60),
        # Context accumulates across the racks.
        ('B', .84, .77), ('F', .82, .65), ('G', .95, .85), ('E', .97, .95),
        # Polling has its own clock. The event is one unaccompanied arrival.
        ('A', .53, 0), ('-', 0, 0), ('G', .87, 0), ('C', .75, .46),
        # A failed approach remembered, a new one proposed.
        ('F', .78, .45), ('G', .92, .71),
        # Two assistants trade notes across the aisle.
        ('B', .98, .85), ('A', .84, .82), ('G', .98, .92), ('C', .87, .77), ('E', .82, .54),
        # Wait for both, leave a hole for the bad screenshot.
        ('A', .81, .46), ('A', .55, 0), ('-', 0, 0),
        ('X', .74, 0), ('G', .76, .43), ('A', .63, .31),
        # Timeout. The spinning drive continues after the music drops.
        ('-', 0, 0), ('B', .49, 0), ('F', .55, .36), ('E', .51, 0),
        # Cancellation on the side projection. Colder, thin chords, no drum kit.
        ('X', .62, 0), ('E', .54, 0), ('X', .56, 0), ('G', .56, 0),
        ('A', .48, 0), ('-', 0, 0),
        # Work resumes on the original branch. Open, bright, then the answer.
        ('E', .82, .42), ('G', .97, .72), ('A', .95, .75),
        ('D', 1.12, .82), ('G', .95, .61), ('C', .80, .53), ('A', .83, 0),
        ('T', 1.10, 0),
    ]
    for i, (name, weight, pulse) in enumerate(sections):
        if name == '-':
            continue
        t = i * 2.5
        chord = harmony[name]
        decay = 2.53 if i in (8, 20, 24, 33, 37) else 3.62
        bass(music, t, chord[0], .039 * weight, 2.36 if i != 42 else 2.93)
        for j, n in enumerate(chord[1:]):
            side = (-.57, .48, -.68, .61)[j]
            pad(music, t + j * .029, n, .0106 * weight, side, decay)
            if i not in (25, 26, 27, 28, 29, 30, 31, 32, 33):
                keys(music, t + .014 + j * .033, n, .0087 * weight, side, 1.91)
        if pulse:
            groove(music, t, pulse)
        if 4 <= i <= 7 or 14 <= i <= 19 or 35 <= i <= 39:
            # A staggered answer on the right follows the lower notes on the left.
            for j, (step, degree) in enumerate(((.51, 1), (1.24, 3), (1.76, 2), (2.99, 4))):
                if i == 4 and j > 1:
                    continue
                keys(music, t + .625 * step, chord[degree] + (12 if j & 1 else 0),
                     weight * (.010 if j != 3 else .0075), .60 if j & 1 else -.61, 1.04, .77)
    # The two-note question appears in different registers as the work proceeds.
    for t, notes, level in [
        (.12, [76, 78], .021), (3.87, [71, 69], .017),
        (8.13, [66, 69, 71], .015), (12.18, [64, 66], .014),
        (19.08, [69, 71, 76], .013), (26.26, [66, 71], .017),
        (29.14, [69, 66], .014), (33.42, [64, 66], .017),
        (38.12, [69, 71], .012), (42.80, [73, 76], .014),
        (49.08, [76, 78], .020), (56.86, [65, 62], .013),
        (60.86, [64, 69], .013), (67.96, [59, 61], .011),
        (78.08, [58, 57], .011), (83.01, [62, 64], .010),
        (88.13, [64, 66, 69], .015), (91.36, [69, 71], .016),
        (93.45, [76, 78], .020), (95.02, [74, 69], .027),
        (98.76, [71, 69], .017), (102.79, [76, 78], .019),
        (105.06, [74, 69, 62], .026),
    ]:
        for j, note in enumerate(notes):
            keys(music, t + (0., .46, .76)[j], note,
                 level * .89 ** j, -.29 + .28 * j, 2.10, .47)
    # A cross-aisle dotted eighth, followed by shorter, darker reflected copies.
    room(music, [(.073, .101), (.186, .073), (.46875, .114), (.9375, .040)])
    music *= (1.47 - .54 * duck[:, None])
    return music


def ventilation(track):
    """Two independent aisles of fans and a shared low floor resonance."""
    for ch, rpm in enumerate((27.15, 28.86)):
        u = np.arange(N, dtype=np.float32) / SR
        air = noise(u, 120, 850) * .00148 + noise(u, 590, 3500) * .00069
        air *= 1 + .11 * sin(.112 * u + .43 * ch) + .06 * sin(.237 * u)
        phase = rpm * u + .26 * sin(.093 * u + .37 * ch)
        air += .00105 * sin(4 * phase) + .00041 * sin(7 * phase)
        air += .00060 * sin(60 * u) * (1 + .13 * sin(.16 * u))
        track[:, ch] += air


def chime(track, t, note, pan=0., level=1., length=.55):
    """A tiny glass contact, followed by a softer, lower enclosure resonance."""
    x = clock(length)
    ph = x * pitch(note)
    y = sin(ph + .068 * (1 - np.exp(-99 * x)))
    y += .28 * sin(2.352 * ph) * np.exp(-35 * x)
    y += .21 * sin(3.027 * ph) * np.exp(-55 * x)
    y += .25 * sin(.5 * ph) * np.exp(-3 * x)
    env = smooth(x / .0025) * np.exp(-6 * x / length) * smooth((length - x) / .04)
    put(track, t, level * .041 * y * env, pan)


def tap(track, t, pan=0., level=1.):
    x = clock(.089)
    y = .012 * noise(x, 1700, 7600) + .028 * sin(895 * x + .67 * (1 - np.exp(-73 * x)))
    put(track, t, level * y * smooth(x / .0009) * np.exp(-82 * x), pan)


def fly(track, a, b, left, right, note, level=1., through=None):
    """An arc heard in stereo. The arrival rebounds twice, losing energy."""
    x = clock(b - a)
    u = x / (b - a)
    sine_arc = np.sin(np.pi * u)
    pan = left + (right - left) * smooth(u)
    if through is not None:
        # One flight continues across a match cut; pass the listener at the cut.
        pivot = (through - a) / (b - a)
        exit_pan = left + (.67 - left) * smooth(u / pivot)
        entry_pan = -.67 + (right + .67) * smooth((u - pivot) / (1 - pivot))
        pan = exit_pan + (entry_pan - exit_pan) * smooth((u - pivot + .04) / .08)
    pitch_curve = pitch(note - 12) * (.67 + .87 * sine_arc - .12 * u)
    phase = np.cumsum(pitch_curve) / SR
    wave = .0094 * sin(phase) + .0032 * sin(phase * 2.004)
    wave += noise(x, 710, 4100) * .0035 + noise(x, 170, 1200) * .0045
    put(track, a, wave * sine_arc ** 1.8 * level, pan)
    tap(track, a, left, .58 * level)
    chime(track, b, note, right, level)
    chime(track, b + .105, note + 7, right * .86, level * .47, .31)
    tap(track, b + .172, right * .80, level * .35)


def wipe(track, t, level):
    x = clock(.54)
    u = x / .54
    z = np.sin(np.pi * u) ** 3
    y = noise(x, 210, 1230) * .0093 + noise(x, 1200, 5200) * .0048 * u
    put(track, t - .27, level * z * y, -.78 + 1.56 * smooth(u))
    impact = .033 * sin(63 * x + 1.45 * (1 - np.exp(-40 * x)))
    put(track, t, level * impact * smooth(x / .01) * np.exp(-12.4 * x))


def jump(track, start, end, side, role):
    """Short air valve, ascending coil, then two low floor contacts."""
    x = clock(end - start)
    u = x / (end - start)
    motor = (175 + role * 17) * (1. + .72 * np.sin(np.pi * u))
    y = .006 * sin(np.cumsum(motor) / SR) + .0048 * noise(x, 470, 2750)
    put(track, start, y * np.sin(np.pi * u) ** 2.3, side)
    x = clock(.31)
    for t, weight in [(start - .058, .49), (end, .96), (end + .045, .36)]:
        y = .032 * sin(93 * x + .82 * (1 - np.exp(-70 * x))) + .0092 * noise(x, 250, 1520)
        put(track, t, weight * y * np.exp(-29 * x) * smooth(x / .003), side)


def footsteps(track, rows):
    # Keep foot variation independent of the rest of the sound design.
    rng = np.random.default_rng(17418)
    for t, actor, pan, power in rows:
        if not (0 <= t <= SECONDS and type(actor) is int and actor in range(4)
                and -.75 <= pan <= .75 and 0 <= power <= 1):
            raise ValueError(f'Bad step cue: {(t, actor, pan, power)}')
        x = clock(.171)
        f = (166, 128, 209, 188)[actor] * rng.uniform(.953, 1.047)
        gain = power ** 1.45 * rng.uniform(.83, 1.08)
        # Servo closes, the heel compresses, then the toe latch settles.
        servo = .0029 * (sin(f * 3.5 * x + 1550 * x ** 2) + .53 * noise(x, 670, 3400, rng))
        put(track, t - .106, servo * np.sin(x * np.pi / .171) ** 3 * gain, pan)
        body = .026 * sin(f * x + .37 * (1 - np.exp(-120 * x)))
        body += .010 * sin(2.45 * f * x) + .012 * noise(x, 180, 930, rng)
        put(track, t, body * smooth(x / .0022) * np.exp(-39 * x) * gain, pan)
        toe = .0095 * noise(x, 1400, 5300, rng) + .015 * sin(4.7 * f * x)
        put(track, t + .022, toe * smooth(x / .001) * np.exp(-99 * x) * gain, pan)


def effects_bed(duck):
    fx = stereo()
    # Light slashes crossing the lens. Hard cuts are intentionally quiet.
    for t, amount in [(10.21, .74), (29.51, .77), (35.13, 1.), (46.46, .83),
                      (62.88, .84), (73.28, .91), (86.72, .90), (95.14, .99), (105.31, .74)]:
        wipe(fx, t, amount)

    # S7 enters the rack and passes from PM to DEV.
    fly(fx, .39, .91, -.46, .31, 71, .72)
    tap(fx, 1.72, .20, .69)
    chime(fx, 2.44, 66, .26, .72)
    fly(fx, 7.06, 8.72, -.55, .52, 69, .84)
    # Bursts of text pile up in the glass.
    for t in (10.84, 12.22, 13.60):
        tap(fx, t, -.21, .76)
        tap(fx, t + .51, .45, .58)
        chime(fx, t + 1.25, 69, -.19, .62, .33)
    for j in range(21):
        z = j / 21
        tap(fx, 16.64 + 3.28 * (1 - (1 - z) ** 1.5), -.51 + z, .29 + z * .27)
    # Equal-spaced polling contrasted with a single completed packet.
    for t in (21.31, 22.42, 23.53):
        tap(fx, t, .0, .70)
        tap(fx, t + .51, .41, .61)
        chime(fx, t + 1.07, 64, .0, .74, .21)
    fly(fx, 26.17, 27.94, .51, -.49, 76, 1.)
    # Rewrite, fork, two arrivals on different sides of the aisle.
    chime(fx, 30.01, 61, -.32, .59)
    tap(fx, 32.66, -.30)
    chime(fx, 33.11, 71, -.41, .73)
    jump(fx, 35.44, 36.13, -.56, 2)
    jump(fx, 35.79, 36.48, .56, 3)
    fly(fx, 35.89, 36.95, -.08, -.54, 71, .89)
    fly(fx, 36.36, 37.47, .08, .55, 76, .83)
    for t, side in [(38., .13), (38.72, .31), (40.62, .48), (41.68, -.29),
                    (42.44, -.20), (43.65, -.48)]:
        tap(fx, t, side, .78)
    fly(fx, 47.70, 48.81, -.56, -.08, 69, .82)
    fly(fx, 48.98, 50.09, .56, .08, 76, .91)
    # A rising test result, then an old image. No victory fanfare at Join.
    jump(fx, 51.37, 51.94, -.51, 2)
    chime(fx, 51.59, 76, -.33, .80)
    chime(fx, 52.84, 70, .40, .91)
    chime(fx, 53.02, 65, .35, .81)
    tap(fx, 56.06, -.32)
    tap(fx, 59.34, -.43)
    chime(fx, 60.19, 69, -.48, .71)
    # The timer expires; low writer clicks stay alive underneath it.
    chime(fx, 64.08, 66, .21, .80, .32)
    chime(fx, 64.27, 61, .24, .85, .44)
    for j in range(19):
        t = 63.46 + .496 * j
        pan = .45 if t < 69.31 else -.21
        tap(fx, t, pan, .43 if j % 4 else .68)
        if j % 3 == 0:
            tap(fx, t + .078, pan, .40)
    chime(fx, 71.24, 64, -.21, .63, .41)
    chime(fx, 71.50, 59, -.37, .67, .31)
    # Cancellation drill, receipt and a separate notification of full stop.
    # The amber portal on the left spreads across the entire listening field.
    x = clock(1.05)
    env = np.sin(x * np.pi / 1.05) ** 2
    y = .009 * sin(116 * x + 30 * x ** 2) + .0039 * noise(x, 260, 2300)
    put(fx, 73.60, env * y, -.39)
    for j in range(3):
        wipe(fx, 76.31 + .12 * j, .43 - .06 * j)
    fly(fx, 77.10, 77.87, -.60, -.14, 65, .74)
    fly(fx, 77.89, 78.59, -.14, -.60, 69, .50)
    fly(fx, 77.89, 78.79, -.14, .37, 65, .46)
    fly(fx, 77.96, 79.08, -.14, .60, 62, .43)
    fly(fx, 80.96, 81.61, .60, -.14, 64, .59)
    for t in (82.22, 82.79, 83.43):
        tap(fx, t, .37, .51)
    fly(fx, 84.29, 85.06, .37, -.14, 64, .62)
    fly(fx, 85.11, 85.73, -.14, -.60, 62, .69)
    # One correct image. The click opens the original at the PM's side.
    fly(fx, 88.51, 90.17, -.47, .48, 71, .93)
    tap(fx, 91.62, -.28, .89)
    chime(fx, 92.46, 76, -.27, .83)
    chime(fx, 92.93, 78, -.34, .91)
    jump(fx, 93.19, 93.84, .45, 3)
    tap(fx, 95.38, .37, .89)
    chime(fx, 95.84, 74, .45, .88, 1.)
    fly(fx, 99.57, 101.50, -.32, .32, 73, .79, through=100.68)
    tap(fx, 103.06, .12, 1.19)
    chime(fx, 103.44, 76, -.29, .61)
    chime(fx, 105.38, 74, -.08, .83, 1.19)
    for j, (role, note) in enumerate([(2, 66), (0, 69), (1, 71), (3, 74)]):
        side = -.58 + j * .387
        lead = .149 * j
        jump(fx, 106.13 + lead, 106.72 + lead, side, role)
        chime(fx, 106.72 + lead, note, side, .53 + j * .085, .88)

    steps = WORK / 'steps.json'
    rows = json.loads(steps.read_text()) if steps.exists() else []
    footsteps(fx, rows)
    print(f'{len(rows)} mechanical foot contacts')
    room(fx, [(.041, .136), (.074, .091), (.118, .062), (.208, .031)])
    fx *= (1.75 - .32 * duck[:, None])
    ventilation(fx)
    return fx


def render():
    WORK.mkdir(exist_ok=True)
    voice, duck = dialogue()
    score = music_bed(duck)
    effects = effects_bed(duck)
    # Let the close breathe under the two-beat end hold.
    fade_out = smooth(np.linspace(1., 0., round(1.27 * SR)))[:, None]
    for layer in (score, effects):
        layer[:2400] *= smooth(np.linspace(0., 1., 2400))[:, None]
        layer[-len(fade_out):] *= fade_out
    mix = voice + score + effects
    for dst, layer in [(AUDIO / 'Narration.wav', voice), (AUDIO / 'Score.wav', score),
                       (AUDIO / 'Effects.wav', effects), (WORK / 'mix.wav', mix)]:
        peak = float(np.max(abs(layer)))
        if not 0 < peak < .98:
            raise ValueError(f'Check levels before exporting {dst.name}: peak {peak}')
        sf.write(dst, layer, SR, subtype='PCM_24')
        print(f'{dst.name:16} peak {20 * math.log10(peak):6.2f} dBFS   '
              f'RMS {20 * math.log10(rms(layer)):6.2f} dBFS')


if __name__ == '__main__':
    render()
