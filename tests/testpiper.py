import os
import wave
from piper import PiperVoice

import time


script_dir = os.path.dirname(os.path.abspath(__file__))
wav_path = os.path.join(script_dir, "test.wav")
model_path = os.path.join(script_dir, "..", "piper_models", "en_US-amy-medium.onnx")

if os.path.exists(wav_path):
    os.remove(wav_path)

voice = PiperVoice.load(model_path, use_cuda=False)
with wave.open(wav_path, "wb") as wav_file:
    start_time = time.time()
    voice.synthesize_wav(
        "Your room will start to feel warmer as I slowly increase the temperature by 2 degrees. I aim to reach a comfortable reference temperature based on today's forecast, ensuring we don't overheat. Would you like to provide any additional preferences or should I proceed with these settings? ", wav_file)
    end_time = time.time()
    print(f"Synthesis took {end_time - start_time:.3f} seconds.")
