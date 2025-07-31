"""
Memory usage metrics collection.
"""

import psutil
import contextlib
from typing import Optional
from .base import MetricsCollector

class MemoryMetrics(MetricsCollector):
    """Collects memory usage metrics."""

    def __init__(self):
        """Initialize memory metrics collector."""
        super().__init__("memory", "Memory usage metrics")
        self.process = psutil.Process()

    def capture_current_usage(self, metric_name: str = "ram_usage_mb") -> float:
        """Capture current memory usage of the process.

        Args:
            metric_name: Name to use for the metric

        Returns:
            Current memory usage in MB
        """
        ram_usage = self.process.memory_info().rss / (1024 * 1024)
        self.add_metric(metric_name, ram_usage)
        return ram_usage

    @contextlib.contextmanager
    def measure_usage(self, metric_name: str = "ram_usage_mb"):
        """Context manager to measure change in memory usage.

        Args:
            metric_name: Name to use for the metric
        """
        before = self.process.memory_info().rss / (1024 * 1024)
        try:
            yield
        finally:
            after = self.process.memory_info().rss / (1024 * 1024)
            self.add_metric(metric_name, after - before)

    def get_max_memory(self) -> float:
        """Get maximum memory usage recorded.

        Returns:
            Maximum memory usage in MB
        """
        if "ram_usage_mb" not in self.metrics or not self.metrics["ram_usage_mb"]:
            return 0.0
        return max(self.metrics["ram_usage_mb"])
