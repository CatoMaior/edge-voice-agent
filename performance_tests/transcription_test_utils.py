import os
import subprocess
import json
import logging
import traceback
import sys


def run_moonshine_command(input_file):
    """
    Runs transcription with moonshine on specified file input.

    Args:
        input_file (str): The path to the input file for transcription.

    Returns:
        dict: A dictionary containing the parsed metrics or an error message.
    """
    runner_file = os.path.join(
        os.getcwd(), "performance_tests/run_transcription.py")
    wav_path = os.path.join(os.getcwd(), input_file)
    command = ["python", runner_file, wav_path]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True)
        stats = eval(result.stdout.strip())
        return stats
    except subprocess.CalledProcessError as e:
        logging.error(f"Error running Moonshine command: {str(e)}")
        traceback.print_exc()
        sys.exit(1)


def get_stats(input_file):
    """
    Retrieves statistics for speech transcription with Moonshine.

    Args:
        input_file (str): The path to the input file for transcription.

    Returns:
        dict: A dictionary containing the model's statistics, including RAM usage and RTF.
    """

    moonshine_stats = run_moonshine_command(input_file)

    return moonshine_stats
