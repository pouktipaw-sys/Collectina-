import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
out = {}
for name in sys.argv[2:]:
    import numpy as np; a=np.fromfile(name,dtype=np.int16).astype(np.float32)/32768; segs, _ = m.transcribe(a, language="fr", word_timestamps=True, vad_filter=True)
    out[name] = [{"s":s.start,"e":s.end,"t":s.text,"w":[(w.start,w.end,w.word) for w in s.words]} for s in segs]
json.dump(out, open(sys.argv[1],"w"), ensure_ascii=False)
for k,v in out.items():
    print("==",k)
    for s in v: print(f"{s['s']:.2f}-{s['e']:.2f} {s['t']}")
