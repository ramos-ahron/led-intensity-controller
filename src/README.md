# Firmware

C source for the PIC24F16KA101, built with XC16 through the Makefile in this folder.

- `main.c`: configuration bits, `init()`, the state machine in `handleStateTransition()` and the Timer1, Timer2, Timer3 and change-notification interrupts.
- `stateMachine.h`: the `state_t` enum and the global `systemState` (there is no `stateMachine.c`).
- `PWM.c`, `PWM.h`: brightness scaling, blink control and `transmitVoltageADC()`.
- `ADC.c`, `ADC.h`: AN5 conversion.
- `IOs.c`, `IOs.h`: LED pin, button inputs and edge detection.
- `UART2.c`, `UART2.h`: serial output.
- `timeDelay.c`, `timeDelay.h`, `clkChange.c`, `clkChange.h`: timers, delay and clock switching.

Pins and the state diagram are in the [main README](../README.md).
