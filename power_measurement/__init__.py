"""
Power Measurement Package
========================

This package contains modules for measuring power consumption of different
pipeline components on Raspberry Pi hardware using the PMIC ADC interface.

Modules:
    - adc_reader: Functions for reading and parsing ADC values
    - constants: Configuration values and constants
    - utils: Utility functions for power measurements
    - component_tests: Component-specific test implementations
    - report: Report generation functionality
"""

from .adc_reader import read_adc, simulate_adc_output
from .utils import measure_power, calculate_statistics
from .component_tests import measure_llm_power, measure_transcription_power, measure_synthesis_power, measure_idle_power
from .report import generate_report_string, save_power_report

__all__ = [
    'read_adc', 'simulate_adc_output',
    'measure_power', 'calculate_statistics',
    'measure_llm_power', 'measure_transcription_power', 'measure_synthesis_power', 'measure_idle_power',
    'generate_report_string', 'save_power_report'
]
