import time
import numpy as np
import os
from moonshine_onnx import MoonshineOnnxModel, load_tokenizer

script_dir = os.path.dirname(os.path.abspath(__file__))
wav_path = os.path.join(script_dir, "moonshineinput.wav")

model = MoonshineOnnxModel(model_name="moonshine/base")
tokenizer = load_tokenizer()

audio = np.memmap(wav_path, dtype=np.int16, mode="r")
audio_input = audio[np.newaxis, :].astype(np.float32)

start_time = time.time()
tokens = model.generate(audio_input)
transcription = tokenizer.decode_batch(tokens)[0]
end_time = time.time()

transcription_time = end_time - start_time
audio_duration = len(audio) / 16000
real_time_factor = transcription_time / \
    audio_duration if audio_duration > 0 else float('inf')

print(transcription)
print(f"Audio duration: {audio_duration:.2f} seconds")
print(f"Transcription time: {transcription_time:.2f} seconds")
print(f"Real-time factor: {real_time_factor:.3f}x")
