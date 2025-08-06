import subprocess

def is_jetson():
    """
    Check if the system is running on an NVIDIA Jetson platform.

    Returns:
        bool: True if running on a Jetson platform (has "tegra" in uname output), False otherwise.
    """
    try:
        uname_output = subprocess.check_output(['uname', '-a']).decode('utf-8').lower()
        return 'tegra' in uname_output
    except (subprocess.SubprocessError, UnicodeDecodeError):
        # If there's an error running the command, assume not a Jetson
        return False
