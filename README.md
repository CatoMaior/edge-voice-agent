# Pipeline Project

This repository contains an interactive pipeline for **speech-to-text transcription**, **local LLM reasoning**, and **speech synthesis**, designed to run entirely on edge devices without cloud dependencies.
Audio transcription is performed with [Moonshine](https://github.com/usefulsensors/moonshine), LLM interaction is handled through [Ollama](https://github.com/ollama/ollama), and speech synthesis is provided by [Piper](https://github.com/rhasspy/piper).
The default hardware target is **NVIDIA Jetson Orin AGX**, but the codebase should work on other platforms with minimal modifications.

Use cases include:

* **General Q&A**: interact with the LLM using either voice or text.
* **Thermostat agent**: control and query household temperature settings through natural dialogue.
* **Washing machine agent**: configure washing cycles and receive status updates through conversational interaction.

Here is a flowchart of the pipeline:
![Pipeline Flowchart](flowchart.png)

---

## Demo Video

A demo video showcasing the pipeline in action will be added here:
[Watch the demo](https://youtu.be/jY4fCNaUwPA)

---

## Usage Instructions

### 1. Install dependencies

On Debian-based distributions:

```bash
sudo apt update
sudo apt install git
```

### 2. Clone the Repository

```bash
git clone git@github.com:CatoMaior/pipeline.git
cd pipeline
```

### 3. Run setup script

```bash
./setup.sh
```

### 4. Run the Pipeline

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Start the main pipeline script:

```bash
python pipeline.py
```

You can customize the pipeline by modifying parameters in `core/config.py`.

---

## Main Files and Command-Line Options

### `pipeline.py`

Runs the full interactive pipeline.

**Options:**

* `-u, --use-case {general,thermostat,washing_machine}`: select use case.
* `-m, --mode {audio,text}`: choose input type.
* `-t, --text TEXT`: text input when `--mode=text`.
* `-s, --source {file,microphone}`: audio source.
* `-f, --file PATH`: WAV file path (when `--source=file`).
* `--use-default-input`: use default WAV file input.
* `-o, --output {save,play,both,none}`: output handling.
* `-n, --output-name FILENAME`: custom output filename.
* `--use-default-output`: use default output path.
* `--log-to-console`: show debug logs.
* `--no-follow-up`: disable follow-up interactions.
* `--save-timing-report`: save timing report automatically.

---

### `performance_test.py`

Runs performance tests for pipeline components.

**Options:**

* `--no-transcription`: skip transcription tests.
* `--no-synthesis`: skip synthesis tests.
* `--no-llm`: skip LLM inference tests.
* `--save`: save results to file.
* `--test-cases N`: number of test cases (0 = all).

---

### `power_measurement.py`

Measures power consumption of individual components.

**Options:**

* `--no-llm`: skip LLM power measurement.
* `--no-transcription`: skip transcription measurement.
* `--no-synthesis`: skip synthesis measurement.
* `--no-idle`: skip idle measurement.
* `--save`: save report to file.

---

## Notes

* The repository is designed for **local execution**: transcription, reasoning, and synthesis all run on-device.
* Default deployment is tested on **NVIDIA Jetson Orin AGX**, but portability to other Linux-based platforms is straightforward.
* All configuration parameters are documented in `core/config.py`.