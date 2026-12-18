# ReanÃ¡lisis EstadÃ­stico Avanzado (Bloque C0) â€” Datos Reales LABVPN

> **Nota de potencia estadÃ­stica ($n = 10$ por grupo, $\alpha = 0,05$ bilateral):**
> Con $n = 10$ observaciones independientes por escenario, una prueba bilateral alcanza una potencia de $0,80$ solo para tamaÃ±os de efecto grandes ($d \ge 1,32$ en $t$ de Student; $\approx 1,35$ en U de Mann-Whitney). En consecuencia, la ausencia de significancia estadÃ­stica ($p \ge 0,05$) no demuestra equivalencia ni ausencia de efectos pequeÃ±os o moderados.

## 1. HipÃ³tesis H1: VerificaciÃ³n funcional de control de acceso (30 intentos reales/escenario)
- **E1**: Autorizado (`Betzabeth`) aceptado = 10/10 (100%) | Usuario AD fuera de grupo (`Narcisa`) rechazado = 0/10 (0%) | Credenciales invÃ¡lidas rechazadas = 10/10 (100%) | Agregado no autorizados = 10/20 (50%)
- **E2**: Autorizado (`Betzabeth`) aceptado = 10/10 (100%) | Usuario AD fuera de grupo (`Narcisa`) rechazado = 10/10 (100%) | Credenciales invÃ¡lidas rechazadas = 10/10 (100%) | Agregado no autorizados = 20/20 (100%)
- **E3**: Autorizado (`Betzabeth`) aceptado = 10/10 (100%) | Usuario AD fuera de grupo (`Narcisa`) rechazado = 10/10 (100%) | Credenciales invÃ¡lidas rechazadas = 10/10 (100%) | Agregado no autorizados = 20/20 (100%)
- **Apoyo descriptivo (Prueba exacta de Fisher, E1 vs. E2):** fuera de grupo `p = 1.08251e-05`; agregado 20 intentos `p = 0.00043592` (naturaleza determinista por polÃ­tica de acceso).

## 2. HipÃ³tesis H2: Consumo de CPU y Memoria por corrida independiente (E1, E2, E3)
### CPU en reposo (IDLE)
- **E1** (n=9): Media Â± DE = 36.96 Â± 3.33% | Mediana [Q1â€“Q3] (RIC) = 38.14% [36.63â€“38.90] (RIC=2.27) | Shapiro p=0.0021
- **E2** (n=8): Media Â± DE = 35.72 Â± 4.72% | Mediana [Q1â€“Q3] (RIC) = 37.27% [36.49â€“37.74] (RIC=1.24) | Shapiro p=0.0001
- **E3** (n=8): Media Â± DE = 38.32 Â± 23.28% | Mediana [Q1â€“Q3] (RIC) = 28.27% [26.04â€“34.92] (RIC=8.88) | Shapiro p=0.0004
- **Kruskal-Wallis global (E1â€“E3):** H = 3.058, p = 0.216786
  - **E1 vs E2**: U = 47.0, p_raw = 0.3213, **p_Holm = 0.6425** | Î”Med = -0.87 pp (IC95% [-2.48, +1.16]) | Cliff's Î´ = -0.306 (IC95% [-0.806, +0.278])
  - **E1 vs E3**: U = 52.0, p_raw = 0.1388, **p_Holm = 0.4164** | Î”Med = -9.87 pp (IC95% [-12.63, +13.84]) | Cliff's Î´ = -0.444 (IC95% [-1.000, +0.250])
  - **E2 vs E3**: U = 42.0, p_raw = 0.3282, **p_Holm = 0.6425** | Î”Med = -9.00 pp (IC95% [-11.63, +14.56]) | Cliff's Î´ = -0.312 (IC95% [-1.000, +0.344])
  - **Equivalencia en reposo (TOST Â±5 pp y Â±10 pp, e IC 95% de diferencia de medias):**
    - E1 vs E2: Î”Media = -1.24 pp, IC95% [-5.58, +3.11], TOST(Â±5 pp) p = 0.0419, TOST(Â±10 pp) p = 0.0004
    - E1 vs E3: Î”Media = +1.36 pp, IC95% [-18.14, +20.87], TOST(Â±5 pp) p = 0.3372, TOST(Â±10 pp) p = 0.1659
    - E2 vs E3: Î”Media = +2.60 pp, IC95% [-16.96, +22.16], TOST(Â±5 pp) p = 0.3914, TOST(Â±10 pp) p = 0.2027

### CPU bajo rÃ¡faga TCP (connect)
- **E1** (n=10): Media Â± DE = 95.67 Â± 2.40% | Mediana [Q1â€“Q3] (RIC) = 95.47% [94.75â€“96.14] (RIC=1.39) | Shapiro p=0.3912
- **E2** (n=10): Media Â± DE = 96.34 Â± 3.27% | Mediana [Q1â€“Q3] (RIC) = 96.20% [93.15â€“99.72] (RIC=6.57) | Shapiro p=0.0440
- **E3** (n=10): Media Â± DE = 86.38 Â± 13.12% | Mediana [Q1â€“Q3] (RIC) = 92.33% [89.91â€“92.69] (RIC=2.78) | Shapiro p=0.0001
- **Kruskal-Wallis global (E1â€“E3):** H = 12.552, p = 0.00188067
  - **E1 vs E2**: U = 40.0, p_raw = 0.4727, **p_Holm = 0.4727** | Î”Med = +0.73 pp (IC95% [-2.96, +4.70]) | Cliff's Î´ = +0.200 (IC95% [-0.360, +0.700])
  - **E1 vs E3**: U = 92.0, p_raw = 0.0017, **p_Holm = 0.0051** | Î”Med = -3.14 pp (IC95% [-13.88, -2.10]) | Cliff's Î´ = -0.840 (IC95% [-1.000, -0.500])
  - **E2 vs E3**: U = 88.0, p_raw = 0.0046, **p_Holm = 0.0092** | Î”Med = -3.87 pp (IC95% [-14.39, -0.30]) | Cliff's Î´ = -0.760 (IC95% [-1.000, -0.400])

### CPU bajo rÃ¡faga UDP (512 B)
- **E1** (n=10): Media Â± DE = 90.91 Â± 3.39% | Mediana [Q1â€“Q3] (RIC) = 90.12% [88.97â€“91.10] (RIC=2.13) | Shapiro p=0.0153
- **E2** (n=10): Media Â± DE = 92.89 Â± 1.57% | Mediana [Q1â€“Q3] (RIC) = 93.35% [91.55â€“94.28] (RIC=2.73) | Shapiro p=0.1725
- **E3** (n=10): Media Â± DE = 89.38 Â± 8.97% | Mediana [Q1â€“Q3] (RIC) = 93.21% [89.39â€“93.94] (RIC=4.55) | Shapiro p=0.0058
- **Kruskal-Wallis global (E1â€“E3):** H = 4.160, p = 0.12493
  - **E1 vs E2**: U = 20.0, p_raw = 0.0257, **p_Holm = 0.0772** | Î”Med = +3.23 pp (IC95% [+0.49, +5.00]) | Cliff's Î´ = +0.600 (IC95% [+0.140, +0.960])
  - **E1 vs E3**: U = 38.0, p_raw = 0.3847, **p_Holm = 0.7693** | Î”Med = +3.09 pp (IC95% [-7.62, +4.77]) | Cliff's Î´ = +0.240 (IC95% [-0.280, +0.760])
  - **E2 vs E3**: U = 58.0, p_raw = 0.5708, **p_Holm = 0.7693** | Î”Med = -0.15 pp (IC95% [-10.38, +2.14]) | Cliff's Î´ = -0.160 (IC95% [-0.660, +0.380])

### Memoria del kernel en SRV-FS01 (% Committed Bytes In Use y Available MBytes fÃ­sicos)
- **IDLE / E1**: Committed = 46.41 Â± 0.35% (Med 46.66%, RIC 0.44) | FÃ­sica libre = 923.5 Â± 10.1 MB (Med 917.0 MB)
- **IDLE / E2**: Committed = 44.04 Â± 0.17% (Med 44.10%, RIC 0.11) | FÃ­sica libre = 988.4 Â± 7.7 MB (Med 989.4 MB)
- **IDLE / E3**: Committed = 45.32 Â± 0.31% (Med 45.18%, RIC 0.44) | FÃ­sica libre = 935.0 Â± 8.3 MB (Med 938.2 MB)
- **SYN / E1**: Committed = 45.45 Â± 0.22% (Med 45.33%, RIC 0.30) | FÃ­sica libre = 955.2 Â± 7.1 MB (Med 958.2 MB)
- **SYN / E2**: Committed = 43.64 Â± 0.04% (Med 43.62%, RIC 0.05) | FÃ­sica libre = 1002.7 Â± 3.5 MB (Med 1004.1 MB)
- **SYN / E3**: Committed = 44.95 Â± 0.10% (Med 44.95%, RIC 0.14) | FÃ­sica libre = 948.1 Â± 2.1 MB (Med 948.2 MB)
- **UDP / E1**: Committed = 44.75 Â± 0.39% (Med 44.47%, RIC 0.74) | FÃ­sica libre = 974.7 Â± 10.0 MB (Med 981.4 MB)
- **UDP / E2**: Committed = 43.47 Â± 0.05% (Med 43.47%, RIC 0.08) | FÃ­sica libre = 1007.1 Â± 3.2 MB (Med 1006.5 MB)
- **UDP / E3**: Committed = 44.72 Â± 0.30% (Med 44.87%, RIC 0.39) | FÃ­sica libre = 954.0 Â± 8.7 MB (Med 949.5 MB)

## 3. HipÃ³tesis H3: DesempeÃ±o de red (Ref. sin VPN vs E1, E2, E3; n = 10)
### Latencia RTT ICMP (ms)
- **Ref_NoVPN** (n=10): Media Â± DE = 0.00 Â± 0.00 | Mediana [Q1â€“Q3] (RIC) = 0.00 [0.00â€“0.00] (RIC=0.00) | Rango=[0.00, 0.00] | Shapiro p=N/A
- **E1** (n=10): Media Â± DE = 1.20 Â± 0.42 | Mediana [Q1â€“Q3] (RIC) = 1.00 [1.00â€“1.00] (RIC=0.00) | Rango=[1.00, 2.00] | Shapiro p=0.0000
- **E2** (n=10): Media Â± DE = 1.30 Â± 0.67 | Mediana [Q1â€“Q3] (RIC) = 1.00 [1.00â€“1.00] (RIC=0.00) | Rango=[1.00, 3.00] | Shapiro p=0.0000
- **E3** (n=10): Media Â± DE = 2.20 Â± 1.69 | Mediana [Q1â€“Q3] (RIC) = 1.50 [1.00â€“2.75] (RIC=1.75) | Rango=[1.00, 6.00] | Shapiro p=0.0067
- **Kruskal-Wallis global (E1â€“E3):** H = 3.541, p = 0.170207
  - **E1 vs E2**: U = 49.0, p_raw = 0.95675, **p_Holm = 0.95675** | Î”Med = +0.00 (IC95% [-0.50, +0.50]) | Cliff's Î´ = +0.020 (IC95% [-0.300, +0.400])
  - **E1 vs E3**: U = 32.0, p_raw = 0.118682, **p_Holm = 0.356047** | Î”Med = +0.50 (IC95% [+0.00, +2.00]) | Cliff's Î´ = +0.360 (IC95% [-0.060, +0.740])
  - **E2 vs E3**: U = 33.5, p_raw = 0.154774, **p_Holm = 0.356047** | Î”Med = +0.50 (IC95% [+0.00, +2.00]) | Cliff's Î´ = +0.330 (IC95% [-0.080, +0.700])

### Ancho de banda TCP iPerf3 (Mbps)
- **Ref_NoVPN** (n=10): Media Â± DE = 615.39 Â± 64.87 | Mediana [Q1â€“Q3] (RIC) = 599.02 [565.40â€“674.33] (RIC=108.93) | Rango=[531.13, 708.94] | Shapiro p=0.2616
- **E1** (n=10): Media Â± DE = 51.26 Â± 5.50 | Mediana [Q1â€“Q3] (RIC) = 53.07 [51.07â€“54.32] (RIC=3.25) | Rango=[36.60, 55.03] | Shapiro p=0.0004
- **E2** (n=10): Media Â± DE = 56.15 Â± 1.92 | Mediana [Q1â€“Q3] (RIC) = 56.25 [54.63â€“57.64] (RIC=3.01) | Rango=[53.27, 59.07] | Shapiro p=0.7013
- **E3** (n=10): Media Â± DE = 35.05 Â± 12.11 | Mediana [Q1â€“Q3] (RIC) = 37.85 [31.13â€“44.41] (RIC=13.28) | Rango=[14.08, 47.65] | Shapiro p=0.0925
- **Kruskal-Wallis global (E1â€“E3):** H = 21.912, p = 1.74507e-05
  - **E1 vs E2**: U = 11.0, p_raw = 0.00361051, **p_Holm = 0.00361051** | Î”Med = +3.18 (IC95% [+0.86, +6.36]) | Cliff's Î´ = +0.780 (IC95% [+0.440, +1.000])
  - **E1 vs E3**: U = 95.0, p_raw = 0.000768539, **p_Holm = 0.00153708** | Î”Med = -15.21 (IC95% [-28.21, -7.59]) | Cliff's Î´ = -0.900 (IC95% [-1.000, -0.640])
  - **E2 vs E3**: U = 100.0, p_raw = 0.000182672, **p_Holm = 0.000548015** | Î”Med = -18.39 (IC95% [-31.17, -10.87]) | Cliff's Î´ = -1.000 (IC95% [-1.000, -1.000])

### Ancho de banda UDP 50M iPerf3 (Mbps)
- **Ref_NoVPN** (n=10): Media Â± DE = 49.91 Â± 0.04 | Mediana [Q1â€“Q3] (RIC) = 49.90 [49.87â€“49.94] (RIC=0.07) | Rango=[49.86, 49.97] | Shapiro p=0.2866
- **E1** (n=10): Media Â± DE = 49.89 Â± 0.08 | Mediana [Q1â€“Q3] (RIC) = 49.90 [49.87â€“49.93] (RIC=0.07) | Rango=[49.69, 49.97] | Shapiro p=0.0767
- **E2** (n=10): Media Â± DE = 49.86 Â± 0.03 | Mediana [Q1â€“Q3] (RIC) = 49.86 [49.84â€“49.89] (RIC=0.04) | Rango=[49.81, 49.89] | Shapiro p=0.1184
- **E3** (n=10): Media Â± DE = 49.67 Â± 0.35 | Mediana [Q1â€“Q3] (RIC) = 49.82 [49.68â€“49.88] (RIC=0.21) | Rango=[48.83, 49.93] | Shapiro p=0.0024
- **Kruskal-Wallis global (E1â€“E3):** H = 5.544, p = 0.0625444
  - **E1 vs E2**: U = 72.0, p_raw = 0.10398, **p_Holm = 0.207959** | Î”Med = -0.04 (IC95% [-0.09, +0.02]) | Cliff's Î´ = -0.440 (IC95% [-0.880, +0.100])
  - **E1 vs E3**: U = 78.0, p_raw = 0.0376353, **p_Holm = 0.112906** | Î”Med = -0.08 (IC95% [-0.40, +0.00]) | Cliff's Î´ = -0.560 (IC95% [-0.920, -0.120])
  - **E2 vs E3**: U = 63.5, p_raw = 0.325387, **p_Holm = 0.325387** | Î”Med = -0.04 (IC95% [-0.34, +0.04]) | Cliff's Î´ = -0.270 (IC95% [-0.800, +0.320])

### Jitter UDP iPerf3 (ms)
- **Ref_NoVPN** (n=10): Media Â± DE = 0.34 Â± 0.07 | Mediana [Q1â€“Q3] (RIC) = 0.35 [0.28â€“0.39] (RIC=0.11) | Rango=[0.24, 0.41] | Shapiro p=0.1729
- **E1** (n=10): Media Â± DE = 0.42 Â± 0.28 | Mediana [Q1â€“Q3] (RIC) = 0.44 [0.17â€“0.66] (RIC=0.49) | Rango=[0.08, 0.80] | Shapiro p=0.2441
- **E2** (n=10): Media Â± DE = 0.68 Â± 0.28 | Mediana [Q1â€“Q3] (RIC) = 0.78 [0.42â€“0.92] (RIC=0.51) | Rango=[0.27, 1.00] | Shapiro p=0.1458
- **E3** (n=10): Media Â± DE = 0.92 Â± 0.52 | Mediana [Q1â€“Q3] (RIC) = 0.77 [0.65â€“0.97] (RIC=0.32) | Rango=[0.16, 1.86] | Shapiro p=0.1232
- **Kruskal-Wallis global (E1â€“E3):** H = 7.079, p = 0.0290321
  - **E1 vs E2**: U = 23.0, p_raw = 0.0451546, **p_Holm = 0.0903091** | Î”Med = +0.34 (IC95% [-0.13, +0.70]) | Cliff's Î´ = +0.540 (IC95% [+0.060, +0.880])
  - **E1 vs E3**: U = 18.0, p_raw = 0.0172575, **p_Holm = 0.0517724** | Î”Med = +0.33 (IC95% [+0.03, +0.84]) | Cliff's Î´ = +0.640 (IC95% [+0.220, +0.940])
  - **E2 vs E3**: U = 41.0, p_raw = 0.520523, **p_Holm = 0.520523** | Î”Med = -0.01 (IC95% [-0.23, +0.58]) | Cliff's Î´ = +0.180 (IC95% [-0.360, +0.680])

### PÃ©rdida UDP iPerf3 (%)
- **Ref_NoVPN** (n=10): Media Â± DE = 0.51 Â± 0.54 | Mediana [Q1â€“Q3] (RIC) = 0.35 [0.16â€“0.62] (RIC=0.45) | Rango=[0.01, 1.65] | Shapiro p=0.0466
- **E1** (n=10): Media Â± DE = 0.02 Â± 0.06 | Mediana [Q1â€“Q3] (RIC) = 0.00 [0.00â€“0.00] (RIC=0.00) | Rango=[0.00, 0.18] | Shapiro p=0.0000
- **E2** (n=10): Media Â± DE = 0.03 Â± 0.08 | Mediana [Q1â€“Q3] (RIC) = 0.00 [0.00â€“0.00] (RIC=0.00) | Rango=[0.00, 0.26] | Shapiro p=0.0000
- **E3** (n=10): Media Â± DE = 0.27 Â± 0.47 | Mediana [Q1â€“Q3] (RIC) = 0.00 [0.00â€“0.40] (RIC=0.40) | Rango=[0.00, 1.43] | Shapiro p=0.0003
- **Kruskal-Wallis global (E1â€“E3):** H = 4.060, p = 0.131336
  - **E1 vs E2**: U = 49.5, p_raw = 1, **p_Holm = 1** | Î”Med = +0.00 (IC95% [+0.00, +0.00]) | Cliff's Î´ = +0.010 (IC95% [-0.300, +0.300])
  - **E1 vs E3**: U = 34.0, p_raw = 0.123584, **p_Holm = 0.370753** | Î”Med = +0.00 (IC95% [+0.00, +0.48]) | Cliff's Î´ = +0.320 (IC95% [-0.040, +0.670])
  - **E2 vs E3**: U = 34.0, p_raw = 0.123584, **p_Holm = 0.370753** | Î”Med = +0.00 (IC95% [+0.00, +0.48]) | Cliff's Î´ = +0.320 (IC95% [-0.040, +0.700])

## 4. Bloque C: Pruebas experimentales complementarias de validez interna y resiliencia
### 4.1 C1: Escenario realista con cortafuegos predeterminado de Windows Server 2025 (E1_fw_default)
- **Puertos TCP abiertos en WAN (de 12):** 4 (80, 135, 445, 5985) vs. 8 con FW OFF y 0 en E3.
- **Puertos UDP sondeados:** {'53': 'OPEN(resp=104B)', '123': 'OPEN|FILTERED', '137': 'OPEN|FILTERED', '500': 'OPEN|FILTERED', '1701': 'OPEN|FILTERED', '4500': 'OPEN|FILTERED'}
- **Host CPU (IDLE, n=8):** Media Â± DE = 39.48 Â± 9.58% | Mediana = 36.98% [34.57â€“41.73]
  - **SRV-FS01 Kernel (IDLE, 1 muestras):** % DPC Time = 1.33 Â± 0.00% (Med 1.33%, Max 1.33%) | Interrupciones/s = 676.6 Â± 0.0
- **Host CPU (TCP, n=10):** Media Â± DE = 91.70 Â± 2.83% | Mediana = 91.12% [90.44â€“93.46]
  - **SRV-FS01 Kernel (TCP, 4 muestras):** % DPC Time = 41.10 Â± 44.50% (Med 31.68%, Max 99.59%) | Interrupciones/s = 500.8 Â± 362.5
- **Host CPU (UDP, n=10):** Media Â± DE = 78.82 Â± 7.47% | Mediana = 77.36% [73.22â€“82.42]
  - **SRV-FS01 Kernel (UDP, 8 muestras):** % DPC Time = 38.93 Â± 23.88% (Med 43.16%, Max 77.24%) | Interrupciones/s = 565.1 Â± 186.9

### 4.2 C2: SeparaciÃ³n del efecto del cortafuegos (E3a sin registro) frente al registro pfirewall.log (E3b con registro; 8 s Ã— 10)
- **Ancho de banda TCP 8 s hacia SRV-DC01 (Mbps):**
  - E3a (FW sin log): 26.63 Â± 2.00 | Med 26.60 [25.06â€“28.25]
  - E3b (FW con log): 29.47 Â± 2.36 | Med 30.13 [28.61â€“30.66]
  - E3a vs E3b: U = 17.0, p = 0.0140, Î”Med = +3.54 (IC95% [+0.37, +5.57]), Cliff's Î´ = +0.660
- **Ancho de banda UDP 50M 8 s (Mbps):**
  - E3a (FW sin log): 43.21 Â± 2.59 | Med 44.26 [43.28â€“44.41]
  - E3b (FW con log): 40.72 Â± 2.62 | Med 41.16 [38.75â€“41.81]
  - E3a vs E3b: U = 79.0, p = 0.0312, Î”Med = -3.10 (IC95% [-5.74, -1.38]), Cliff's Î´ = -0.580
- **Jitter UDP 8 s (ms):**
  - E3a (FW sin log): 0.64 Â± 0.68 | Med 0.36 [0.29â€“0.66]
  - E3b (FW con log): 0.63 Â± 0.26 | Med 0.64 [0.40â€“0.74]
  - E3a vs E3b: U = 32.0, p = 0.1859, Î”Med = +0.28 (IC95% [-0.19, +0.45]), Cliff's Î´ = +0.360
- **PÃ©rdida UDP 8 s (%):**
  - E3a (FW sin log): 8.60 Â± 17.87 | Med 0.11 [0.00â€“0.46]
  - E3b (FW con log): 3.56 Â± 11.11 | Med 0.00 [0.00â€“0.04]
  - E3a vs E3b: U = 65.0, p = 0.2415, Î”Med = -0.11 (IC95% [-21.10, +0.06]), Cliff's Î´ = -0.300
- **Host CPU en rÃ¡faga TCP:** E3a = 91.32% (Med 91.95%) vs. E3b = 92.76% (Med 92.60%), p = 0.5962, Î´ = +0.160
- **Host CPU en rÃ¡faga UDP:** E3a = 77.20% (Med 74.16%) vs. E3b = 65.89% (Med 64.09%), p = 0.0640, Î´ = -0.500

### 4.3 C3 + C5: Disponibilidad operativa del tÃºnel VPN bajo rÃ¡fagas activas (puertos cerrados vs. UDP 500/4500 permitidos)
- **TCP_Closed** (tasa emitida 13,187 Â± 1,435 pps):
  - Ã‰xito de conexiÃ³n VPN: **7/10 (70 %)** (fallos: error RAS 809)
  - Tiempo de establecimiento (exitosas): 1.76 Â± 1.56 s | Med 1.04 s [0.95â€“1.62] (Max 5.20 s)
  - Rendimiento TCP activo bajo rÃ¡faga: 7.83 Â± 1.37 Mbps | Med 7.89 Mbps [7.56â€“8.58]
  - SRV-FS01 Kernel: CPU = 85.2% (Med 100.0%) | % DPC Time = 21.69% (Med 11.59%) | Int/s = 581.6 | Host CPU = 68.3% (Med 68.8%)
- **UDP_Closed** (tasa emitida 42,692 Â± 9,847 pps):
  - Ã‰xito de conexiÃ³n VPN: **3/10 (30 %)** (fallos: error RAS 809)
  - Tiempo de establecimiento (exitosas): 3.99 Â± 1.73 s | Med 4.81 s [3.41â€“4.98] (Max 5.16 s)
  - Rendimiento TCP activo bajo rÃ¡faga: 8.20 Â± 0.70 Mbps | Med 8.48 Mbps [7.94â€“8.59]
  - SRV-FS01 Kernel: CPU = 82.7% (Med 100.0%) | % DPC Time = 33.91% (Med 35.32%) | Int/s = 521.1 | Host CPU = 75.2% (Med 81.2%)
- **UDP_IKE_Allowed** (tasa emitida 27,699 Â± 764 pps):
  - Ã‰xito de conexiÃ³n VPN: **5/10 (50 %)** (fallos: error RAS 809)
  - Tiempo de establecimiento (exitosas): 10.11 Â± 4.68 s | Med 11.45 s [8.28â€“12.51] (Max 15.27 s)
  - Rendimiento TCP activo bajo rÃ¡faga: 8.35 Â± 1.30 Mbps | Med 8.91 Mbps [7.04â€“9.18]
  - SRV-FS01 Kernel: CPU = 86.6% (Med 100.0%) | % DPC Time = 19.96% (Med 16.40%) | Int/s = 603.7 | Host CPU = 61.1% (Med 63.0%)
- **Enfriamiento (COOL):** SRV-FS01 CPU = 44.3%, % DPC = 1.17%, Host CPU = 21.0%
- **Contrastes C3+C5:** Fisher Ã©xito TCP_Closed (7/10) vs UDP_Closed (3/10): p = 0.1789; Tiempo de conexiÃ³n TCP_Closed vs UDP_IKE_Allowed: U = 1.0, p = 0.0051, Î”Med = +10.41 s, Cliff's Î´ = +0.943

### 4.4 C4: Referencia comparable sin VPN vs. sobre VPN IKEv2 al mismo destino SRV-FS01 (15 s Ã— 10, RTT sub-milisegundo)
- **RTT TCP sub-milisegundo (mediana por corrida, ms):**
  - Sin VPN (192.168.254.148): 3.31 Â± 0.19 | Med 3.29 [3.17â€“3.42]
  - Sobre VPN IKEv2 (192.168.10.2): 12.79 Â± 4.17 | Med 12.24 [10.79â€“13.36]
  - Sin VPN vs VPN: U = 0.0, p = 0.000182672, Î”Med = +8.95 (IC95% [+7.00, +11.56]), Cliff's Î´ = +1.000
- **RTT TCP sub-milisegundo (mÃ­nimo por corrida, ms):**
  - Sin VPN (192.168.254.148): 2.59 Â± 0.12 | Med 2.57 [2.50â€“2.69]
  - Sobre VPN IKEv2 (192.168.10.2): 4.60 Â± 1.00 | Med 4.46 [3.93â€“5.33]
  - Sin VPN vs VPN: U = 0.0, p = 0.000182672, Î”Med = +1.89 (IC95% [+1.18, +3.02]), Cliff's Î´ = +1.000
- **Ancho de banda TCP 15 s al mismo SRV-FS01 (Mbps):**
  - Sin VPN (192.168.254.148): 297.00 Â± 96.38 | Med 295.25 [219.35â€“353.69]
  - Sobre VPN IKEv2 (192.168.10.2): 16.71 Â± 2.34 | Med 16.20 [15.06â€“17.49]
  - Sin VPN vs VPN: U = 100.0, p = 0.000182672, Î”Med = -279.06 (IC95% [-350.56, -193.84]), Cliff's Î´ = -1.000
- **Ancho de banda UDP 50M 15 s al mismo SRV-FS01 (Mbps):**
  - Sin VPN (192.168.254.148): 49.96 Â± 0.03 | Med 49.96 [49.94â€“49.97]
  - Sobre VPN IKEv2 (192.168.10.2): 44.89 Â± 7.58 | Med 47.68 [46.13â€“47.71]
  - Sin VPN vs VPN: U = 100.0, p = 0.000182672, Î”Med = -2.28 (IC95% [-4.00, -2.08]), Cliff's Î´ = -1.000
- **Jitter UDP 15 s al mismo SRV-FS01 (ms):**
  - Sin VPN (192.168.254.148): 0.51 Â± 0.68 | Med 0.23 [0.19â€“0.27]
  - Sobre VPN IKEv2 (192.168.10.2): 5.20 Â± 13.28 | Med 0.31 [0.22â€“1.19]
  - Sin VPN vs VPN: U = 33.0, p = 0.212294, Î”Med = +0.08 (IC95% [-0.38, +3.05]), Cliff's Î´ = +0.340
- **PÃ©rdida UDP 15 s al mismo SRV-FS01 (%):**
  - Sin VPN (192.168.254.148): 19.81 Â± 3.23 | Med 20.53 [19.73â€“21.16]
  - Sobre VPN IKEv2 (192.168.10.2): 1.88 Â± 5.80 | Med 0.00 [0.00â€“0.00]
  - Sin VPN vs VPN: U = 98.0, p = 0.000207487, Î”Med = -20.53 (IC95% [-21.74, -17.88]), Cliff's Î´ = -0.960
- **Sobrecarga pura del tÃºnel IKEv2+ESP+WFP en TCP 15 s (mismo destino SRV-FS01):** -94.5% (retenciÃ³n de 5.5% del rendimiento sin VPN).

