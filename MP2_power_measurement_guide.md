# STM32MP257F‑EV1 — Rail Current & Power Measurement Guide (with Analog Discovery 3)

This guide explains how to measure the **average current** and **power** of the main power domains on the STM32MP257F‑EV1 using a Digilent **Analog Discovery 3** (AD3) and the **WaveForms** software.

---

## 1. Equipment

- STM32MP257F‑EV1 evaluation board (reachable over the network with a known IP, or locally with USB keyboard/mouse and a monitor).
- Digilent **Analog Discovery 3**.
- **WaveForms** installed on the PC.

---

## 2. Board preparation

Remove the 0‑Ω links indicated below so that the onboard shunt resistors are in the current path: **R35, R36, R39, R45, R47, R53**.

![Locations of the jumpers to remove](mp2_pm_img/shunts.png)

---

## 3. Power rails and test header

The board exposes the six power domains on the **PWR meas** header. You will use it to pick up the rail voltages.

![Power measurement header: rails and GND](mp2_pm_img/testpin.png)

The nominal shunt values and nominal rail voltages are:

| Domain | R_shunt (Ω) | V_domain (V) |
|:------:|:-----------:|:-------:|
| CPU    | 0.100       | 0.80 |
| CORE   | 0.033       | 0.82 |
| GPU    | 0.033       | 0.80 |
| VDDIO  | 0.330       | 3.30 |
| 1V8    | 0.330       | 1.80 |
| DDR    | 0.100       | 1.20 |

> You will take measurements in **three rounds** (two channels available × six domains). For each round, probe two **shunt drops** on two different domains.

---

## 4. Fix CPU frequency

To minimize variability due to DVFS, you can fix the CPU frequency at 1.5 GHz on the board:

```bash
cd /sys/devices/system/cpu/cpu0/cpufreq/
echo 1500000 > scaling_min_freq
echo 1500000 > scaling_max_freq
```

---

## 5. Connections

- **CH1 (1±)**: differential across the shunt of the domain under test (observe polarity so the average is positive).
- **CH2 (2±)**: rail voltage referred to **GND** on the PWR meas header (2‑ is GND, 2+ is the selected rail).

> If you prefer, you can measure two shunts at once by using CH1 and CH2 both differentially across two different shunts and repeat a second pass for the corresponding rail voltages.

---

## 6. WaveForms setup

1. Launch WaveForms and open **Scope**.  
   ![Open Scope](mp2_pm_img/scope.png)

2. Make sure **both channels are enabled** and set small ranges around zero (millivolt scale for shunts).  
   ![Enable and range channels](mp2_pm_img/channels.png)

3. By using the mouse wheel set the **time base** so that you can see a few seconds of activity and switch **Mode** to **Record**.  
   ![Record settings](mp2_pm_img/measurements1.png)

4. Click the **Config** button on the top left of the screen and configure e.g. **10 M samples @ 1 MHz for 10 s**, then press **Start**.  
   ![Record mode and time base](mp2_pm_img/config.png)

5. Press the **X** button twice to create two **X cursors** to define the averaging window and drag them to the intended places.
   ![Cursors X1–X2](mp2_pm_img/cursors.png)

6. Open the **Measurements** pane, press **Add**, choose **Defined Measurements > Channel1 > Vertical > Average**, set **Extent = Cursors**, select the two cursors and repeat the same procedure form Channel 2.  
   ![Add measurements](mp2_pm_img/measurements2.png)

7. Read the **Average** values for CH1 and CH2 in the right panel.  
   ![Average values example](mp2_pm_img/average.png)

---

## 7. Calculations

For each domain:

- Let **V_shunt** be the average drop on the shunt (from CH1 or CH2 depending on your wiring).
- Let **V_domain** be the domain voltage (from the table above).

Compute

$$ I_\text{domain} = \frac{V_\text{shunt}}{R_\text{shunt}} \qquad
P_\text{domain} = V_\text{domain} \cdot I_\text{domain}. $$

> Example: if you read *V_shunt = 7.29 mV* on a 0.100 Ω shunt, then *I_domain ≈ 72.9 mA*. With *V_domain = 0.80 V*, *P_domain ≈ 58 mW*.

Finally, **sum the six domain powers** to obtain the board total.

---

## 8. References

- [STM32MP257F‑EV1 User Manual (UM3359)](https://www.st.com/resource/en/user_manual/um3359-evaluation-board-with-stm32mp257f-mpu-stmicroelectronics.pdf)
- [ST application note on measuring power on STM32MP2](https://www.st.com/resource/en/application_note/an5730-guidelines-for-measuring-the-system-power-consumption-on-the-stm32mp25x-line-mpus-stmicroelectronics.pdf)

