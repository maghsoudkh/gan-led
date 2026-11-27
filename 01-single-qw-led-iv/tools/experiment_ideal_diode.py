"""Experiment (not in the slides): reference LED vs ideal diode alone, + Rs, + Rs and Rp.
Run from the HW04 folder: python3 tools/experiment_ideal_diode.py  ->  figures/experiment_ideal_Rs_Rp.png"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size': 12, 'axes.grid': True, 'grid.alpha': .25, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titlesize': 13, 'axes.titleweight': 'bold', 'legend.frameon': False})
D = "2_exported_data/"; kT = 0.025852; Rs, Rp = 10.0, 1e6


def iv(f):
    d = pd.read_csv(D + f).values
    return d[:, 0], np.abs(d[:, 1])


V, I = iv("IV_ref.csv")
m = (V >= 1.8) & (V <= 2.3)
b, a = np.polyfit(V[m], np.log(I[m]), 1)
n, I0 = 1 / (b * kT), np.exp(a)
Id = lambda v: I0 * np.expm1(v / (n * kT))


def solve(v, rp):
    """Circuit of the sdevice file: source -> Rs -> node 'in'; diode and Rp from 'in' to ground. Returns the source current.
    Uses Id(vin) rather than (v - vin)/Rs, which loses all precision at tiny currents."""
    lo, hi = 0.0, v
    for _ in range(200):
        vin = (lo + hi) / 2
        if (v - vin) / Rs > Id(vin) + (vin / rp if rp else 0): lo = vin
        else: hi = vin
    vin = (lo + hi) / 2
    return Id(vin) + (vin / rp if rp else 0)


Vg = np.linspace(0.01, 3.2, 320)
ideal = Id(Vg)
rs_only = np.array([solve(v, None) for v in Vg])
Isrc = np.array([solve(v, Rp) for v in Vg])
Vx = Vg[np.argmax(rs_only > Vg / Rp)]
P, INK = '#9467bd', '#333333'

fig, axs = plt.subplots(1, 2, figsize=(14, 5.6))
for ax, log in zip(axs, [False, True]):
    f = ax.semilogy if log else ax.plot
    sc = (lambda y: np.clip(y, 1e-30, None)) if log else (lambda y: 1e3 * y)
    f(V, sc(I), color='#1f77b4', lw=2.4, marker='o', ms=6, markevery=0.08, mec='white', mew=.8, label='simulation (reference), diode current i(D1)')
    f(Vg, sc(ideal), '--', color=P, lw=1.8, label=f'ideal diode only (n = {n:.2f})')
    f(Vg, sc(rs_only), ':', color=P, lw=2.6, label='ideal diode + R$_s$ = 10 Ω')
    f(Vg, sc(Isrc), '-', color=P, lw=2.2, alpha=.8, label='ideal diode + R$_s$ + R$_p$ = 1 MΩ (source current)')
axs[0].set_xlim(2.0, 3.2); axs[0].set_ylim(0, 45); axs[0].set_ylabel('Current (mA)'); axs[0].set_title('linear scale (2.0–3.2 V)')
axs[1].set_xlim(0, 3.2); axs[1].set_ylim(1e-18, 10); axs[1].set_ylabel('Current (A)'); axs[1].set_title('semilog scale (0–3.2 V)')
axs[1].axvspan(0, Vx, color='#fff7bc', alpha=.5, lw=0, zorder=0); axs[1].axvspan(Vx, 3.2, color='#e5f5e0', alpha=.5, lw=0, zorder=0)
axs[1].text(Vx / 2, 3e-4, 'source current set by the\nshunt R$_p$: I ≈ V / R$_p$', ha='center', fontsize=10, color=INK)
axs[1].text((Vx + 3.2) / 2, 1e-14, f'diode wins\nabove {Vx:.2f} V', ha='center', fontsize=10, color=INK)
for ax in axs:
    ax.set_xlabel('Voltage (V)')
axs[0].legend(loc='upper left', fontsize=9.5)
fig.suptitle('EXPERIMENT: reference LED vs ideal diode with R$_s$ and R$_p$', fontsize=14, fontweight='bold')
fig.tight_layout(); fig.savefig("figures/experiment_ideal_Rs_Rp.png", dpi=300)
print(f"n = {n:.3f}, I0 = {I0:.2e} A, crossover {Vx:.2f} V, source current at 3.2 V = {Isrc[-1]*1e3:.1f} mA")
