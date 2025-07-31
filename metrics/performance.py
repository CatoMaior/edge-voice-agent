"""
Performance metrics collection.
"""

from .base import MetricsCollector

class RTFMetrics(MetricsCollector):
    """Collects Real-Time Factor metrics."""

    def __init__(self):
        """Initialize RTF metrics collector."""
        super().__init__("rtf", "Real-Time Factor metrics")

    def record_rtf(self, process_time: float, audio_duration: float, label: str = "rtf"):
        """Record a Real-Time Factor measurement.

        Args:
            process_time: Time taken for processing in seconds
            audio_duration: Duration of the processed audio in seconds
            label: Optional label for this RTF measurement

        Returns:
            The calculated RTF value
        """
        if audio_duration <= 0:
            return 0.0

        rtf = process_time / audio_duration
        self.add_metric(label, rtf)
        return rtf


class EvaluationRateMetrics(MetricsCollector):
    """Collects LLM evaluation rate metrics (tokens/second)."""

    def __init__(self):
        """Initialize evaluation rate metrics collector."""
        super().__init__("eval_rate", "LLM evaluation rate metrics")

    def record_rate(self, num_tokens: int, process_time: float, label: str = "eval_rate"):
        """Record an evaluation rate measurement.

        Args:
            num_tokens: Number of tokens processed
            process_time: Time taken for processing in seconds
            label: Optional label for this measurement

        Returns:
            The calculated evaluation rate (tokens/second)
        """
        if process_time <= 0:
            return 0.0

        rate = num_tokens / process_time
        self.add_metric(label, rate)
        return rate
