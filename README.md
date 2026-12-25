---
license: cc-by-4.0
language: en
library_name: sherpa-onnx
pipeline_tag: automatic-speech-recognition
base_model: nvidia/parakeet-tdt_ctc-110m
tags:
  - on-device
  - dictation
  - onnx
  - asr
  - sherpa-onnx
---

# Riku English 110M v4

Riku is NorfBay's on-device English dictation model. It runs locally on your computer or phone with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), so audio never leaves your device.

- **Web:** [norfbay.ai/riku](https://norfbay.ai/riku) ([full results](https://norfbay.ai/results/riku))
- **Weights:** [huggingface.co/rmb707/riku-en-110m](https://huggingface.co/rmb707/riku-en-110m)
- **Code & Releases:** [github.com/rmb707/riku](https://github.com/rmb707/riku)

## Highlights

- **58 MB download, 63 MB unpacked** (`62.98 MB` ONNX: 4-bit/8-bit weights) — **54% smaller** than the 136 MB base model, and **10× smaller** than the 631 MB model it matches in meetings
- **7.07% WER** across 600 clips (10,690 words) — **28.5% fewer errors** than the base model (`9.89%`), **41.1% fewer errors in 10 dB noise** (`8.45%` vs `14.35%`), and **37.5% fewer errors in meetings** (`7.75%` vs `12.40%`)
- **19% faster** than Riku v3 on the same single-thread CPU benchmark across all 600 clips
- Writes punctuation, capitals, and formatted numbers (`nb_itn.py`)
- Powers the PrivateFlow dictation apps on Mac, Windows, Android, and iOS

## Run it

```bash
pip install sherpa-onnx==2.0.4 numpy
python transcribe.py recording.wav
```

The recording must be a 16 kHz, 16-bit, mono WAV. `transcribe.py` loads the weights next to it: `encoder.int8.onnx` (`57.6 MB`), `decoder.int8.onnx` (`4.0 MB`), `joiner.int8.onnx` (`1.4 MB`), and `tokens.txt`.

Release archive `riku-en-110m-v4.tar.bz2` (`57.9 MB`, `55.24 MiB`):
`SHA-256: 37dba09b1a787bcfcf04bac6ad16867cf2bff8edfc9d96d105c6289f6aafb532`

## Word error rate

600 clips (10,690 words), modified beam search with 4 paths, numbers written as digits by `nb_itn.py`. Lower is better. NorfBay chose the clips and ran the test, so measure it on your own audio before relying on it.

| Benchmark | Riku v4 | Riku v3 | NVIDIA `parakeet-tdt_ctc-110m` (base) |
| --- | ---: | ---: | ---: |
| Unpacked size on disk | **63 MB** | 86 MB | 136 MB |
| Download size (`.tar.bz2`) | **58 MB** | 75 MB | — |
| **All 600 clips (10,690 words)** | **7.07%** (756) | 7.35% (786) | 9.89% (1,057) |
| Meetings (AMI headset, 2,104 words) | **7.75%** (163) | 7.94% (167) | 12.40% (261) |
| Read speech in 10 dB noise (LibriSpeech, 2,710 words) | **8.45%** (229) | 8.93% (242) | 14.35% (389) |
| Read speech (LibriSpeech test-other, 2,628 words) | **6.20%** (163) | 6.93% (182) | 7.38% (194) |
| Speeches (VoxPopuli, 3,248 words) | 6.19% (201) | **6.00%** (195) | 6.56% (213) |

Larger speech models are generally more accurate than this one. It has not been compared with Whisper or Moonshine on these clips.

## Silence, noise, and short commands

- **Environmental noise (ESC-50, 176 non-speech clips):** wrote words on **4 of 176** clips (down from 12 of 176 in Riku v3).
- **Quiet and room-tone audio (432 speechless clips):** wrote words on **132 of 432** raw (down from 170 in v3, higher than base's 29). The steady-noise guard in `transcribe.py` brings this down to **2 of 432**. Keep that guard, or an equivalent VAD/energy gate, in your own app.
- **Short commands (384 clips):** **384 of 384** transcribed (**367 of 384** exact match).

## Limits

- English only.
- Always pair with a silence/noise gate (such as the one in `transcribe.py` or a VAD) before transcribing continuous microphone audio.

## Training and licence

Fine-tuned from NVIDIA's [parakeet-tdt_ctc-110m](https://huggingface.co/nvidia/parakeet-tdt_ctc-110m) (CC-BY-4.0, by NVIDIA NeMo and Suno.ai) on LibriSpeech, AMI Meeting Corpus and VCTK (CC-BY-4.0), VoxPopuli (CC0-1.0), and YODAS-Granary (CC-BY-3.0). No user or owner recordings were used.

The model and the code here are licensed under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/), copyright NorfBay LLC. See `NOTICE.txt`.
