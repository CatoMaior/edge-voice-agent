"""
Core Module
-----------
This module contains core functionality for the pipeline:

- config: Configuration settings for the entire pipeline
- transcriber: Speech-to-text transcription functionality
- synthesizer: Text-to-speech synthesis functionality
- log_utils: Logging utilities
"""

from .config import (
    Config, LoggingConfig, AudioConfig, TranscriptionConfig, LLMConfig, SynthesisConfig
)
from .transcriber import Transcriber
from .synthesizer import Synthesizer
from .log_utils import setup_logging

__all__ = [
    # Config class exports
    'Config', 'LoggingConfig', 'AudioConfig', 'TranscriptionConfig', 'LLMConfig', 'SynthesisConfig',

    # Class exports
    'Transcriber', 'Synthesizer',

    # Logging utilities
    'setup_logging'
]
