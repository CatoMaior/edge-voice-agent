"""
Functions for measuring power consumption of different pipeline components.
"""

import os
import time
import threading
import subprocess
import signal
import psutil

from .utils import measure_power
from .adc_reader import using_simulation
from .constants import (
    WARMUP_WAIT_TIME, MEASUREMENT_WAIT_TIME, MEASUREMENT_DURATION,
    LLM_WARMUP_PROMPT, LLM_MEASUREMENT_PROMPT,
    TRANSCRIPTION_WARMUP_FILE, TRANSCRIPTION_MEASUREMENT_FILE, TRANSCRIPTION_FALLBACK_FILE,
    SYNTHESIS_WARMUP_TEXT, SYNTHESIS_TEMP_FILE, SYNTHESIS_TEXT_FILE, SYNTHESIS_DEFAULT_TEXT
)

# Global flags to track component status
transcription_running = False
synthesis_running = False
llm_running = False

# Global flag for simulation mode - set once at import time
is_simulation = using_simulation()

def wait_if_real_hardware(duration):
    """
    Wait for the specified duration only if not in simulation mode.

    Args:
        duration (float): Time to wait in seconds
    """
    if not is_simulation:
        time.sleep(duration)

def transcribe(wav_file):
    """
    Run transcription in a separate thread.

    Args:
        wav_file (str): Path to WAV file for transcription
    """
    global transcription_running
    try:
        from core.transcriber import Transcriber
        transcriber = Transcriber()

        print("Starting transcription...")
        # Set the flag to True once transcriber is initialized
        transcription_running = True

        try:
            result = transcriber.transcribe_from_file(wav_file)
        except Exception as e:
            print(f"Transcription error: {e}")
        transcription_running = False
    except Exception as e:
        print(f"Failed to initialize transcriber: {e}")
        transcription_running = False  # Make sure flag is False if initialization fails

def synthesize(text):
    """
    Run synthesis in a separate thread.

    Args:
        text (str): Text to synthesize
    """
    global synthesis_running
    try:
        from core.synthesizer import Synthesizer
        from core.config import Config
        synthesizer = Synthesizer(Config.SYNTHESIS.PIPER_MODEL_PATH)

        print("Starting synthesis...")
        try:
            temp_file = SYNTHESIS_TEMP_FILE
            synthesis_running = True
            result = synthesizer.save_output(text, temp_file)
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except Exception as e:
            print(f"Synthesis error: {e}")
        synthesis_running = False
    except Exception as e:
        synthesis_running = False
        print(f"Failed to initialize synthesizer: {e}")

def continuous_llm(prompt):
    """
    Run continuous LLM inference in a separate thread.

    Args:
        prompt (str): Prompt for LLM inference
    """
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

def measure_idle_power():
    """
    Measure idle power consumption.

    Returns:
        list: Power readings in watts
    """
    print("Measuring idle power consumption...")
    wait_if_real_hardware(WARMUP_WAIT_TIME)
    return measure_power(MEASUREMENT_DURATION)

def measure_llm_power():
    """
    Measure power consumption of LLM inference.

    Returns:
        list: Power readings in watts
    """
    global llm_running

    print("\nMeasuring LLM power consumption...")

    # Run warmup LLM
    try:
        import ollama
        from core.config import Config
        model_name = Config.LLM.MODEL

        print("Running LLM warmup...")
        response = ollama.chat(model=model_name, messages=[
            {"role": "user", "content": LLM_WARMUP_PROMPT}
        ])
        print("LLM warmup completed")
    except Exception as e:
        print(f"LLM warmup failed: {e}")
        return []

    # Start continuous LLM inference
    llm_running = True
    llm_thread = threading.Thread(target=continuous_llm, args=(LLM_MEASUREMENT_PROMPT,))
    llm_thread.daemon = True  # Mark as daemon so it exits when main thread exits
    llm_thread.start()

    wait_if_real_hardware(MEASUREMENT_WAIT_TIME)
    llm_readings = measure_power(MEASUREMENT_DURATION)

    # Stop LLM gracefully
    print("Stopping LLM inference...")
    llm_running = False

    # Try graceful shutdown first
    try:
        for proc in psutil.process_iter(['pid', 'cmdline']):
            cmdline = ' '.join(proc.info['cmdline'] or [])
            if 'ollama' in cmdline and 'runner' in cmdline:
                print(f"Sending SIGTERM to ollama runner process {proc.info['pid']}")
                os.kill(proc.info['pid'], signal.SIGTERM)
    except Exception as e:
        print(f"Error during graceful shutdown: {e}")
        # Fallback to more aggressive shutdown
        subprocess.run(['sudo', 'pkill', '-f', 'ollama runner'], check=False)

    llm_thread.join(timeout=5)

    return llm_readings

def measure_transcription_power():
    """
    Measure power consumption of speech transcription.

    Returns:
        list: Power readings in watts
    """
    global transcription_running

    print("\nMeasuring transcription power consumption...")

    # Run warmup transcription
    try:
        from core.transcriber import get_stats as get_trans_stats

        print("Running transcription warmup...")
        if os.path.exists(TRANSCRIPTION_WARMUP_FILE):
            result = get_trans_stats(TRANSCRIPTION_WARMUP_FILE)
            print("Transcription warmup completed")
        else:
            print("Warmup file not found, skipping warmup")
    except Exception as e:
        print(f"Transcription warmup failed: {e}")

    # Start continuous transcription
    wav_file = TRANSCRIPTION_MEASUREMENT_FILE
    if not os.path.exists(wav_file):
        print(f"Warning: {wav_file} not found, using fallback")
        wav_file = TRANSCRIPTION_FALLBACK_FILE
        if not os.path.exists(wav_file):
            print("No audio files found, using simulation for transcription")
            wait_if_real_hardware(WARMUP_WAIT_TIME)
            return measure_power(MEASUREMENT_DURATION)

    transcription_readings = []
    while len(transcription_readings) < MEASUREMENT_DURATION:
        # Reset flag before starting thread
        transcription_running = False

        # Start transcription in background thread
        transcription_thread = threading.Thread(target=transcribe, args=(wav_file,))
        transcription_thread.daemon = True
        transcription_thread.start()

        # Wait until transcription is actually running
        wait_start = time.time()
        while not transcription_running:
            time.sleep(0.1)
            if time.time() - wait_start > 10:  # Timeout after 10 seconds
                print("Timeout waiting for transcription to start")
                break

        if transcription_running:
            wait_if_real_hardware(WARMUP_WAIT_TIME)
            readings = measure_power(5)

            # Stop transcription
            transcription_running = False
            transcription_thread.join(timeout=10)
            transcription_readings.extend(readings)
        else:
            # If transcription didn't start, break out of the loop
            break

    return transcription_readings[:MEASUREMENT_DURATION]

def measure_synthesis_power():
    """
    Measure power consumption of speech synthesis.

    Returns:
        list: Power readings in watts
    """
    print("\nMeasuring synthesis power consumption...")

    # Run warmup synthesis
    try:
        from core.synthesizer import get_stats as get_synth_stats

        print("Running synthesis warmup...")
        result = get_synth_stats(SYNTHESIS_WARMUP_TEXT, SYNTHESIS_TEMP_FILE)
        if os.path.exists(SYNTHESIS_TEMP_FILE):
            os.remove(SYNTHESIS_TEMP_FILE)
        print("Synthesis warmup completed")
    except Exception as e:
        print(f"Synthesis warmup failed: {e}")

    # Read synthesis text
    try:
        with open(SYNTHESIS_TEXT_FILE, 'r') as f:
            synthesis_text = f.read()
    except FileNotFoundError:
        print(f"Warning: {SYNTHESIS_TEXT_FILE} not found, using default text")
        synthesis_text = SYNTHESIS_DEFAULT_TEXT

    # Start continuous synthesis
    synthesis_thread = threading.Thread(target=synthesize, args=(synthesis_text,))
    synthesis_thread.daemon = True
    synthesis_thread.start()

    wait_if_real_hardware(WARMUP_WAIT_TIME)
    synthesis_readings = measure_power(MEASUREMENT_DURATION)

    # Stop synthesis
    synthesis_thread.join(timeout=5)

    return synthesis_readings
