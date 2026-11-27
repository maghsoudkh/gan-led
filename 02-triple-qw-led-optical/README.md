# Triple-quantum-well GaN LED: light output and efficiency

A Sentaurus TCAD model of an LED with three In<sub>0.15</sub>Ga<sub>0.85</sub>N quantum wells and an Al<sub>0.30</sub>Ga<sub>0.70</sub>N electron blocking layer (EBL). The drive current goes from 0.01 mA to 30 mA. The study computes the optical power and the internal quantum efficiency (IQE) for three Shockley-Read-Hall (SRH) lifetimes, then tests the effect of the EBL Al fraction and the n-GaN doping.

![Optical power and IQE against current for SRH lifetimes of 1, 10 and 100 ns](figures/00_LI.png)

## Method

The optical power is the radiative recombination rate integrated over the three quantum wells, multiplied by the 0.1 cm × 0.1 cm device area and the 2.6 eV photon energy. The IQE is the photon flux divided by the electron flux, (P / E<sub>ph</sub>) / (I / q).

| Run | SRH lifetime | Parameter changed |
|---|---|---|
| 1 | 1 ns | none |
| 2 | 10 ns | none (reference for runs 4 to 7) |
| 3 | 100 ns | none |
| 4, 5 | 10 ns | EBL Al fraction 0.25 and 0.10 |
| 6, 7 | 10 ns | n-GaN doping 10<sup>17</sup> and 10<sup>19</sup> cm<sup>-3</sup> |

The other parameters are the same in every run: p-GaN doping 2×10<sup>19</sup> cm<sup>-3</sup>, EBL doping 10<sup>19</sup> cm<sup>-3</sup>, n-GaN doping 10<sup>18</sup> cm<sup>-3</sup>, p-contact workfunction 5.15 eV, polarization factor 0.3, series resistor 10 Ω, shunt resistor 1 MΩ.

## Results

| SRH lifetime | Optical power at 30 mA | IQE at 30 mA |
|---|---|---|
| 1 ns | 8.8 mW | 11 % |
| 10 ns | 30.5 mW | 39 % |
| 100 ns | 36.1 mW | 46 % |

- A short SRH lifetime models a crystal with many defects. At 1 ns, SRH recombination takes most of the carriers below 1 mA and the IQE stays under 2 %.
- For all three lifetimes the IQE at 30 mA is at least twice the IQE at 0.01 mA. Radiative recombination grows with the square of the carrier density, and SRH recombination grows only linearly.
- An EBL Al fraction of 0.10 or 0.25 instead of 0.30 changes the power at 30 mA by less than 1 % (30.3 mW and 30.6 mW against 30.5 mW).
- An n-GaN doping of 10<sup>17</sup> or 10<sup>19</sup> cm<sup>-3</sup> instead of 10<sup>18</sup> cm<sup>-3</sup> raises the power by 6.3 % and 4.9 %.

`figures/` also has the band diagrams, carrier densities, recombination profiles and the I-V regions set by the series and shunt resistors. `figures/LI_summary.csv` lists the power and the IQE at every current.

## Files

| Path | Content |
|---|---|
| `1_simulation_inputs/led_sde_hw05.scm` | Sentaurus Structure Editor script |
| `1_simulation_inputs/sdevice_hw05_des.cmd` | Sentaurus Device command file with the current ramp and the 12 saved solutions |
| `1_simulation_inputs/sdevice.par` | Parameter file. It loads the Synopsys material files and sets the SRH lifetime from the Workbench variable `tau`. |
| `2_exported_data/` | Exported I-V curves, radiative recombination profiles and vertical cuts |
| `hw05.py`, `HW05_plots.ipynb` | Analysis. Open the notebook and run all cells to rebuild `figures/` and `HW05_plots.pdf`. `hw05.py` is the notebook's source: after an edit, run `python3 tools/to_ipynb.py hw05.py HW05_plots.ipynb`. |
