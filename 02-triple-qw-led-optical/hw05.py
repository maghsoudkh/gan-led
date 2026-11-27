# %% [markdown]
# # HW05 – triple-QW LED: I-V, L-I, band diagrams
# Put the exported CSVs in `2_exported_data/` (names in README.md), then Run All. Figures go to `figures/` and `HW05_plots.pdf`.

# %%
import io, os, re
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.backends.backend_pdf import PdfPages

DATA = "2_exported_data"
TAUS = {"1ns": "τ = 1 ns", "10ns": "τ = 10 ns", "100ns": "τ = 100 ns"}
CASES = {"1ns": "high-defect, τ = 1 ns", "100ns": "low-defect, τ = 100 ns"}
SNAPS = {"A": "0.01 mA", "J": "10 mA"}
CURRENTS = [1e-5, 2e-5, 5e-5, 1e-4, 2e-4, 5e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 3e-2]   # files A ... L
E_PH = 2.6            # photon energy [eV], as the Moodle Matlab script
AREA = 0.1 * 0.1      # cm^2: 1 µm × 1 µm × AreaFactor 1e6
OPT_I = 3e-2          # optional questions: P at 30 mA, tau = 10 ns
RS, RP = 10, 1e6      # series and shunt resistors of the circuit [Ω]
OPTIONAL = {
    "Al content in the EBL": [("Rrad_Al10.csv", "10 %"), ("Rrad_Al25.csv", "25 %"), ("Rrad_tau10ns.csv", "30 % (ref)")],
    "n-GaN doping": [("Rrad_Nd1e17.csv", "10$^{17}$ cm$^{-3}$"), ("Rrad_tau10ns.csv", "10$^{18}$ cm$^{-3}$ (ref)"),
                     ("Rrad_Nd1e19.csv", "10$^{19}$ cm$^{-3}$")],
}

LAYERS = [(0.000, 0.070, "p-GaN"), (0.070, 0.110, "EBL"), (0.110, 0.115, "spacer"),
          (0.115, 0.118, "QW"), (0.118, 0.123, "barrier"), (0.123, 0.126, "QW"), (0.126, 0.131, "barrier"),
          (0.131, 0.134, "QW"), (0.134, 0.139, "barrier"), (0.139, 0.439, "n-GaN")]   # µm
QWS = [(a, b) for a, b, n in LAYERS if n == "QW"]
LAYER_COLOR = {"p-GaN": "#fde0dd", "EBL": "#fff7bc", "spacer": "#e5f5e0", "QW": "#fee391", "barrier": "#e5f5e0", "n-GaN": "#deebf7"}
C = dict(ec="#1f77b4", ev="#d62728", efn="#2ca02c", efp="#ff7f0e")
SERIES = ["#1f77b4", "#2ca02c", "#d62728"]
CUR_CMAP = LinearSegmentedColormap.from_list("cur", ["#1f77b4", "#2ca02c", "#e6b400", "#ff7f0e", "#d62728"])
Q = 1.602176634e-19
trapz = getattr(np, "trapezoid", None) or np.trapz

plt.rcParams.update({"font.size": 14, "axes.labelsize": 14, "xtick.labelsize": 12.5, "ytick.labelsize": 12.5, "axes.linewidth": 0.8, "axes.grid": True, "grid.alpha": .25, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 18,
                     "legend.frameon": False, "legend.fontsize": 12, "savefig.bbox": "tight", "pdf.fonttype": 42})
os.makedirs("figures", exist_ok=True)
figs = []

def finish(fig, name, title):
    fig.suptitle(title, fontsize=16, fontweight="bold")
    fig.tight_layout(); fig.savefig(f"figures/{name}.png", dpi=300); fig.savefig(f"figures/{name}.pdf"); figs.append(fig); plt.show()

def shade(ax):
    x0, x1 = ax.get_xlim()
    for a, b, n in LAYERS:
        ax.axvspan(a, b, color=LAYER_COLOR[n], alpha=.45, lw=0, zorder=0)
        if n in ("p-GaN", "EBL", "n-GaN") and min(b, x1) - max(a, x0) > 0.1 * (x1 - x0):
            ax.text((max(a, x0) + min(b, x1)) / 2, 1.01, n, transform=ax.get_xaxis_transform(), ha="center", fontsize=9.5, color="0.4")
    if x1 - x0 < 0.12:
        for i, (a, b) in enumerate(QWS, 1):
            ax.text((a + b) / 2, 1.01, f"QW{i}", transform=ax.get_xaxis_transform(), ha="center", fontsize=9, color="0.3")
    else:
        ax.text((QWS[0][0] + QWS[-1][1]) / 2, 1.01, "3 QWs", transform=ax.get_xaxis_transform(), ha="center", fontsize=9.5, color="0.4")

def pairs(name):
    """Sentaurus CSV: X,Y column pairs, possibly several blocks (Inspect). -> [(column name, x, y)]"""
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    out = []
    for block in re.split(r"\n\s*\n", open(path).read().strip()):
        df = pd.read_csv(io.StringIO(block))
        for k in range(0, df.shape[1] - 1, 2):
            xy = df.iloc[:, [k, k + 1]].apply(pd.to_numeric, errors="coerce").dropna()
            out.append((df.columns[k], xy.iloc[:, 0].values, xy.iloc[:, 1].values))
    return out

def load_iv(name):
    """Diode current = the curve smallest at 1 V (total and shunt currents carry V/Rp there)."""
    curves = [(np.unique(x, return_index=True), y) for _, x, y in pairs(name)]
    curves = [(V, np.abs(y[i])) for (V, i), y in curves]
    return min(curves, key=lambda c: np.interp(1.0, *c)) if curves else None

def rrad(name):
    """[(current, x, R)]; the current comes from 'I=1e-05' in the column name, else the order A ... L."""
    ps = pairs(name)[:len(CURRENTS)]
    found = [re.search(r"I=([0-9.]+e[-+]?\d+)", c) for c, _, _ in ps]
    cur = [float(m.group(1)) for m in found] if ps and all(found) else [OPT_I] if len(ps) == 1 else CURRENTS
    return sorted(zip(cur, (x for _, x, _ in ps), (y for _, _, y in ps)), key=lambda t: t[0])

def cut(name):
    keys = {"radiative": "Rrad", "srh": "Rsrh", "conductionband": "Ec", "ec ": "Ec", "valenceband": "Ev", "ev ": "Ev",
            "equasifermi": "Efn", "efn": "Efn", "hquasifermi": "Efp", "efp": "Efp", "edensity": "n", "hdensity": "p"}
    return {next((v for k, v in keys.items() if k in c.lower() + " "), c): (x, y) for c, x, y in pairs(name)}

def optical_power(x_um, R):
    """Moodle Matlab script: ∫R over each QW (x in cm) × area × E_ph × q, summed over the QWs."""
    return sum(trapz(R[m], x_um[m] * 1e-4) for a, b in QWS if (m := (x_um >= a - 1e-6) & (x_um <= b + 1e-6)).any()) * AREA * E_PH * Q

def fmt_I(I):
    return f"{I*1e3:.3g} mA" if I >= 1e-4 else f"{I*1e6:.3g} µA"

LI = {t: c for t in TAUS if (c := rrad(f"Rrad_tau{t}.csv"))}
IV = {t: d for t in TAUS if (d := load_iv(f"IV_tau{t}.csv")) is not None}
CUTS = {(s, t): c for s in SNAPS for t in CASES if (c := cut(f"cut_tau{t}_{s}.csv"))}
print("L-I:", list(LI), " I-V:", list(IV), " cuts:", list(CUTS))

# %% L-I table (the Matlab script's printout) and IQE = (P / E_ph) / (I / q)
li = pd.DataFrame([{"tau": t, "I (A)": I, "P (W)": (P := optical_power(x, R)), "IQE (%)": 100 * P / (E_PH * I)}
                   for t, curves in LI.items() for I, x, R in curves])
li.to_csv("figures/LI_summary.csv", index=False)
li

# %% L-I characteristics
if LI:
    fig, axs = plt.subplots(1, 3, figsize=(17, 5.4))
    Ig = np.array([CURRENTS[0], CURRENTS[-1]])
    for ax in axs[:2]:
        ax.plot(Ig * 1e3, Ig * E_PH * 1e3, "--", color="0.55", lw=1.2, label="IQE = 100 %")
    for (t, d), c, mk in zip(li.groupby("tau", sort=False), SERIES, "os^"):
        style = dict(color=c, lw=1.5, marker=mk, ms=5, mec="white", label=TAUS[t])
        axs[0].plot(d["I (A)"] * 1e3, d["P (W)"] * 1e3, **style)
        axs[1].loglog(d["I (A)"] * 1e3, d["P (W)"] * 1e3, **style)
        axs[2].semilogx(d["I (A)"] * 1e3, d["IQE (%)"], **style)
        end = d.iloc[-1]
        axs[0].annotate(f'{end["P (W)"]*1e3:.1f} mW', (end["I (A)"] * 1e3, end["P (W)"] * 1e3), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10, color=c)
        axs[2].annotate(f'{end["IQE (%)"]:.0f} %', (end["I (A)"] * 1e3, end["IQE (%)"]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=10, color=c)
    axs[0].set(xlim=(0, 34), ylim=(0, None), xlabel="Current (mA)", ylabel="Optical power (mW)", title="(a) linear")
    axs[1].set(xlabel="Current (mA)", ylabel="Optical power (mW)", title="(b) log–log")
    axs[2].set(xlim=(7e-3, 60), ylim=(0, 105), xlabel="Current (mA)", ylabel="IQE (%)", title="(c) IQE = (P / E$_{ph}$) / (I / q)")
    axs[0].legend(loc="upper left"); axs[1].legend(loc="lower right")
    finish(fig, "00_LI", f"L-I characteristics (E$_{{ph}}$ = {E_PH} eV)")

# %% Radiative rate at the 12 currents (Matlab figure 1)
show = [t for t in CASES if t in LI]
if show:
    fig, axs = plt.subplots(1, len(show) + 1, figsize=(6.8 * len(show) + 0.8, 5.4), squeeze=False,
                            gridspec_kw={"width_ratios": [1] * len(show) + [0.04]})
    for ax, t, p in zip(axs[0][:-1], show, "ab"):
        for k, (I, x, R) in enumerate(LI[t]):
            ax.semilogy(x, np.clip(R, 1e-30, None), color=CUR_CMAP(k / (len(LI[t]) - 1)), lw=1.3, label=fmt_I(I))
        top = max(R[(x >= QWS[0][0]) & (x <= QWS[-1][1])].max() for _, x, R in LI[t])
        ax.set(xlim=(0.10, 0.145), ylim=(top * 1e-12, top * 30), xlabel="y (µm)",
               ylabel="Radiative recombination (cm$^{-3}$ s$^{-1}$)", title=f"({p}) {CASES[t]}", xticks=np.arange(0.10, 0.146, 0.01))
        shade(ax)
    sm = plt.cm.ScalarMappable(cmap=CUR_CMAP, norm=plt.matplotlib.colors.LogNorm(CURRENTS[0] * 1e3, CURRENTS[-1] * 1e3))
    fig.colorbar(sm, cax=axs[0][-1], label="Current (mA)")
    finish(fig, "01_Rrad_profiles", "Radiative recombination rate, 0.01 – 30 mA")

# %% I-V characteristics
if IV:
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
    for (t, (V, I)), c, mk in zip(IV.items(), SERIES, "os^"):
        style = dict(color=c, lw=1.5, marker=mk, ms=4.5, markevery=0.08, mec="white", label=TAUS[t])
        axs[0].plot(V, I * 1e3, **style)
        axs[1].semilogy(V, np.clip(I, 1e-30, None), **style)
    axs[0].set(xlim=(2.4, 5), ylim=(0, None), xlabel="Voltage (V)", ylabel="Current (mA)", title="(a) linear")
    axs[1].set(xlim=(1, 5), ylim=(1e-18, None), xlabel="Voltage (V)", ylabel="Current (A)", title="(b) semilog")
    axs[0].legend(loc="upper left")
    finish(fig, "02_IV", "I-V characteristics vs SRH lifetime")

# %% Band diagram, densities, recombination rates at 0.01 mA and 10 mA
def bands(ax, c):
    for k, col, ls in [("Ec", C["ec"], "-"), ("Ev", C["ev"], "-"), ("Efn", C["efn"], "--"), ("Efp", C["efp"], "--")]:
        if k in c: ax.plot(*c[k], ls, color=col, lw=1.5)
    ys = np.concatenate([y[(x >= 0.06) & (x <= 0.145)] for k, (x, y) in c.items() if k in ("Ec", "Ev")] or [np.zeros(1)])
    ax.set(ylim=(ys.min() - 0.4, ys.max() + 0.4), ylabel="Energy (eV)")

def densities(ax, c):
    for k, col in [("n", C["ec"]), ("p", C["ev"])]:
        if k in c: ax.semilogy(c[k][0], np.clip(c[k][1], 1e-30, None), color=col, lw=1.5)
    ax.set(ylim=(1, 1e21), ylabel="Density (cm$^{-3}$)")

def rates(ax, c):
    for k, col, ls in [("Rrad", "#2ca02c", "-"), ("Rsrh", "0.5", "--")]:
        if k in c: ax.semilogy(c[k][0], np.clip(c[k][1], 1e-30, None), ls, color=col, lw=1.5)
    if "Rrad" in c and "Rsrh" in c:
        rad, srh = (sum(trapz(y[(x >= a) & (x <= b)], x[(x >= a) & (x <= b)]) for a, b in QWS) for x, y in (c["Rrad"], c["Rsrh"]))
        ax.text(0.03, 0.06, f"in the QWs: R$_{{rad}}$/(R$_{{rad}}$+R$_{{SRH}}$) = {100 * rad / (rad + srh):.1f} %",
                transform=ax.transAxes, fontsize=10.5)
    ax.set(ylim=(1e10, 1e30), ylabel="Recombination rate (cm$^{-3}$ s$^{-1}$)")

PANELS = [(bands, "03_band_diagram", "Band diagram", [("E$_c$", C["ec"], "-"), ("E$_v$", C["ev"], "-"), ("E$_{F,n}$", C["efn"], "--"), ("E$_{F,p}$", C["efp"], "--")]),
          (densities, "04_densities", "Electron and hole densities", [("electrons", C["ec"], "-"), ("holes", C["ev"], "-")]),
          (rates, "05_recombination", "Radiative and SRH recombination", [("radiative", "#2ca02c", "-"), ("SRH", "0.5", "--")])]
if CUTS:
    for draw, name, title, legend in PANELS:
        fig, axs = plt.subplots(len(SNAPS), len(CASES), figsize=(13, 9.8), squeeze=False)
        for ax, ((s, snap), (t, case)), p in zip(axs.flat, [(s, t) for s in SNAPS.items() for t in CASES.items()], "abcd"):
            draw(ax, CUTS.get((s, t), {}))
            ax.set(xlim=(0.06, 0.145), xlabel="y (µm)", title=f"({p}) {snap}, {case}")
            shade(ax)
        fig.legend(handles=[Line2D([], [], color=c, ls=ls, lw=1.5, label=l) for l, c, ls in legend],
                   loc="upper center", bbox_to_anchor=(0.5, 0), ncol=len(legend))
        finish(fig, name, f"{title} at 0.01 mA and 10 mA")

# %% Optional: P at 30 mA vs Al in the EBL and n-GaN doping (tau = 10 ns)
opt = {}
for question, runs in OPTIONAL.items():
    pts = [(label, optical_power(x, R)) for f, label in runs for I, x, R in rrad(f) if abs(I / OPT_I - 1) < 1e-6]
    if len(pts) >= 2:
        opt[question] = pts
if opt:
    fig, axs = plt.subplots(1, len(opt), figsize=(5.4 * len(opt), 4.8), squeeze=False)
    for ax, (question, pts), p in zip(axs[0], opt.items(), "ab"):
        P = [v * 1e3 for _, v in pts]
        ax.plot(range(len(P)), P, "o-", color=C["ec"], ms=7, mec="white")
        ref = next(v * 1e3 for l, v in pts if "ref" in l)
        for i, v in enumerate(P):
            ax.annotate(f"{v:.1f} mW\n({100 * (v / ref - 1):+.1f} %)" if abs(v - ref) > 1e-12 else f"{v:.1f} mW", (i, v),
                        xytext=(0, 9), textcoords="offset points", ha="center", va="bottom", fontsize=10)
        ax.set_xticks(range(len(P)), [l for l, _ in pts])
        ax.set(xlim=(-0.5, len(P) - 0.5), ylim=(0, max(P) * 1.3), ylabel="Optical power at 30 mA (mW)", title=f"({p}) {question}")
    finish(fig, "06_optional_P_30mA", "Optical power at 30 mA (τ = 10 ns)")

# %% Circuit currents: shunt resistor Rp and series resistor Rs (from the same I-V exports)
def circuit(name):
    """{'Rp' | 'Rs' | 'D1': (V, |I|)} from the columns i(shunt_res:0), i(serie_res:in), i(D1:in)."""
    tags = {"shunt_res": "Rp", "serie_res": "Rs", "d1:in": "D1"}
    out = {}
    for c, x, y in pairs(name):
        for k, v in tags.items():
            if k in c.lower():
                V, i = np.unique(x, return_index=True)
                out[v] = (V, np.abs(y[i]))
    return out

CIRC = {t: c for t in TAUS if len(c := circuit(f"IV_tau{t}.csv")) == 3}
if CIRC:
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
    V = np.linspace(0.05, 5, 100)
    for ax, p in zip(axs, "ab"):
        ax.semilogy(V, V / RP, ":", color="0.4", lw=1.5, label=f"V / R$_p$ (R$_p$ = {RP/1e6:g} MΩ)")
    for (t, c), col, mk in zip(CIRC.items(), SERIES, "os^"):
        axs[0].semilogy(*c["Rp"], color=col, lw=1.5, marker=mk, ms=4.5, markevery=0.1, mec="white", label=f"I(R$_p$), {TAUS[t]}")
        axs[1].semilogy(*c["D1"], color=col, lw=1.5, label=f"I(LED), {TAUS[t]}")
    t0, c0 = next(iter(CIRC.items()))
    axs[1].semilogy(*c0["Rp"], "--", color="0.5", lw=1.5, label="I(R$_p$)")
    V_eq = c0["D1"][0][np.argmax(c0["D1"][1] > np.interp(c0["D1"][0], *c0["Rp"]))]
    axs[1].axvline(V_eq, color="0.6", lw=1, ls="-.")
    axs[1].annotate(f"I(LED) = I(R$_p$)\nat {V_eq:.2f} V", (V_eq, np.interp(V_eq, *c0["Rp"])), xytext=(-150, 60), textcoords="offset points",
                    fontsize=11, arrowprops=dict(arrowstyle="->", color="0.3"))
    axs[0].set(xlim=(0, 5), ylim=(1e-8, 1e-5), xlabel="Voltage v(vv) (V)", ylabel="Current (A)", title="(a) current through the shunt resistor")
    axs[1].set(xlim=(0, 5), ylim=(1e-12, 1e-1), xlabel="Voltage v(vv) (V)", ylabel="Current (A)", title="(b) shunt vs LED current")
    axs[0].legend(loc="lower right"); axs[1].legend(loc="lower right")
    finish(fig, "08_I_Rp", f"Shunt resistor R$_p$ = {RP/1e6:g} MΩ")

    fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
    for (t, c), col, mk in zip(CIRC.items(), SERIES, "os^"):
        V, I = c["Rs"]
        style = dict(color=col, lw=1.5, marker=mk, ms=4.5, markevery=0.08, mec="white", label=TAUS[t])
        axs[0].plot(V, I * 1e3, **style)
        axs[1].plot(V, I * RS * 1e3, **style)
    t1 = max(CIRC, key=lambda t: CIRC[t]["Rs"][1][-1])
    Vmax, Imax = CIRC[t1]["Rs"][0][-1], CIRC[t1]["Rs"][1][-1]
    axs[1].annotate(f"{Imax*RS*1e3:.0f} mV at {Vmax:.0f} V, {TAUS[t1]}\n({100 * Imax * RS / Vmax:.0f} % of the applied voltage)",
                    (Vmax, Imax * RS * 1e3), xytext=(-300, 0), textcoords="offset points", va="center", fontsize=11,
                    arrowprops=dict(arrowstyle="->", color="0.3"))
    axs[0].set(xlim=(2.4, 5), ylim=(0, None), xlabel="Voltage v(vv) (V)", ylabel="Current (mA)", title="(a) current through the series resistor")
    axs[1].set(xlim=(2.4, 5), ylim=(0, None), xlabel="Voltage v(vv) (V)", ylabel="I · R$_s$ (mV)", title="(b) voltage drop on R$_s$")
    axs[0].legend(loc="upper left")
    finish(fig, "09_I_Rs", f"Series resistor R$_s$ = {RS:g} Ω")

# %% All I-V curves superimposed, with the regions of the characteristic
if CIRC:
    KT = 0.025852
    def ideality(V, I):
        return 1 / (KT * np.gradient(np.log(np.clip(I, 1e-40, None)), V))
    Vr, Ir = CIRC["10ns"]["D1"] if "10ns" in CIRC else next(iter(CIRC.values()))["D1"]
    nr = ideality(Vr, Ir)
    up = lambda n0: Vr[(Vr > 1.5) & (nr > n0)][0]                  # first voltage above 1.5 V where n exceeds n0
    V_eq = Vr[np.argmax(Ir > np.interp(Vr, *next(iter(CIRC.values()))["Rp"]))]
    REGIONS = [(0.0, 1.0, "#deebf7", "ohmic\n(R$_p$ only)"),
               (1.0, up(2.5), "#e5f5e0", "exponential\nn ≈ 2 (SRH)"),
               (up(2.5), up(7), "#fff7bc", "transition\nn = 2.5 → 7"),
               (up(7), 5.0, "#fde0dd", "contact + R$_s$\nlimited, n > 7")]

    fig, axs = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw={"width_ratios": [1.3, 1]})
    for ax in axs:
        for a, b, col, label in REGIONS[ax is axs[1]:]:
            ax.axvspan(a, b, color=col, alpha=.7, lw=0, zorder=0)
            ax.text((a + b) / 2, 0.97, label, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=10.5, color="0.25")
        ax.axvline(V_eq, color="0.4", lw=1, ls="-.")
    for (t, c), col in zip(CIRC.items(), SERIES):
        axs[0].semilogy(*c["Rs"], color=col, lw=1.5, label=f"I(R$_s$) = total, {TAUS[t]}")
        axs[0].semilogy(*c["D1"], "--", color=col, lw=1.3, label=f"I(LED), {TAUS[t]}")
        axs[1].plot(c["D1"][0], ideality(*c["D1"]), color=col, lw=1.5, label=TAUS[t])
    axs[0].semilogy(*next(iter(CIRC.values()))["Rp"], ":", color="0.3", lw=1.8, label=f"I(R$_p$), R$_p$ = {RP/1e6:g} MΩ")
    axs[0].annotate(f"I(LED) = I(R$_p$) at {V_eq:.2f} V:\nR$_p$ dominates the total below", (V_eq, np.interp(V_eq, *next(iter(CIRC.values()))["Rp"])),
                    xytext=(0.15, 3e-4), fontsize=10.5, arrowprops=dict(arrowstyle="->", color="0.3"))
    axs[1].axhline(2, color="0.4", ls=":", lw=1.2)
    axs[1].text(1.05, 2.3, "n = 2", fontsize=11, color="0.3")
    axs[0].set(xlim=(0, 5), ylim=(1e-18, 1), xlabel="Voltage v(vv) (V)", ylabel="Current (A)", title="(a) total, LED and shunt current")
    axs[1].set(xlim=(1, 5), ylim=(0, 32), xlabel="Voltage v(vv) (V)", ylabel="n = 1 / (kT · d ln I$_{LED}$ / dV)", title="(b) local ideality factor of the LED")
    axs[0].legend(loc="lower right", fontsize=10, ncol=1)
    axs[1].legend(loc="center left")
    finish(fig, "10_IV_regions", "I-V characteristics: regions of operation")

# %% Structure: xMoleFraction for the three Al contents (Al in the EBL, In in the QWs)
STRUCT = {"Al30": "Al 30 % (runs 1–3)", "Al25": "Al 25 % (run 4)", "Al10": "Al 10 % (run 5)"}
xm = {k: c for k in STRUCT if (c := [(x, y) for name, x, y in pairs(f"cut_structure_{k}.csv") if "molefraction" in name.lower()])}
if xm:
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.3, 1]})
    for ax, xl, p in zip(axs, [(0, 0.439), (0.06, 0.145)], "ab"):
        for (k, curves), c, ls in zip(xm.items(), SERIES, ["-", "--", ":"]):
            ax.plot(*curves[0], ls, color=c, lw=1.5, label=STRUCT[k])
        ax.set(xlim=xl, ylim=(0, 0.36), xlabel="y (µm)", ylabel="mole fraction", title=f"({p}) " + ("full device" if p == "a" else "EBL and QWs"))
        shade(ax)
    axs[1].text(0.09, 0.315, "Al$_x$Ga$_{1-x}$N EBL", ha="center", fontsize=10)
    axs[1].text(0.1245, 0.16, "In$_{0.15}$Ga$_{0.85}$N QWs", ha="center", va="bottom", fontsize=10)
    axs[1].legend(loc="upper right")
    finish(fig, "07_structure_xMole", "Composition: Al in the EBL, In = 0.15 in the three QWs")

# %%
with PdfPages("HW05_plots.pdf") as pdf:
    for f in figs:
        pdf.savefig(f)
