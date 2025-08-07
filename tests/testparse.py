import re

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
    metrics["eval_rate"] = metrics["eval_count"] / float(metrics["eval_duration"][:-1])
    return metrics


string = """total duration:       4.746946312s
load duration:        2.003214789s
prompt eval count:    10 token(s)
prompt eval duration: 1.372445719s
prompt eval rate:     7.29 tokens/s
eval count:           50 token(s)
eval duration:        1.368402927s
eval rate:            36.54 tokens/s"""

print(parse_ollama_output(string)["eval_rate"])

