"""
Functions for generating and saving power measurement reports.
"""

import os
import datetime
import platform
from metrics.reporting import format_metrics, save_report
from metrics.constants import DEFAULT_PRECISION
from .utils import PowerMetrics

def format_metric(component_name, stats):
    """
    Format metrics for a component in a clean, readable format.

    Args:
        component_name (str): Name of the component
        stats (dict): Component statistics

    Returns:
        str: Formatted metrics
    """
    result = ""
    for key, value in stats.items():
        # Format each statistic as a simple key-value pair
        formatted_key = key.replace('_', ' ').capitalize()
        precision = DEFAULT_PRECISION.get('power', 3)
        result += f"  {formatted_key}: {value:.{precision}} W\n"

    return result

def generate_report_string(report_data, disabled_components=None):
    """
    Generate a formatted report from power measurement data.

    Args:
        report_data (dict): Component power statistics
        disabled_components (list): List of components that were skipped

    Returns:
        str: Formatted report text
    """
    report_text = "Power Consumption Report:\n\n"

    # Add list of disabled components if any
    if disabled_components and len(disabled_components) > 0:
        report_text += "Disabled Components:\n"
        for component in disabled_components:
            report_text += f"  - {component.replace('_', ' ').capitalize()}\n"
        report_text += "\n"

    # Add data for each component
    for component, stats in report_data.items():
        display_name = component.replace('_', ' ').capitalize()
        report_text += f"{display_name}:\n"
        report_text += format_metric(component, stats)
        report_text += "\n"

    return report_text

def print_report_summary(report_data):
    """
    Print a summary of the power consumption report to the console.

    Args:
        report_data (dict): Component power statistics
    """
    print("\nPower Consumption Report:")
    precision = DEFAULT_PRECISION.get('power', 3)
    for component, stats in report_data.items():
        print(f"{component.capitalize()} - Min: {stats['min']:.{precision}f} W, Max: {stats['max']:.{precision}f} W, "
              f"Avg: {stats['avg']:.{precision}f} W, Std Dev: {stats['std_dev']:.{precision}f} W")

def save_power_report(report_data, filename=None):
    """
    Save the power measurement report to a file.

    Args:
        report_data (dict): Component power statistics
        filename (str, optional): Output filename

    Returns:
        str: Path to the saved file
    """
    report_text = generate_report_string(report_data)
    return save_report(report_text, base_dir="power_logs", filename=filename)
