"""
Timing metrics collection for conversation turns.
"""

import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from metrics.constants import DEFAULT_PRECISION

@dataclass
class PhaseTiming:
    """Stores timing information for a specific phase of processing."""
    duration: float  # Duration in seconds
    percentage: float = 0.0  # Percentage of total turn time (calculated later)

@dataclass
class TurnTiming:
    """Stores timing information for a complete conversation turn."""
    transcription: PhaseTiming
    llm_inference: PhaseTiming
    synthesis: PhaseTiming
    total: float  # Total turn duration in seconds
    extra: Dict[str, PhaseTiming] = field(default_factory=dict)  # For any additional phases


class ConversationTimingTracker:
    """Tracks timing information for all conversation turns."""

    def __init__(self):
        """Initialize the timing tracker."""
        self.turns: List[TurnTiming] = []
        self.current_turn: Dict[str, float] = {}
        self.audio_mode: bool = False

    def set_audio_mode(self, is_audio_mode: bool):
        """Set whether the interaction is in audio mode."""
        self.audio_mode = is_audio_mode

    def start_phase(self, phase_name: str):
        """Start timing a specific phase."""
        if not self.audio_mode:
            return

        self.current_turn[f"{phase_name}_start"] = time.time()

    def end_phase(self, phase_name: str):
        """End timing a specific phase and record duration."""
        if not self.audio_mode:
            return

        if f"{phase_name}_start" in self.current_turn:
            self.current_turn[f"{phase_name}_duration"] = time.time() - self.current_turn[f"{phase_name}_start"]

    def complete_turn(self):
        """Complete the current turn and prepare for the next one."""
        if not self.audio_mode or not self._has_timing_data():
            return

        # Extract phase durations with fallback to 0.0 if missing
        transcription_duration = self.current_turn.get("transcription_duration", 0.0)
        llm_inference_duration = self.current_turn.get("llm_inference_duration", 0.0)
        synthesis_duration = self.current_turn.get("synthesis_duration", 0.0)

        # Get any extra phases (not the standard three)
        extra_phases = {}
        for key, value in self.current_turn.items():
            if key.endswith("_duration") and key not in ["transcription_duration", "llm_inference_duration", "synthesis_duration"]:
                phase_name = key.replace("_duration", "")
                extra_phases[phase_name] = value

        # Calculate total turn duration
        total_duration = transcription_duration + llm_inference_duration + synthesis_duration + sum(extra_phases.values())

        # Calculate percentages
        trans_percent = (transcription_duration / total_duration * 100) if total_duration > 0 else 0
        llm_percent = (llm_inference_duration / total_duration * 100) if total_duration > 0 else 0
        synth_percent = (synthesis_duration / total_duration * 100) if total_duration > 0 else 0

        # Create extra phase timings
        extra_phase_timings = {}
        for phase_name, duration in extra_phases.items():
            percent = (duration / total_duration * 100) if total_duration > 0 else 0
            extra_phase_timings[phase_name] = PhaseTiming(duration, percent)

        # Create timing objects
        turn_timing = TurnTiming(
            transcription=PhaseTiming(transcription_duration, trans_percent),
            llm_inference=PhaseTiming(llm_inference_duration, llm_percent),
            synthesis=PhaseTiming(synthesis_duration, synth_percent),
            total=total_duration,
            extra=extra_phase_timings
        )

        # Add to list of turns
        self.turns.append(turn_timing)

        # Reset current turn
        self.current_turn = {}

    def _has_timing_data(self) -> bool:
        """Check if there is any timing data for the current turn."""
        return any(key.endswith("_duration") for key in self.current_turn.keys())

    def generate_report(self) -> str:
        """Generate a formatted timing report for all conversation turns."""
        if not self.audio_mode:
            return "Timing report is only available in audio interaction mode."

        if not self.turns:
            return "No timing data available."

        report = ["Conversation Turn Timing Report", "=" * 35]

        time_precision = 3
        percentage_precision = 2

        for i, turn in enumerate(self.turns, 1):
            report.append(f"\nTurn {i}:")
            report.append(f"  Total duration: {turn.total:.{time_precision}f} seconds")
            report.append(f"  Transcription: {turn.transcription.duration:.{time_precision}f}s ({turn.transcription.percentage:.{percentage_precision}f}%)")
            report.append(f"  LLM Inference: {turn.llm_inference.duration:.{time_precision}f}s ({turn.llm_inference.percentage:.{percentage_precision}f}%)")
            report.append(f"  Speech Synthesis: {turn.synthesis.duration:.{time_precision}f}s ({turn.synthesis.percentage:.{percentage_precision}f}%)")

        # Add summary if more than one turn
        if len(self.turns) > 1:
            avg_total = sum(turn.total for turn in self.turns) / len(self.turns)
            avg_trans = sum(turn.transcription.duration for turn in self.turns) / len(self.turns)
            avg_llm = sum(turn.llm_inference.duration for turn in self.turns) / len(self.turns)
            avg_synth = sum(turn.synthesis.duration for turn in self.turns) / len(self.turns)

            report.append("\nSummary (Average):")
            report.append(f"  Average turn duration: {avg_total:.{time_precision}f} seconds")
            report.append(f"  Average transcription: {avg_trans:.{time_precision}f}s ({avg_trans/avg_total*100:.{percentage_precision}f}%)")
            report.append(f"  Average LLM inference: {avg_llm:.{time_precision}f}s ({avg_llm/avg_total*100:.{percentage_precision}f}%)")
            report.append(f"  Average speech synthesis: {avg_synth:.{time_precision}f}s ({avg_synth/avg_total*100:.{percentage_precision}f}%)")

        return "\n".join(report)

    def _has_timing_data(self) -> bool:
        """Check if there is any timing data for the current turn."""
        return any(key.endswith("_duration") for key in self.current_turn.keys())

    def generate_report(self) -> str:
        """Generate a formatted timing report for all conversation turns."""
        if not self.audio_mode:
            return "Timing report is only available in audio interaction mode."

        if not self.turns:
            return "No timing data available."

        report = ["Conversation Turn Timing Report", "=" * 35]

        time_precision = DEFAULT_PRECISION["time"]
        percentage_precision = DEFAULT_PRECISION["percentage"]

        for i, turn in enumerate(self.turns, 1):
            report.append(f"\nTurn {i}:")
            report.append(f"  Total duration: {turn.total:.{time_precision}f} seconds")
            report.append(f"  Transcription: {turn.transcription.duration:.{time_precision}f}s ({turn.transcription.percentage:.{percentage_precision}f}%)")
            report.append(f"  LLM Inference: {turn.llm_inference.duration:.{time_precision}f}s ({turn.llm_inference.percentage:.{percentage_precision}f}%)")
            report.append(f"  Speech Synthesis: {turn.synthesis.duration:.{time_precision}f}s ({turn.synthesis.percentage:.{percentage_precision}f}%)")

        # Add summary if more than one turn
        if len(self.turns) > 1:
            avg_total = sum(turn.total for turn in self.turns) / len(self.turns)
            avg_trans = sum(turn.transcription.duration for turn in self.turns) / len(self.turns)
            avg_llm = sum(turn.llm_inference.duration for turn in self.turns) / len(self.turns)
            avg_synth = sum(turn.synthesis.duration for turn in self.turns) / len(self.turns)

            report.append("\nSummary (Average):")
            report.append(f"  Average turn duration: {avg_total:.{time_precision}f} seconds")
            report.append(f"  Average transcription: {avg_trans:.{time_precision}f}s ({avg_trans/avg_total*100:.{percentage_precision}f}%)")
            report.append(f"  Average LLM inference: {avg_llm:.{time_precision}f}s ({avg_llm/avg_total*100:.{percentage_precision}f}%)")
            report.append(f"  Average speech synthesis: {avg_synth:.{time_precision}f}s ({avg_synth/avg_total*100:.{percentage_precision}f}%)")

        return "\n".join(report)
