"""
Functions for generating and saving power measurement reports.
"""

import os
import datetime
from .constants import REPORT_FILE, PRECISION_MAP

def format_metric(component_name, stats):
    """
    Format metrics for a component according to the standard format.

    Args:
        component_name (str): Name of the component
        stats (dict): Component statistics

    Returns:
        str: Formatted metrics
    """
    formatted = f"  Power Consumption:\n"

    precision = PRECISION_MAP.get('power', 3)
    unit_suffix = " W"

    formatted += f"    Minimum: {stats['min']:.{precision}f}{unit_suffix}\n"
    formatted += f"    Maximum: {stats['max']:.{precision}f}{unit_suffix}\n"
    formatted += f"    Average: {stats['avg']:.{precision}f}{unit_suffix}\n"
    formatted += f"    Std Dev: {stats['std_dev']:.{precision}f}{unit_suffix}\n"

    return formatted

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
    This is kept for backward compatibility but not used in the new flow.

    Args:
        report_data (dict): Component power statistics
    """
    print("\nPower Consumption Report:")
    for component, stats in report_data.items():
        print(f"{component.capitalize()} - Min: {stats['min']:.3f} W, Max: {stats['max']:.3f} W, "
              f"Avg: {stats['avg']:.3f} W, Std Dev: {stats['std_dev']:.3f} W")

def save_report(report_data, filename=None):
    """
    Save the power measurement report to a file.

    Args:
        report_data (dict): Component power statistics
        filename (str, optional): Output filename

    Returns:
        str: Path to the saved file
    """
    try:
        # Create logs directory if it doesn't exist
        logs_dir = "power_logs"
        os.makedirs(logs_dir, exist_ok=True)

        # Generate filename based on current datetime if not provided
        if not filename:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(logs_dir, f"power_report_{timestamp}.txt")
        else:
            if os.path.dirname(filename) == '':  # If no directory was specified
                filename = os.path.join(logs_dir, filename)

        # Generate report content
        report_text = generate_report_string(report_data)

        # Write to file
        with open(filename, 'w') as f:
            f.write(report_text)

        # Create a symlink to the latest report
        latest_link = os.path.join(logs_dir, "latest")
        if os.path.exists(latest_link):
            os.unlink(latest_link)
        os.symlink(os.path.abspath(filename), latest_link)

        return filename
    except Exception as e:
        print(f"Error saving report: {e}")
        return None
