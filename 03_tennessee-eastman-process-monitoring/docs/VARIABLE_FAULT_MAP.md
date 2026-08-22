# Tennessee Eastman Variable and Fault Reference Map

## Dataset structure
The Braatz-style test files contain 52 variables in this exact order:

- Features 1-41: XMEAS(1)-XMEAS(41)
- Features 42-52: XMV(1)-XMV(11)

The public reference dataset uses a 180 s (3 minute) sampling interval. Test files contain 960 samples. The project currently treats the benchmark fault onset at sample 160, consistent with the cited public TEP documentation used in this workspace.

## Continuous process measurements
| Feature | Variable | Description | Unit |
|---:|---|---|---|
| 1 | XMEAS(1) | A Feed, stream 1 | kscmh |
| 2 | XMEAS(2) | D Feed, stream 2 | kg/h |
| 3 | XMEAS(3) | E Feed, stream 3 | kg/h |
| 4 | XMEAS(4) | A and C Feed, stream 4 | kscmh |
| 5 | XMEAS(5) | Recycle Flow, stream 8 | kscmh |
| 6 | XMEAS(6) | Reactor Feed Rate, stream 6 | kscmh |
| 7 | XMEAS(7) | Reactor Pressure | kPa gauge |
| 8 | XMEAS(8) | Reactor Level | % |
| 9 | XMEAS(9) | Reactor Temperature | deg C |
| 10 | XMEAS(10) | Purge Rate, stream 9 | kscmh |
| 11 | XMEAS(11) | Product Separator Temperature | deg C |
| 12 | XMEAS(12) | Product Separator Level | % |
| 13 | XMEAS(13) | Product Separator Pressure | kPa gauge |
| 14 | XMEAS(14) | Product Separator Underflow, stream 10 | m3/h |
| 15 | XMEAS(15) | Stripper Level | % |
| 16 | XMEAS(16) | Stripper Pressure | kPa gauge |
| 17 | XMEAS(17) | Stripper Underflow, stream 11 | m3/h |
| 18 | XMEAS(18) | Stripper Temperature | deg C |
| 19 | XMEAS(19) | Stripper Steam Flow | kg/h |
| 20 | XMEAS(20) | Compressor Work | kW |
| 21 | XMEAS(21) | Reactor Cooling-Water Outlet Temperature | deg C |
| 22 | XMEAS(22) | Separator Cooling-Water Outlet Temperature | deg C |
| 23-28 | XMEAS(23-28) | Reactor feed composition, components A-F | mol % |
| 29-36 | XMEAS(29-36) | Purge-gas composition, components A-H | mol % |
| 37-41 | XMEAS(37-41) | Product composition, components D-H | mol % |

## Manipulated variables
| Feature | Variable | Description |
|---:|---|---|
| 42 | XMV(1) | D Feed Flow |
| 43 | XMV(2) | E Feed Flow |
| 44 | XMV(3) | A Feed Flow |
| 45 | XMV(4) | A and C Feed Flow |
| 46 | XMV(5) | Compressor Recycle Valve |
| 47 | XMV(6) | Purge Valve |
| 48 | XMV(7) | Separator Pot Liquid Flow |
| 49 | XMV(8) | Stripper Liquid Product Flow |
| 50 | XMV(9) | Stripper Steam Valve |
| 51 | XMV(10) | Reactor Cooling-Water Flow |
| 52 | XMV(11) | Condenser Cooling-Water Flow |

## Fault reference
| Fault | Disturbance | Type |
|---:|---|---|
| 1 | A/C feed ratio, B composition constant, stream 4 | Step |
| 2 | B composition, A/C ratio constant, stream 4 | Step |
| 3 | D feed temperature, stream 2 | Step |
| 4 | Reactor cooling-water inlet temperature | Step |
| 5 | Condenser cooling-water inlet temperature | Step |
| 6 | A feed loss, stream 1 | Step |
| 7 | C header pressure loss, stream 4 | Step |
| 8 | A/B/C feed composition, stream 4 | Random |
| 9 | D feed temperature, stream 2 | Random |
| 10 | C feed temperature, stream 4 | Random |
| 11 | Reactor cooling-water inlet temperature | Random |
| 12 | Condenser cooling-water inlet temperature | Random |
| 13 | Reaction kinetics | Slow drift |
| 14 | Reactor cooling-water valve | Sticking |
| 15 | Condenser cooling-water valve | Sticking |
| 16-20 | Unknown/reserved disturbance definitions | Unknown |
| 21 | Valve position constant, stream 4 | Dataset-specific reference |

## Source boundary
Descriptions above are source-derived from the public TEP/Braatz reference documentation. They are not inferred from the PCA model.
