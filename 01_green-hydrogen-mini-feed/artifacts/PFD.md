# Preliminary Process Flow Diagram — Green Hydrogen Mini-FEED

```mermaid
flowchart LR
  RW[Water supply] --> WT[DI water treatment]
  WT --> T101[DI water tank]
  T101 --> P101[Feed pump]
  P101 --> EL101[PEM electrolyzer]
  EL101 --> SEP101[H2 gas-liquid separator]
  SEP101 --> DR101[H2 dryer]
  DR101 --> C101[H2 compressor]
  C101 --> TK101[Product battery limit]
  EL101 --> O2SEP[O2 separator / handling]
  SEP101 --> T101
  EL101 --> HX101[Cooling heat exchanger]
  CW[Cooling-water loop] --> HX101
  HX101 --> CW
```

## Notes
- Product basis: 125 kg/h H2 at nameplate.
- Compressor screening case: 31 to 351 bar absolute, three stages.
- Oxygen disposition and detailed water-treatment reject handling remain open design items.
- Preliminary preliminary PFD only; not an issued-for-construction drawing.
