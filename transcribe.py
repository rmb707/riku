#!/usr/bin/env python3
"""Writes down a 16 kHz mono 16-bit WAV with Riku, on this computer.

    python transcribe.py recording.wav [model folder]

The model folder defaults to the folder of this file.
"""
import sys
import wave
from pathlib import Path

import numpy as np
import sherpa_onnx

from nb_itn import normalize_text

RATE = 16000
FRAME = 480  # 30 ms
PIECE = RATE * 25
SEARCH = RATE * 5


def has_speech(samples):
    """Whether the sixth loudest 30 ms stands out from the quietest tenth.

    The model writes words into steady noise, so a recording without that rise is treated
    as silence. Too short to tell counts as speech.
    """
    count = len(samples) // FRAME
    if not np.any(np.abs(samples) >= 0.0001):
        return False
    if count < 7:
        return True
    frames = np.asarray(samples[: count * FRAME], dtype=np.float64).reshape(count, FRAME)
    levels = np.sort(10 * np.log10(frames.var(axis=1) + 1e-10))
    return bool(levels[-6] - levels[count // 10] >= 8)


def pieces(samples):
    """Splits long audio at its quietest 30 ms in the last five seconds of each 25."""
    start = 0
    while len(samples) - start > PIECE:
        positions = range(start + PIECE - SEARCH, start + PIECE - FRAME + 1, FRAME)
        quietest = min(positions, key=lambda at: float(np.sum(samples[at : at + FRAME] ** 2)))
        cut = quietest + FRAME // 2
        yield samples[start:cut]
        start = cut
    yield samples[start:]


def load(folder):
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=str(folder / "encoder.int8.onnx"),
        decoder=str(folder / "decoder.int8.onnx"),
        joiner=str(folder / "joiner.int8.onnx"),
        tokens=str(folder / "tokens.txt"),
        model_type="nemo_transducer",
        decoding_method="modified_beam_search",
        max_active_paths=4,
        num_threads=4,
    )


def transcribe(recognizer, samples):
    if not has_speech(samples):
        return ""
    texts = []
    for piece in pieces(samples):
        stream = recognizer.create_stream()
        stream.accept_waveform(RATE, piece)
        recognizer.decode_stream(stream)
        texts.append(stream.result.text.strip())
    return normalize_text(" ".join(text for text in texts if text))


def read(path):
    with wave.open(str(path), "rb") as audio:
        if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (RATE, 1, 2):
            sys.exit("Expected a 16 kHz, 16-bit, mono WAV file.")
        data = audio.readframes(audio.getnframes())
    return np.frombuffer(data, dtype="<i2").astype(np.float32) / 32768


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__.strip())
    folder = Path(sys.argv[2]) if len(sys.argv) == 3 else Path(__file__).resolve().parent
    print(transcribe(load(folder), read(sys.argv[1])))
