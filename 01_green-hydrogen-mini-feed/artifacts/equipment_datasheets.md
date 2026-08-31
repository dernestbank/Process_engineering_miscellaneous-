# Preliminary Equipment Datasheets

All values are screening-level unless explicitly sourced. Final equipment selection requires vendor data and detailed mechanical/code design.

## P-101 A/B — DI Water Feed Pump
| Field | Preliminary value |
|---|---|
| Service | PEM electrolyzer DI-water feed |
| Configuration | 1 duty + 1 standby concept |
| Normal mass flow | 1,293.75 kg/h |
| Design flow factor | 1.20 |
| Differential head basis | 40 m water (screening assumption) |
| Pump efficiency basis | 70% (screening assumption) |
| Design volumetric flow | Calculated by src/mini_feed.py |
| Shaft power | Calculated by src/mini_feed.py |
| Materials | TBD after water-quality/vendor review |
| Control | Flow follows electrolyzer demand; low-flow permissive |
| Mechanical design | Vendor/code design required |

## V-101 — Hydrogen/Water Separator
| Field | Preliminary value |
|---|---|
| Service | H2 / condensed-water disengagement |
| H2 mass flow | 125 kg/h |
| Pressure basis | 31 bar(abs) screening inlet |
| Temperature basis | 313.15 K |
| Gas sizing method | Ideal-gas flow + 0.10 m/s max superficial velocity assumption |
| Diameter design factor | 1.20 |
| Screening diameter | Calculated by src/mini_feed.py |
| Level control | LIT/LIC with separate high-high protective input |
| Relief design | Not performed |
| Materials / corrosion allowance | TBD vendor/code basis |

## HX-101 — Electrolyzer Cooling Heat Exchanger
| Field | Preliminary value |
|---|---|
| Duty | Remove preliminary electrolyzer-system heat rejection |
| Screening duty | 2,208.75 kW |
| Cooling-water temperature rise | 10 C |
| Screening U | 800 W/m2-K |
| Screening LMTD | 15 K |
| Screening area | 184.063 m2 |
| Fouling/design margins | Not vendor-qualified |
| Mechanical design | Not performed |

## K-101 — Hydrogen Compression Train
| Field | Preliminary value |
|---|---|
| Service | H2 product compression |
| H2 mass flow | 125 kg/h |
| Suction / discharge | 31 / 351 bar(abs) |
| Stages | 3 equal-ratio idealized stages |
| Intercooling | Idealized back to 313.15 K |
| Isentropic efficiency | 75% screening assumption |
| Screening shaft power | 163.232 kW |
| Specific compression energy | 1.3059 kWh/kg H2 |
| Vendor map / turndown / recycle | Required for detailed design |
