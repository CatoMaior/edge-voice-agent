import os
import platform
from metrics.base import StatisticsResult
from metrics.reporting import generate_report, save_report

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
    """Format the results as a string using the centralized metrics system"""
    # Extract all collectors from test runners
    collectors = []
    for test in test_runners:
        if hasattr(test, 'metrics_collectors'):
            collectors.extend(test.metrics_collectors)

    # Generate the report using the centralized metrics system
    return generate_report(
        collectors,
        title="Performance Test Results",
        disabled_components=disabled_components
    )

def save_results(results_string):
    """Save results to a log file using the centralized metrics system"""
    return save_report(
        results_string,
        base_dir="performance_logs"
    )

def save_results(results_string):
    """Save results to a log file and create a symlink to the latest results"""
    return save_report(
        results_string,
        base_dir="performance_logs"
    )
