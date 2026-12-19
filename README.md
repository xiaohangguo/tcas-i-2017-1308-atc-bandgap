# TCAS-I-2017-1308 — Sub-1 V Bandgap Reference with ATC Compensation (L1 Reproduction)

Open-source **L1 pre-layout** reproduction of *A Sub-1 ppm/°C Precision Bandgap Reference With Adjusted-Temperature-Curvature Compensation* (IEEE TCAS-I 2017, Vol. 64 No. 6, pp. 1308, DOI [`10.1109/TCSI.2017.2658186`](https://doi.org/10.1109/TCSI.2017.2658186)) on **GlobalFoundries GF180MCU** (`Apache-2.0` open-source 180 nm CMOS).

- **Full Report**: [`docs/report.md`](docs/report.md)
- **Spectre Netlists**: [`netlist/`](netlist/) (all real GF180MCU devices: `vpnp_10x10`, `npolyf_u`, `nmos_3p3`, `pmos_3p3`)
- **Sweep & Plotting Scripts**: [`scripts/`](scripts/)
- **CSV Summary Data**: [`results/`](results/) (`FINAL_R.csv`, `REAL1.csv`, `line.csv`)

## Key L1 Results (TT, 1.8 V, −40 °C to 140 °C)

| Metric | Paper Post-Layout / Meas | L1 Reproduction (GF180MCU) |
| :--- | :---: | :---: |
| `VREF @ 1.8 V, 27 °C` | 0.5471 V (meas 0.547 V) | **0.546738 V** |
| Quiescent Current (`IQ`) | 28 µA | **24.32 µA** |
| Uncompensated Core TC | 1.483 ppm/°C | **9.93 ppm/°C** |
| ATC-Compensated TC | 0.2 ppm/°C (8 chips: 1.67–10.55) | **3.29 ppm/°C** (`0.324 mV` spread) |
| Line Regulation (`1.3–1.8 V`) | < 0.08 %/V | Achieved (see [`docs/report.md`](docs/report.md)) |

> Note: This is a **node-migration reproduction** on open-source GF180MCU (not the paper's commercial 0.18 µm 1P6M PDK). The remaining gap between `3.29 ppm/°C` and the paper's `0.2 ppm/°C` post-layout TC is quantitatively traced to vertical PNP temperature-curvature differences across foundries.

## Reproduction

Required environment:
- Cadence Spectre (or compatible Spectre-syntax simulator)
- Local `gf180mcu_spectre.scs` model file from the Apache-2.0 GF180MCU PDK
- Python 3 with `numpy` and `matplotlib`

```bash
export GF180_SPECTRE_MODEL=/path/to/gf180mcu_spectre.scs
bash scripts/run_atc.sh FINAL_R
python3 scripts/figs.py
```

## Disclaimer

This repository contains **open-source GF180MCU (`Apache-2.0`)** L1 netlists, scripts, figures, and CSV summary data only. Copyrighted paper PDFs, raw simulation databases, commercial PDK files, and host paths are excluded.
