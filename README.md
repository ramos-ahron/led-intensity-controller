<div align="center">

# LED intensity controller

A PIC24F16KA101 firmware that sets LED brightness from a potentiometer with software PWM, blinks it on demand, and streams intensity and ADC readings to a PC for plotting.

![Language](https://img.shields.io/badge/firmware-C%20(XC16)-blue)
![MCU](https://img.shields.io/badge/MCU-PIC24F16KA101-informational)
![Logger](https://img.shields.io/badge/logger-Python-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

[Overview](#how-it-works) · [Results](#a-logged-run) · [Method](#method) · [Reproduce](#reproduce-it) · [Layout](#repository-layout)

<img src="docs/diagrams/overview.svg" alt="A potentiometer and three push buttons feed the PIC24F16KA101, which drives an LED and sends data over UART to a Python logger." width="860">

</div>

## Highlights

- One potentiometer sets LED brightness through a 10-bit ADC reading scaled to a 50-tick software PWM period.
- Three push buttons drive a six-state machine: off and on (PB1), blinking (PB2) and UART logging (PB3).
- Button presses and PWM timing run from interrupts, and the off state idles the CPU in `delay_ms()`.
- A Python script records 60 seconds of duty cycle and ADC values, writes a CSV and opens two interactive plots.
- The repository includes one recorded run of 937 samples.

## Table of contents

- [How it works](#how-it-works)
- [A logged run](#a-logged-run)
- [Method](#method)
- [Limitations](#limitations)
- [Reproduce it](#reproduce-it)
- [Repository layout](#repository-layout)
- [Authors](#authors)
- [License](#license)

## How it works

The firmware is a finite state machine with six states, switched by three buttons.
PB1 toggles between off and on.
PB2 toggles blinking in whichever mode is active.
PB3 starts and stops UART logging while the system is on.

<p align="center">
<img src="docs/diagrams/state-machine.svg" alt="State machine with six states: OFF MODE, OFF BLINK, ON MODE, ON BLINK, TRANSMIT UART ON and TRANSMIT UART BLINK, connected by PB1, PB2 and PB3 transitions." width="860">
</p>

The diagram shows every transition in `handleStateTransition()` in [src/main.c](src/main.c).
In the off-blink state the LED blinks at full intensity, because `updateBrightness(pwmControl.period)` overrides the ADC.
In all other blinking states the blink brightness comes from the potentiometer.

### Brightness path

<p align="center">
<img src="docs/diagrams/brightness-chain.svg" alt="Five steps: read the ADC, scale to a 0 to 50 duty cycle, gate with the blink timer, compare with a Timer1 counter to drive the LED, and report duty percent over UART." width="860">
</p>

The ADC reading (0 to 1023) is scaled to a duty cycle of 0 to 50 ticks.
Timer1 runs a counter from 0 to 49 and the LED is on while the counter is below the duty cycle.
Timer2 toggles the blink state every 500 ms, which sets the duty cycle to zero during the off phase.
The value sent over UART is the duty cycle times 100 divided by 50, so it moves in steps of 2.

<details>
<summary><b>Pin and peripheral map</b></summary>
<br>

| Function | Pin | Source |
| --- | --- | --- |
| PB1, on and off | RA2 | [src/main.c](src/main.c) |
| PB2, blink | RB4 | [src/main.c](src/main.c) |
| PB3, UART logging | RA4 | [src/main.c](src/main.c) |
| LED | RB8 | [src/IOs.c](src/IOs.c) |
| Potentiometer | AN5 (RA3) | [src/ADC.c](src/ADC.c) |
| Clock | 500 kHz, set by `newClk(500)` | [src/main.c](src/main.c) |

Buttons use internal pull-ups and change-notification interrupts.
A press is a falling then rising edge, detected in `IOcheck()`.

</details>

## A logged run

The sample file [log/Group_26.csv](log/Group_26.csv) holds one 60 second recording of 937 samples, about one every 64 ms (median).
Intensity ranges from 0 to 100 percent and the ADC from 0 to 1023.

<p align="center">
<img src="docs/diagrams/logged-run.svg" alt="Two line charts over 60 seconds. The ADC reading rises to 1023, falls to about 400, 100 and 300 and rises again. LED intensity follows it, with rapid drops to zero during two blinking periods." width="860">
</p>

The left chart is the potentiometer position and the right chart is what the LED was told to do.
Both are redrawn from the CSV by [docs/diagrams/build_diagrams.py](docs/diagrams/build_diagrams.py).
The repeated drops to zero on the right are the blink phases: 240 of the 937 samples have intensity 0 while the ADC is non-zero.
Every other sample satisfies intensity = 2 × floor(ADC × 50 / 1023), which matches the scaling in the firmware.
The recording does not say which button presses produced which segment, so the blink periods are inferred from the pattern.

## Method

| Item | Value |
| --- | --- |
| Microcontroller | PIC24F16KA101 |
| Toolchain | XC16 through [src/Makefile](src/Makefile) |
| Clock | 500 kHz |
| PWM | Software, Timer1 interrupt, period 50 ticks |
| Blink | Timer2, 500 ms toggle |
| ADC | AN5, 10 bit, one conversion per update |
| UART | 4800 baud in the logger script |
| Log line | `<duty percent> <adc>` per line, then CSV columns `Index`, `Time`, `Intensity`, `ADC Value` |

The logger reads the serial port for 60 seconds, drops the first and last line, and saves `Group_26.csv` in the current directory.

## Limitations

| Limitation | Detail |
| --- | --- |
| Software PWM | Resolution is 50 steps, so intensity moves in 2 percent steps. |
| Hardware | The repository has no schematic or photos, so the wiring is known only from the source. |
| Timing | Sample spacing in the CSV comes from the PC clock on arrival, not from the microcontroller. |
| Logging | Data is only sent in the two TRANSMIT UART states. |

## Reproduce it

> [!IMPORTANT]
> The repository holds source files and a Makefile only.
> It has no MPLAB X project files, so the build below needs a working XC16 installation and device support, which were not tried here.

Build the firmware from the `src` folder:

```sh
cd src
make
```

Install the logger dependencies and record a run (edit `port` in the script first, it defaults to `COM5`):

```sh
pip install pyserial pandas plotly
python log/VoltageADCPlotter.py
```

Press PB3 on the board once the script is running.
These commands were not run while writing this README, because they need the board and toolchain.

## Repository layout

```text
src/    firmware: main.c (state machine, interrupts), PWM, ADC, UART2, IOs, timers, clock
log/    VoltageADCPlotter.py, Group_26.csv sample run, README.pdf for the script
docs/   diagrams and the script that rebuilds them from the CSV
```

See [src/README.md](src/README.md) and [log/README.md](log/README.md) for details.

## Authors

| Name | Role |
| --- | --- |
| Ahron Ramos | Author |
| Adrian Co | Author |
| Zaira Ramji | Author |

Source headers credit all three, and the project was made for Fall 2024 at the University of Calgary.
Individual contributions are not recorded in the repository.

## License

MIT, see [LICENSE](LICENSE).
Copyright 2024 Ahron Ramos.
