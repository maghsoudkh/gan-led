# GaN LED simulations in Sentaurus TCAD

Two Synopsys Sentaurus TCAD studies of InGaN/GaN light-emitting diodes, from the Optoelectronics course of the M.Sc. in Electronic Engineering, University of Padova, academic year 2026/2027.

The first study changes five design parameters of a single-quantum-well LED, one at a time, and compares the I-V curves. The second computes the light output and the internal quantum efficiency of a three-well LED for three Shockley-Read-Hall lifetimes.

![Optical power and internal quantum efficiency of the triple-quantum-well LED for SRH lifetimes of 1, 10 and 100 ns](02-triple-qw-led-optical/figures/00_LI.png)

## Main results

| Study | Device | Result |
|---|---|---|
| [01](01-single-qw-led-iv/) | One In<sub>0.10</sub>Ga<sub>0.90</sub>N quantum well with a p-type AlGaN electron blocking layer, swept from 0 to 3.2 V | A p-GaN doping of 6×10<sup>19</sup> cm<sup>-3</sup> instead of 2×10<sup>19</sup> cm<sup>-3</sup> raises the current at 3.2 V 66 times, from 0.375 mA to 24.8 mA. A p-contact workfunction of 4.8 eV lowers it 19 times, and a polarization factor of 0.6 lowers it 26 times. |
| [02](02-triple-qw-led-optical/) | Three In<sub>0.15</sub>Ga<sub>0.85</sub>N quantum wells with an Al<sub>0.30</sub>Ga<sub>0.70</sub>N electron blocking layer, driven at 0.01 to 30 mA | At 30 mA the LED emits 8.8 mW, 30.5 mW and 36.1 mW for SRH lifetimes of 1 ns, 10 ns and 100 ns. The internal quantum efficiency is 11 %, 39 % and 46 %. The Al fraction of the blocking layer changes the output by less than 1 %. |

## Methods

- Sentaurus Structure Editor for the layer stack, doping and mesh.
- Sentaurus Device drift-diffusion simulations with polarization charge at the heterointerfaces, SRH and radiative recombination, and an external circuit with a series and a shunt resistor.
- Sentaurus Workbench sweeps that change one parameter at a time from a reference device.
- Band diagrams, carrier densities and recombination profiles exported from Sentaurus Visual as CSV files.
- Python with NumPy, pandas and Matplotlib for the analysis and the figures. The optical power is the radiative recombination rate integrated over the quantum wells, multiplied by the 0.1 cm × 0.1 cm device area and the 2.6 eV photon energy.

## Repository layout

```
01-single-qw-led-iv/        I-V study of the single-quantum-well LED
02-triple-qw-led-optical/   Light output and efficiency of the triple-quantum-well LED
```

Each folder has the Sentaurus input files, the exported data, the analysis notebook, the figures and a PDF with all the plots.

## Material parameter files

The `sdevice.par` files load `GaN.par`, `InGaN.par` and `AlGaN.par` with `#includeext`. Synopsys distributes these material files with Sentaurus under its license, so this repository does not include them. Copy them from your Sentaurus installation into the `1_simulation_inputs` folder before you run a simulation. The analysis notebooks need only the CSV files in this repository.

## License

[CC BY 4.0](LICENSE)
