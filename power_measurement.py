import subprocess
import time
import math
import sys
import os
import statistics
import random
import threading

# Global flag to track if we're using simulation
using_simulation = False

def simulate_adc_output():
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
    global using_simulation
    power_readings = []
    for _ in range(seconds):
        if not using_simulation:
            time.sleep(1)
        lines = read_adc()
        currents = parse_currents(lines)
        voltages = parse_voltage(lines)

        power = sum(v * i for v, i in zip(voltages, currents))
        power_readings.append(power)
        if using_simulation:
            print(f"Power measurement: {power:.3f} W")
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

# Global variables to control continuous operations
transcription_running = False
synthesis_running = False
llm_running = False

def continuous_transcription(wav_file):
    """Run continuous transcription in a separate thread"""
    global transcription_running
    try:
        from core.transcriber import Transcriber
        transcriber = Transcriber()

        print("Starting continuous transcription...")
        # Set the flag to True once transcriber is initialized
        transcription_running = True

        while transcription_running:
            try:
                result = transcriber.transcribe_from_file(wav_file)
            except Exception as e:
                print(f"Transcription error: {e}")
            transcription_running = False
    except Exception as e:
        print(f"Failed to initialize transcriber: {e}")
        transcription_running = False  # Make sure flag is False if initialization fails

def continuous_synthesis(text):
    """Run continuous synthesis in a separate thread"""
    global synthesis_running
    try:
        from core.synthesizer import Synthesizer
        from core.config import Config
        synthesizer = Synthesizer(Config.SYNTHESIS.PIPER_MODEL_PATH)

        print("Starting continuous synthesis...")
        counter = 0
        while synthesis_running:
            try:
                temp_file = f"/tmp/power_synthesis_{counter}.wav"
                result = synthesizer.save_output(text, temp_file)
                # Clean up the file to save space
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                counter += 1
                time.sleep(0.1)  # Small delay between syntheses
            except Exception as e:
                print(f"Synthesis error: {e}")
                time.sleep(1)
    except Exception as e:
        print(f"Failed to initialize synthesizer: {e}")

def continuous_llm(prompt):
    """Run continuous LLM inference in a separate thread"""
    global llm_running
    try:
        import ollama
        from core.config import Config
        model_name = Config.LLM.MODEL

        print("Starting continuous LLM inference...")
        while llm_running:
            try:
                response = ollama.chat(model=model_name, messages=[
                    {"role": "user", "content": prompt}
                ])
                time.sleep(0.5)  # Small delay between inferences
            except Exception as e:
                print(f"LLM error: {e}")
                time.sleep(2)
    except Exception as e:
        print(f"Failed to initialize LLM: {e}")

def main(save_report):
    global transcription_running, synthesis_running, llm_running
    report = {}

    # Task 1: Idle power measurement
    print("Measuring idle power consumption...")
    time.sleep(3)
    idle_readings = measure_power(20)
    report['idle'] = calculate_statistics(idle_readings)
    print(f"Idle power readings (sample): {idle_readings[:5]}...")

    # Task 2: Transcription power measurement
    print("\nMeasuring transcription power consumption...")

    # Run warmup transcription
    try:
        from core.transcriber import get_stats as get_trans_stats
        print("Running transcription warmup...")
        warmup_file = "wav_performance_tests/dry_run.wav"
        if os.path.exists(warmup_file):
            result = get_trans_stats(warmup_file)
            print("Transcription warmup completed")
        else:
            print("Warmup file not found, skipping warmup")
    except Exception as e:
        print(f"Transcription warmup failed: {e}")

    # Start continuous transcription
    wav_file = "power_measurement_assets/long.wav"
    if not os.path.exists(wav_file):
        print(f"Warning: {wav_file} not found, using fallback")
        wav_file = "wav_performance_tests/dry_run.wav"
        if not os.path.exists(wav_file):
            print("No audio files found, using simulation for transcription")
            time.sleep(3)
            transcription_readings = measure_power(20)
        else:
            transcription_readings = []
    else:
        transcription_readings = []

    if os.path.exists(wav_file) and len(transcription_readings) == 0:
        while len(transcription_readings) < 20:
            # Reset flag before starting thread
            transcription_running = False

            # Start transcription in background thread
            transcription_thread = threading.Thread(target=continuous_transcription, args=(wav_file,))
            transcription_thread.start()

            # Wait until transcription is actually running
            wait_start = time.time()
            while not transcription_running:
                time.sleep(0.1)
                if time.time() - wait_start > 10:  # Timeout after 10 seconds
                    print("Timeout waiting for transcription to start")
                    break

            if transcription_running:
                time.sleep(3)  # Wait 3 seconds after starting
                readings = measure_power(min(20, 20 - len(transcription_readings)))

                # Stop transcription
                transcription_running = False
                transcription_thread.join(timeout=5)

                # Discard last 2 measurements as requested
                if len(readings) > 2:
                    transcription_readings.extend(readings[:-2])
                else:
                    transcription_readings.extend(readings)
            else:
                # If transcription didn't start, break out of the loop
                break

    report['transcription'] = calculate_statistics(transcription_readings[:20])
    print(f"Transcription power readings (sample): {transcription_readings[:5]}...")

    # Task 3: Synthesis power measurement
    print("\nMeasuring synthesis power consumption...")

    # Run warmup synthesis
    try:
        from core.synthesizer import get_stats as get_synth_stats
        print("Running synthesis warmup...")
        result = get_synth_stats("This is a warmup", "/tmp/warmup_power.wav")
        if os.path.exists("/tmp/warmup_power.wav"):
            os.remove("/tmp/warmup_power.wav")
        print("Synthesis warmup completed")
    except Exception as e:
        print(f"Synthesis warmup failed: {e}")

    # Read synthesis text
    synthesis_text_file = "power_measurement_assets/textpower.txt"
    try:
        with open(synthesis_text_file, 'r') as f:
            synthesis_text = f.read()
    except FileNotFoundError:
        print(f"Warning: {synthesis_text_file} not found, using default text")
        synthesis_text = "This is a test text for speech synthesis power measurement. The quality of a speech synthesizer is judged by its similarity to the human voice and by its ability to be understood clearly."

    # Start continuous synthesis
    synthesis_running = True
    synthesis_thread = threading.Thread(target=continuous_synthesis, args=(synthesis_text,))
    synthesis_thread.start()

    time.sleep(3)  # Wait 3 seconds after starting
    synthesis_readings = measure_power(20)

    # Stop synthesis
    synthesis_running = False
    synthesis_thread.join(timeout=5)

    report['synthesis'] = calculate_statistics(synthesis_readings)
    print(f"Synthesis power readings (sample): {synthesis_readings[:5]}...")

    # Task 4: LLM power measurement
    print("\nMeasuring LLM power consumption...")

    # Run warmup LLM
    try:
        import ollama
        from core.config import Config
        model_name = Config.LLM.MODEL
        print("Running LLM warmup...")
        response = ollama.chat(model=model_name, messages=[
            {"role": "user", "content": "What's after 1? No explanation just answer"}
        ])
        print("LLM warmup completed")
    except Exception as e:
        print(f"LLM warmup failed: {e}")

    # Start continuous LLM inference
    llm_prompt = "Generate the longest story you can"
    llm_running = True
    llm_thread = threading.Thread(target=continuous_llm, args=(llm_prompt,))
    llm_thread.start()

    time.sleep(10)  # Wait 10 seconds after starting
    llm_readings = measure_power(20)

    # Stop LLM
    llm_running = False
    llm_thread.join(timeout=5)

    report['llm'] = calculate_statistics(llm_readings)
    print(f"LLM power readings (sample): {llm_readings[:5]}...")

    # Report generation
    print("\nPower Consumption Report:")
    for component, stats in report.items():
        print(f"{component.capitalize()} - Min: {stats['min']:.3f} W, Max: {stats['max']:.3f} W, Avg: {stats['avg']:.3f} W, Std Dev: {stats['std_dev']:.3f} W")

    if save_report is None:
        save_report = input("Do you want to save the report? (Y/n): ").strip().lower() in ['y', 'yes', '']

    if save_report:
        with open("power_report.txt", 'w') as f:
            f.write("Power Consumption Report\n")
            f.write("========================\n\n")
            for component, stats in report.items():
                f.write(f"{component.capitalize()}:\n")
                f.write(f"  Min: {stats['min']:.3f} W\n")
                f.write(f"  Max: {stats['max']:.3f} W\n")
                f.write(f"  Avg: {stats['avg']:.3f} W\n")
                f.write(f"  Std Dev: {stats['std_dev']:.3f} W\n\n")
        print("Report saved to power_report.txt")

if __name__ == '__main__':
    save_option = None
    if len(sys.argv) >= 2:
        save_option = sys.argv[1].lower() in ['--save', '-s']
    main(save_option)
