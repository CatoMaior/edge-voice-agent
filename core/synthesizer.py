import wave
import os
import json
import numpy as np
import argparse
import time
from piper.voice import PiperVoice
from .config import Config
import logging
import traceback
import sys

class Synthesizer:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.voice = None
        self.sample_rate = 16000  # Default sample rate
        self._initialize()

    def _initialize(self):
        """Initialize the PiperVoice model."""

        try:
            self.voice = PiperVoice.load(self.model_path)
            with open(f"{self.model_path}.json", "r") as model_config_file:
                piper_config = json.load(model_config_file)
                self.sample_rate = piper_config["audio"]["sample_rate"]
            self._initialized = True
            return True
        except Exception as e:
            logging.error(f"Error initializing Synthesizer: {str(e)}")
            traceback.print_exc()
            sys.exit(1)

    def save_output(self, text: str, filename: str):
        try:
            os.makedirs(os.path.dirname(filename), exist_ok=True)

            with wave.open(filename, "w") as wav_file:
                self.voice.synthesize(text, wav_file)

            return {
                "output_file": filename
            }
        except Exception as e:
            if hasattr(self, 'logger') and self.logger:
                self.logger.error("Synthesis failed: %s", e)
            raise

    def play_output(self, filename: str):
        try:
            import sounddevice as sd
            with wave.open(filename, "rb") as wav_file:
                audio_data = np.frombuffer(wav_file.readframes(wav_file.getnframes()), dtype=np.int16)
                sd.play(audio_data, samplerate=wav_file.getframerate())
                sd.wait()
        except Exception as e:
            if hasattr(self, 'logger') and self.logger:
                self.logger.error(f"Error playing audio: {e}")

    def play_raw_output(self, text: str, timing_tracker=None):
        try:
            if timing_tracker:
                # Begin timing synthesis phase
                timing_tracker.start_phase("synthesis")
            raw_audio = b''.join(self.voice.synthesize_stream_raw(text))
            if timing_tracker:
                # End timing synthesis phase
                timing_tracker.end_phase("synthesis")
            audio = np.frombuffer(raw_audio, dtype=np.int16)
            import sounddevice as sd
            sd.play(audio, samplerate=self.sample_rate)
            sd.wait()
            return True
        except Exception as e:
            if hasattr(self, 'logger') and self.logger:
                self.logger.error(f"Error in raw audio playback: {e}")
            return False

def get_stats(text: str, output_file: str) -> dict:
    """
    Synthesize speech from text.
    :param text: Text to synthesize.
    :param output_file: Path to save the synthesized audio file.
    :return: Dictionary with output file path.
    """
    try:
        synthesizer = Synthesizer(Config.SYNTHESIS.PIPER_MODEL_PATH)
        stats = synthesizer.save_output(text, output_file)
        return stats
    except Exception as e:
        return {"error": str(e), "output_file": output_file}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Synthesize speech from text using PiperVoice.")
    parser.add_argument("text", type=str, help="Text to synthesize.")
    parser.add_argument("-o", "--output_file", type=str, help="Path to save the synthesized audio file.", default=None)
    args = parser.parse_args()

    stats = get_stats(args.text, args.output_file)
    print(json.dumps(stats, indent=4))
