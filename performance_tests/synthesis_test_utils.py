import os
import subprocess
import json
import logging
import traceback
import sys


def run_piper_command(text, output_path):
    """
    Runs speech synthesis with piper on specified model with given input.

    Args:
        text (str): The text to synthesize.
        output_path (str): The path to the output WAV file.

    Returns:
        dict: A dictionary containing the parsed metrics or an error message.
    """
    runner_file = os.path.join(
        os.getcwd(), "performance_tests/run_synthesis.py")
    wav_path = os.path.join(os.getcwd(), output_path)
    command = ["python", runner_file, text, wav_path]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, check=True)
        stats = eval(result.stdout.strip())
        return stats
    except subprocess.CalledProcessError as e:
        logging.error(f"Error running Piper command: {str(e)}")
        traceback.print_exc()
        sys.exit(1)


def get_stats(text, output_path):
    """
    Retrieves statistics for speech synthesis with Piper.

    Args:
        text (str): The text to synthesize.
        output_path (str): The path to the output WAV file.

    Returns:
        dict: A dictionary containing the synthesis statistics, including RAM usage and RTF.
    """

    piper_stats = run_piper_command(text, output_path)

    return piper_stats
