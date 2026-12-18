# VPN de Acceso Remoto IKEv2 sobre RRAS en Windows Server 2025 (Laboratorio Experimental)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Repositorio oficial de reproducibilidad, conjuntos de datos empíricos, capturas de red, registros de auditoría NPS y scripts de análisis del estudio experimental:

> **Cajamarca, S. (2026).** *Seguridad y desempeño de una VPN de acceso remoto con IKEv2 sobre RRAS en Windows Server 2025 para el teletrabajo en pymes: estudio experimental en un laboratorio con un cliente remoto.* Universidad Técnica de Machala (UTMACH), Facultad de Ingeniería Civil, Carrera de Tecnologías de la Información.

---

## Estructura del repositorio

```text
├── datos_csv/                        # 39+ archivos CSV reales (Ref, E1–E3 y Bloque C: C1, C2, C3+C5, C4)
├── capturas/                         # Capturas Wireshark (.pcapng), auditoría NPS (.evtx) y figuras (300 DPI)
│   ├── E1_wireshark_vmnet8.pcapng
│   ├── E2_wireshark_vmnet8.pcapng
│   ├── E3_wireshark_vmnet8.pcapng
│   ├── SRV-DC01_NPS_Security.evtx
│   └── fig1..fig4_*.png / captura_real_*.png
├── scripts/
│   ├── wan_probe.py                  # Sondeo TCP/UDP y ráfagas controladas en red WAN aislada
│   ├── analisis_estadistico_c0.py    # Reanálisis completo (Kruskal-Wallis, Mann-Whitney + Holm, Cliff's δ, bootstrap, TOST)
│   ├── generate_charts.py            # Generación reproducible de figuras científicas (300 DPI)
│   └── setup_lab_reference.ps1       # Comandos PowerShell de referencia (RRAS, NPS, Firewall E3, auditoría IPsec)
├── resultados/
│   ├── analisis_estadistico.md       # Tablas y contrastes estadísticos completos
│   ├── analisis_estadistico_c0.json  # Salida estructurada JSON de todas las métricas
│   └── datos_p1_p4_verificados.txt   # Salidas reales de auditoría IPsec, RAM, AD y pfirewall.log
├── LICENSE
└── README.md
```

---

## Arquitectura y escenarios evaluados

- **Topología aislada (VMware Workstation):**
  - `SRV-DC01` (Windows Server 2025 Eval, `192.168.10.10/24`, LAN `VMnet10`): AD DS, DNS interno, NPS/RADIUS (`E2–E3`), servidor `iPerf3`.
  - `SRV-FS01` (Windows Server 2025 Eval, `192.168.10.2/24` LAN + `192.168.254.148/24` WAN `VMnet8`): RRAS IKEv2, AD CS (`labvpn-SRV-FS01-CA`), Archivos, DNS, IIS y Cortafuegos (`E3`).
  - `CLIENTE-01` (Windows 10 Pro, `192.168.254.50/24` WAN sin puerta de enlace): perfil `VPN-LABVPN-EXP` (IKEv2, EAP-MSCHAPv2).
- **Diseño incremental acumulativo (`n = 10`):**
  - **E1:** IKEv2 base con AD DS y certificado AD CS (cortafuegos WAN desactivado deliberadamente).
  - **E2:** + Delegación RADIUS/NPS restringida al grupo `LABVPN\VPN` (Event IDs `6272/6273`).
  - **E3:** + Cortafuegos restrictivo en WAN (`UDP 500`, `UDP 4500`, `ESP Proto 50`), registro `pfirewall.log` y reglas mínimas en LAN.
- **Pruebas complementarias de validez interna y resiliencia (Bloque C, `n = 10`):**
  - **C1 (`E1_fw_default`):** Cortafuegos predeterminado de Windows Server 2025 (`netsh advfirewall reset`).
  - **C2 (`E3a` vs. `E3b`):** Separación de cortafuegos estricto sin registro (`E3a`) frente a con `pfirewall.log` (`E3b`).
  - **C3 + C5:** Disponibilidad real de nuevas sesiones VPN y rendimiento activo bajo ráfagas de 18 s hacia puertos cerrados (TCP/UDP) vs. puertos permitidos `UDP 500/4500`, midiendo `% DPC Time` y CPU del equipo anfitrión.
  - **C4:** Referencia comparable sin VPN vs. sobre VPN IKEv2 al mismo destino `SRV-FS01` (`15 s × 10`, RTT TCP sub-milisegundo).

---

## Reproducción del análisis estadístico y figuras

Requiere Python 3.10+ (`numpy`, `pandas`, `scipy`, `matplotlib`):

```bash
pip install numpy pandas scipy matplotlib
python scripts/analisis_estadistico_c0.py
python scripts/generate_charts.py
```

---

## Ética y seguridad

Todas las pruebas de sondeo de puertos, ráfagas controladas y verificación de credenciales inválidas se ejecutaron **exclusivamente** en un laboratorio virtualizado propio y aislado (`VMnet8` / `VMnet10`), sin involucrar redes, cuentas ni sistemas de terceros.
