"""
Standardized storage for metrics reports.

This module provides functionality for saving reports to a standardized
filesystem structure with hostname-based folders and latest symlinks.
"""

import os
import datetime
import socket
from typing import Optional
from .constants import LOG_DIRECTORIES

def save_report(report_content: str, report_type: str = "timing", filename_prefix: str = "results") -> str:
    """
    Save a report to the appropriate location with timestamp and update 'latest' symlink.

    Args:
        report_content: The content of the report to save
        report_type: Type of report (e.g., "timing", "performance", "power")
        filename_prefix: Prefix for the filename (default: "results")

    Returns:
        str: The path where the report was saved
    """
    # Get the base directory for this report type
    if report_type in LOG_DIRECTORIES:
        base_dir = LOG_DIRECTORIES[report_type]
    else:
        base_dir = f"{report_type}_reports"

    # Make base_dir path absolute (relative to project root)
    # Find the project root by going up from the current file's directory
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    base_dir = os.path.join(project_root, base_dir)

    # Get hostname
    hostname = socket.gethostname()

    # Create hostname directory if it doesn't exist
    hostname_dir = os.path.join(base_dir, hostname)
    os.makedirs(hostname_dir, exist_ok=True)

    # Generate filename with timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_prefix}_{timestamp}.txt"
    filepath = os.path.join(hostname_dir, filename)

    # Write report to file
    with open(filepath, 'w') as f:
        f.write(report_content)

    # Update 'latest' softlink
    latest_link = os.path.join(hostname_dir, "latest")

    # Remove existing link if it exists
    if os.path.exists(latest_link) or os.path.islink(latest_link):
        os.remove(latest_link)

    # Create new link (using relative path)
    os.symlink(filename, latest_link)

    return filepath

def save_timing_report(report_content: str) -> str:
    """
    Save a timing report using the standardized storage system.

    Args:
        report_content: The content of the timing report

    Returns:
        str: The path where the report was saved
    """
    return save_report(report_content, report_type="timing", filename_prefix="results")

# Rename this function to avoid conflict with the one defined above
def save_report_legacy(report_text: str, base_dir: str = "metrics_logs", filename: Optional[str] = None) -> str:
    """Save a report to a file. Re-exported from reporting module for convenience.

    Args:
        report_text: The formatted report text
        base_dir: Base directory for logs
        filename: Optional specific filename

    Returns:
        Path to the saved file
    """
    from .reporting import save_report as reporting_save_report
    return reporting_save_report(
        report_text,
        base_dir=base_dir,
        filename=filename
    )

