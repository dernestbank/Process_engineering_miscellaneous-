from pathlib import Path
from mini_feed import calculate

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "pid_h2_separator_compression.svg"
r = calculate()

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="780" viewBox="0 0 1500 780">
<style>
text {{ font-family: Arial, sans-serif; fill: #111; }}
.title {{ font-size: 30px; font-weight: 700; }}
.sub {{ font-size: 16px; }}
.tag {{ font-size: 18px; font-weight: 700; }}
.note {{ font-size: 14px; }}
.eq {{ fill: #fff; stroke: #111; stroke-width: 2; }}
.pipe {{ stroke: #111; stroke-width: 4; fill: none; marker-end: url(#arrow); }}
.sig {{ stroke: #555; stroke-width: 2; stroke-dasharray: 8 5; fill: none; }}
.inst {{ fill: #fff; stroke: #111; stroke-width: 2; }}
</style>
<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#111"/></marker></defs>
<text x="45" y="48" class="title">P&amp;ID-Level Node: H2 Separation and Compression</text>
<text x="45" y="78" class="sub">Portfolio screening schematic — not IFC; setpoints, SIL, relief sizing and code certification intentionally excluded</text>

<!-- process equipment -->
<rect x="70" y="260" width="220" height="120" class="eq"/>
<text x="110" y="300" class="tag">EL-101</text><text x="93" y="335" class="sub">PEM Electrolyzer</text>
<text x="93" y="365" class="note">{r['h2_kg_h']:.1f} kg/h H2</text>

<line x1="290" y1="320" x2="420" y2="320" class="pipe"/>
<ellipse cx="520" cy="320" rx="90" ry="125" class="eq"/>
<text x="485" y="300" class="tag">V-101</text><text x="463" y="330" class="sub">H2 / Water</text>
<text x="465" y="357" class="sub">Separator</text><text x="454" y="386" class="note">D screen {r['separator_screening_diameter_m']:.3f} m</text>

<line x1="610" y1="320" x2="735" y2="320" class="pipe"/>
<rect x="745" y="245" width="165" height="150" class="eq"/>
<text x="790" y="288" class="tag">AI-101</text><text x="770" y="323" class="sub">Product Quality</text><text x="785" y="350" class="sub">Boundary</text>

<line x1="910" y1="320" x2="1020" y2="320" class="pipe"/>
<rect x="1030" y="235" width="235" height="170" class="eq"/>
<text x="1105" y="280" class="tag">K-101</text><text x="1073" y="315" class="sub">3-Stage H2</text><text x="1070" y="342" class="sub">Compression</text>
<text x="1065" y="374" class="note">{r['compressor_shaft_power_kw']:.1f} kW; 31→351 bar(abs)</text>
<line x1="1265" y1="320" x2="1430" y2="320" class="pipe"/><text x="1290" y="295" class="sub">Product header</text>

<!-- separator drain -->
<line x1="520" y1="445" x2="520" y2="555" class="pipe"/><text x="540" y="515" class="sub">Water return/drain boundary</text>

<!-- instrumentation -->
<circle cx="520" cy="145" r="45" class="inst"/><text x="490" y="151" class="tag">PIT</text><text x="500" y="173" class="note">101</text>
<line x1="520" y1="190" x2="520" y2="195" class="sig"/>

<circle cx="380" cy="470" r="45" class="inst"/><text x="350" y="477" class="tag">LIC</text><text x="360" y="499" class="note">101</text>
<line x1="425" y1="470" x2="475" y2="410" class="sig"/>

<circle cx="670" cy="145" r="45" class="inst"/><text x="633" y="151" class="tag">PSHH</text><text x="650" y="173" class="note">101</text>
<line x1="650" y1="186" x2="585" y2="220" class="sig"/>

<circle cx="820" cy="520" r="45" class="inst"/><text x="790" y="527" class="tag">GD</text><text x="800" y="549" class="note">101</text>
<line x1="820" y1="475" x2="820" y2="395" class="sig"/>

<rect x="1000" y="560" width="180" height="80" class="eq"/><text x="1050" y="595" class="tag">ESD-001</text><text x="1030" y="620" class="note">Package safe-state interface</text>
<line x1="1090" y1="560" x2="1090" y2="405" class="sig"/>
<line x1="865" y1="520" x2="1000" y2="600" class="sig"/>
<line x1="700" y1="160" x2="1000" y2="585" class="sig"/>

<text x="70" y="700" class="note">Safeguard concept: separator level protection, pressure trip input, gas detection, product-quality boundary, compressor protection, and ESD interface.</text>
<text x="70" y="727" class="note">Detailed relief valves, vent header design, hazardous-area classification, shutdown voting and trip setpoints require formal project/vendor/code review.</text>
</svg>"""
OUT.write_text(svg, encoding="utf-8")
print("generated", OUT)
