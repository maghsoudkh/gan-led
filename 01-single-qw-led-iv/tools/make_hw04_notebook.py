"""Builds HW04_plots.ipynb with the HW03 figure style. Usage: python3 make_hw04_notebook.py OUT.ipynb [--script OUT.py]"""
import json, sys

cells = []
md = lambda s: cells.append(("markdown", s.strip("\n")))
code = lambda s: cells.append(("code", s.strip("\n")))

md(r"""
# HW04 – I-V characteristics of the SQW LED: figures for the slides

Same colours and format as HW03 (`HW03/3_scripts/make_plots.py`).

1. Put the exported CSVs in `2_exported_data/` with the names in SETTINGS (I-V: x = `v(vv)`, y = `i(D1 in)`; bands and densities: vertical cut from Sentaurus Visual).
2. **Run → Run All Cells**. PNGs (300 dpi) go to `figures/`, all pages together in `HW04_plots.pdf`. Missing files are skipped.
""")

code(r'''
# ======================= SETTINGS =======================
DATA_DIR = "2_exported_data"

# Each parameter group: its runs from the LOWEST to the HIGHEST value (the reference sits at its own value).
GROUPS = {
    "pGaN": ("p-GaN doping", [
        ("IV_ref.csv",       "N$_A$ = 2×10$^{19}$ cm$^{-3}$ (ref)",          "2×10$^{19}$ cm$^{-3}$"),
        ("IV_pGaN_4e19.csv", "N$_A$ = 4×10$^{19}$ cm$^{-3}$",                "4×10$^{19}$ cm$^{-3}$"),
        ("IV_pGaN_6e19.csv", "N$_A$ = 6×10$^{19}$ cm$^{-3}$",                "6×10$^{19}$ cm$^{-3}$")]),
    "Wk": ("metal/p-GaN workfunction", [
        ("IV_Wk_4.8.csv",    "Φ$_m$ = 4.8 eV",                               "4.8 eV"),
        ("IV_ref.csv",       "Φ$_m$ = 5.15 eV (ref)",                        "5.15 eV"),
        ("IV_Wk_5.3.csv",    "Φ$_m$ = 5.3 eV",                               "5.3 eV")]),
    "In": ("indium content in the QW", [
        ("IV_In_05.csv",     "In = 5 %",                                     "5 %"),
        ("IV_ref.csv",       "In = 10 % (ref)",                              "10 %"),
        ("IV_In_15.csv",     "In = 15 %",                                    "15 %"),
        ("IV_In_20.csv",     "In = 20 %",                                    "20 %")]),
    "PE": ("polarization activation factor", [
        ("IV_PE_0.csv",      "PE = 0",                                       "0"),
        ("IV_ref.csv",       "PE = 0.3 (ref)",                               "0.3"),
        ("IV_PE_0.6.csv",    "PE = 0.6",                                     "0.6")]),
    "EBL": ("EBL doping", [
        ("IV_EBL_3e18.csv",  "N$_A$(EBL) = 3×10$^{18}$ cm$^{-3}$",           "3×10$^{18}$ cm$^{-3}$"),
        ("IV_ref.csv",       "N$_A$(EBL) = 1×10$^{19}$ cm$^{-3}$ (ref)",     "1×10$^{19}$ cm$^{-3}$"),
        ("IV_EBL_3e19.csv",  "N$_A$(EBL) = 3×10$^{19}$ cm$^{-3}$",           "3×10$^{19}$ cm$^{-3}$")]),
}
REF = "IV_ref.csv"

# Band diagram and densities of the reference at two voltages: file -> label
BAND_FILES = {"BD_ref_0V.csv": "0 V", "BD_ref_3p0V.csv": "3.0 V"}
DENSITY_FILES = {"eh_ref_0V.csv": "0 V", "eh_ref_3p0V.csv": "3.0 V"}
# Band diagram at 3.0 V: reference vs other runs
BAND_COMPARE = {"BD_ref_3p0V.csv": "reference", "BD_Wk_4.8_3p0V.csv": "Φ$_m$ = 4.8 eV", "BD_PE_0.6_3p0V.csv": "PE = 0.6"}
''')

md(r"""
## HW03 style and file reading (plumbing)
""")

code(r'''
import os, re, numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.backends.backend_pdf import PdfPages

# ---- HW03 style (make_plots.py) ----
plt.rcParams.update({'font.size': 12, 'axes.grid': True, 'grid.alpha': .25, 'grid.linewidth': .6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .8,
                     'axes.titlesize': 12.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlepad': 18,
                     'xtick.labelsize': 11, 'ytick.labelsize': 11, 'xtick.minor.visible': True, 'ytick.minor.visible': True,
                     'legend.frameon': False, 'legend.fontsize': 10.5, 'pdf.fonttype': 42,
                     'savefig.bbox': 'tight', 'savefig.pad_inches': .1,
                     'font.family': 'sans-serif', 'font.sans-serif': ['Inter', 'DejaVu Sans']})   # HW03 figures use Inter
C = dict(ec='#1f77b4', ev='#d62728', efn='#2ca02c', efp='#ff7f0e', e='#1f77b4', h='#d62728')
SERIES = {3: ['#1f77b4', '#2ca02c', '#d62728'], 4: ['#1f77b4', '#2ca02c', '#ff7f0e', '#d62728']}   # low -> high, as HW03 Q1
CASE_LS = ['-', '--', ':']                                                                            # cases, as HW03 Q2
LAY = [(0, 0.070, 'p-GaN'), (0.070, 0.110, 'EBL'), (0.110, 0.115, 'spacer'), (0.115, 0.118, 'QW'), (0.118, 0.123, 'barrier'), (0.123, 0.423, 'n-GaN')]
LAY_COL = ['#fde0dd', '#fff7bc', '#e5f5e0', '#fee391', '#e5f5e0', '#deebf7']
MARKERS = ['o', 's', '^', 'D']   # second cue next to colour: readable in grey print and for colour-blind readers
INK = '#333333'

def shade(ax):
    """Layer colours and names: above the axes when the name fits, else vertical at the bottom of a thin layer. Call after set_xlim."""
    x0, x1 = ax.get_xlim()
    r = ax.figure.canvas.get_renderer()
    for (a, b, name), c in zip(LAY, LAY_COL):
        ax.axvspan(a, b, color=c, alpha=.45, lw=0, zorder=0)
        lo, hi = max(a, x0), min(b, x1)
        if hi <= lo:
            continue
        span = ax.transData.transform((hi, 0))[0] - ax.transData.transform((lo, 0))[0]
        t = ax.text((lo + hi) / 2, 1.01, name, transform=ax.get_xaxis_transform(), ha='center', va='bottom', fontsize=9.5, color='0.4')
        if t.get_window_extent(r).width * 1.05 <= span:
            continue
        t.remove()
        if a < x0 or b > x1:
            continue
        t = ax.text((lo + hi) / 2, 0.02, name, transform=ax.get_xaxis_transform(), ha='center', va='bottom', rotation=90,
                    fontsize=9, color='0.4')
        if t.get_window_extent(r).width * 1.2 > span:
            t.remove()

O = "figures/"
os.makedirs(O, exist_ok=True)
figs = []

def finish(fig, name, sup=None):
    if sup: fig.suptitle(sup, fontsize=14, fontweight='bold')
    fig.tight_layout(); fig.savefig(O + name + '.png', dpi=300); figs.append((name, fig)); plt.show()

def legend_below(fig, handles, ncol):
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=ncol, fontsize=11, handlelength=2.6)

# ---- reading ----
def load_iv(name):
    """Exported I-V CSV (voltage, current) -> (V, |I|) sorted, repeated voltages dropped; None if missing."""
    p = os.path.join(DATA_DIR, name)
    if not os.path.exists(p):
        print(f"  – {name}: not in {DATA_DIR}/ yet"); return None
    df = pd.read_csv(p, sep=None, engine="python").apply(pd.to_numeric, errors="coerce").dropna()
    V, k = np.unique(df.iloc[:, 0].values, return_index=True)
    return V, np.abs(df.iloc[:, 1].values[k])

def curves(name):
    """Sentaurus Visual CSV with (X, Y) column pairs -> {Ec|Ev|Efn|Efp|n|p: (x, y)}, or {} if missing."""
    p = os.path.join(DATA_DIR, name)
    if not os.path.exists(p):
        print(f"  – {name}: not in {DATA_DIR}/ yet"); return {}
    df = pd.read_csv(p)
    out = {}
    for k in range(0, df.shape[1] - 1, 2):
        n = df.columns[k].lower()
        key = ("Ec" if n.startswith("ec") or "conduction" in n else "Ev" if n.startswith("ev") or "valence" in n else
               "Efn" if n.startswith("efn") or "equasifermi" in n else "Efp" if n.startswith("efp") or "hquasifermi" in n else
               "n" if "edensity" in n else "p" if "hdensity" in n else df.columns[k])
        out[key] = (df.iloc[:, k].values, df.iloc[:, k + 1].values)
    return out

def V_at_I(V, I, I0):
    k = np.argmax(I >= I0)
    if I[k] < I0 or k == 0: return np.nan
    return np.interp(np.log10(I0), np.log10([max(I[k - 1], 1e-300), I[k]]), [V[k - 1], V[k]])

def plain(lab):
    return re.sub(r"[$^{}_]", "", re.sub(r"×10\$\^\{(-?\d+)\}\$", r"e\1", lab))

def fmt_I(I):
    return f"{I*1e3:.3g} mA" if I >= 1e-4 else f"{I*1e6:.3g} µA"

IV = {f: d for f in {r[0] for _, runs in GROUPS.values() for r in runs} if (d := load_iv(f)) is not None}
print("I-V files read:", len(IV))
''')

md(r"""
## Check what was read and summary numbers
✅ Every run should reach 3.2 V. Turn-on = voltage at 1 µA (and 0.1 mA).
""")

code(r'''
rows = []
for grp, (title, runs) in GROUPS.items():
    for f, lab, short in runs:
        if f in IV:
            V, I = IV[f]
            rows.append({"group": grp, "run": plain(lab), "file": f, "V max": round(V.max(), 2),
                         "V @ 1 µA (V)": round(V_at_I(V, I, 1e-6), 3), "V @ 0.1 mA (V)": round(V_at_I(V, I, 1e-4), 3),
                         "I @ 3.2 V (mA)": round(1e3 * np.interp(3.2, V, I), 3)})
summary = pd.DataFrame(rows)
summary.to_csv(O + "IV_summary.csv", index=False)
summary
''')

md(r"""
## Reference I-V: ideal-diode and series-limited regions
Panel (b) is the local ideality factor n = 1 / (kT · d ln I / dV). It is 1.00 in the exponential region (only radiative recombination is in the model) and rises above ≈ 2.4 V, where a series element (the Schottky p-contact, the p-side and the external R$_s$) starts to limit the current.
""")

code(r'''
if REF in IV:
    V, I = IV[REF]
    kT = 0.025852
    FIT = (1.6, 2.3)                       # exponential region, where the local n is flat
    m = (V >= FIT[0]) & (V <= FIT[1])
    s, c = np.polyfit(V[m], np.log(I[m]), 1)
    n_d, I_fit = 1 / (s * kT), np.exp(c + s * V)
    n_loc = np.where(I > 1e-25, 1 / (kT * np.gradient(np.log(np.clip(I, 1e-300, None)), V)), np.nan)   # below 1e-25 A: noise
    after = (V > FIT[1]) & (I < I_fit / 2)
    V_bend = V[after][0] if after.any() else V[-1]
    V_on = V_at_I(V, I, 1e-6)
    VLO = 1.4
    REG = [(VLO, V_bend, '#e5f5e0', f'ideal diode\nn = {n_d:.2f}'), (V_bend, 3.2, '#fde0dd', 'series /\ncontact limited')]

    def regions(ax, labels=True):
        for a, b, col, t in REG:
            ax.axvspan(a, b, color=col, alpha=.6, lw=0, zorder=0)
            if labels:
                ax.text((a + b) / 2, 0.96, t, transform=ax.get_xaxis_transform(), ha='center', va='top', fontsize=10.5, color=INK)

    fig, axs = plt.subplots(1, 3, figsize=(17, 5.4), gridspec_kw={'width_ratios': [1.25, 1, 1]})

    ax = axs[0]; regions(ax)
    ax.semilogy(V, np.clip(I, 1e-30, None), color=C['ec'], lw=2.6, label='simulation (reference)', zorder=3)
    fv = V <= V_bend + 0.15
    ax.semilogy(V[fv], I_fit[fv], '--', color=C['efn'], lw=1.6, label=f'exponential fit, n = {n_d:.2f}')
    ax.plot(V_on, 1e-6, 'o', color=INK, ms=5, zorder=4)
    ax.annotate(f'turn-on (1 µA)\n{V_on:.2f} V', xy=(V_on, 1e-6), xytext=(10, -55), textcoords='offset points',
                fontsize=10, color=INK, arrowprops=dict(arrowstyle='->', color=INK, lw=.9))
    ax.set_xlim(VLO, 3.2); ax.set_ylim(1e-25, I.max() * 1e3)
    ax.set_xlabel('Voltage (V)'); ax.set_ylabel('Current (A)'); ax.set_title('(a) semilog scale')
    ax.legend(loc='lower right')

    ax = axs[1]; regions(ax)
    ax.plot(V, n_loc, color=C['ev'], lw=2.4, zorder=3)
    ax.axhline(1, color='0.4', ls=':', lw=1.1)
    ax.text(3.2, 1, '  n = 1', va='center', fontsize=10, color='0.3', clip_on=False)
    ax.set_xlim(VLO, 3.2); ax.set_ylim(0.5, 6)
    ax.set_xlabel('Voltage (V)'); ax.set_ylabel('n = 1 / (kT · d ln I / dV)'); ax.set_title('(b) local ideality factor')

    ax = axs[2]; regions(ax, labels=False)
    ax.plot(V, 1e3 * I, color=C['ec'], lw=2.6)
    ax.annotate(f'{fmt_I(I[-1])} at {V[-1]:.1f} V', xy=(V[-1], 1e3 * I[-1]), xytext=(-125, -10), textcoords='offset points',
                fontsize=10, color=INK, arrowprops=dict(arrowstyle='->', color=INK, lw=.9))
    ax.set_xlim(2.4, 3.2); ax.set_ylim(0, 1e3 * I.max() * 1.15)
    ax.set_xlabel('Voltage (V)'); ax.set_ylabel('Current (mA)'); ax.set_title('(c) linear scale')

    finish(fig, "00_IV_reference", f"Reference LED: ideal-diode region (n = {n_d:.2f}), series/contact limited above {V_bend:.2f} V")
    print(f"n = {n_d:.3f} (fit {FIT[0]}–{FIT[1]} V), bend at {V_bend:.2f} V, turn-on {V_on:.3f} V, I(3.2 V) = {fmt_I(I[-1])}")
''')

md(r"""
## I-V curves, linear and semilog (one figure per parameter)
Colours from HW03, ordered low → high value. Each value also has its own marker; the legend gives the current at 3.2 V.
""")

code(r'''
for num, (grp, (title, runs)) in enumerate(GROUPS.items(), start=1):
    runs = [r for r in runs if r[0] in IV]
    if len(runs) < 2:
        print(f"{grp}: not enough runs yet"); continue
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
    for (f, lab, short), c, mk in zip(runs, SERIES[len(runs)], MARKERS):
        V, I = IV[f]
        style = dict(color=c, lw=2.2, marker=mk, ms=6, markevery=0.08, mec='white', mew=0.8)
        axs[0].plot(V, 1e3 * I, label=f"{lab}:  {fmt_I(I[-1])}", **style)
        axs[1].semilogy(V, np.clip(I, 1e-30, None), **style)
    imax = max(IV[r[0]][1].max() for r in runs)
    vlo = np.nanmin([V_at_I(*IV[r[0]], 1e-18) for r in runs])
    axs[0].set_xlim(2.4, 3.2); axs[0].set_ylim(0, 1e3 * imax * 1.08)
    axs[0].set_ylabel('Current (mA)'); axs[0].set_title('(a) linear scale')
    axs[0].legend(loc='upper left', title='current at 3.2 V', title_fontsize=10.5, alignment='left')
    axs[1].set_xlim(np.floor(vlo * 10) / 10 - 0.1, 3.2); axs[1].set_ylim(1e-18, imax * 20)
    axs[1].set_ylabel('Current (A)'); axs[1].set_title('(b) semilog scale')
    for ax in axs:
        ax.set_xlabel('Voltage (V)')
    finish(fig, f"0{num}_IV_{grp}", f"I-V characteristics vs {title}")
''')

md(r"""
## Summary: current at 3.2 V for every run
""")

code(r'''
if REF in IV:
    Iref = IV[REF][1][-1]
    fig, ax = plt.subplots(figsize=(11, 8))
    y, yt, ylab, allI = 0, [], [], []
    for grp, (title, runs) in GROUPS.items():
        runs = [r for r in runs if r[0] in IV]
        ax.annotate(title, xy=(0, y), xycoords=ax.get_yaxis_transform(), xytext=(-8, 0),
                    textcoords='offset points', ha='right', va='center', fontsize=11.5, fontweight='bold', color=INK)
        y += 1
        for f, lab, short in runs:
            I = IV[f][1][-1]; is_ref = f == REF; allI.append(I)
            ax.plot([Iref, I], [y, y], color='0.8', lw=1.5, zorder=1)
            ax.plot(I, y, marker='D' if is_ref else 'o', ms=9, color='0.55' if is_ref else C['ec'], mec='white', mew=1, zorder=3)
            txt = fmt_I(I) if is_ref else f"{fmt_I(I)}  (×{I / Iref:.2g})"
            left = I < Iref * 0.999
            ax.text(I / 1.3 if left else I * 1.3, y, txt, va='center', ha='right' if left else 'left', fontsize=10.5, color=INK)
            yt.append(y); ylab.append(short + ('  (ref)' if is_ref else ''))
            y += 1
        y += 0.5
    ax.axvline(Iref, color='0.55', lw=1.2, ls='--', zorder=0)
    ax.text(Iref * 1.1, -0.9, f'reference {fmt_I(Iref)}', ha='left', fontsize=10.5, color=INK)
    ax.set_xscale('log'); ax.set_yticks(yt); ax.set_yticklabels(ylab, fontsize=10.5); ax.invert_yaxis()
    ax.set_ylim(y - 0.5, -1.5)
    ax.tick_params(axis='y', which='both', length=0); ax.minorticks_off()
    ax.set_xlim(min(allI) / 25, max(allI) * 6)
    ax.set_xlabel('Current at 3.2 V (A, log scale)'); ax.grid(axis='y', visible=False)
    finish(fig, "09_summary_I_at_3p2V", "Current at 3.2 V: effect of each parameter vs the reference")
''')

md(r"""
## Band diagram of the reference at 0 V and 3.0 V
""")

code(r'''
bd = {lab: c for f, lab in BAND_FILES.items() if (c := curves(f))}
if bd:
    fig, axs = plt.subplots(len(bd), 2, figsize=(13, 5.2 * len(bd)), squeeze=False)
    panel = iter('abcdefgh')
    for row, (lab, c) in zip(axs, bd.items()):
        eq = np.allclose(c["Efn"][1], c["Efp"][1], atol=1e-3)
        for ax, (xl, what) in zip(row, [((0, 0.423), 'full device'), ((0.06, 0.13), 'zoom on EBL, spacer and QW')]):
            ax.plot(*c["Ec"], color=C['ec'], lw=2); ax.plot(*c["Ev"], color=C['ev'], lw=2)
            if eq:
                ax.plot(*c["Efn"], 'k--', lw=1.2)
            else:
                ax.plot(*c["Efn"], '--', color=C['efn'], lw=1.4); ax.plot(*c["Efp"], '--', color=C['efp'], lw=1.4)
            ax.set_xlim(*xl); shade(ax)
            ax.set_xlabel('Position y (µm), p-contact at y = 0'); ax.set_ylabel('Energy (eV)')
            ax.set_title(f'({next(panel)}) {lab}, {what}')
        ev0 = c["Ev"][1][0]
        row[0].annotate(f'hole barrier at the contact\nE$_{{F,p}}$ − E$_v$ = {c["Efp"][1][0] - ev0:.2f} eV', xy=(c["Ev"][0][0], ev0),
                        xytext=(0.03, ev0 + 0.2), fontsize=10.5, color=INK, arrowprops=dict(arrowstyle='->', color=INK))
        if not eq:
            yf, efp = c["Efp"]
            drop = efp[np.argmin(abs(yf - 0.02))] - efp[0]
            row[0].annotate(f'{drop:.2f} V lost at the\nSchottky p-contact', xy=(0.006, efp[np.argmin(abs(yf - 0.006))]),
                            xytext=(0.025, -1.75), fontsize=10.5, color=INK, arrowprops=dict(arrowstyle='->', color=INK))
            q = (yf > 0.1155) & (yf < 0.1175)
            top, bot = np.mean(c["Efn"][1][q]), np.mean(efp[q])
            row[1].annotate('', xy=(0.1165, top), xytext=(0.1165, bot), arrowprops=dict(arrowstyle='<->', color=INK, lw=1.2))
            row[1].text(0.1185, (top + bot) / 2, f'quasi-Fermi\nsplitting in QW\n{top - bot:.2f} eV', fontsize=10.5, color=INK, va='center')
    legend_below(fig, [Line2D([], [], color=C['ec'], lw=2, label='E$_c$'), Line2D([], [], color=C['ev'], lw=2, label='E$_v$'),
                       Line2D([], [], color='k', ls='--', lw=1.2, label='E$_F$ at 0 V (equilibrium)'),
                       Line2D([], [], color=C['efn'], ls='--', lw=1.4, label='E$_{F,n}$'),
                       Line2D([], [], color=C['efp'], ls='--', lw=1.4, label='E$_{F,p}$')], ncol=5)
    finish(fig, "06_band_diagram_ref", "Band diagram of the reference LED at 0 V and 3.0 V")
''')

md(r"""
## Band diagram at 3.0 V: reference vs other runs
""")

code(r'''
cmp = {lab: c for f, lab in BAND_COMPARE.items() if (c := curves(f))}
if len(cmp) >= 2:
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.6))
    for ax, (xl, t) in zip(axs, [((0, 0.02), '(a) metal/p-GaN contact'), ((0.06, 0.13), '(b) EBL, spacer and QW')]):
        for (lab, c), ls in zip(cmp.items(), CASE_LS):
            ax.plot(*c["Ec"], ls, color=C['ec'], lw=2.2)
            ax.plot(*c["Ev"], ls, color=C['ev'], lw=2.2)
        yv = np.concatenate([c[k][1][(c[k][0] >= xl[0]) & (c[k][0] <= xl[1])] for c in cmp.values() for k in ("Ec", "Ev")])
        ax.set_xlim(*xl); ax.set_ylim(yv.min() - .3, yv.max() + .3); shade(ax)
        ax.set_xlabel('Position y (µm), p-contact at y = 0'); ax.set_ylabel('Energy (eV)'); ax.set_title(t)
    txt = "hole barrier at the contact, E$_{F,p}$ − E$_v$:\n" + "\n".join(
        f"   {lab}: {c['Efp'][1][0] - c['Ev'][1][0]:.2f} eV" for lab, c in cmp.items())
    axs[0].text(0.0105, axs[0].get_ylim()[0] + 0.35, txt, fontsize=10.5, color=INK, va='bottom')
    legend_below(fig, [Line2D([], [], color=C['ec'], lw=2.2, label='E$_c$'), Line2D([], [], color=C['ev'], lw=2.2, label='E$_v$')] +
                      [Line2D([], [], color='0.3', ls=ls, lw=2.2, label=lab) for lab, ls in zip(cmp, CASE_LS)], ncol=5)
    finish(fig, "07_band_diagram_compare_3V", "Band diagram at 3.0 V: reference vs Φ$_m$ = 4.8 eV and PE = 0.6")
''')

md(r"""
## Electron and hole densities of the reference at 0 V and 3.0 V
""")

code(r'''
dens = {lab: c for f, lab in DENSITY_FILES.items() if (c := curves(f))}
if dens:
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw={'width_ratios': [1.25, 1]})
    for ax, (xl, t) in zip(axs, [((0, 0.423), '(a) full device'), ((0.06, 0.13), '(b) zoom on EBL, spacer, QW and barrier')]):
        for (lab, c), ls in zip(dens.items(), CASE_LS):
            ax.semilogy(c["n"][0], np.clip(c["n"][1], 1e-30, None), ls, color=C['e'], lw=2)
            ax.semilogy(c["p"][0], np.clip(c["p"][1], 1e-30, None), ls, color=C['h'], lw=2)
        ax.set_xlim(*xl); ax.set_ylim(1e-6, 1e23); shade(ax)
        ax.set_xlabel('Position y (µm), p-contact at y = 0'); ax.set_ylabel('Density (cm$^{-3}$)'); ax.set_title(t)
    last = list(dens.items())[-1]
    yq = last[1]["n"][0]; q = (yq > 0.115) & (yq < 0.118)
    nq, pq = last[1]["n"][1][q].max(), last[1]["p"][1][q].max()
    axs[1].annotate(f'QW at {last[0]}:\nn = {nq:.1e} cm$^{{-3}}$\np = {pq:.1e} cm$^{{-3}}$', xy=(0.1172, nq), xytext=(0.1205, 3e19),
                    fontsize=10.5, color=INK, va='bottom', arrowprops=dict(arrowstyle='->', color=INK))
    legend_below(fig, [Line2D([], [], color=C['e'], lw=2, label='electrons'), Line2D([], [], color=C['h'], lw=2, label='holes')] +
                      [Line2D([], [], color='0.3', ls=ls, lw=2, label=lab) for lab, ls in zip(dens, CASE_LS)], ncol=4)
    finish(fig, "08_densities_ref", "Electron and hole densities of the reference LED at 0 V and 3.0 V")
''')

md(r"""
## All figures in one PDF (as HW03_plots.pdf)
""")

code(r'''
with PdfPages("HW04_plots.pdf") as pdf:
    for n, f in figs:
        pdf.savefig(f)
print("HW04_plots.pdf:", [n for n, _ in figs])
''')

out = sys.argv[1]
nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}},
      "cells": []}
for i, (kind, src) in enumerate(cells):
    c = {"cell_type": kind, "metadata": {}, "source": src.splitlines(keepends=True), "id": f"c{i:02d}"}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    nb["cells"].append(c)
json.dump(nb, open(out, "w"), indent=1, ensure_ascii=False)
if "--script" in sys.argv:
    open(sys.argv[sys.argv.index("--script") + 1], "w").write(
        "import matplotlib; matplotlib.use('Agg')\n" + "\n\n".join(s for k, s in cells if k == "code"))
print("wrote", out)
