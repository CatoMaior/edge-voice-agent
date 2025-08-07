from abc import ABC, abstractmethod
from metrics.base import MetricsCollector, StatisticsResult
from metrics.constants import DEFAULT_PRECISION

class PerformanceTest(ABC):
    """Base class for performance tests"""

    def __init__(self, name, display_name=None):
        self.name = name
        self.display_name = display_name or name.capitalize()

        # Initialize metrics collectors
        self.metrics_collectors = []
        self.main_collector = MetricsCollector(self.display_name)
        self.metrics_collectors.append(self.main_collector)

        # Keep legacy metrics dict for backward compatibility
        self.metrics = {}
        self._initialize_metrics()

    def _initialize_metrics(self):
        """Initialize the metrics dictionary with empty lists"""
        self.metrics = {
            "ram_usages": []
        }

    @abstractmethod
    def run_test(self, *args, **kwargs):
        """Run the test and collect metrics"""
        pass

    def add_metric(self, metric_name, value, collect_metrics=True):
        """Add a metric value to the collection"""
        if not collect_metrics:
            return

        # Add to both legacy system and new metrics collector
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        self.metrics[metric_name].append(value)

        # Also add to the modern metrics collector
        self.main_collector.add_metric(metric_name, value)

    def get_results(self):
        """Calculate statistics for the collected metrics"""
        statistics = self.main_collector.get_all_statistics()

        # Convert to legacy format for backward compatibility
        results = {}

        # Handle other metrics
        for metric_name, values in self.metrics.items():
                if metric_name == "rtf_values":
                    base_name = "rtf"
                else:
                    base_name = metric_name.rstrip("s")

                stats = self.main_collector.get_statistics(metric_name) or StatisticsResult(0, 0, 0, 0)

                results[base_name] = {
                    "min": stats.min,
                    "max": stats.max,
                    "avg": stats.avg,
                    "std": stats.std_dev
                }

        return results
