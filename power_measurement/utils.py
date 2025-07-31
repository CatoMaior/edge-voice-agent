"""
Utility functions for power measurement.
"""

import time
from metrics.base import MetricsCollector, StatisticsResult
from .adc_reader import read_adc, parse_currents, parse_voltage, using_simulation

class PowerMetrics(MetricsCollector):
    """Collects power consumption metrics."""

    def __init__(self):
        """Initialize power metrics collector."""
        super().__init__("power", "Power consumption metrics")

    def measure_power(self, seconds):
        """
        Measure power consumption for a specified number of seconds.

        Args:
            seconds (int): Duration of measurement in seconds

        Returns:
            list: Power readings in watts
        """
        for _ in range(seconds):
            if not using_simulation:
                time.sleep(1)
            lines = read_adc()
            currents = parse_currents(lines)
            voltages = parse_voltage(lines)

            power = sum(v * i for v, i in zip(voltages, currents))
            self.add_metric("power_consumption", power)
            print(f"Power measurement: {power:.3f} W")

        return self.metrics.get("power_consumption", [])

    def get_statistics(self):
        """
        Calculate statistics from power readings.

        Returns:
            StatisticsResult: Statistics including min, max, avg, and std_dev
        """
        if "power_consumption" not in self.metrics:
            return StatisticsResult(0, 0, 0, 0, "W")

        return StatisticsResult.from_values(self.metrics["power_consumption"], "W")

# Legacy function for backwards compatibility
def measure_power(seconds):
    """Legacy function that uses the new PowerMetrics class internally."""
    metrics = PowerMetrics()
    return metrics.measure_power(seconds)

# Legacy function for backwards compatibility
def calculate_statistics(readings):
    """Legacy function that uses the new metrics system internally."""
    if not readings:
        return {}

    stats = StatisticsResult.from_values(readings, "W")
    return {
        'min': stats.min,
        'max': stats.max,
        'avg': stats.avg,
        'std_dev': stats.std_dev
    }
