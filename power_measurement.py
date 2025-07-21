#!/usr/bin/env python3
"""
Power Measurement Tool for Pipeline Components

This script measures the power consumption of different pipeline components:
- LLM inference
- Transcription
- Synthesis
- Idle state

Usage:
    python power_measurement.py [options]

Options:
    --no-llm           Skip LLM power measurement
    --no-transcription Skip transcription power measurement
    --no-synthesis     Skip synthesis power measurement
    --no-idle          Skip idle power measurement
    --save             Save the results to a file
    -h, --help         Show this help message and exit
"""

# First do minimal imports for dependency checking
import os
import sys

# Try to perform dependency check
try:
    # Use the dependency checker from core directory
    from core.check_dependencies import check_dependencies
    check_dependencies()
except ImportError as e:
    # If we can't import the dependency checker itself, show a friendly message
    print("\nError: Missing required packages. Please install them or activate the correct virtual environment.")
    print(f"Could not import dependency checker: {e}")
    print("\nYou might need to run: pip install -r requirements.txt")
    sys.exit(1)

# Now proceed with other imports
import argparse
from power_measurement.utils import calculate_statistics
from power_measurement.component_tests import (
    measure_idle_power,
    measure_llm_power,
    measure_transcription_power,
    measure_synthesis_power
)
from power_measurement.report import generate_report_string, save_report

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="Measure power consumption of pipeline components")
    parser.add_argument("--no-llm", action="store_true", help="Skip LLM power measurement")
    parser.add_argument("--no-transcription", action="store_true", help="Skip transcription power measurement")
    parser.add_argument("--no-synthesis", action="store_true", help="Skip synthesis power measurement")
    parser.add_argument("--no-idle", action="store_true", help="Skip idle power measurement")
    parser.add_argument("--save", action="store_true", help="Save the results to a file")
    return parser.parse_args()

def main():
    """Main function to run power measurements and generate reports."""
    args = parse_arguments()
    report = {}
    disabled_components = []

    # Check which components to skip
    if args.no_llm:
        disabled_components.append("llm")
    if args.no_transcription:
        disabled_components.append("transcription")
    if args.no_synthesis:
        disabled_components.append("synthesis")
    if args.no_idle:
        disabled_components.append("idle")

    # Measure idle power consumption
    if not args.no_idle:
        idle_readings = measure_idle_power()
        report['idle'] = calculate_statistics(idle_readings)

    # Measure LLM power consumption
    if not args.no_llm:
        llm_readings = measure_llm_power()
        report['llm'] = calculate_statistics(llm_readings)

    # Measure transcription power consumption
    if not args.no_transcription:
        transcription_readings = measure_transcription_power()
        report['transcription'] = calculate_statistics(transcription_readings)

    # Measure synthesis power consumption
    if not args.no_synthesis:
        synthesis_readings = measure_synthesis_power()
        report['synthesis'] = calculate_statistics(synthesis_readings)

    # Generate and print report
    report_text = generate_report_string(report, disabled_components)
    print(report_text)

    # Ask user if they want to save the report if --save wasn't specified
    if not args.save and report:
        user_input = input("\nDo you want to save these results? [Y/n]: ").strip().lower()
        if user_input == '' or user_input == 'y':
            saved_path = save_report(report)
            print(f"Results saved to: {saved_path}")
    elif args.save and report:
        saved_path = save_report(report)
        print(f"Results saved to: {saved_path}")

if __name__ == '__main__':
    main()
