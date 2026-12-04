# Making the recorded voices

Cami (speaker 0) and Seba (speaker 1) are made with XTTS-v2 (Coqui, CPML, non-commercial), cloned from OpenSLR SLR71 volunteers (CC BY-SA 4.0): Cami from `clf_01523`, Seba from `clm_08784`.

1. `node tools/dump-lines.js` writes `lines.json` (every line the app can speak, with its audio id).
2. `tools/polish.py` holds the clean-up (cut stray tails, low-pass, denoise, fades, level). `tools/make-audio.py` loads XTTS-v2, generates each line twice with different seeds, keeps the more complete (longer) take, and writes `audio/<id>.mp3` plus `audio/index.json`. It needs a Python venv with `coqui-tts[codec]`, `transformers>=4.57,<5`, `noisereduce`, and ffmpeg, plus 8 reference clips per speaker in `slr/ref2/`.
3. Existing mp3s are kept, so re-running only makes new lines.
