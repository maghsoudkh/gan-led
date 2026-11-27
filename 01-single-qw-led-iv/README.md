# Single-quantum-well GaN LED: I-V study

A Sentaurus TCAD model of an InGaN/GaN LED with one quantum well and a p-type AlGaN electron blocking layer (EBL). The bias goes from 0 to 3.2 V. Each run changes one parameter of the reference device, and the study compares the current at 3.2 V.

![Current at 3.2 V for each parameter change, against the 0.375 mA of the reference device](figures/09_summary_I_at_3p2V.png)

## Runs

| Run | Parameter changed | In fraction | p-GaN doping (cm<sup>-3</sup>) | p-contact workfunction (eV) | Polarization factor | EBL doping (cm<sup>-3</sup>) |
|---|---|---|---|---|---|---|
| 1 | none (reference) | 0.10 | 2×10<sup>19</sup> | 5.15 | 0.3 | 1×10<sup>19</sup> |
| 2, 3 | p-GaN doping | 0.10 | **4×10<sup>19</sup>, 6×10<sup>19</sup>** | 5.15 | 0.3 | 1×10<sup>19</sup> |
| 4, 5 | p-contact workfunction | 0.10 | 2×10<sup>19</sup> | **4.8, 5.3** | 0.3 | 1×10<sup>19</sup> |
| 6, 7, 8 | In fraction in the well | **0.05, 0.15, 0.20** | 2×10<sup>19</sup> | 5.15 | 0.3 | 1×10<sup>19</sup> |
| 9, 10 | Polarization factor | 0.10 | 2×10<sup>19</sup> | 5.15 | **0, 0.6** | 1×10<sup>19</sup> |
| 11, 12 | EBL doping | 0.10 | 2×10<sup>19</sup> | 5.15 | 0.3 | **3×10<sup>18</sup>, 3×10<sup>19</sup>** |

All runs use a 10 Ω series resistor and a 1 MΩ shunt resistor.

## Results

- p-GaN doping has the largest effect. At 6×10<sup>19</sup> cm<sup>-3</sup> the current at 3.2 V is 24.8 mA, 66 times the reference. More holes in the p-GaN lower the resistance of the p side.
- A p-contact workfunction of 4.8 eV gives 19.8 µA, 19 times less than the reference. The lower workfunction forms a Schottky barrier for holes at the p contact. At 5.3 eV the current rises to 1.21 mA.
- A polarization factor of 0.6 gives 14.6 µA, 26 times less than the reference. The larger polarization charge at the heterointerfaces raises the barriers that the holes must cross.
- A lower EBL doping of 3×10<sup>18</sup> cm<sup>-3</sup> lowers the current to 61.7 µA.
- The In fraction changes the current by less than a factor of 2.

`figures/IV_summary.csv` lists the voltage at 1 µA and 0.1 mA and the current at 3.2 V for every run.

## Files

| Path | Content |
|---|---|
| `1_simulation_inputs/led_sde_hw.scm` | Sentaurus Structure Editor script. The In fraction is the Workbench variable `xIn`. |
| `1_simulation_inputs/sdevice_hw04_des.cmd` | Sentaurus Device command file with the 0 to 3.2 V ramp |
| `1_simulation_inputs/sdevice.par` | Parameter file that loads the Synopsys material files |
| `HW04/` | Exported I-V curves, band diagrams and carrier densities |
| `HW04_plots.ipynb` | Analysis notebook. Open it and run all cells to rebuild `figures/` and `HW04_plots.pdf`. |
| `tools/` | The script that generates the notebook, and a check of the ideal-diode model |
