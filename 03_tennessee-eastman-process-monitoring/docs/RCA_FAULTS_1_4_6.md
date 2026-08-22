# RCA Interpretation for Current PCA Benchmark: Faults 1, 4, and 6

## Interpretation rule
SPE contribution rankings identify variables that explain residual deviation from the PCA normal-operation subspace. They are useful for triage and root-cause screening, but they are not causal proof. The known fault definitions below come from source documentation; the variable ranking comes from this project's local PCA output.

## Fault 1: A/C feed-ratio disturbance
Source-defined disturbance: step change in A/C feed ratio with B composition held constant in stream 4.

Current top SPE contributors:
1. Feature 29 = XMEAS(29), purge-gas component A
2. Feature 21 = XMEAS(21), reactor cooling-water outlet temperature
3. Feature 31 = XMEAS(31), purge-gas component C
4. Feature 30 = XMEAS(30), purge-gas component B
5. Feature 20 = XMEAS(20), compressor work

Engineering interpretation: the ranking is physically coherent with a feed-composition upset because purge-gas composition variables dominate while reactor heat-removal and recycle/compressor behavior also leave the normal multivariate relationship. This supports a diagnosis of feed composition/ratio upset affecting reactor-recycle conditions, but the PCA contribution list alone cannot identify the imposed A/C-ratio disturbance without the benchmark label.

Operator-facing checks:
- verify A/C feed ratio and stream-4 composition/analyzer signals;
- inspect purge composition trend and recycle flow/compressor work;
- check reactor temperature and cooling-water response;
- compare feed-valve/controller outputs for compensation or saturation.

## Fault 4: reactor cooling-water inlet-temperature disturbance
Source-defined disturbance: step change in reactor cooling-water inlet temperature.

Current top SPE contributors:
1. Feature 51 = XMV(10), reactor cooling-water flow
2. Feature 9 = XMEAS(9), reactor temperature
3. Feature 33 = XMEAS(33), purge-gas component E
4. Feature 38 = XMEAS(38), product component E
5. Feature 31 = XMEAS(31), purge-gas component C

Engineering interpretation: the strongest two contributors align directly with the thermal disturbance: reactor cooling-water manipulation and reactor temperature. Composition deviations farther downstream are plausible consequences of reaction-temperature changes and controller action. This ranking therefore has strong mechanism alignment.

Operator-facing checks:
- check reactor cooling-water inlet/outlet temperatures and flow;
- verify cooling-water valve/controller action and available cooling capacity;
- inspect reactor temperature excursion and pressure response;
- review downstream product/purge composition after the thermal loop is checked.

## Fault 6: A-feed loss
Source-defined disturbance: step loss of A feed, stream 1.

Current top SPE contributors:
1. Feature 9 = XMEAS(9), reactor temperature
2. Feature 20 = XMEAS(20), compressor work
3. Feature 51 = XMV(10), reactor cooling-water flow
4. Feature 46 = XMV(5), compressor recycle valve
5. Feature 38 = XMEAS(38), product component E

Engineering interpretation: a feed loss changes reaction stoichiometry and heat release, so reactor temperature/cooling action and recycle/compressor behavior can move together. The current ranking does not place XMEAS(1), the A-feed measurement, in the top five. That is useful evidence that contribution analysis highlights multivariate residual structure rather than necessarily the physically disturbed variable itself.

Operator-facing checks:
- verify A-feed flow measurement and A-feed valve/controller demand;
- check feed-source/header availability before assuming a sensor fault;
- inspect reactor temperature and cooling demand for altered reaction load;
- inspect recycle valve/compressor work for compensatory process response;
- confirm product/purge composition shifts.

## Current RCA evidence assessment
- Fault 4: strong mechanism alignment in top contributions.
- Fault 1: moderate mechanism alignment through purge composition and recycle/thermal response.
- Fault 6: plausible system-response alignment, but direct A-feed signal is not among the top five, so causal localization remains incomplete.

## Next validation step
Expand contribution analysis to additional faults and compare whether known disturbance-related variables appear consistently near the top. Keep a separate known-fault-definition column so diagnostic performance is never confused with supervised knowledge of the injected fault.
