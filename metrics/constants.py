"""
Constants used by the metrics package.
"""

# Default precision for different metric types when formatting
DEFAULT_PRECISION = {
    "ram_usage_mb": 2,
    "rtf": 4,
    "eval_rate": 10,
    "power": 3,
    "time": 3,
    "percentage": 2,
    "accuracy": 4,
    "adc_reading": 8,  # For ADC simulated output in adc_reader.py
}

# Default units for different metric types
DEFAULT_UNITS = {
    "ram_usage_mb": "MB",
    "rtf": "",
    "eval_rate": "token/s",
    "power": "W",
    "time": "s",
}

# Base directories for different types of logs
LOG_DIRECTORIES = {
    "performance": "performance_logs",
    "power": "power_logs",
    "benchmark": "benchmark_results",
    "timing": "timing_reports"
}
