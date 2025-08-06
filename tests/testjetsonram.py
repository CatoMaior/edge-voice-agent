from jtop import jtop # type: ignore

n_meas = 1000

with jtop() as jetson:
    measurements = 0
    while jetson.ok() and measurements < n_meas:
        # measurement = jetson.processes
        measurements += 1
        print("="*15)
        ram, gpu_ram = 0, 0
        for measurement in jetson.processes:
            if measurement[9] == "ollama":
                ram += measurement[7]
                gpu_ram += measurement[8]
            if (ram, gpu_ram) == (0, 0):
                continue
        print(f"RAM: {ram / 1000:.2f} MB", end="\t")
        print(f"GPU RAM: {gpu_ram / 1000:.2f} MB", end="\t")
        print(f"Total RAM: {(ram + gpu_ram) / 1000:.2f} MB")
