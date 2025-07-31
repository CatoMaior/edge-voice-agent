"""
Utility module for tracking timings of different phases in conversation turns.
"""
import time
from typing import Dict, List, Tuple
from dataclasses import dataclass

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
        
        # Calculate total turn duration
        total_duration = transcription_duration + llm_inference_duration + synthesis_duration
        
        # Calculate percentages
        trans_percent = (transcription_duration / total_duration * 100) if total_duration > 0 else 0
        llm_percent = (llm_inference_duration / total_duration * 100) if total_duration > 0 else 0
        synth_percent = (synthesis_duration / total_duration * 100) if total_duration > 0 else 0
        
        # Create timing objects
        turn_timing = TurnTiming(
            transcription=PhaseTiming(transcription_duration, trans_percent),
            llm_inference=PhaseTiming(llm_inference_duration, llm_percent),
            synthesis=PhaseTiming(synthesis_duration, synth_percent),
            total=total_duration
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
        
        for i, turn in enumerate(self.turns, 1):
            report.append(f"\nTurn {i}:")
            report.append(f"  Total duration: {turn.total:.2f} seconds")
            report.append(f"  Transcription: {turn.transcription.duration:.2f}s ({turn.transcription.percentage:.1f}%)")
            report.append(f"  LLM Inference: {turn.llm_inference.duration:.2f}s ({turn.llm_inference.percentage:.1f}%)")
            report.append(f"  Speech Synthesis: {turn.synthesis.duration:.2f}s ({turn.synthesis.percentage:.1f}%)")
        
        # Add summary if more than one turn
        if len(self.turns) > 1:
            avg_total = sum(turn.total for turn in self.turns) / len(self.turns)
            avg_trans = sum(turn.transcription.duration for turn in self.turns) / len(self.turns)
            avg_llm = sum(turn.llm_inference.duration for turn in self.turns) / len(self.turns)
            avg_synth = sum(turn.synthesis.duration for turn in self.turns) / len(self.turns)
            
            report.append("\nSummary (Average):")
            report.append(f"  Average turn duration: {avg_total:.2f} seconds")
            report.append(f"  Average transcription: {avg_trans:.2f}s ({avg_trans/avg_total*100:.1f}%)")
            report.append(f"  Average LLM inference: {avg_llm:.2f}s ({avg_llm/avg_total*100:.1f}%)")
            report.append(f"  Average speech synthesis: {avg_synth:.2f}s ({avg_synth/avg_total*100:.1f}%)")
            
        return "\n".join(report)
