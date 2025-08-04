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
    for component, stats in report_data.items():
        print(f"{component.capitalize()} - Min: {stats['min']:.3f} W, Max: {stats['max']:.3f} W, "
              f"Avg: {stats['avg']:.3f} W, Std Dev: {stats['std_dev']:.3f} W")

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
    try:
        # Get hostname
        hostname = platform.node().lower()

        # Create logs directory structure similar to performance logs
        logs_base_dir = "power_logs"
        logs_dir = os.path.join(logs_base_dir, hostname)
        os.makedirs(logs_dir, exist_ok=True)

        # Generate timestamp-based filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        if not filename:
            filename = os.path.join(logs_dir, f"results_{timestamp}.txt")
        else:
            # If a filename is provided but no directory, put it in the proper directory
            if os.path.dirname(filename) == '':
                filename = os.path.join(logs_dir, filename)

        # Generate report content
        report_text = generate_report_string(report_data)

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

        print(f"Report saved in {logs_dir} directory")
        return filename
    except Exception as e:
        print(f"Error saving report: {e}")
        return None
