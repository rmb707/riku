# Riku English 110M v5

<img src="riku.jpg" alt="Riku, a silver-haired robot with glowing teal eyes, an equalizer mouth, and a yellow NB vest holding a microphone" width="340">

Riku is NorfBay's 65 MB on-device English dictation model. It runs locally on your computer or phone with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), so audio never leaves your device.

- **Web:** [norfbay.ai/riku](https://norfbay.ai/riku) · [Full benchmark results](https://norfbay.ai/results/riku)
- **Weights:** [huggingface.co/rmb707/riku-en-110m](https://huggingface.co/rmb707/riku-en-110m)
- **Releases:** [github.com/rmb707/riku/releases](https://github.com/rmb707/riku/releases)

## Highlights

- **60.9 MB download, 64.7 MB unpacked** (`64.67 MB` ONNX, 4-bit block-64 / 8-bit weights) — **52.6% smaller** than the 136.5 MB base model
- **6.99% WER** across 600 clips (10,690 words) — **29.3% fewer errors** than base (`9.89%`), **43.2% fewer errors in 10 dB noise** (`8.15%` vs `14.35%`), and **42.5% fewer errors in meetings** (`7.13%` vs `12.40%`)
- **0 / 480 non-speech hallucinations (no silence guard required):** `0/128` quiet & room-pause clips (`0` words) and `0/352` held-out ESC-50 Fold-5 real noises (`0` words)
- Writes native punctuation, capitalization, and formatted numbers (`nb_itn.py`) — no post-processing control tags
- Powers **PrivateFlow** (Mac, Windows, Android, iOS) and **NB Code**

## Run it

```bash
pip install sherpa-onnx==2.0.4 numpy
python transcribe.py recording.wav
```

Input must be a 16 kHz, 16-bit, mono WAV. `transcribe.py` loads the weights in the same directory:

| File | Size | Role |
|---|---:|---|
| `encoder.int8.onnx` | 59.3 MB | Acoustic encoder (4-bit block-64 / 8-bit) |
| `decoder.int8.onnx` | 4.0 MB | Prediction network |
| `joiner.int8.onnx` | 1.4 MB | Joint network |
| `tokens.txt` | <0.1 MB | Vocabulary |
| **Total unpacked** | **64.67 MB** | (`60.9 MB` / `58.1 MiB` compressed `.tar.bz2`) |

Release archive `riku-en-110m-v5.tar.bz2` SHA-256:

```text
91cd9d7cd8e97483e2861916b56bb69033f3fd10c70b81cb43da7750de3e6c21
```

## Word error rate

Evaluated on 600 clips (10,690 words) with modified beam search (4 paths) and number formatting via `nb_itn.py` (`sherpa-onnx 2.0.4`). Lower is better.

| Benchmark | Riku v5 | Riku v4 | Riku v3 | Base (`parakeet-110m`) | v5 vs Base |
|---|---:|---:|---:|---:|---:|
| Unpacked size on disk | **64.7 MB** | 63.0 MB | 85.7 MB | 136.5 MB | **-52.6%** |
| Download size (`.tar.bz2`) | **60.9 MB** | 57.9 MB | 75.0 MB | — | — |
| **All 600 clips (10,690 words)** | **6.99%** (747) | 7.07% (756) | 7.35% (786) | 9.89% (1,057) | **-29.3% errors** |
| Meetings (AMI headset, 2,104 words) | **7.13%** (150) | 7.75% (163) | 7.94% (167) | 12.40% (261) | **-42.5% errors** |
| Read speech in 10 dB noise (LibriSpeech, 2,710 words) | **8.15%** (221) | 8.45% (229) | 8.93% (242) | 14.35% (389) | **-43.2% errors** |
| Read speech (LibriSpeech test-other, 2,628 words) | 6.62% (174) | **6.20%** (163) | 6.93% (182) | 7.38% (194) | **-10.3% errors** |
| Speeches (VoxPopuli, 3,248 words) | 6.22% (202) | 6.19% (201) | **6.00%** (195) | 6.56% (213) | **-5.2% errors** |

## Silence & real-noise hallucinations (no silence guard)

Same 128 quiet/room-pause clips and 352 held-out ESC-50 Fold-5 environmental noise clips, decoded raw with `sherpa-onnx 2.0.4` (beam=4, 8 threads):

| Model | Size | All 600 WER | Decode time | Quiet & room (128) | ESC-50 Fold-5 (352) |
|---|---:|---:|---:|---:|---:|
| **Riku v5** | **64.7 MB** | **6.99%** (747) | 69.7 s | **0** (0 words) | **0** (0 words) |
| Riku v4 | 63.0 MB | 7.07% (756) | 84.7 s | 12 (58 words) | 4 (10 words) |
| Peel Listen 1 (46 MB) | 46.0 MB | 7.10% (759) | **56.0 s** | 9 (37 words) | 13 (21 words) |
| Peel Listen 1 (71 MB) | 70.7 MB | **6.89%** (737) | 95.4 s | 15 (52 words) | 20 (28 words) |

## Limits

- English only.
- In continuous microphone apps, still pair with a lightweight VAD or silence check to skip decoding empty audio and save battery.

## Training and licence

Fine-tuned from NVIDIA's [parakeet-tdt_ctc-110m](https://huggingface.co/nvidia/parakeet-tdt_ctc-110m) (CC-BY-4.0, by NVIDIA NeMo and Suno.ai) on LibriSpeech, AMI Meeting Corpus and VCTK (CC-BY-4.0), VoxPopuli (CC0-1.0), YODAS-Granary (CC-BY-3.0), room pauses, and non-speech ESC-50 folds 1–3 (fold 5 strictly held out for evaluation). No user or owner recordings were used.

The model and code are licensed under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/), copyright NorfBay LLC. See `NOTICE.txt`.
