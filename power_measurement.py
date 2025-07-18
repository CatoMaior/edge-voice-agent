import subprocess
import time
import math
import sys
import os
import statistics


def read_adc():
    result = subprocess.run(['vcgencmd', 'pmic_read_adc'],
                            capture_output=True, text=True)
    return result.stdout.splitlines()


def parse_currents(lines):
    currents = []
    for line in lines:
        if 'current' in line:
            value = line.split('=')[-1].strip().replace('A', '')
            currents.append(float(value))
    return currents


def parse_voltage(lines):
    tensions = []
    for line in lines:
        if 'volt' in line:
            value = line.split('=')[-1].strip().replace('V', '')
            tensions.append(float(value))
    return tensions


def measure_power(seconds):
    power_readings = []
    for _ in range(seconds):
        time.sleep(1)
        lines = read_adc()
        currents = parse_currents(lines)
        voltages = parse_voltage(lines)

        power = sum(v * i for v, i in zip(voltages, currents))
        power_readings.append(power)
    return power_readings


def calculate_statistics(readings):
    if not readings:
        return {}
    return {
        'min': min(readings),
        'max': max(readings),
        'avg': statistics.mean(readings),
        'std_dev': statistics.stdev(readings) if len(readings) > 1 else 0
    }


def run_transcription(wav_file):
    return subprocess.Popen(['python3', 'pipeline.py', '--transcribe', wav_file], stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def run_synthesis(text):
    return subprocess.Popen(['python3', 'pipeline.py', '--synthesize', text], stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def run_llm(prompt):
    return subprocess.Popen(['python3', 'pipeline.py', '--llm', prompt], stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def main(save_report):
    report = {}

    # Task 1: Idle power measurement
    print("Measuring idle power consumption...")
    time.sleep(3)
    idle_readings = measure_power(20)
    report['idle'] = calculate_statistics(idle_readings)
    print("Idle power readings:", idle_readings)

    # Task 2: Transcription power measurement
    print("Measuring transcription power consumption...")
    transcription_file = "power_meausurement_assets/long.wav"
    transcription_process = run_transcription(transcription_file)
    time.sleep(3)

    transcription_readings = []
    while len(transcription_readings) < 20:
        readings = measure_power(20)
        transcription_readings.extend(readings[:-2])
        transcription_process.terminate()
        transcription_process = run_transcription(transcription_file)
        time.sleep(3)

    transcription_process.kill()
    report['transcription'] = calculate_statistics(transcription_readings[:20])
    print("Transcription power readings:", transcription_readings[:20])

    # Task 3: Synthesis power measurement
    print("Measuring synthesis power consumption...")
    synthesis_text_file = "power_meausurement_assets/textpower.txt"
    with open(synthesis_text_file, 'r') as f:
        synthesis_text = f.read()

    synthesis_process = run_synthesis(synthesis_text)
    time.sleep(3)
    synthesis_readings = measure_power(20)
    synthesis_process.kill()
    report['synthesis'] = calculate_statistics(synthesis_readings)
    print("Synthesis power readings:", synthesis_readings)

    # Task 4: LLM power measurement
    print("Measuring LLM power consumption...")
    llm_prompt = "Generate the longest story you can"
    llm_process = run_llm(llm_prompt)
    time.sleep(10)
    llm_readings = measure_power(20)
    llm_process.kill()
    report['llm'] = calculate_statistics(llm_readings)
    print("LLM power readings:", llm_readings)

    # Report generation
    print("\nPower Consumption Report:")
    for component, stats in report.items():
        print(f"{component.capitalize()} - Min: {stats['min']:.3f} W, Max: {stats['max']:.3f} W, Avg: {stats['avg']:.3f} W, Std Dev: {stats['std_dev']:.3f} W")

    if save_report is None:
        save_report = input("Do you want to save the report? (Y/n): ").strip().lower() in ['y', 'yes', '']

    if save_report:
        with open("power_report.txt", 'w') as f:
            for component, stats in report.items():
                f.write(f"{component.capitalize()} - Min: {stats['min']:.3f} W, Max: {stats['max']:.3f} W, Avg: {stats['avg']:.3f} W, Std Dev: {stats['std_dev']:.3f} W\n")
        print("Report saved to power_report.txt")


if __name__ == '__main__':
    save_option = None
    if len(sys.argv) >= 2:
        save_option = sys.argv[1].lower() in ['--save', '-s']
    main(save_option)
