import os
from os import path
import sys
import wave
import argparse
from piper import PiperVoice
import time
import psutil
import threading

wkspace_dir = path.dirname(path.dirname(path.abspath(__file__)))
sys.path.append(wkspace_dir)
from core import SynthesisConfig

def monitor_ram_usage(interval, max_usage):
    process = psutil.Process(os.getpid())  # Get current process
    while True:
        current_usage = process.memory_info().rss / (1024 ** 2)  # Convert RSS to MB
        max_usage[0] = max(max_usage[0], current_usage)
        time.sleep(interval)

parser = argparse.ArgumentParser(description="Synthesize speech using PiperVoice.")
parser.add_argument("text", type=str, help="Text to synthesize.")
parser.add_argument("output", type=str, help="Path to the output WAV file.")
args = parser.parse_args()

model_path = os.path.join(wkspace_dir, SynthesisConfig.PIPER_MODEL_PATH)

max_ram_usage = [0]
monitor_thread = threading.Thread(
    target=monitor_ram_usage, args=(0.1, max_ram_usage), daemon=True)
monitor_thread.start()

voice = PiperVoice.load(model_path, use_cuda=False)
with wave.open(args.output, "wb") as wav_file:
    voice.synthesize("Warm-up", wav_file)
with wave.open(args.output, "wb") as wav_file:
    start_time = time.perf_counter()
    voice.synthesize(args.text, wav_file)
    end_time = time.perf_counter()

with wave.open(args.output, "rb") as wav_file:
    audio_duration = wav_file.getnframes() / wav_file.getframerate()

synthesis_time = end_time - start_time
rtf = synthesis_time / audio_duration

stats = {
    "real_time_factor": rtf,
    "ram_usage_mb": max_ram_usage[0]
}

print(stats)
