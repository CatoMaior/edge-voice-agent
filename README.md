# edge-voice-agent

An end-to-end, cloud-free conversational AI pipeline combining **speech-to-text transcription**, **local LLM reasoning**, and **text-to-speech synthesis**, designed to run entirely on edge devices.

* **Speech-to-Text (STT):** [Moonshine](https://github.com/usefulsensors/moonshine) (ONNX Runtime)
* **Local LLM Reasoning:** [Ollama](https://github.com/ollama/ollama) (default: `granite3.3:8b`)
* **Text-to-Speech (TTS):** [Piper](https://github.com/rhasspy/piper) (`en_US-amy-medium`)

The default hardware target is **NVIDIA Jetson AGX Orin**, and the codebase has also been deployed and characterized on **Raspberry Pi 5**, **STM32MP257F-EV1**, and standard Linux hosts.

## Use Cases

* **General Assistant (`general`):** Interact with the local LLM via voice or text for general Q&A.
* **Smart Thermostat Agent (`thermostat`):** Control and query household temperature settings through natural dialogue.
* **Smart Washing Machine Agent (`washing_machine`):** Configure washing cycles and receive status updates through conversational interaction.

## Architecture

![Pipeline Flowchart](flowchart.png)

## Demo Video

[Watch the demo on YouTube](https://youtu.be/jY4fCNaUwPA)

---

## Getting Started

### 1. Prerequisites

On Debian/Ubuntu-based distributions:

```bash
sudo apt update
sudo apt install -y git
```

### 2. Clone the Repository

```bash
git clone https://github.com/CatoMaior/edge-voice-agent.git
cd edge-voice-agent
```

### 3. Run the Setup Script

```bash
./setup.sh
```

`setup.sh` installs system dependencies, downloads the Piper voice model into `piper_models/`, installs Ollama and `uv`, creates the `.venv` virtual environment (automatically selecting `requirements_jetson.txt` on Jetson `tegra` platforms or `requirements.txt` otherwise), and pulls the configured Ollama model.

You can run or skip specific setup stages with `--run-parts` or `--exclude-parts` (available parts: `dependencies`, `submodules`, `piper`, `ollama-install`, `uv`, `python`, `ollama-config`). Run `./setup.sh --help` for details.

### 4. Run the Pipeline

Activate the virtual environment and start the interactive pipeline:

```bash
source .venv/bin/activate
python pipeline.py
```

All configurable parameters (audio sampling rate, VAD thresholds, Moonshine model, Ollama model and reasoning settings, Piper voice path, and available use cases) are documented in [`core/config.py`](core/config.py).

---

## Main Scripts & CLI Options

### `pipeline.py`

Runs the full interactive STT–LLM–TTS pipeline.

* `-u, --use-case {general,thermostat,washing_machine}`: select use case.
* `-m, --mode {audio,text}`: choose input type.
* `-t, --text TEXT`: text input when `--mode=text`.
* `-s, --source {file,microphone}`: audio source (when `--mode=audio`).
* `-f, --file PATH`: WAV file path (when `--source=file`).
* `--use-default-input`: use the default WAV file input for the selected use case without prompting.
* `-o, --output {save,play,both,none}`: output handling.
* `-n, --output-name FILENAME`: custom output filename (when `--output` includes `save`).
* `--use-default-output`: use default output path without prompting.
* `--log-to-console`: display detailed debug logs in the console.
* `--no-follow-up`: disable follow-up questions.
* `--save-timing-report`: save timing report to `timing_reports/` without prompting.

### `performance_test.py`

Runs standalone component benchmarks (transcription, LLM inference, and synthesis).

* `--no-transcription`: skip transcription performance tests.
* `--no-synthesis`: skip synthesis performance tests.
* `--no-llm`: skip LLM inference performance tests.
* `--save`: save results to `performance_logs/` without prompting.
* `--test-cases N`: number of test cases to run (`0` = all).

### `power_measurement.py`

Measures power consumption of individual pipeline components and idle state.

* `--no-llm`: skip LLM power measurement.
* `--no-transcription`: skip transcription power measurement.
* `--no-synthesis`: skip synthesis power measurement.
* `--no-idle`: skip idle power measurement.
* `--save`: save report to `power_logs/` without prompting.

---

## Hardware Power Measurement & Benchmark Logs

* **STM32MP257F-EV1 Power Measurement:** See [`MP2_power_measurement_guide.md`](MP2_power_measurement_guide.md) for the rail current and power measurement procedure using a Digilent Analog Discovery 3 and WaveForms.
* **Characterization Logs:** Recorded benchmark, power, and end-to-end timing outputs from tested platforms are available under `performance_logs/`, `power_logs/`, and `timing_reports/`.

---

## Publications & Citation

If you use this codebase or its benchmark methodology in your research, please cite our published papers:

1. **Cross-platform deployment and characterization of an on-device generative conversational agent**  
   Pietro Firpo, Riccardo Berta, Francesco Bellotti, Luca Lazzaroni, Matteo Fresta, Alessandro Pighetti, Aydin Abedinia, Niloofar Yoonesi, Danilo Pietro Pau  
   *Journal of Systems Architecture*, Vol. 181, 103981, 2026  
   Link: [https://doi.org/10.1016/j.sysarc.2026.103981](https://doi.org/10.1016/j.sysarc.2026.103981) ([ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1383762126002997))

   ```bibtex
   @article{firpo2026crossplatform,
     author  = {Firpo, Pietro and Berta, Riccardo and Bellotti, Francesco and Lazzaroni, Luca and Fresta, Matteo and Pighetti, Alessandro and Abedinia, Aydin and Yoonesi, Niloofar and Pau, Danilo Pietro},
     title   = {Cross-platform deployment and characterization of an on-device generative conversational agent},
     journal = {Journal of Systems Architecture},
     volume  = {181},
     pages   = {103981},
     year    = {2026},
     doi     = {10.1016/j.sysarc.2026.103981},
     url     = {https://doi.org/10.1016/j.sysarc.2026.103981}
   }
   ```

2. **Turning a Thermostat into an Agent at the Edge**  
   Pietro Firpo, Riccardo Berta, Francesco Bellotti, Danilo Pau  
   *Applications in Electronics Pervading Industry, Environment and Society (APPLEPIES 2025)*, Lecture Notes in Electrical Engineering, Vol. 1553, pp. 193–198, Springer, 2026  
   Link: [https://doi.org/10.1007/978-3-032-17174-0_26](https://doi.org/10.1007/978-3-032-17174-0_26) ([SpringerLink](https://link.springer.com/chapter/10.1007/978-3-032-17174-0_26))

   ```bibtex
   @inproceedings{firpo2026thermostat,
     author    = {Firpo, Pietro and Berta, Riccardo and Bellotti, Francesco and Pau, Danilo},
     title     = {Turning a Thermostat into an Agent at the Edge},
     booktitle = {Applications in Electronics Pervading Industry, Environment and Society (APPLEPIES 2025)},
     series    = {Lecture Notes in Electrical Engineering},
     volume    = {1553},
     pages     = {193--198},
     publisher = {Springer},
     year      = {2026},
     doi       = {10.1007/978-3-032-17174-0_26},
     url       = {https://doi.org/10.1007/978-3-032-17174-0_26}
   }
   ```
