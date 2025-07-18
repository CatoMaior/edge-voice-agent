"""
Utility functions for power measurement.
"""

import time
import statistics
from .adc_reader import read_adc, parse_currents, parse_voltage, using_simulation

def measure_power(seconds):
    """
    Measure power consumption for a specified number of seconds.

    Args:
        seconds (int): Duration of measurement in seconds

    Returns:
        list: Power readings in watts
    """
    power_readings = []
    for _ in range(seconds):
        if not using_simulation:
            time.sleep(1)
        lines = read_adc()
        currents = parse_currents(lines)
        voltages = parse_voltage(lines)

        power = sum(v * i for v, i in zip(voltages, currents))
        power_readings.append(power)
        print(f"Power measurement: {power:.3f} W")
    return power_readings

def calculate_statistics(readings):
    """
    Calculate statistics from power readings.

    Args:
        readings (list): Power readings in watts

    Returns:
        dict: Statistics including min, max, avg, and std_dev
    """
    if not readings:
        return {}
    return {
        'min': min(readings),
        'max': max(readings),
        'avg': statistics.mean(readings),
        'std_dev': statistics.stdev(readings) if len(readings) > 1 else 0
    }
