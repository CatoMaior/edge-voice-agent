"""
Utility functions for power measurement.
"""

import time
import subprocess
import logging
import traceback
import sys
from metrics.base import MetricsCollector, StatisticsResult
from metrics.constants import DEFAULT_PRECISION
from .adc_reader import read_adc, parse_currents, parse_voltage

# Check if running on Jetson (has "tegra" in uname output)


def is_jetson():
    try:
        uname_output = subprocess.check_output(
            ["uname", "-a"]).decode("utf-8").lower()
        return "tegra" in uname_output
    except Exception as e:
        logging.error(f"Error checking if system is Jetson: {str(e)}")
        traceback.print_exc()
        sys.exit(1)


# Conditionally import jtop
if is_jetson():
    try:
        from jtop import jtop # type: ignore
    except ImportError:
        print("Warning: jtop not installed but running on Jetson. Falling back to ADC measurement.")
        jtop = None
else:
    jtop = None


class PowerMetrics(MetricsCollector):
    """Collects power consumption metrics."""

    def __init__(self):
        """Initialize power metrics collector."""
        super().__init__("power", "Power consumption metrics")

    def measure_power(self, seconds):
        """
        Measure power consumption for a specified number of seconds.
        Uses jtop on Jetson platforms, or ADC reading on other platforms.

        Args:
            seconds (int): Duration of measurement in seconds

        Returns:
            list: Power readings in watts
        """
        if is_jetson() and jtop is not None:
            # Use jtop for Jetson power measurement
            return self._measure_power_jetson(seconds)
        else:
            # Use ADC for standard measurement
            return self._measure_power_adc(seconds)

    def _measure_power_jetson(self, seconds):
        """Measure power using Jetson jtop utility"""
        print("Using Jetson jtop for power measurement")
        with jtop() as jetson:
            measurements = 0
            while jetson.ok() and measurements < seconds:
                power = jetson.power["tot"]["power"] / 1000
                self.add_metric("power_consumption", power)
                power_precision = DEFAULT_PRECISION.get("power", 3)
                print(f"Power measurement (Jetson): {power:.{power_precision}f} W")
                measurements += 1

        return self.metrics.get("power_consumption", [])

    def _measure_power_adc(self, seconds):
        """Measure power using ADC readings"""
        print("Using ADC for power measurement")
        power_precision = DEFAULT_PRECISION.get("power", 3)
        for _ in range(seconds):
            time.sleep(1)
            lines = read_adc()
            currents = parse_currents(lines)
            voltages = parse_voltage(lines)

            power = sum(v * i for v, i in zip(voltages, currents))
            self.add_metric("power_consumption", power)
            print(f"Power measurement: {power:.{power_precision}f} W")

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
