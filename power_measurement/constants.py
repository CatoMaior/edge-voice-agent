"""
Constants for power measurement.
"""

# General measurement settings
WARMUP_WAIT_TIME = 3  # Seconds to wait after warmup
MEASUREMENT_WAIT_TIME = 10  # Seconds to wait before measuring
MEASUREMENT_DURATION = 20  # Seconds to measure power

# LLM-specific constants
LLM_WARMUP_PROMPT = "What's after 1? No explanation just answer"
LLM_MEASUREMENT_PROMPT = "Generate the longest story you can"

# Transcription-specific constants
TRANSCRIPTION_WARMUP_FILE = "wav_performance_tests/dry_run.wav"
TRANSCRIPTION_MEASUREMENT_FILE = "power_measurement_assets/long.wav"
TRANSCRIPTION_FALLBACK_FILE = "wav_performance_tests/dry_run.wav"

# Synthesis-specific constants
SYNTHESIS_WARMUP_TEXT = "This is a warmup"
SYNTHESIS_TEMP_FILE = "/tmp/warmup_power.wav"
SYNTHESIS_TEXT_FILE = "power_measurement_assets/textpower.txt"
SYNTHESIS_DEFAULT_TEXT = "This is a test text for speech synthesis power measurement. The quality of a speech synthesizer is judged by its similarity to the human voice and by its ability to be understood clearly."

# Report constants
REPORT_FILE = "power_report.txt"

# Define precision map for report formatting
PRECISION_MAP = {
    'power': 3,
    'rtf': 3,
    'ram_usage': 2,
    'eval_rate': 2
}
