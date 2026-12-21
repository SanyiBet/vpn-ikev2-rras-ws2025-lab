import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_DIR = os.path.join(BASE, "datos_csv")
CAP_DIR = os.path.join(BASE, "capturas")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.5,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

def to_float(s):
    return s.astype(str).str.replace(",", ".", regex=False).astype(float)

# ==============================================================================
# FIGURA 1: H1 - Control de acceso y rechazo de intentos no autorizados (E1-E3)
# ==============================================================================
scenarios = ["E1\n(IKEv2 base\nsin NPS)", "E2\n(IKEv2 +\nNPS/RADIUS)", "E3\n(IKEv2 + NPS +\nFirewall WAN)"]
auth_rates, dom_unauth_rej, global_unauth_rej = [], [], []
for sc in ["E1", "E2", "E3"]:
    df = pd.read_csv(os.path.join(CSV_DIR, f"{sc}_h1_access.csv"))
    a_ok = 100.0 * ((df["Category"] == "Authorized_VPN_Group") & (df["Result"] == "ACCEPTED")).sum() / 10.0
    u_rej = 100.0 * ((df["Category"] == "Unauthorized_Domain_User") & (df["Result"] == "REJECTED")).sum() / 10.0
    i_rej = 100.0 * ((df["Category"] == "Invalid_Credentials") & (df["Result"] == "REJECTED")).sum() / 10.0
    auth_rates.append(a_ok)
    dom_unauth_rej.append(u_rej)
    global_unauth_rej.append((u_rej + i_rej) / 2.0)

x = np.arange(len(scenarios))
w = 0.24
fig, ax = plt.subplots(figsize=(8.6, 4.7))
b1 = ax.bar(x - w, auth_rates, width=w, label="Autorizados aceptados (Grupo VPN, n=10)", color="#2E7D32", edgecolor="#1B5E20")
b2 = ax.bar(x, dom_unauth_rej, width=w, label="Dominio NO autorizado rechazado (n=10)", color="#1565C0", edgecolor="#0D47A1")
b3 = ax.bar(x + w, global_unauth_rej, width=w, label="Rechazo global no autorizados (n=20)", color="#D84315", edgecolor="#BF360C")

for bars in [b1, b2, b3]:
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f"{h:.0f}%", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=9.2, fontweight="bold")

ax.set_ylabel("Porcentaje (%)")
ax.set_xticks(x)
ax.set_xticklabels(scenarios)
ax.set_ylim(0, 118)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.15), ncol=3, frameon=True, fontsize=8.0)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
fig.suptitle("Control de acceso VPN IKEv2 por categorÃ­a (H1: verificaciÃ³n funcional, 30 intentos/escenario)",
             fontsize=10.2, fontweight="bold", y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.90])
fig.savefig(os.path.join(CAP_DIR, "fig1_h1_rechazo_acceso.png"))
plt.close(fig)

# ==============================================================================
# FIGURA 2: H2 - Superficie WAN (puertos TCP abiertos) y CPU bajo inundaciones
# ==============================================================================
open_tcp_counts = []
cpu_idle_m, cpu_idle_s = [], []
cpu_syn_m, cpu_syn_s = [], []
cpu_udp_m, cpu_udp_s = [], []

for sc in ["E1", "E2", "E3"]:
    ps = pd.read_csv(os.path.join(CSV_DIR, f"{sc}_h2_portscan.csv"))
    open_tcp_counts.append(int(((ps["Protocol"] == "TCP") & (ps["State"] == "OPEN")).sum()))
    df = pd.read_csv(os.path.join(CSV_DIR, f"{sc}_h2_perf.csv"))
    df["Grp"] = df["Phase"].str.extract(r"^([A-Z]+)")
    pr = df[df["Grp"].isin(["IDLE", "SYN", "UDP"])].groupby(["Grp", "Phase"])["CpuPct"].mean().reset_index()
    for grp, lm, ls in [("IDLE", cpu_idle_m, cpu_idle_s), ("SYN", cpu_syn_m, cpu_syn_s), ("UDP", cpu_udp_m, cpu_udp_s)]:
        vals = pr[pr["Grp"] == grp]["CpuPct"].values
        lm.append(np.mean(vals))
        ls.append(np.std(vals, ddof=1))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.9), gridspec_kw={"width_ratios": [1, 2.15]})

# Panel A: Open WAN TCP Ports
cols_p = ["#C62828", "#C62828", "#2E7D32"]
bp = ax1.bar(["E1", "E2", "E3"], open_tcp_counts, color=cols_p, width=0.52, edgecolor="#222222")
for bar in bp:
    h = bar.get_height()
    ax1.annotate(f"{int(h)}", xy=(bar.get_x() + bar.get_width()/2, h),
                 xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=11, fontweight="bold")
ax1.set_ylabel("Puertos TCP expuestos en WAN")
ax1.set_title("(a) Superficie expuesta en WAN", pad=12)
ax1.set_ylim(0, 10.2)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Panel B: CPU under IDLE / SYN / UDP flood
x2 = np.arange(3)
w2 = 0.25
c1 = ax2.bar(x2 - w2, cpu_idle_m, yerr=cpu_idle_s, capsize=3.5, width=w2, label="Reposo (IDLE)", color="#546E7A")
c2 = ax2.bar(x2, cpu_syn_m, yerr=cpu_syn_s, capsize=3.5, width=w2, label="RÃ¡faga TCP (connect)", color="#E65100")
c3 = ax2.bar(x2 + w2, cpu_udp_m, yerr=cpu_udp_s, capsize=3.5, width=w2, label="RÃ¡faga UDP (512 B)", color="#AD1457")

for bars, stds in [(c1, cpu_idle_s), (c2, cpu_syn_s), (c3, cpu_udp_s)]:
    for bar, sd in zip(bars, stds):
        h = bar.get_height()
        top_y = h + sd
        ax2.annotate(f"{h:.1f}%".replace(".", ","), xy=(bar.get_x() + bar.get_width()/2, top_y),
                     xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=8.3, fontweight="bold")

ax2.set_ylabel("Uso de CPU en SRV-FS01 (%)")
ax2.set_title("(b) Consumo de CPU ante rÃ¡fagas TCP/UDP (media Â± DE)", pad=28)
ax2.set_xticks(x2)
ax2.set_xticklabels(["E1\n(Sin cortafuegos*)", "E2\n(Sin cortafuegos*)", "E3\n(Cortafuegos estricto)"])
ax2.set_ylim(0, 114)
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, fontsize=8.2, frameon=True)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.suptitle("ExposiciÃ³n WAN y carga de CPU ante rÃ¡fagas (*E1â€“E2 con cortafuegos desactivado deliberadamente)",
             fontsize=10.2, fontweight="bold", y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(os.path.join(CAP_DIR, "fig2_h2_cpu_ataques.png"))
plt.close(fig)

# ==============================================================================
# FIGURA 3: H3 - DesempeÃ±o del tÃºnel IKEv2 (Latencia RTT y Ancho de banda TCP/UDP)
# ==============================================================================
labels_h3 = ["Ref.\n(Sin VPN)", "E1\n(IKEv2)", "E2\n(+NPS)", "E3\n(+Cortafuegos)"]
prefixes_h3 = ["ref_novpn", "E1_h3", "E2_h3", "E3_h3"]
rtt_m, rtt_s, tcp_m, tcp_s, udp_m, udp_s, jit_m, jit_s = [], [], [], [], [], [], [], []
for pf in prefixes_h3:
    dp = pd.read_csv(os.path.join(CSV_DIR, f"{pf}_ping.csv"))
    dt = pd.read_csv(os.path.join(CSV_DIR, f"{pf}_iperf_tcp.csv"))
    du = pd.read_csv(os.path.join(CSV_DIR, f"{pf}_iperf_udp.csv"))
    r = to_float(dp["AvgMs"])
    t = to_float(dt["ThroughputMbps"])
    u = to_float(du["ThroughputMbps"])
    j = to_float(du["JitterMs"])
    rtt_m.append(r.mean()); rtt_s.append(r.std(ddof=1))
    tcp_m.append(t.mean()); tcp_s.append(t.std(ddof=1))
    udp_m.append(u.mean()); udp_s.append(u.std(ddof=1))
    jit_m.append(j.mean()); jit_s.append(j.std(ddof=1))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.9))

# Panel A: RTT Latency & UDP Jitter
x3 = np.arange(len(labels_h3))
w3 = 0.34
r1 = ax1.bar(x3 - w3/2, rtt_m, yerr=rtt_s, capsize=3.5, width=w3, label="Latencia RTT ICMP (ms)", color="#1565C0")
r2 = ax1.bar(x3 + w3/2, jit_m, yerr=jit_s, capsize=3.5, width=w3, label="Jitter UDP iPerf3 (ms)", color="#00838F")
for bars, stds in [(r1, rtt_s), (r2, jit_s)]:
    for bar, sd in zip(bars, stds):
        h = bar.get_height()
        ax1.annotate(f"{h:.2f}".replace(".", ","), xy=(bar.get_x() + bar.get_width()/2, h + sd),
                     xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=8.3, fontweight="bold")
ax1.set_ylabel("Milisegundos (ms)")
ax1.set_title("(a) Latencia RTT y jitter (n = 10 corridas)", pad=26)
ax1.set_xticks(x3)
ax1.set_xticklabels(labels_h3)
ax1.set_ylim(0, 4.7)
ax1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, fontsize=8.2, frameon=True)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Panel B: TCP & UDP Throughput (E1, E2, E3 vs 0.2 Mbps threshold)
x3v = np.arange(3)
b_tcp = ax2.bar(x3v - w3/2, tcp_m[1:], yerr=tcp_s[1:], capsize=3.5, width=w3, label="TCP (Mbps)", color="#2E7D32")
b_udp = ax2.bar(x3v + w3/2, udp_m[1:], yerr=udp_s[1:], capsize=3.5, width=w3, label="UDP 50M (Mbps)", color="#6A1B9A")
ax2.axhline(0.2, color="#D32F2F", linestyle="--", linewidth=1.6, label="Umbral (0,2 Mbps)")
for bars, stds in [(b_tcp, tcp_s[1:]), (b_udp, udp_s[1:])]:
    for bar, sd in zip(bars, stds):
        h = bar.get_height()
        ax2.annotate(f"{h:.1f}".replace(".", ","), xy=(bar.get_x() + bar.get_width()/2, h + sd),
                     xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
ax2.set_ylabel("Rendimiento efectivo (Mbps)")
ax2.set_title(f"(b) Rendimiento del tÃºnel (Ref. TCP = {tcp_m[0]:.1f} Mbps)".replace(".", ","), pad=26)
ax2.set_xticks(x3v)
ax2.set_xticklabels(labels_h3[1:])
ax2.set_ylim(0, 68)
ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, fontsize=8.0, frameon=True)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.suptitle("DesempeÃ±o del tÃºnel VPN IKEv2 frente a la lÃ­nea base y al umbral de teletrabajo (H3)",
             fontsize=11.0, fontweight="bold", y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(os.path.join(CAP_DIR, "fig3_h3_desempeno_tunel.png"))
plt.close(fig)

# ==============================================================================
# FIGURA 4: Bloque C - Disponibilidad VPN bajo rÃ¡fagas (C3+C5) y validez (C2/C4)
# ==============================================================================
av = pd.read_csv(os.path.join(CSV_DIR, "C3_availability_under_burst.csv"))
c3_pf = pd.read_csv(os.path.join(CSV_DIR, "C3_perf_kernel.csv"))
c3_hc = pd.read_csv(os.path.join(CSV_DIR, "C3_host_cpu.csv"))
c3_pf["ts"] = pd.to_datetime(c3_pf["Timestamp"])
c3_hc["ts"] = pd.to_datetime(c3_hc["Timestamp"])
c3_m = pd.merge_asof(c3_pf.sort_values("ts"), c3_hc.sort_values("ts")[["ts", "Phase", "HostCpuPct"]],
                     on="ts", direction="nearest", tolerance=pd.Timedelta("2s"))
c3_m["Cond"] = c3_m["Phase"].astype(str).str.replace(r"_\d+$", "", regex=True)

cond_keys = ["TCP_Closed", "UDP_Closed", "UDP_IKE_Allowed"]
cond_lbls = ["TCP\ncerrados\n(13,2 kpps)", "UDP\ncerrados\n(42,7 kpps)", "UDP 500/4500\npermitidos\n(27,7 kpps)"]
succ_pct, dpc_mean, conn_mean, conn_sd, conn_med = [], [], [], [], []
for ck in cond_keys:
    sub = av[av["Condition"] == ck]
    succ_pct.append(100.0 * sub["ConnectSuccess"].mean())
    dpc_mean.append(c3_m[c3_m["Cond"] == ck]["DpcPct"].mean())
    ok_t = sub[sub["ConnectSuccess"] == 1]["ConnectMs"].values / 1000.0
    conn_mean.append(np.mean(ok_t))
    conn_sd.append(np.std(ok_t, ddof=1))
    conn_med.append(np.median(ok_t))

c2a_t = to_float(pd.read_csv(os.path.join(CSV_DIR, "C2_E3a_tcp.csv"))["ThroughputMbps"])
c2b_t = to_float(pd.read_csv(os.path.join(CSV_DIR, "C2_E3b_tcp.csv"))["ThroughputMbps"])
c4n_t = to_float(pd.read_csv(os.path.join(CSV_DIR, "C4_novpn_fs01_tcp.csv"))["ThroughputMbps"])
c4v_t = to_float(pd.read_csv(os.path.join(CSV_DIR, "C4_vpn_fs01_tcp.csv"))["ThroughputMbps"])

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.6, 4.9), gridspec_kw={"width_ratios": [1.15, 1.0, 1.25]})

# Panel A: C3+C5 Availability (%) vs Kernel % DPC Time
x4 = np.arange(3)
w4 = 0.35
b_s = ax1.bar(x4 - w4/2, succ_pct, width=w4, label="Ã‰xito conexiÃ³n VPN (%)", color="#1565C0", edgecolor="#0D47A1")
b_d = ax1.bar(x4 + w4/2, dpc_mean, width=w4, label="SRV-FS01 % DPC Time", color="#E65100", edgecolor="#BF360C")
for bar in b_s:
    h = bar.get_height()
    ax1.annotate(f"{h:.0f}%", xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                 textcoords="offset points", ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#0D47A1")
for bar in b_d:
    h = bar.get_height()
    ax1.annotate(f"{h:.1f}%".replace(".", ","), xy=(bar.get_x() + bar.get_width()/2, h), xytext=(0, 3),
                 textcoords="offset points", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#BF360C")
ax1.set_ylabel("Porcentaje (%)")
ax1.set_title("(a) Disponibilidad VPN y % DPC Time", pad=26)
ax1.set_xticks(x4)
ax1.set_xticklabels(cond_lbls, fontsize=8.3)
ax1.set_ylim(0, 92)
ax1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=1, fontsize=7.8, frameon=True)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Panel B: VPN Setup Time (s) under bursts (only successful connections: n=7, n=3, n=5)
cols_t = ["#2E7D32", "#F57C00", "#C62828"]
ok_counts = [int(av[av["Condition"] == ck]["ConnectSuccess"].sum()) for ck in cond_keys]
bt = ax2.bar(x4, conn_mean, yerr=conn_sd, capsize=3.5, width=0.52, color=cols_t, edgecolor="#222222")
for bar, sd, md, nk in zip(bt, conn_sd, conn_med, ok_counts):
    h = bar.get_height()
    lbl = f"{h:.2f} s\n(Mdn {md:.2f}; n={nk})".replace(".", ",")
    ax2.annotate(lbl, xy=(bar.get_x() + bar.get_width()/2, h + sd),
                 xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=7.6, fontweight="bold")
ax2.set_ylabel("Tiempo de establecimiento VPN (s)")
ax2.set_title("(b) Demora IKEv2 (sesiones exitosas)", pad=26)
ax2.set_xticks(x4)
ax2.set_xticklabels(cond_lbls, fontsize=8.3)
ax2.set_ylim(0, 18.2)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

# Panel C: Factor-control TCP Throughput (log scale)
y_lbls = [
    "VPN IKEv2\na SRV-FS01 (15 s)",
    "E3 sin registro\na SRV-DC01 (8 s)",
    "E3 con registro\na SRV-DC01 (8 s)",
    "Sin VPN (con filtro)\na SRV-FS01 (15 s)",
]
y_means = [c4v_t.mean(), c2a_t.mean(), c2b_t.mean(), c4n_t.mean()]
y_sds   = [c4v_t.std(ddof=1), c2a_t.std(ddof=1), c2b_t.std(ddof=1), c4n_t.std(ddof=1)]
y_cols  = ["#6A1B9A", "#00838F", "#2E7D32", "#455A64"]
y_pos = np.arange(len(y_lbls))
bh = ax3.barh(y_pos, y_means, xerr=y_sds, capsize=3.0, height=0.55, color=y_cols, edgecolor="#222222")
ax3.set_xscale("log")
ax3.set_xlim(5, 1800)
for bar, m, sd in zip(bh, y_means, y_sds):
    ax3.annotate(f"{m:.1f} Mbps".replace(".", ","), xy=(m + sd, bar.get_y() + bar.get_height()/2),
                 xytext=(5, 0), textcoords="offset points", ha="left", va="center", fontsize=8.3, fontweight="bold")
ax3.set_yticks(y_pos)
ax3.set_yticklabels(y_lbls, fontsize=8.2)
ax3.set_xlabel("Rendimiento TCP efectivo (Mbps, escala log)")
ax3.set_title("(c) Control de rendimiento TCP", pad=26)
ax3.spines["top"].set_visible(False)
ax3.spines["right"].set_visible(False)

fig.suptitle("Verificaciones complementarias de disponibilidad bajo rÃ¡fagas y control de desempeÃ±o (n = 10)",
             fontsize=10.5, fontweight="bold", y=0.98)
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig(os.path.join(CAP_DIR, "fig4_bloque_c_resiliencia_y_validez.png"))
plt.close(fig)

print("Polished fig1, fig2, fig3, and NEW fig4 successfully!")

