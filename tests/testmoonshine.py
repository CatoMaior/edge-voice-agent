import os
import time

try:
    import moonshine_onnx as moonshine
except ImportError:
    import moonshine

script_dir = os.path.dirname(os.path.abspath(__file__))
wav_path = os.path.join(script_dir, "moonshineinput.wav")

start_time = time.time()
transc = moonshine.transcribe(wav_path, "moonshine/tiny")
end_time = time.time()

print(transc)
print(f"Transcription took {end_time - start_time:.3f} seconds.")
