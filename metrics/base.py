"""
Base classes for metrics collection.
"""

import time
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Union
import statistics
import contextlib
import logging
import traceback
import sys

@dataclass
class StatisticsResult:
    """Standard container for statistics results."""
    min: float
    max: float
    avg: float
    std_dev: float
    unit: str = ""

    @classmethod
    def from_values(cls, values: List[float], unit: str = "") -> 'StatisticsResult':
        """Create a StatisticsResult from a list of values."""
        if not values:
            return cls(0.0, 0.0, 0.0, 0.0, unit)

        return cls(
            min=min(values),
            max=max(values),
            avg=statistics.mean(values),
            std_dev=statistics.stdev(values) if len(values) > 1 else 0.0,
            unit=unit
        )

class MetricsCollector:
    """Base class for all metrics collectors."""

    def __init__(self, name: str, description: str = ""):
        """Initialize a metrics collector.

        Args:
            name: Identifier for this collector
            description: Human-readable description
        """
        self.name = name
        self.description = description
        self.metrics: Dict[str, List[float]] = {}
        self.active = True

    def add_metric(self, metric_name: str, value: float) -> None:
        """Add a metric value to the collection.

        Args:
            metric_name: Name of the metric
            value: Value to add
        """
        if not self.active:
            return

        if metric_name not in self.metrics:
            self.metrics[metric_name] = []

        self.metrics[metric_name].append(value)

    def get_statistics(self, metric_name: str, unit: str = "") -> Optional[StatisticsResult]:
        """Get statistics for a specific metric.

        Args:
            metric_name: Name of the metric to analyze
            unit: Unit for the metric values

        Returns:
            StatisticsResult if metric exists, None otherwise
        """
        if metric_name not in self.metrics:
            return None

        return StatisticsResult.from_values(self.metrics[metric_name], unit)

    def get_all_statistics(self) -> Dict[str, StatisticsResult]:
        """Get statistics for all metrics."""
        return {
            metric_name: StatisticsResult.from_values(values, "")
            for metric_name, values in self.metrics.items()
        }

    def reset(self) -> None:
        """Reset all collected metrics."""
        self.metrics = {}

    def enable(self) -> None:
        """Enable metrics collection."""
        self.active = True

    def disable(self) -> None:
        """Disable metrics collection."""
        self.active = False

    @contextlib.contextmanager
    def measure_time(self, metric_name: str):
        """Context manager to measure execution time.

        Args:
            metric_name: Name to use for the timing metric
        """
        start_time = time.time()
        try:
            yield
        except Exception as e:
            logging.error(f"Error measuring time for {metric_name}: {str(e)}")
            traceback.print_exc()
            sys.exit(1)
        finally:
            end_time = time.time()
            self.add_metric(metric_name, end_time - start_time)
