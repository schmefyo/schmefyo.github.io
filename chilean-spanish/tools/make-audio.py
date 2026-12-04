import os, json, glob, torch, numpy as np, scipy.io.wavfile as wf, subprocess, sys
sys.argv=["x"]; exec(open("fix.py").read().split("os.makedirs")[0])  # cut_tail, polish
from huggingface_hub import snapshot_download
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts
d = snapshot_download("coqui/XTTS-v2", allow_patterns=["*.json","*.pth","*.pt","*.txt","*.safetensors"])
cfg = XttsConfig(); cfg.load_json(os.path.join(d, "config.json"))
m = Xtts.init_from_config(cfg); m.load_checkpoint(cfg, checkpoint_dir=d, use_deepspeed=False, eval=True)
SP = {0:"clf_01523", 1:"clm_08784"}; cond = {}
for k, sp in SP.items(): cond[k] = m.get_conditioning_latents(audio_path=sorted(glob.glob(f"slr/ref2/{sp}_*.wav")), gpt_cond_len=30, max_ref_length=60, sound_norm_refs=True)
out = "/home/user/schmefyo.github.io/chilean-spanish/audio"; os.makedirs(out, exist_ok=True)
lines = json.load(open("lines.json")); index = {}
for n, l in enumerate(lines):
    mp = f"{out}/{l['id']}.mp3"
    if not os.path.exists(mp):
        lat, emb = cond[l["speaker"]]; best = None
        for seed in (11, 23):
            torch.manual_seed(seed)
            w = np.asarray(m.inference(l["text"], "es", lat, emb, temperature=0.35, top_k=30, top_p=0.8, repetition_penalty=5.0)["wav"], dtype=np.float32)
            w = polish(w)
            if best is None or len(w) > len(best): best = w   # longer take = fewer skipped words (stray tails are cut in polish)
        wf.write("tmp.wav", SR, (np.clip(best, -1, 1) * 32767).astype(np.int16))
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i","tmp.wav","-b:a","48k",mp], check=True)
    index[l["id"]] = {"text": l["text"], "voice": "xtts-" + SP[l["speaker"]]}
    json.dump(index, open(f"{out}/index.json","w"), ensure_ascii=False, indent=1)
    print(n+1, len(lines), l["text"][:40], flush=True)
