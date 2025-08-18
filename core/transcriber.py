import wave
from moonshine_onnx import MoonshineOnnxModel, load_tokenizer
import sys
import numpy as np
import json
import time
from .config import Config
import logging
import traceback

class Transcriber:
	def __init__(self, logger=None, model_name=None, return_stats=False):
		try:
			self.audio_duration = -1
			model_name = model_name or Config.TRANSCRIPTION.MOONSHINE_MODEL
			self.model = MoonshineOnnxModel(model_name=model_name)
			self.tokenizer = load_tokenizer()
		except Exception as e:
			logging.error(f"Error initializing Transcriber with model {model_name}: {str(e)}")
			traceback.print_exc()
			sys.exit(1)
		self.logger = logger
		self.return_stats = return_stats

	def __call__(self, audio):
		if len(audio) == 0:
			if self.logger:
				self.logger.warning("Empty audio received for transcription")
			return "[empty audio]"
		try:
			start_time = time.time()
			tokens = self.model.generate(audio)
			transcription = self.tokenizer.decode_batch(tokens)[0]

			if self.return_stats:
				return transcription, 0.0  # Return placeholder for RTF
			return transcription
		except Exception as e:
			if self.logger:
				self.logger.error("Transcription failed: %s", e)
			return "[transcription error]"

	def transcribe_from_file(self, file_path: str) -> str:
		try:
			with wave.open(file_path, "rb") as wav_file:
				self.audio_duration = wav_file.getnframes() / wav_file.getframerate()
			audio = (np.memmap(file_path, dtype=np.int16, mode="r").astype(np.float32) / 32768.0).flatten()[np.newaxis, :]
			return self(audio)
		except Exception as e:
			if self.logger:
				self.logger.error("Failed to read audio file for transcription: %s", e)
			return "[file read error]"

def get_stats(file_path: str) -> dict:
	"""
	Get transcription from an audio file.
	:param file_path: Path to the audio file to transcribe.
	:return: Dictionary with transcription.
	"""
	transcriber = Transcriber(return_stats=True)
	transcription, _ = transcriber.transcribe_from_file(file_path)
	return {
		"transcription": transcription
	}

if __name__ == "__main__":
	import argparse

	parser = argparse.ArgumentParser(description="Transcribe an audio file using MoonshineOnnxModel.")
	parser.add_argument("file_path", type=str, help="Path to the audio file to transcribe.")
	args = parser.parse_args()

	transcriber = Transcriber(return_stats=True)

	stats = get_stats(args.file_path)

	print(json.dumps(stats, indent=4))
	transcriber = Transcriber(return_stats=True)

	stats = get_stats(args.file_path)

	print(json.dumps(stats, indent=4))
