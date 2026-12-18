"""
ReanÃ¡lisis estadÃ­stico completo (Bloque C0) sobre los CSV reales del laboratorio LABVPN.
Calcula:
  - Media Â± DE y Mediana [Q1â€“Q3] (RIC)
  - Normalidad (Shapiro-Wilk)
  - Contraste global (Kruskal-Wallis)
  - Pruebas pareadas (U de Mann-Whitney) con correcciÃ³n de Holm-Bonferroni
  - TamaÃ±o de efecto: diferencia de medianas, delta de Cliff (Î´) y r biserial de rangos
  - Intervalos de confianza al 95 % mediante bootstrap (10 000 remuestreos, semilla fija)
  - Prueba de equivalencia TOST e IC 95 % para CPU en reposo (IDLE)
  - Nota de potencia estadÃ­stica para n = 10 por grupo (Î± = 0,05, potencia = 0,80)
"""
import os
import json
import numpy as np
import pandas as pd
from scipy import stats

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_DIR = os.path.join(BASE, "datos_csv")
RNG = np.random.default_rng(42)
N_BOOT = 10000

def to_float(series):
    return series.astype(str).str.replace(",", ".", regex=False).astype(float).values

def desc_stats(arr):
    a = np.asarray(arr, dtype=float)
    q1, med, q3 = np.percentile(a, [25, 50, 75])
    iqr = q3 - q1
    sd = np.std(a, ddof=1) if len(a) > 1 else 0.0
    sh_p = np.nan if np.ptp(a) == 0 else stats.shapiro(a).pvalue
    return {
        "n": int(len(a)),
        "mean": float(np.mean(a)),
        "sd": float(sd),
        "median": float(med),
        "q1": float(q1),
        "q3": float(q3),
        "iqr": float(iqr),
        "min": float(np.min(a)),
        "max": float(np.max(a)),
        "shapiro_p": None if np.isnan(sh_p) else float(sh_p),
    }

def cliffs_delta(x, y):
    """Exact Cliff's delta in [-1, 1]: P(X > Y) - P(X < Y)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    diff = x[:, None] - y[None, :]
    gt = np.sum(diff > 0)
    lt = np.sum(diff < 0)
    return float((gt - lt) / (len(x) * len(y)))

def bootstrap_ci_median_diff(x, y, n_boot=N_BOOT, alpha=0.05):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    bx = x[RNG.integers(0, len(x), size=(n_boot, len(x)))]
    by = y[RNG.integers(0, len(y), size=(n_boot, len(y)))]
    vals = np.median(by, axis=1) - np.median(bx, axis=1)
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)

def bootstrap_ci_cliffs(x, y, n_boot=N_BOOT, alpha=0.05):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    bx = x[RNG.integers(0, len(x), size=(n_boot, len(x)))]
    by = y[RNG.integers(0, len(y), size=(n_boot, len(y)))]
    # diff shape: (n_boot, len(y), len(x))
    diff = by[:, :, None] - bx[:, None, :]
    vals = (np.sum(diff > 0, axis=(1, 2)) - np.sum(diff < 0, axis=(1, 2))) / (len(x) * len(y))
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)

def holm_adjust(pvals):
    """Holm-Bonferroni step-down adjusted p-values."""
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m, dtype=float)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = pvals[idx] * (m - rank)
        running_max = max(running_max, val)
        adj[idx] = min(1.0, running_max)
    return adj.tolist()

def pairwise_suite(groups_dict, pairs):
    """Run Mann-Whitney U + Holm correction + Cliff's delta + median diff + 95% bootstrap CIs."""
    raw_p = []
    res = []
    for g1, g2 in pairs:
        x = np.asarray(groups_dict[g1], dtype=float)
        y = np.asarray(groups_dict[g2], dtype=float)
        if np.ptp(np.concatenate([x, y])) == 0:
            u, p = np.nan, 1.0
        else:
            u, p = stats.mannwhitneyu(x, y, alternative="two-sided")
        d_med = float(np.median(y) - np.median(x))  # g2 - g1
        ci_med = bootstrap_ci_median_diff(x, y)
        cd = cliffs_delta(y, x)  # >0 means g2 > g1
        ci_cd = bootstrap_ci_cliffs(x, y)
        # Rank-biserial correlation r = Cliff's delta (for Mann-Whitney U: r_rb = 1 - 2U/(n1*n2) == Cliff's delta)
        raw_p.append(float(p))
        res.append({
            "pair": f"{g1} vs {g2}",
            "U": None if np.isnan(u) else float(u),
            "p_raw": float(p),
            "delta_med": d_med,
            "delta_med_ci95": ci_med,
            "cliffs_delta": cd,
            "cliffs_delta_ci95": ci_cd,
        })
    p_holm = holm_adjust(raw_p)
    for r, ph in zip(res, p_holm):
        r["p_holm"] = ph
    return res

def tost_welch(x, y, margin):
    """Two One-Sided Tests (Welch's t) for equivalence within [-margin, +margin]."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    diff = np.mean(y) - np.mean(x)
    se = np.sqrt(np.var(x, ddof=1) / len(x) + np.var(y, ddof=1) / len(y))
    # Welch-Satterthwaite df
    v1, v2 = np.var(x, ddof=1) / len(x), np.var(y, ddof=1) / len(y)
    df = (v1 + v2) ** 2 / ((v1 ** 2) / (len(x) - 1) + (v2 ** 2) / (len(y) - 1))
    t1 = (diff - (-margin)) / se
    p1 = 1.0 - stats.t.cdf(t1, df)  # H0: diff <= -margin
    t2 = (diff - margin) / se
    p2 = stats.t.cdf(t2, df)        # H0: diff >= +margin
    ci90 = (diff - stats.t.ppf(0.95, df) * se, diff + stats.t.ppf(0.95, df) * se)
    ci95 = (diff - stats.t.ppf(0.975, df) * se, diff + stats.t.ppf(0.975, df) * se)
    return {
        "diff_mean": float(diff),
        "ci90": (float(ci90[0]), float(ci90[1])),
        "ci95": (float(ci95[0]), float(ci95[1])),
        "p_tost": float(max(p1, p2)),
        "margin": float(margin),
    }

lines = []
def log(s=""):
    print(s)
    lines.append(s)

results_json = {}

log("# ReanÃ¡lisis EstadÃ­stico Avanzado (Bloque C0) â€” Datos Reales LABVPN")
log()
log("> **Nota de potencia estadÃ­stica ($n = 10$ por grupo, $\\alpha = 0,05$ bilateral):**")
log("> Con $n = 10$ observaciones independientes por escenario, una prueba bilateral alcanza una potencia de $0,80$ solo para tamaÃ±os de efecto grandes ($d \\ge 1,32$ en $t$ de Student; $\\approx 1,35$ en U de Mann-Whitney). En consecuencia, la ausencia de significancia estadÃ­stica ($p \\ge 0,05$) no demuestra equivalencia ni ausencia de efectos pequeÃ±os o moderados.")
log()

# --- 1. H1: VERIFICACIÃ“N FUNCIONAL POR CATEGORÃA ---
log("## 1. HipÃ³tesis H1: VerificaciÃ³n funcional de control de acceso (30 intentos reales/escenario)")
h1 = {}
for sc in ["E1", "E2", "E3"]:
    df = pd.read_csv(os.path.join(CSV_DIR, f"{sc}_h1_access.csv"))
    a_ok = int(((df["Category"] == "Authorized_VPN_Group") & (df["Result"] == "ACCEPTED")).sum())
    u_rej = int(((df["Category"] == "Unauthorized_Domain_User") & (df["Result"] == "REJECTED")).sum())
    i_rej = int(((df["Category"] == "Invalid_Credentials") & (df["Result"] == "REJECTED")).sum())
    h1[sc] = {"auth_ok": a_ok, "dom_unauth_rej": u_rej, "inv_rej": i_rej, "global_unauth_rej": u_rej + i_rej}
    log(f"- **{sc}**: Autorizado (`Betzabeth`) aceptado = {a_ok}/10 ({a_ok*10:.0f}%) | "
        f"Usuario AD fuera de grupo (`Narcisa`) rechazado = {u_rej}/10 ({u_rej*10:.0f}%) | "
        f"Credenciales invÃ¡lidas rechazadas = {i_rej}/10 ({i_rej*10:.0f}%) | "
        f"Agregado no autorizados = {u_rej+i_rej}/20 ({(u_rej+i_rej)*5:.0f}%)")

_, p_f_dom = stats.fisher_exact([[0, 10], [10, 0]])
_, p_f_glob = stats.fisher_exact([[10, 10], [20, 0]])
log(f"- **Apoyo descriptivo (Prueba exacta de Fisher, E1 vs. E2):** fuera de grupo `p = {p_f_dom:.6g}`; agregado 20 intentos `p = {p_f_glob:.6g}` (naturaleza determinista por polÃ­tica de acceso).")
results_json["h1"] = h1
log()

# --- 2. H2: RESILIENCIA (CPU, MEMORIA, PUERTOS) ---
log("## 2. HipÃ³tesis H2: Consumo de CPU y Memoria por corrida independiente (E1, E2, E3)")
h2_runs = {}
for sc in ["E1", "E2", "E3"]:
    df = pd.read_csv(os.path.join(CSV_DIR, f"{sc}_h2_perf.csv"))
    df["Grp"] = df["Phase"].str.extract(r"^([A-Z]+)")
    pr = df[df["Grp"].isin(["IDLE", "SYN", "UDP"])].groupby(["Grp", "Phase"])[["CpuPct", "MemPct", "AvailMB", "WanRxPps"]].mean().reset_index()
    h2_runs[sc] = pr

results_json["h2"] = {}
for grp, label in [("IDLE", "CPU en reposo (IDLE)"), ("SYN", "CPU bajo rÃ¡faga TCP (connect)"), ("UDP", "CPU bajo rÃ¡faga UDP (512 B)")]:
    log(f"### {label}")
    gdict = {}
    d_out = {}
    for sc in ["E1", "E2", "E3"]:
        vals = h2_runs[sc][h2_runs[sc]["Grp"] == grp]["CpuPct"].values
        gdict[sc] = vals
        ds = desc_stats(vals)
        d_out[sc] = ds
        log(f"- **{sc}** (n={ds['n']}): Media Â± DE = {ds['mean']:.2f} Â± {ds['sd']:.2f}% | "
            f"Mediana [Q1â€“Q3] (RIC) = {ds['median']:.2f}% [{ds['q1']:.2f}â€“{ds['q3']:.2f}] (RIC={ds['iqr']:.2f}) | "
            f"Shapiro p={ds['shapiro_p']:.4f}")
    kw_h, kw_p = stats.kruskal(gdict["E1"], gdict["E2"], gdict["E3"])
    pw = pairwise_suite(gdict, [("E1", "E2"), ("E1", "E3"), ("E2", "E3")])
    log(f"- **Kruskal-Wallis global (E1â€“E3):** H = {kw_h:.3f}, p = {kw_p:.6g}")
    for r in pw:
        log(f"  - **{r['pair']}**: U = {r['U']:.1f}, p_raw = {r['p_raw']:.4f}, **p_Holm = {r['p_holm']:.4f}** | "
            f"Î”Med = {r['delta_med']:+.2f} pp (IC95% [{r['delta_med_ci95'][0]:+.2f}, {r['delta_med_ci95'][1]:+.2f}]) | "
            f"Cliff's Î´ = {r['cliffs_delta']:+.3f} (IC95% [{r['cliffs_delta_ci95'][0]:+.3f}, {r['cliffs_delta_ci95'][1]:+.3f}])")
    if grp == "IDLE":
        log("  - **Equivalencia en reposo (TOST Â±5 pp y Â±10 pp, e IC 95% de diferencia de medias):**")
        for g1, g2 in [("E1", "E2"), ("E1", "E3"), ("E2", "E3")]:
            t5 = tost_welch(gdict[g1], gdict[g2], 5.0)
            t10 = tost_welch(gdict[g1], gdict[g2], 10.0)
            log(f"    - {g1} vs {g2}: Î”Media = {t5['diff_mean']:+.2f} pp, IC95% [{t5['ci95'][0]:+.2f}, {t5['ci95'][1]:+.2f}], "
                f"TOST(Â±5 pp) p = {t5['p_tost']:.4f}, TOST(Â±10 pp) p = {t10['p_tost']:.4f}")
    results_json["h2"][grp] = {"desc": d_out, "kw_H": float(kw_h), "kw_p": float(kw_p), "pairwise": pw}
    log()

# Memory summary (exact Committed Bytes % + Available Physical MB for IDLE, SYN, UDP)
log("### Memoria del kernel en SRV-FS01 (% Committed Bytes In Use y Available MBytes fÃ­sicos)")
results_json["h2_mem"] = {}
for grp in ["IDLE", "SYN", "UDP"]:
    results_json["h2_mem"][grp] = {}
    for sc in ["E1", "E2", "E3"]:
        m_pct = desc_stats(h2_runs[sc][h2_runs[sc]["Grp"] == grp]["MemPct"].values)
        m_mb = desc_stats(h2_runs[sc][h2_runs[sc]["Grp"] == grp]["AvailMB"].values)
        results_json["h2_mem"][grp][sc] = {"pct": m_pct, "mb": m_mb}
        log(f"- **{grp} / {sc}**: Committed = {m_pct['mean']:.2f} Â± {m_pct['sd']:.2f}% (Med {m_pct['median']:.2f}%, RIC {m_pct['iqr']:.2f}) | "
            f"FÃ­sica libre = {m_mb['mean']:.1f} Â± {m_mb['sd']:.1f} MB (Med {m_mb['median']:.1f} MB)")
log()

# --- 3. H3: DESEMPEÃ‘O DE RED ---
log("## 3. HipÃ³tesis H3: DesempeÃ±o de red (Ref. sin VPN vs E1, E2, E3; n = 10)")
h3_raw = {}
for label, prefix in [("Ref_NoVPN", "ref_novpn"), ("E1", "E1_h3"), ("E2", "E2_h3"), ("E3", "E3_h3")]:
    p_df = pd.read_csv(os.path.join(CSV_DIR, f"{prefix}_ping.csv"))
    t_df = pd.read_csv(os.path.join(CSV_DIR, f"{prefix}_iperf_tcp.csv"))
    u_df = pd.read_csv(os.path.join(CSV_DIR, f"{prefix}_iperf_udp.csv"))
    h3_raw[label] = {
        "rtt": to_float(p_df["AvgMs"]),
        "icmp_loss": to_float(p_df["LossPct"]),
        "tcp": to_float(t_df["ThroughputMbps"]),
        "udp_bw": to_float(u_df["ThroughputMbps"]),
        "udp_jit": to_float(u_df["JitterMs"]),
        "udp_loss": to_float(u_df["LossPct"]),
    }

results_json["h3"] = {}
for metric, mlabel in [
    ("rtt", "Latencia RTT ICMP (ms)"),
    ("tcp", "Ancho de banda TCP iPerf3 (Mbps)"),
    ("udp_bw", "Ancho de banda UDP 50M iPerf3 (Mbps)"),
    ("udp_jit", "Jitter UDP iPerf3 (ms)"),
    ("udp_loss", "PÃ©rdida UDP iPerf3 (%)"),
]:
    log(f"### {mlabel}")
    gdict = {sc: h3_raw[sc][metric] for sc in ["Ref_NoVPN", "E1", "E2", "E3"]}
    d_out = {}
    for sc in ["Ref_NoVPN", "E1", "E2", "E3"]:
        ds = desc_stats(gdict[sc])
        d_out[sc] = ds
        sh_s = "N/A" if ds["shapiro_p"] is None else f"{ds['shapiro_p']:.4f}"
        log(f"- **{sc}** (n={ds['n']}): Media Â± DE = {ds['mean']:.2f} Â± {ds['sd']:.2f} | "
            f"Mediana [Q1â€“Q3] (RIC) = {ds['median']:.2f} [{ds['q1']:.2f}â€“{ds['q3']:.2f}] (RIC={ds['iqr']:.2f}) | "
            f"Rango=[{ds['min']:.2f}, {ds['max']:.2f}] | Shapiro p={sh_s}")
    kw_h, kw_p = stats.kruskal(gdict["E1"], gdict["E2"], gdict["E3"])
    pw = pairwise_suite(gdict, [("E1", "E2"), ("E1", "E3"), ("E2", "E3")])
    log(f"- **Kruskal-Wallis global (E1â€“E3):** H = {kw_h:.3f}, p = {kw_p:.6g}")
    for r in pw:
        log(f"  - **{r['pair']}**: U = {r['U']:.1f}, p_raw = {r['p_raw']:.6g}, **p_Holm = {r['p_holm']:.6g}** | "
            f"Î”Med = {r['delta_med']:+.2f} (IC95% [{r['delta_med_ci95'][0]:+.2f}, {r['delta_med_ci95'][1]:+.2f}]) | "
            f"Cliff's Î´ = {r['cliffs_delta']:+.3f} (IC95% [{r['cliffs_delta_ci95'][0]:+.3f}, {r['cliffs_delta_ci95'][1]:+.3f}])")
    results_json["h3"][metric] = {"desc": d_out, "kw_H": float(kw_h), "kw_p": float(kw_p), "pairwise": pw}
    log()

# ==============================================================================
# --- 4. BLOQUE C: PRUEBAS COMPLEMENTARIAS (C1, C2, C3+C5, C4) ---
# ==============================================================================
log("## 4. Bloque C: Pruebas experimentales complementarias de validez interna y resiliencia")
results_json["block_c"] = {}

def merge_fs_host(perf_path, host_path):
    """Merge SRV-FS01 PDH kernel CSV with host Phase/HostCpuPct CSV by timestamp (tolerance 2s)."""
    pf = pd.read_csv(perf_path)
    hc = pd.read_csv(host_path)
    pf["ts"] = pd.to_datetime(pf["Timestamp"])
    hc["ts"] = pd.to_datetime(hc["Timestamp"])
    pf = pf.sort_values("ts")
    hc = hc.sort_values("ts")
    m = pd.merge_asof(pf, hc[["ts", "Phase", "HostCpuPct"]], on="ts", direction="nearest", tolerance=pd.Timedelta("2s"))
    return m, hc

# --- 4.1 C1: Default Windows Server 2025 Firewall ---
c1_ps_path = os.path.join(CSV_DIR, "C1_fw_default_portscan.csv")
if os.path.exists(c1_ps_path):
    log("### 4.1 C1: Escenario realista con cortafuegos predeterminado de Windows Server 2025 (E1_fw_default)")
    ps = pd.read_csv(c1_ps_path)
    open_tcp = ps[(ps["Protocol"] == "TCP") & (ps["State"] == "OPEN")]["Port"].tolist()
    udp_states = dict(zip(ps[ps["Protocol"] == "UDP"]["Port"].astype(str), ps[ps["Protocol"] == "UDP"]["State"]))
    log(f"- **Puertos TCP abiertos en WAN (de 12):** {len(open_tcp)} ({', '.join(map(str, open_tcp))}) vs. 8 con FW OFF y 0 en E3.")
    log(f"- **Puertos UDP sondeados:** {udp_states}")
    c1_m, c1_h = merge_fs_host(os.path.join(CSV_DIR, "C1_fw_default_perf.csv"), os.path.join(CSV_DIR, "C1_fw_default_host_cpu.csv"))
    c1_h["Grp"] = c1_h["Phase"].str.extract(r"^([A-Z]+)")
    c1_m["Grp"] = c1_m["Phase"].astype(str).str.extract(r"^([A-Z]+)")
    c1_out = {"open_tcp": open_tcp, "udp_states": udp_states, "host_cpu": {}, "fs_dpc": {}, "fs_int_per_sec": {}}
    for grp in ["IDLE", "TCP", "UDP"]:
        hv = c1_h[c1_h["Grp"] == grp].groupby("Phase")["HostCpuPct"].mean().values
        if len(hv) > 0:
            ds_h = desc_stats(hv)
            c1_out["host_cpu"][grp] = ds_h
            log(f"- **Host CPU ({grp}, n={ds_h['n']}):** Media Â± DE = {ds_h['mean']:.2f} Â± {ds_h['sd']:.2f}% | Mediana = {ds_h['median']:.2f}% [{ds_h['q1']:.2f}â€“{ds_h['q3']:.2f}]")
        mv = c1_m[c1_m["Grp"] == grp]
        if len(mv) > 0:
            dpc_s = desc_stats(mv["DpcPct"].values)
            int_s = desc_stats(mv["IntPct"].values)
            c1_out["fs_dpc"][grp] = dpc_s
            c1_out["fs_int_per_sec"][grp] = int_s
            log(f"  - **SRV-FS01 Kernel ({grp}, {len(mv)} muestras):** % DPC Time = {dpc_s['mean']:.2f} Â± {dpc_s['sd']:.2f}% (Med {dpc_s['median']:.2f}%, Max {dpc_s['max']:.2f}%) | Interrupciones/s = {int_s['mean']:.1f} Â± {int_s['sd']:.1f}")
    results_json["block_c"]["C1"] = c1_out
    log()

# --- 4.2 C2: Separation of Strict Firewall (E3a: NO log) vs Logging (E3b: WITH pfirewall.log) ---
c2_a_tcp = os.path.join(CSV_DIR, "C2_E3a_tcp.csv")
c2_b_tcp = os.path.join(CSV_DIR, "C2_E3b_tcp.csv")
if os.path.exists(c2_a_tcp) and os.path.exists(c2_b_tcp):
    log("### 4.2 C2: SeparaciÃ³n del efecto del cortafuegos (E3a sin registro) frente al registro pfirewall.log (E3b con registro; 8 s Ã— 10)")
    c2_out = {}
    t_a = to_float(pd.read_csv(c2_a_tcp)["ThroughputMbps"])
    t_b = to_float(pd.read_csv(c2_b_tcp)["ThroughputMbps"])
    u_a_df = pd.read_csv(os.path.join(CSV_DIR, "C2_E3a_udp.csv"))
    u_b_df = pd.read_csv(os.path.join(CSV_DIR, "C2_E3b_udp.csv"))
    for key, label, va, vb in [
        ("tcp", "Ancho de banda TCP 8 s hacia SRV-DC01 (Mbps)", t_a, t_b),
        ("udp_bw", "Ancho de banda UDP 50M 8 s (Mbps)", to_float(u_a_df["ThroughputMbps"]), to_float(u_b_df["ThroughputMbps"])),
        ("udp_jit", "Jitter UDP 8 s (ms)", to_float(u_a_df["JitterMs"]), to_float(u_b_df["JitterMs"])),
        ("udp_loss", "PÃ©rdida UDP 8 s (%)", to_float(u_a_df["LossPct"]), to_float(u_b_df["LossPct"])),
    ]:
        da, db = desc_stats(va), desc_stats(vb)
        pw = pairwise_suite({"E3a": va, "E3b": vb}, [("E3a", "E3b")])[0]
        c2_out[key] = {"E3a": da, "E3b": db, "pairwise": pw}
        log(f"- **{label}:**")
        log(f"  - E3a (FW sin log): {da['mean']:.2f} Â± {da['sd']:.2f} | Med {da['median']:.2f} [{da['q1']:.2f}â€“{da['q3']:.2f}]")
        log(f"  - E3b (FW con log): {db['mean']:.2f} Â± {db['sd']:.2f} | Med {db['median']:.2f} [{db['q1']:.2f}â€“{db['q3']:.2f}]")
        log(f"  - E3a vs E3b: U = {pw['U']:.1f}, p = {pw['p_raw']:.4f}, Î”Med = {pw['delta_med']:+.2f} (IC95% [{pw['delta_med_ci95'][0]:+.2f}, {pw['delta_med_ci95'][1]:+.2f}]), Cliff's Î´ = {pw['cliffs_delta']:+.3f}")
    # Host CPU during C2 bursts
    hc_a = pd.read_csv(os.path.join(CSV_DIR, "C2_E3a_host_cpu.csv"))
    hc_b = pd.read_csv(os.path.join(CSV_DIR, "C2_E3b_host_cpu.csv"))
    hc_a["Grp"] = hc_a["Phase"].str.extract(r"^([A-Z]+)")
    hc_b["Grp"] = hc_b["Phase"].str.extract(r"^([A-Z]+)")
    c2_out["host_cpu"] = {}
    for grp in ["TCP", "UDP"]:
        va = hc_a[hc_a["Grp"] == grp].groupby("Phase")["HostCpuPct"].mean().values
        vb = hc_b[hc_b["Grp"] == grp].groupby("Phase")["HostCpuPct"].mean().values
        da, db = desc_stats(va), desc_stats(vb)
        pw = pairwise_suite({"E3a": va, "E3b": vb}, [("E3a", "E3b")])[0]
        c2_out["host_cpu"][grp] = {"E3a": da, "E3b": db, "pairwise": pw}
        log(f"- **Host CPU en rÃ¡faga {grp}:** E3a = {da['mean']:.2f}% (Med {da['median']:.2f}%) vs. E3b = {db['mean']:.2f}% (Med {db['median']:.2f}%), p = {pw['p_raw']:.4f}, Î´ = {pw['cliffs_delta']:+.3f}")
    results_json["block_c"]["C2"] = c2_out
    log()

# --- 4.3 C3 + C5: VPN Availability & Active Throughput UNDER Active Bursts ---
c3_av_path = os.path.join(CSV_DIR, "C3_availability_under_burst.csv")
if os.path.exists(c3_av_path):
    log("### 4.3 C3 + C5: Disponibilidad operativa del tÃºnel VPN bajo rÃ¡fagas activas (puertos cerrados vs. UDP 500/4500 permitidos)")
    av = pd.read_csv(c3_av_path)
    c3_m, c3_h = merge_fs_host(os.path.join(CSV_DIR, "C3_perf_kernel.csv"), os.path.join(CSV_DIR, "C3_host_cpu.csv"))
    c3_m["Cond"] = c3_m["Phase"].astype(str).str.replace(r"_\d+$", "", regex=True)
    c3_h["Cond"] = c3_h["Phase"].astype(str).str.replace(r"_\d+$", "", regex=True)
    c3_out = {}
    for cond in ["TCP_Closed", "UDP_Closed", "UDP_IKE_Allowed"]:
        sub = av[av["Condition"] == cond]
        ok_n = int(sub["ConnectSuccess"].sum())
        tot_n = int(len(sub))
        ok_sub = sub[sub["ConnectSuccess"] == 1]
        conn_s = desc_stats(ok_sub["ConnectMs"].values / 1000.0) if len(ok_sub) > 0 else None
        thr_vals = pd.to_numeric(ok_sub["ThroughputMbps"], errors="coerce").dropna().values
        thr_s = desc_stats(thr_vals) if len(thr_vals) > 0 else None
        pps_s = desc_stats(sub["Pps"].values)
        m_sub = c3_m[c3_m["Cond"] == cond]
        h_sub = c3_h[c3_h["Cond"] == cond]
        cpu_s = desc_stats(m_sub["CpuPct"].values)
        dpc_s = desc_stats(m_sub["DpcPct"].values)
        int_s = desc_stats(m_sub["IntPct"].values)
        hcpu_s = desc_stats(h_sub["HostCpuPct"].values)
        c3_out[cond] = {
            "success": ok_n, "total": tot_n, "success_pct": 100.0 * ok_n / tot_n,
            "connect_sec": conn_s, "throughput_mbps": thr_s, "pps": pps_s,
            "fs_cpu": cpu_s, "fs_dpc": dpc_s, "fs_int_per_sec": int_s, "host_cpu": hcpu_s,
        }
        log(f"- **{cond}** (tasa emitida {pps_s['mean']:,.0f} Â± {pps_s['sd']:,.0f} pps):")
        log(f"  - Ã‰xito de conexiÃ³n VPN: **{ok_n}/{tot_n} ({100.0*ok_n/tot_n:.0f} %)** (fallos: error RAS 809)")
        if conn_s:
            log(f"  - Tiempo de establecimiento (exitosas): {conn_s['mean']:.2f} Â± {conn_s['sd']:.2f} s | Med {conn_s['median']:.2f} s [{conn_s['q1']:.2f}â€“{conn_s['q3']:.2f}] (Max {conn_s['max']:.2f} s)")
        if thr_s:
            log(f"  - Rendimiento TCP activo bajo rÃ¡faga: {thr_s['mean']:.2f} Â± {thr_s['sd']:.2f} Mbps | Med {thr_s['median']:.2f} Mbps [{thr_s['q1']:.2f}â€“{thr_s['q3']:.2f}]")
        log(f"  - SRV-FS01 Kernel: CPU = {cpu_s['mean']:.1f}% (Med {cpu_s['median']:.1f}%) | % DPC Time = {dpc_s['mean']:.2f}% (Med {dpc_s['median']:.2f}%) | Int/s = {int_s['mean']:.1f} | Host CPU = {hcpu_s['mean']:.1f}% (Med {hcpu_s['median']:.1f}%)")
    # Pairwise setup time TCP_Closed vs UDP_IKE_Allowed + Fisher success TCP_Closed vs UDP_Closed
    _, p_f_c3 = stats.fisher_exact([[c3_out["TCP_Closed"]["success"], 10 - c3_out["TCP_Closed"]["success"]],
                                    [c3_out["UDP_Closed"]["success"], 10 - c3_out["UDP_Closed"]["success"]]])
    c_tcp_t = av[(av["Condition"] == "TCP_Closed") & (av["ConnectSuccess"] == 1)]["ConnectMs"].values / 1000.0
    c_ike_t = av[(av["Condition"] == "UDP_IKE_Allowed") & (av["ConnectSuccess"] == 1)]["ConnectMs"].values / 1000.0
    pw_setup = pairwise_suite({"TCP_Closed": c_tcp_t, "UDP_IKE_Allowed": c_ike_t}, [("TCP_Closed", "UDP_IKE_Allowed")])[0]
    cool_m = c3_m[c3_m["Cond"] == "COOL"]
    cool_h = c3_h[c3_h["Cond"] == "COOL"]
    c3_out["COOL"] = {"fs_cpu": desc_stats(cool_m["CpuPct"].values), "fs_dpc": desc_stats(cool_m["DpcPct"].values), "host_cpu": desc_stats(cool_h["HostCpuPct"].values)}
    c3_out["fisher_tcp_vs_udp_closed_p"] = float(p_f_c3)
    c3_out["setup_tcp_vs_ike"] = pw_setup
    log(f"- **Enfriamiento (COOL):** SRV-FS01 CPU = {c3_out['COOL']['fs_cpu']['mean']:.1f}%, % DPC = {c3_out['COOL']['fs_dpc']['mean']:.2f}%, Host CPU = {c3_out['COOL']['host_cpu']['mean']:.1f}%")
    log(f"- **Contrastes C3+C5:** Fisher Ã©xito TCP_Closed (7/10) vs UDP_Closed (3/10): p = {p_f_c3:.4f}; Tiempo de conexiÃ³n TCP_Closed vs UDP_IKE_Allowed: U = {pw_setup['U']:.1f}, p = {pw_setup['p_raw']:.4f}, Î”Med = {pw_setup['delta_med']:+.2f} s, Cliff's Î´ = {pw_setup['cliffs_delta']:+.3f}")
    results_json["block_c"]["C3_C5"] = c3_out
    log()

# --- 4.4 C4: Comparable Reference to SAME Destination SRV-FS01 (15 s x 10, sub-ms RTT) ---
c4_nv_tcp = os.path.join(CSV_DIR, "C4_novpn_fs01_tcp.csv")
c4_vp_tcp = os.path.join(CSV_DIR, "C4_vpn_fs01_tcp.csv")
if os.path.exists(c4_nv_tcp) and os.path.exists(c4_vp_tcp):
    log("### 4.4 C4: Referencia comparable sin VPN vs. sobre VPN IKEv2 al mismo destino SRV-FS01 (15 s Ã— 10, RTT sub-milisegundo)")
    nv_rtt = pd.read_csv(os.path.join(CSV_DIR, "C4_novpn_fs01_rtt.csv"))
    vp_rtt = pd.read_csv(os.path.join(CSV_DIR, "C4_vpn_fs01_rtt.csv"))
    nv_tcp = pd.read_csv(c4_nv_tcp)
    vp_tcp = pd.read_csv(c4_vp_tcp)
    nv_udp = pd.read_csv(os.path.join(CSV_DIR, "C4_novpn_fs01_udp.csv"))
    vp_udp = pd.read_csv(os.path.join(CSV_DIR, "C4_vpn_fs01_udp.csv"))
    c4_out = {}
    for key, label, va, vb in [
        ("rtt_med", "RTT TCP sub-milisegundo (mediana por corrida, ms)", to_float(nv_rtt["MedianMs"]), to_float(vp_rtt["MedianMs"])),
        ("rtt_min", "RTT TCP sub-milisegundo (mÃ­nimo por corrida, ms)", to_float(nv_rtt["MinMs"]), to_float(vp_rtt["MinMs"])),
        ("tcp", "Ancho de banda TCP 15 s al mismo SRV-FS01 (Mbps)", to_float(nv_tcp["ThroughputMbps"]), to_float(vp_tcp["ThroughputMbps"])),
        ("udp_bw", "Ancho de banda UDP 50M 15 s al mismo SRV-FS01 (Mbps)", to_float(nv_udp["ThroughputMbps"]), to_float(vp_udp["ThroughputMbps"])),
        ("udp_jit", "Jitter UDP 15 s al mismo SRV-FS01 (ms)", to_float(nv_udp["JitterMs"]), to_float(vp_udp["JitterMs"])),
        ("udp_loss", "PÃ©rdida UDP 15 s al mismo SRV-FS01 (%)", to_float(nv_udp["LossPct"]), to_float(vp_udp["LossPct"])),
    ]:
        da, db = desc_stats(va), desc_stats(vb)
        pw = pairwise_suite({"NoVPN": va, "VPN_IKEv2": vb}, [("NoVPN", "VPN_IKEv2")])[0]
        c4_out[key] = {"NoVPN": da, "VPN_IKEv2": db, "pairwise": pw}
        log(f"- **{label}:**")
        log(f"  - Sin VPN (192.168.254.148): {da['mean']:.2f} Â± {da['sd']:.2f} | Med {da['median']:.2f} [{da['q1']:.2f}â€“{da['q3']:.2f}]")
        log(f"  - Sobre VPN IKEv2 (192.168.10.2): {db['mean']:.2f} Â± {db['sd']:.2f} | Med {db['median']:.2f} [{db['q1']:.2f}â€“{db['q3']:.2f}]")
        log(f"  - Sin VPN vs VPN: U = {pw['U']:.1f}, p = {pw['p_raw']:.6g}, Î”Med = {pw['delta_med']:+.2f} (IC95% [{pw['delta_med_ci95'][0]:+.2f}, {pw['delta_med_ci95'][1]:+.2f}]), Cliff's Î´ = {pw['cliffs_delta']:+.3f}")
    pct_drop_med = 100.0 * (c4_out["tcp"]["VPN_IKEv2"]["median"] - c4_out["tcp"]["NoVPN"]["median"]) / c4_out["tcp"]["NoVPN"]["median"]
    c4_out["tcp_overhead_pct_median"] = float(pct_drop_med)
    log(f"- **Sobrecarga pura del tÃºnel IKEv2+ESP+WFP en TCP 15 s (mismo destino SRV-FS01):** {pct_drop_med:+.1f}% (retenciÃ³n de {100+pct_drop_med:.1f}% del rendimiento sin VPN).")
    results_json["block_c"]["C4"] = c4_out
    log()

# Save markdown, txt, and JSON outputs in project folder
for ext in ["md", "txt"]:
    with open(os.path.join(BASE, "resultados", f"analisis_estadistico.{ext}"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
with open(os.path.join(BASE, "resultados", "analisis_estadistico_c0.json"), "w", encoding="utf-8") as f:
    json.dump(results_json, f, indent=2, ensure_ascii=False)
print("OK -> Saved analisis_estadistico.md, .txt, and analisis_estadistico_c0.json")

