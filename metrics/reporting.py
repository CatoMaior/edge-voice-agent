"""
Standardized reporting utilities for metrics.
"""

import os
import datetime
import platform
from typing import Dict, List, Any, Union, Optional
import json
import logging
import traceback
import sys

from .base import MetricsCollector, StatisticsResult
from .constants import DEFAULT_PRECISION

def format_metrics(metrics_collector: MetricsCollector, include_header: bool = True) -> str:
    """Format metrics from a collector into a human-readable string.

    Args:
        metrics_collector: The metrics collector to format
        include_header: Whether to include a header with the collector name

    Returns:
        Formatted metrics as a string
    """
    result_lines = []

    if include_header:
        result_lines.append(f"{metrics_collector.name.replace('_', ' ').capitalize()}:")

    statistics = metrics_collector.get_all_statistics()
    for metric_name, stats in statistics.items():
        display_name = metric_name.replace('_', ' ').capitalize()

        # Determine precision and unit
        precision = DEFAULT_PRECISION.get(metric_name, 2)
        unit = stats.unit if stats.unit else get_default_unit(metric_name)
        unit_suffix = f" {unit}" if unit else ""

        result_lines.append(f"  {display_name}:")
        result_lines.append(f"    Minimum: {stats.min:.{precision}f}{unit_suffix}")
        result_lines.append(f"    Maximum: {stats.max:.{precision}f}{unit_suffix}")
        result_lines.append(f"    Average: {stats.avg:.{precision}f}{unit_suffix}")
        result_lines.append(f"    Std Dev: {stats.std_dev:.{precision}f}{unit_suffix}")

    return "\n".join(result_lines)

def get_default_unit(metric_name: str) -> str:
    """Get the default unit for a metric based on its name.

    Args:
        metric_name: Name of the metric

    Returns:
        The default unit as a string
    """
    if "ram" in metric_name or "memory" in metric_name:
        return "MB"
    elif "rtf" in metric_name:
        return ""
    elif "rate" in metric_name:
        return "token/s"
    elif "time" in metric_name or metric_name.endswith("_t"):
        return "s"
    elif "power" in metric_name:
        return "W"
    else:
        return ""

def generate_report(
    collectors: List[MetricsCollector],
    title: str = "Performance Report",
    disabled_components: Optional[List[str]] = None
) -> tuple:
    """Generate a comprehensive report from multiple collectors.

    Args:
        collectors: List of metrics collectors
        title: Title for the report
        disabled_components: List of component names that were disabled

    Returns:
        A tuple containing:
            - Formatted report as a string
            - JSON representation of the report
    """
    report_lines = [title, "=" * len(title)]

    # Add list of disabled components if any
    if disabled_components and len(disabled_components) > 0:
        report_lines.append("\nDisabled Components:")
        for component in disabled_components:
            report_lines.append(f"  - {component.replace('_', ' ').capitalize()}")

    # Add formatted metrics from each collector
    for collector in collectors:
        if collector.metrics:  # Only include collectors with data
            report_lines.append("")  # Add spacing
            report_lines.append(format_metrics(collector))

    # Generate the text report
    text_report = "\n".join(report_lines)
    
    # Generate the JSON report
    json_report = metrics_to_json(collectors)
    
    return (text_report, json_report)

def save_report(
    report_text: str,
    base_dir: str = "metrics_logs",
    filename: Optional[str] = None
) -> str:
    """Save a report to a file.

    Args:
        report_text: The formatted report text
        base_dir: Base directory for logs
        filename: Optional specific filename, otherwise generate from timestamp

    Returns:
        Path to the saved file
    """
    try:
        # Get hostname for directory structure
        hostname = platform.node().lower()

        # Create logs directory structure
        logs_dir = os.path.join(base_dir, hostname)
        os.makedirs(logs_dir, exist_ok=True)

        # Generate timestamp-based filename if not provided
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        if not filename:
            filename = os.path.join(logs_dir, f"results_{timestamp}.txt")
        else:
            # If a filename is provided but no directory, put it in the proper directory
            if os.path.dirname(filename) == '':
                filename = os.path.join(logs_dir, filename)

        # Write to file
        with open(filename, 'w') as f:
            f.write(report_text)

        # Create a symlink to the latest report
        latest_link = os.path.join(logs_dir, "latest")
        if os.path.exists(latest_link):
            if os.path.islink(latest_link):
                os.unlink(latest_link)
            else:
                os.remove(latest_link)  # In case it's a regular file

        os.symlink(os.path.abspath(filename), latest_link)

        return filename
    except Exception as e:
        logging.error(f"Error saving report: {str(e)}")
        traceback.print_exc()
        sys.exit(1)

def metrics_to_json(collectors: List[MetricsCollector]) -> str:
    """Convert metrics from collectors to JSON format.

    Args:
        collectors: List of metrics collectors

    Returns:
        JSON string representation of the metrics
    """
    result = {}

    for collector in collectors:
        component_metrics = {}

        for metric_name, values in collector.metrics.items():
            stats = StatisticsResult.from_values(values, get_default_unit(metric_name))
            component_metrics[metric_name] = {
                "min": stats.min,
                "max": stats.max,
                "avg": stats.avg,
                "std_dev": stats.std_dev,
                "unit": stats.unit
            }

        result[collector.name] = component_metrics

    return json.dumps(result, indent=2)
