import subprocess

def get_platform_type():
    """
    Determine the platform type by checking system information.
    
    Returns:
        str: Platform type - "jetson", "mp2", or "generic"
    """
    try:
        uname_output = subprocess.check_output(['uname', '-a']).decode('utf-8').lower()
        if 'tegra' in uname_output:
            return "jetson"
        elif 'stm32mp2' in uname_output:
            return "mp2"
        else:
            return "generic"
    except (subprocess.SubprocessError, UnicodeDecodeError):
        # If there's an error running the command, assume generic platform
        return "generic"

def is_jetson():
    """
    Check if the system is running on an NVIDIA Jetson platform.
    Legacy function for backwards compatibility.
    
    Returns:
        bool: True if running on a Jetson platform, False otherwise.
    """
    return get_platform_type() == "jetson"

def is_mp2():
    """
    Check if the system is running on an STM32MP2 platform.
    
    Returns:
        bool: True if running on an STM32MP2 platform, False otherwise.
    """
    return get_platform_type() == "mp2"

def is_generic():
    """
    Check if the system is running on a generic platform (not Jetson or MP2).
    
    Returns:
        bool: True if running on a generic platform, False otherwise.
    """
    return get_platform_type() == "generic"
