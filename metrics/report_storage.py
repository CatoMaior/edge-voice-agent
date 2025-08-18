"""
Utilities for storing timing reports.
"""

import os
import datetime
import socket
import logging

def save_timing_report(report_content, base_dir="timing_reports"):
    """
    Save a timing report to a file.

    Args:
        report_content: Content of the report (string)
        base_dir: Base directory to save the report

    Returns:
        Path to the saved report file
    """
    try:
        # Get hostname to organize reports by machine
        hostname = socket.gethostname().lower()

        # Create timestamped filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"timing_{timestamp}.txt"

        # Create directory structure
        machine_dir = os.path.join(base_dir, hostname)
        os.makedirs(machine_dir, exist_ok=True)

        # Full path for the report file
        report_path = os.path.join(machine_dir, filename)

        # Save the report
        with open(report_path, "w") as report_file:
            report_file.write(report_content)

        # Create a "latest" symlink (overwrite if exists)
        latest_link = os.path.join(machine_dir, "latest")
        if os.path.exists(latest_link):
            os.remove(latest_link)

        os.symlink(os.path.abspath(report_path), latest_link)

        return report_path
    except Exception as e:
        logging.error(f"Error saving timing report: {str(e)}")
        return None

