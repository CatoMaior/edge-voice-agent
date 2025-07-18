"""
Functions for reading ADC values from the Raspberry Pi PMIC.
"""

import subprocess
import random

# Global flag to track if we're using simulation
using_simulation = False

def simulate_adc_output():
    """
    Generate simulated ADC output for testing on platforms without PMIC access.

    Returns:
        list: Simulated lines from ADC output
    """
    simulated_output = """
    3V7_WL_SW_A current(0)={:.8f}A
    3V3_SYS_A current(1)={:.8f}A
    1V8_SYS_A current(2)={:.8f}A
    DDR_VDD2_A current(3)={:.8f}A
    DDR_VDDQ_A current(4)={:.8f}A
    1V1_SYS_A current(5)={:.8f}A
    0V8_SW_A current(6)={:.8f}A
    VDD_CORE_A current(7)={:.8f}A
    3V3_DAC_A current(17)={:.8f}A
    3V3_ADC_A current(18)={:.8f}A
    0V8_AON_A current(16)={:.8f}A
    HDMI_A current(22)={:.8f}A
    3V7_WL_SW_V volt(8)={:.8f}V
    3V3_SYS_V volt(9)={:.8f}V
    1V8_SYS_V volt(10)={:.8f}V
    DDR_VDD2_V volt(11)={:.8f}V
    DDR_VDDQ_V volt(12)={:.8f}V
    1V1_SYS_V volt(13)={:.8f}V
    0V8_SW_V volt(14)={:.8f}V
    VDD_CORE_V volt(15)={:.8f}V
    3V3_DAC_V volt(20)={:.8f}V
    3V3_ADC_V volt(21)={:.8f}V
    0V8_AON_V volt(19)={:.8f}V
    HDMI_V volt(23)={:.8f}V
    EXT5V_V volt(24)={:.8f}V
    BATT_V volt(25)={:.8f}V
    """.format(
        random.uniform(0.05, 0.1), random.uniform(0.05, 0.1), random.uniform(0.1, 0.15), random.uniform(0.005, 0.01),
        random.uniform(0.0, 0.001), random.uniform(0.18, 0.2), random.uniform(0.3, 0.35), random.uniform(1.0, 1.1),
        random.uniform(0.0, 0.001), random.uniform(0.0, 0.001), random.uniform(0.005, 0.01), random.uniform(0.01, 0.02),
        random.uniform(3.7, 3.8), random.uniform(3.3, 3.4), random.uniform(1.8, 1.9), random.uniform(1.1, 1.2),
        random.uniform(0.6, 0.7), random.uniform(1.1, 1.2), random.uniform(0.8, 0.9), random.uniform(0.7, 0.8),
        random.uniform(3.3, 3.4), random.uniform(3.3, 3.4), random.uniform(0.7, 0.8), random.uniform(5.2, 5.3),
        random.uniform(5.1, 5.2), 0.0
    )
    return simulated_output.splitlines()

def read_adc():
    """
    Read the ADC values from the Raspberry Pi PMIC.
    Falls back to simulation if PMIC access is not available.

    Returns:
        list: Lines from ADC output
    """
    global using_simulation
    try:
        result = subprocess.run(['vcgencmd', 'pmic_read_adc'],
                                capture_output=True, text=True, check=True)
        return result.stdout.splitlines()
    except (FileNotFoundError, subprocess.CalledProcessError, PermissionError):
        if not using_simulation:
            print("vcgencmd not available or cannot be executed, using simulated ADC output.")
            using_simulation = True
        return simulate_adc_output()

def parse_currents(lines):
    """
    Parse current values from ADC output.

    Args:
        lines (list): Lines from ADC output

    Returns:
        list: Current values in amperes
    """
    currents = []
    for line in lines:
        if 'current' in line:
            value = line.split('=')[-1].strip().replace('A', '')
            currents.append(float(value))
    return currents

def parse_voltage(lines):
    """
    Parse voltage values from ADC output.

    Args:
        lines (list): Lines from ADC output

    Returns:
        list: Voltage values in volts
    """
    tensions = []
    for line in lines:
        if 'volt' in line:
            value = line.split('=')[-1].strip().replace('V', '')
            tensions.append(float(value))
    return tensions
