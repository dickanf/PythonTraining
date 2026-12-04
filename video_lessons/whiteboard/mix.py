"""Mix local narration, board foley and score, and write timed captions."""
import json
import subprocess
import sys
import wave
from pathlib import Path
from textwrap import wrap
import numpy as np

p = Path(sys.argv[1])
events = json.loads((p / 'events.json').read_text(encoding='utf-8'))
sr = 48000
duration = events['dur']
voice = np.zeros(sr * duration)
ink = np.zeros_like(voice)
score = np.zeros_like(voice)
rng = np.random.default_rng(11)
script = json.loads((p / 'script.json').read_text(encoding='utf-8-sig'))
cues = []

def add(track, signal, time):
    offset = round(time * sr)
    segment = track[offset:offset + len(signal)]
    segment += signal[:len(segment)]

for i, (start, stop, _, caption) in enumerate(script):
    if i + 1 < len(script):
        stop = min(stop, script[i+1][0])
    source = p / f'hazel-{i}.wav'
    with wave.open(str(source)) as f:
        time = f.getnframes() / f.getframerate()
    tempo = max(1, time / (stop - start - .10))
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',str(source),'-af',
        f'atempo={tempo:.5f},highpass=f=75,acompressor=threshold=0.12:ratio=2',
        '-ar',str(sr),'-ac','1','-f','f32le','-'])
    clip = np.frombuffer(raw, '<f4')
    add(voice, clip * .87, start)
    end = min(stop, start + max(1.8, len(clip) / sr + .48))
    if "\n" in caption or len(caption) <= 44:
        cues.append((start, end, caption))
    else:
        lines = wrap(caption, 42, break_long_words=False, break_on_hyphens=False)
        blocks = ["\n".join(lines[j:j+2]) for j in range(0, len(lines), 2)]
        characters = sum(len(block) for block in blocks)
        position = start
        for block in blocks:
            boundary = position + (end - start) * len(block) / characters
            cues.append((position, boundary, block))
            position = boundary
    print(f'Voice {i+1}: {start:.2f}–{start+len(clip)/sr:.2f} s')

for event in events['ev']:
    if event['type'] not in ('write','stroke','tap'):
        continue
    n = max(192, round(sr * event['dur']))
    phase = np.linspace(0,1,n)
    raw = rng.normal(size=n)
    freq = np.fft.rfftfreq(n, 1/sr)
    band = np.exp(-.5*((freq-3600)/1750)**2) + .36*np.exp(-.5*((freq-1000)/450)**2)
    grit = np.fft.irfft(np.fft.rfft(raw)*band,n)
    envelope = np.sin(np.pi*phase)**.75 * (1-.52*np.cos(2*np.pi*phase))
    add(ink,grit*envelope*.012,event['t'])

notes = json.loads((p / 'score.json').read_text(encoding='utf-8-sig'))
t = np.arange(sr*2)/sr
for at, note in notes:
    hz = 440*2**((note-69)/12)
    sound = (np.sin(2*np.pi*hz*t)+.21*np.sin(4*np.pi*hz*t))*np.exp(-t*5)
    add(score, sound * np.minimum(1,t/.013) * .022, at)

ambience = rng.normal(0,.00055,len(voice))
mix = np.column_stack((voice + ink + score + ambience, voice + .91*ink + .92*score + ambience))
with wave.open(str(p/'mix.wav'),'wb') as f:
    f.setparams((2,2,sr,0,'NONE','not compressed'))
    f.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())

def timestamp(value, scale, divider):
    total=round(value*scale)
    minutes, sec=divmod(total//scale,60)
    return f'{minutes//60:02d}:{minutes%60:02d}:{sec:02d}{divider}{total%scale:0{len(str(scale))-1}d}'

ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Board,Architects Daughter,48,&H002C2623,&H002C2623,&H15F8FCFD,&H15F8FCFD,0,0,0,0,100,100,0,0,3,10,0,2,80,80,36,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
vtt = ['WEBVTT', '']
for start, end, line in cues:
    ass_line=line.replace('\n',r'\N')
    ass+=f'Dialogue: 0,{timestamp(start,100,".")},{timestamp(end,100,".")},Board,,0,0,0,,{ass_line}\n'
    vtt.extend([f'{timestamp(start,1000,".")} --> {timestamp(end,1000,".")}', line, ''])
(p / 'captions.ass').write_text(ass, encoding='utf-8')
(p / 'captions.vtt').write_text('\n'.join(vtt), encoding='utf-8')
