# GaN LED simulations

Sentaurus TCAD simulations of InGaN/GaN LEDs. Coursework, M.Sc. in Electronic Engineering, University of Padova, 2026/27.

![Optical power and internal quantum efficiency of the triple-quantum-well LED for SRH lifetimes of 1, 10 and 100 ns](02-triple-qw-led-optical/figures/00_LI.png)

## Results

| Study | Device | Result |
|---|---|---|
| [01](01-single-qw-led-iv/) | One In<sub>0.10</sub>Ga<sub>0.90</sub>N quantum well with a p-type AlGaN electron blocking layer, swept from 0 to 3.2 V | A p-GaN doping of 6×10<sup>19</sup> cm<sup>-3</sup> instead of 2×10<sup>19</sup> cm<sup>-3</sup> raises the current at 3.2 V 66 times, from 0.375 mA to 24.8 mA. A p-contact workfunction of 4.8 eV lowers it 19 times, and a polarization factor of 0.6 lowers it 26 times. |
| [02](02-triple-qw-led-optical/) | Three In<sub>0.15</sub>Ga<sub>0.85</sub>N quantum wells with an Al<sub>0.30</sub>Ga<sub>0.70</sub>N electron blocking layer, driven at 0.01 to 30 mA | At 30 mA the LED emits 8.8 mW, 30.5 mW and 36.1 mW for SRH lifetimes of 1 ns, 10 ns and 100 ns. The internal quantum efficiency is 11 %, 39 % and 46 %. The Al fraction of the blocking layer changes the output by less than 1 %. |

## Material parameter files

The `sdevice.par` files load `GaN.par`, `InGaN.par` and `AlGaN.par` with `#includeext`. Synopsys distributes these material files with Sentaurus under its license, so this repository does not include them. Copy them from your Sentaurus installation into the `1_simulation_inputs` folder before you run a simulation. The analysis notebooks need only the CSV files in this repository.

## License

[CC BY 4.0](LICENSE)
