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
---

# Riku English 110M v4

Riku is NorfBay's English dictation model. It runs on your computer or phone with
[sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), so audio stays on the device.

- 58 MB download, 63 MB unpacked (ONNX, 4-bit and 8-bit weights)
- Writes punctuation and capitals
- Used by the PrivateFlow dictation apps

## Run it

```bash
pip install sherpa-onnx==2.0.4 numpy
python transcribe.py recording.wav
```

The recording has to be a 16 kHz, 16-bit, mono WAV. `transcribe.py` uses the files
next to it: `encoder.int8.onnx`, `decoder.int8.onnx`, `joiner.int8.onnx` and
`tokens.txt`.

## Word error rate

600 clips (10,690 words), modified beam search with 4 paths, numbers written as digits
by `nb_itn.py`. Lower is better. NorfBay chose the clips and ran the test, so measure it
on your own audio before relying on it.

| | Riku v4 | NVIDIA parakeet-tdt_ctc-110m (the base model) |
| --- | ---: | ---: |
| Size on disk | 63 MB | 136 MB |
| All 600 clips | **7.07%** | 9.89% |
| Meetings (AMI, headset) | 7.75% | 12.40% |
| Read speech with noise at 10 dB (LibriSpeech) | 8.45% | 14.35% |
| Read speech (LibriSpeech, test-other) | 6.20% | 7.38% |
| Speeches (VoxPopuli) | 6.19% | 6.56% |

Larger speech models are generally more accurate than this one. It has not been compared
with Whisper or Moonshine on these clips.

## Limits

- English only.
- On audio with no speech it can still write words: it did on 132 of 432 speechless test
  clips, more often than the base model (29). `transcribe.py` skips recordings that are
  only steady noise, which brought that down to 2 of 432. Keep that check, or one like
  it, in your own app.

## Training and licence

Fine-tuned from NVIDIA's
[parakeet-tdt_ctc-110m](https://huggingface.co/nvidia/parakeet-tdt_ctc-110m)
(CC-BY-4.0, by NVIDIA NeMo and Suno.ai) on LibriSpeech, AMI Meeting Corpus and VCTK
(CC-BY-4.0), VoxPopuli (CC0-1.0) and YODAS-Granary (CC-BY-3.0). No user or owner
recordings were used.

The model and the code here are licensed under
[CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/), copyright NorfBay LLC.
See `NOTICE.txt`.
