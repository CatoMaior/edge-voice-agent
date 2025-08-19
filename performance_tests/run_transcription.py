import os
from os import path
import sys
import wave
import argparse
import numpy as np
from moonshine_onnx import MoonshineOnnxModel, load_tokenizer
import time
import psutil
import threading

wkspace_dir = path.dirname(path.dirname(path.abspath(__file__)))
sys.path.append(wkspace_dir)
from core import TranscriptionConfig

def monitor_ram_usage(interval, max_usage):
    process = psutil.Process(os.getpid())  # Get current process
    while True:
        current_usage = process.memory_info().rss / (1024 ** 2)  # Convert RSS to MB
        max_usage[0] = max(max_usage[0], current_usage)
        time.sleep(interval)

parser = argparse.ArgumentParser(description="Transcribe audio using MoonshineOnnxModel.")
parser.add_argument("input", type=str, help="Path to the input WAV file.")
args = parser.parse_args()

max_ram_usage = [0]  # Shared variable to store maximum RAM usage
monitor_thread = threading.Thread(
    target=monitor_ram_usage, args=(0.1, max_ram_usage), daemon=True)
monitor_thread.start()

# Read audio file
audio = np.memmap(args.input, dtype=np.int16, mode="r")
audio_input = audio[np.newaxis, :].astype(np.float32) / 32768.0

model_name = TranscriptionConfig.MOONSHINE_MODEL
model = MoonshineOnnxModel(model_name=model_name)
tokenizer = load_tokenizer()

# Warm-up run
model.generate(audio_input[:, :8000])  # Short warm-up with first 0.5 seconds

# Actual transcription with timing
start_time = time.perf_counter()
tokens = model.generate(audio_input)
tokenizer.decode_batch(tokens)[0]
end_time = time.perf_counter()

# Get audio duration from WAV file
with wave.open(args.input, "rb") as wav_file:
    audio_duration = wav_file.getnframes() / wav_file.getframerate()

transcription_time = end_time - start_time
rtf = transcription_time / audio_duration

stats = {
    "real_time_factor": rtf,
    "ram_usage_mb": max_ram_usage[0]
}

print(stats)