# Logging

- `VoltageADCPlotter.py`: reads 60 seconds from the serial port, saves `Group_26.csv` in the current directory and opens two plotly charts.
- `Group_26.csv`: a recorded run, 937 rows, columns `Index`, `Time`, `Intensity`, `ADC Value`.
- `README.pdf`: older notes on the script, which match the script's defaults (`COM5`, 4800 baud).

The script does not write into this folder on its own, so run it from here to keep the CSV beside the sample.
Chart redrawn from the CSV: see the [main README](../README.md#a-logged-run).
