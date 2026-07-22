# Research and Design Basis — Hydrogen Recycle and Compression

## Engineering question
How do purge fraction, recycle ratio and compression pressure affect hydrogen recovery, impurity buildup and compression energy in a generic hydrogen-rich process loop?

## Public-source context
The U.S. Department of Energy notes that gaseous hydrogen is commonly produced at relatively low pressure, around 20–30 bar, and often requires compression before transport. DOE identifies reciprocating/diaphragm compressors as common high-pressure choices and centrifugal compressors as high-throughput choices for more moderate compression ratios.

## Portfolio first case
Use a synthetic hydrogen-rich gas with:
- H2: 85 mol%
- CH4: 8 mol%
- N2: 4 mol%
- CO2: 3 mol%
- inlet pressure: 20 bar abs
- inlet temperature: 35 C
- total molar flow: 100 kmol/h

These are synthetic screening values, not a refinery or employer stream.

## Verified DWSIM capability
The live MCP survey confirms Hydrogen, Methane, Nitrogen and Carbon dioxide compounds; Peng-Robinson and SRK property packages; and Compressor, Cooler, Splitter, Mixer, Vessel, Pipe and HeatExchanger unit operations. The planned case is therefore directly implementable in the installed open-source 10.2.3 server.

## Compression target
First compression study: 20 bar to 200 bar in three stages with intercooling back toward 35 C between stages. This 10:1 total ratio is chosen as a generic engineering screen.

## Recycle/purge concept
A separator/recycle block will return a hydrogen-rich gas to the loop while a purge prevents inert buildup. Initial purge-fraction sweep: 1%, 3%, 5%, 10% and 20%.

## Metrics
- hydrogen recovery %
- purge hydrogen loss
- inert fraction in recycle
- compressor shaft duty
- intercooler duty
- specific compression energy, kWh/kg H2
- recycle convergence iterations/status
- mass/component balance closure

## Validation gates
- total mass balance within 0.5%
- hydrogen component balance within 1%
- DWSIM compression duty within a documented tolerance of independent ideal/isentropic screen
- all non-converged recycle points retained and explained

## Interpretation boundary
The model is intended to demonstrate process-systems tradeoffs. It does not represent a hydroprocessing recycle gas compressor, PSA tail-gas loop, or any proprietary hydrogen process.
