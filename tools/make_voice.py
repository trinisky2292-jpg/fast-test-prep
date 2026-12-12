"""Record the practice voice for math lessons with our own free voice tool (Kokoro). No paid service.
Run with the Python that has Kokoro installed:
  ~/Desktop/AirDuctMiami/tools/voicebox-tts-venv/bin/python tools/make_voice.py 1-5 [2-9 ...]
Only lines with no recording yet are made. Files: audio/voice/<key>.mp3 and audio/voice/manifest.json."""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from kokoro import KPipeline
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'audio', 'voice'); VOICE = 'af_heart'; SR = 24000
lines = json.loads(subprocess.run(['node', os.path.join(ROOT, 'tools', 'voice_lines.js')] + sys.argv[1:], capture_output=True, text=True, check=True).stdout)
os.makedirs(OUT, exist_ok=True)
todo = [l for l in lines if not os.path.exists(os.path.join(OUT, l['key'] + '.mp3'))]
print(f'{len(lines)} lines, {len(todo)} to record', flush=True)
if todo:
    pipe = KPipeline(lang_code='a'); gap = np.zeros(int(0.4 * SR), dtype=np.float32)
    for n, l in enumerate(todo, 1):
        segs = []
        for part in l['parts']:
            segs.append(np.concatenate([a for _, _, a in pipe(part, voice=VOICE, speed=0.92)]).astype(np.float32)); segs.append(gap)
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f: wav = f.name
        sf.write(wav, np.concatenate(segs[:-1]), SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-b:a', '32k', os.path.join(OUT, l['key'] + '.mp3')], check=True)
        os.unlink(wav)
        if n % 25 == 0: print(n, flush=True)
keys = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith('.mp3'))
json.dump(keys, open(os.path.join(OUT, 'manifest.json'), 'w'))
print('manifest', len(keys), flush=True)
