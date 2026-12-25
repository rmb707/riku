# Riku English 110M v4

<img src="riku.jpg" alt="Riku, a silver-haired robot with glowing teal eyes, an equalizer mouth, and a yellow NB vest holding a microphone" width="340">

Riku is NorfBay's 63 MB on-device English dictation model. It runs locally on your computer or phone with [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), so audio never leaves your device.

- **Web:** [norfbay.ai/riku](https://norfbay.ai/riku) · [Full benchmark results](https://norfbay.ai/results/riku)
- **Weights:** [huggingface.co/rmb707/riku-en-110m](https://huggingface.co/rmb707/riku-en-110m)
- **Releases:** [github.com/rmb707/riku/releases](https://github.com/rmb707/riku/releases)

## Highlights

- **58 MB download, 63 MB unpacked** (`62.98 MB` ONNX, 4-bit/8-bit weights) — **54% smaller** than the 136 MB base model, and **10× smaller** than the 631 MB model it matches in meetings
- **7.07% WER** across 600 clips (10,690 words) — **28.5% fewer errors** than base (`9.89%`), **41.1% fewer errors in 10 dB noise** (`8.45%` vs `14.35%`), and **37.5% fewer errors in meetings** (`7.75%` vs `12.40%`)
- **19% faster** than Riku v3 on the same single-thread CPU benchmark across all 600 clips
- Writes punctuation, capitals, and formatted numbers (`nb_itn.py`)
- Powers **PrivateFlow**, NorfBay's local dictation app for Mac, Windows, and Android

## Run it

```bash
pip install sherpa-onnx==2.0.4 numpy
python transcribe.py recording.wav
```

Input must be a 16 kHz, 16-bit, mono WAV. `transcribe.py` loads the weights in the same directory:

| File | Size | Role |
|---|---:|---|
| `encoder.int8.onnx` | 57.6 MB | Acoustic encoder |
| `decoder.int8.onnx` | 4.0 MB | Prediction network |
| `joiner.int8.onnx` | 1.4 MB | Joint network |
| `tokens.txt` | <0.1 MB | Vocabulary |
| **Total unpacked** | **62.98 MB** | (`57.9 MB` / `55.24 MiB` compressed `.tar.bz2`) |

Release archive `riku-en-110m-v4.tar.bz2` SHA-256:

```text
37dba09b1a787bcfcf04bac6ad16867cf2bff8edfc9d96d105c6289f6aafb532
```

## Word error rate

Evaluated on 600 clips (10,690 words) with modified beam search (4 paths) and number formatting via `nb_itn.py` (`sherpa-onnx 2.0.4`). Lower is better. NorfBay chose the clips and ran the test, so measure it on your own audio before relying on it.

| Benchmark | Riku v4 | Riku v3 | Base (`parakeet-110m`) | v4 vs Base |
|---|---:|---:|---:|---:|
| Unpacked size on disk | **63 MB** | 86 MB | 136 MB | **-54%** |
| Download size (`.tar.bz2`) | **58 MB** | 75 MB | — | — |
| **All 600 clips (10,690 words)** | **7.07%** (756) | 7.35% (786) | 9.89% (1,057) | **-28.5% errors** |
| Meetings (AMI headset, 2,104 words) | **7.75%** (163) | 7.94% (167) | 12.40% (261) | **-37.5% errors** |
| Read speech in 10 dB noise (LibriSpeech, 2,710 words) | **8.45%** (229) | 8.93% (242) | 14.35% (389) | **-41.1% errors** |
| Read speech (LibriSpeech test-other, 2,628 words) | **6.20%** (163) | 6.93% (182) | 7.38% (194) | **-16.0% errors** |
| Speeches (VoxPopuli, 3,248 words) | 6.19% (201) | **6.00%** (195) | 6.56% (213) | **-5.6% errors** |

Larger speech models are generally more accurate than a 110M model. Riku has not been benchmarked against Whisper or Moonshine on these clips.

## Silence, noise, and short commands

| Check | Clips | Riku v4 | Riku v3 | Notes |
|---|---:|---:|---:|---|
| Environmental noise (ESC-50, non-speech) | 176 | **4** hallucinations | 12 | Lower is better |
| Quiet & room tone (raw model) | 432 | 132 | 170 | Base: 29; pair with a gate |
| Quiet & room tone (`transcribe.py` guard) | 432 | **2** | — | Keep guard or VAD in apps |
| Short dictation commands | 384 | **384 / 384** transcribed | — | **367 / 384** exact match |

## Limits

- English only.
- Always pair with a silence/noise gate (such as the steady-noise guard in `transcribe.py` or a VAD) before transcribing continuous microphone audio.

## Training and licence

Fine-tuned from NVIDIA's [parakeet-tdt_ctc-110m](https://huggingface.co/nvidia/parakeet-tdt_ctc-110m) (CC-BY-4.0, by NVIDIA NeMo and Suno.ai) on LibriSpeech, AMI Meeting Corpus and VCTK (CC-BY-4.0), VoxPopuli (CC0-1.0), and YODAS-Granary (CC-BY-3.0). No user or owner recordings were used.

The model and code are licensed under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/), copyright NorfBay LLC. See `NOTICE.txt`.
