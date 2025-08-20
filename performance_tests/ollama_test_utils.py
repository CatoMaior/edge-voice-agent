import re
import subprocess
import numpy as np
import psutil
import threading
import time
import json
import logging
import traceback
import sys
from utils import get_platform_type, is_jetson, is_mp2

def parse_ollama_output(stderr_output):
    """
    Parses the stderr output from the 'ollama run' command to extract metrics.

    Args:
        stderr_output (str): The stderr output string.

    Returns:
        dict: A dictionary containing the extracted metrics.
    """
    metrics = {}
    pattern = r"([\w\s]+):\s+([\d.]+)([a-zA-Z]*)"
    for line in stderr_output.splitlines():
        match = re.match(pattern, line)
        if match:
            key = match.group(1).strip().replace(" ", "_").lower()
            value = float(match.group(2))
            unit = match.group(3)
            metrics[key] = f"{value}{unit}" if unit else value
    return metrics

def run_ollama_command(model_input, model_name):
    """
    Runs LLM inference with ollama on specified model with given input.

    Args:
        model_input (str): The text to pass to the model.
        model_name (str): The name of the model to use.

    Returns:
        dict: A dictionary containing the parsed metrics or an error message.
    """
    command = ["ollama", "run", model_name, "--verbose", model_input]
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        stats = parse_ollama_output(result.stderr.strip())
        return stats
    except subprocess.CalledProcessError as e:
        logging.error(f"Error running Ollama command with {model_name}: {str(e)}")
        traceback.print_exc()
        sys.exit(1)

def get_ram_usage():
    """
    Monitors the RAM usage of LLM inference with ollama.
    Uses different methods depending on platform (Jetson vs MP2 vs generic).

    Returns:
        float: The average RAM usage in MB during the process execution.
    """
    platform = get_platform_type()
    if platform == "jetson":
        # Jetson-specific RAM usage monitoring using jetson-stats
        logging.info("Detected Jetson platform - using Jetson RAM monitoring")
        return get_jetson_ram_usage()
    elif platform == "mp2":
        # MP2-specific RAM usage monitoring
        logging.info("Detected MP2 platform - using MP2 RAM monitoring")
        return get_mp2_ram_usage()
    else:
        # Generic RAM usage monitoring
        logging.info("Detected generic platform - using generic RAM monitoring")
        return get_generic_ram_usage()

def get_jetson_ram_usage():
    """
    Monitors RAM usage on Jetson platforms using jetson-stats.

    Returns:
        float: The average RAM usage in MB during the process execution.
    """
    from jtop import jtop  # type: ignore
    process_name = "ollama"
    max_ram_usage = 0
    with jtop() as jetson:
        while not chat_completed and jetson.ok():
            ram_usage = 0
            for measurement in jetson.processes:
                if measurement[9] == process_name:
                    ram_usage += measurement[7]
                    ram_usage += measurement[8]
            max_ram_usage = max(max_ram_usage, ram_usage / 1000)
    return max_ram_usage
    # from jtop import jtop  # type: ignore
    # process_name = "ollama"
    # ram_usages = []
    # with jtop() as jetson:
    #     while not chat_completed and jetson.ok():
    #         ram_usage = 0
    #         for measurement in jetson.processes:
    #             if measurement[9] == process_name:
    #                 ram_usage += measurement[7]
    #                 ram_usage += measurement[8]
    #             if ram_usage != 0:
    #                 ram_usages.append(ram_usage / 1000)
    # return np.average(ram_usages) if ram_usages else 0.0

def get_mp2_ram_usage():
    """
    Monitors RAM usage on MP2 platforms.

    Returns:
        float: The average RAM usage in MB during the process execution.
    """
    # TODO: Implement proper MP2 RAM monitoring
    logging.warning("MP2 RAM monitoring not yet implemented. Using generic method instead.")
    return get_generic_ram_usage()

def get_generic_ram_usage():
    """
    Monitors RAM usage on generic platforms.

    Returns:
        float: The average RAM usage in MB during the process execution.
    """
    process_name = "ollama"
    ram_usages = []
    while not chat_completed:
        ram_usage = 0
        for proc in psutil.process_iter(['name', 'cmdline', 'pid']):
            if proc.info['name'].lower() != process_name:
                continue
            try:
                p = psutil.Process(proc.info['pid'])
                mem_rss = p.memory_info().rss / (1024 ** 2)
                ram_usage += mem_rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        ram_usages.append(ram_usage)
        time.sleep(1)
        return np.average(ram_usages) if ram_usages else 0.0

def get_stats(model_name, warmup=False):
    """
    Retrieves statistics for a given model during inference with ollama.

    Args:
        model_name (str): The name of the model to run.
        warmup (bool, optional): Whether to perform a warmup run. Defaults to False.

    Returns:
        dict: A dictionary containing the model's statistics, including RAM usage.
    """

    if warmup:
        model_input = "What's after 1? No explaination just answer"
    else:
        model_input = "Hi!"

    global chat_completed, ram_usage
    chat_completed = False
    ram_usage = 0

    thread = threading.Thread(target=lambda: globals().__setitem__('ram_usage', get_ram_usage()))
    thread.start()

    ollama_stats = run_ollama_command(model_input, model_name)

    chat_completed = True
    thread.join()

    ollama_stats["ram_usage_mb"] = ram_usage

    return ollama_stats

if __name__ == "__main__":
    ollama_stats = get_stats("granite3.2:2b")
    print(json.dumps(ollama_stats, indent=4))
