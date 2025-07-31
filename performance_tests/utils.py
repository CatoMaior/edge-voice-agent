import os
import platform
import numpy as np
from datetime import datetime
from metrics.reporting import save_report, format_metrics, generate_report
from metrics.base import StatisticsResult

def calculate_stats(values, precision=2):
    """Calculate min, max, average, and standard deviation from a list of values"""
    if not values:
        return {"min": 0, "max": 0, "avg": 0, "std": 0}

    stats = StatisticsResult.from_values(values)
    return {
        "min": stats.min,
        "max": stats.max,
        "avg": stats.avg,
        "std": stats.std_dev
    }

def format_results(test_results, test_runners, disabled_components=None):
    """Format the results as a string using the new metrics system"""
    # Convert old-style test results to use the new reporting system
    collectors = []

    for test_name, result in test_results.items():
        # Find the corresponding test runner
        test = next((t for t in test_runners if t.name == test_name), None)
        if not test:
            continue

        # Use each test's collectors
        if hasattr(test, 'metrics_collectors'):
            collectors.extend(test.metrics_collectors)

    # Generate the report using the new reporting system
    return generate_report(
        collectors,
        title="Performance Test Results",
        disabled_components=disabled_components
    )

def save_results(results_string):
    """Save results to a log file and create a symlink to the latest results"""
    return save_report(
        results_string,
        base_dir="performance_logs"
    )
