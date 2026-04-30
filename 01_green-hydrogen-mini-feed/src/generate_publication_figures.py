from pathlib import Path
import csv
import json
from html import escape

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

def svg_begin(w,h,title):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{w/2}" y="28" text-anchor="middle" font-family="Arial, sans-serif" font-size="17" font-weight="700">{escape(title)}</text>',
    ]

def text(x,y,s,size=11,anchor="start",weight="400"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>'

def line(x1,y1,x2,y2,width=1,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="black" stroke-width="{width}"{d}/>'

def circle(cx,cy,r=3,fill="black"):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="black"/>'

def rect(x,y,w,h,fill="#d9d9d9"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="black" stroke-width="0.6"/>'

# Figure 1: lifecycle LCOH
rows=list(csv.DictReader((ART/"publication_doe_lifecycle_scenarios.csv").open(encoding="utf-8")))
rows=[r for r in rows if r["degradation_mode"]=="constant_production"]
series={}
for r in rows:
    series.setdefault(r["case"],[]).append((float(r["electricity_price_usd_kwh"]),float(r["discounted_lifecycle_lcoh_usd_kg"])))
for k in series: series[k]=sorted(series[k])
w,h=760,470; left,right,top,bottom=80,30,55,70
x0,x1=0.03,0.07; y0,y1=1.0,6.6
X=lambda x:left+(x-x0)/(x1-x0)*(w-left-right)
Y=lambda y:h-bottom-(y-y0)/(y1-y0)*(h-top-bottom)
s=svg_begin(w,h,"Discounted lifecycle LCOH under DOE PEM status/target combinations")
for y in [1,2,3,4,5,6]:
    yy=Y(y); s.append(line(left,yy,w-right,yy,0.6,"3,4")); s.append(text(left-10,yy+4,f"{y:.0f}",10,"end"))
for x in [0.03,0.05,0.07]:
    xx=X(x); s.append(line(xx,top,xx,h-bottom,0.4,"2,5")); s.append(text(xx,h-bottom+22,f"{x:.02f}",10,"middle"))
patterns={"DOE_2022_status":None,"DOE_2026_target":"8,4","DOE_ultimate":"2,3"}
labels={"DOE_2022_status":"DOE 2022 status","DOE_2026_target":"DOE 2026 target","DOE_ultimate":"DOE ultimate"}
for k,pts in series.items():
    coords=[(X(x),Y(y)) for x,y in pts]
    for (a,b),(c,d) in zip(coords[:-1],coords[1:]): s.append(line(a,b,c,d,2,patterns[k]))
    for a,b in coords: s.append(circle(a,b,4,"white" if k!="DOE_2022_status" else "black"))
s.append(line(left,top,left,h-bottom,1.2)); s.append(line(left,h-bottom,w-right,h-bottom,1.2))
s.append(text(20,(top+h-bottom)/2,"LCOH [USD/kg H2]",11,"middle"))
s.append(text((left+w-right)/2,h-20,"Electricity price [USD/kWh]",11,"middle"))
ly=74
for k in ["DOE_2022_status","DOE_2026_target","DOE_ultimate"]:
    s.append(line(500,ly,535,ly,2,patterns[k])); s.append(circle(518,ly,3,"white" if k!="DOE_2022_status" else "black")); s.append(text(545,ly+4,labels[k],10)); ly+=20
s.append(text(left,h-43,"Constant-production degradation boundary; project finance/installation assumptions retained.",9))
s.append('</svg>')
(FIG/"publication_lifecycle_lcoh.svg").write_text("\n".join(s),encoding="utf-8")

# Figure 2: signed Spearman sensitivity
j=json.loads((ART/"publication_upgrade_summary.json").read_text(encoding="utf-8"))
rank=j["bounded_sensitivity_summary"]["rank_correlations"]
w,h=800,500; left,right,top,bottom=220,50,55,55
maxabs=1.0; mid=left+(w-left-right)/2
SX=lambda r:mid+r*((w-left-right)/2)
s=svg_begin(w,h,"Global monotonic sensitivity in bounded 2,000-point scenario exploration")
rowh=(h-top-bottom)/len(rank)
s.append(line(mid,top,mid,h-bottom,1.2))
for i,r in enumerate(rank):
    cy=top+(i+0.5)*rowh
    rho=float(r["spearman_rho"]); xend=SX(rho)
    x=min(mid,xend); ww=abs(xend-mid)
    s.append(rect(x,cy-9,ww,18,"#d9d9d9"))
    s.append(text(left-10,cy+4,r["parameter"].replace("_"," "),10,"end"))
    s.append(text(xend+(6 if rho>=0 else -6),cy+4,f'{rho:+.3f}',10,"start" if rho>=0 else "end"))
for r in [-1,-0.5,0,0.5,1]:
    xx=SX(r); s.append(text(xx,h-bottom+20,f"{r:g}",10,"middle"))
s.append(text((left+w-right)/2,h-18,"Spearman rank correlation with modeled LCOH",11,"middle"))
s.append(text(left,top-10,"Ranges mix DOE-anchored technology bounds and explicit project scenario bounds; not a probability model.",9))
s.append('</svg>')
(FIG/"publication_sensitivity_rank.svg").write_text("\n".join(s),encoding="utf-8")

# Figure 3: matched compressor cross-validation
c=j["dwsim_cross_validation"]; orig=j["original_compressor_sanity"]
vals=[
    ("Mini-FEED constant-k",float(c["mini_feed_constant_k_duty_kw"])),
    ("DWSIM Peng-Robinson",float(c["dwsim_peng_robinson_duty_kw"])),
    ("NIST-Shomate screen",float(c["dwsim_nist_shomate_screen_kw"])),
]
w,h=760,470; left,right,top,bottom=80,30,65,120
ymax=220; Y=lambda y:h-bottom-y/ymax*(h-top-bottom)
s=svg_begin(w,h,"Matched-basis hydrogen compressor cross-validation")
barw=120; gap=70; start=120
for i,(lab,val) in enumerate(vals):
    x=start+i*(barw+gap); yy=Y(val)
    s.append(rect(x,yy,barw,h-bottom-yy,"#d9d9d9"))
    s.append(text(x+barw/2,yy-8,f"{val:.2f} kW",11,"middle","700"))
    parts=lab.split(" ")
    s.append(text(x+barw/2,h-bottom+22," ".join(parts[:2]),10,"middle"))
    s.append(text(x+barw/2,h-bottom+37," ".join(parts[2:]),10,"middle"))
for y in [0,50,100,150,200]:
    yy=Y(y); s.append(line(left,yy,w-right,yy,0.5,"3,4")); s.append(text(left-10,yy+4,y,10,"end"))
s.append(line(left,top,left,h-bottom,1.2)); s.append(line(left,h-bottom,w-right,h-bottom,1.2))
s.append(text(22,(top+h-bottom)/2,"Compressor duty [kW]",11,"middle"))
s.append(text(left,h-58,"Matched basis: 3,000 kg/day H2, 20→200 bar, 308.15 K, one stage, 75% isentropic efficiency.",9))
s.append(text(left,h-42,f'Mini-FEED vs DWSIM difference: {100*float(c["mini_feed_vs_dwsim_relative_diff"]):+.2f}%; DWSIM vs NIST screen: {100*float(c["dwsim_vs_nist_relative_diff"]):+.2f}%.',9))
s.append(text(left,h-26,f'Original 31→351 bar / 3-stage screen: {orig["modeled_specific_kwh_kg"]:.3f} kWh/kg; same-basis isothermal lower bound {orig["ideal_isothermal_lower_bound_kwh_kg"]:.3f} kWh/kg.',9))
s.append('</svg>')
(FIG/"publication_compressor_validation.svg").write_text("\n".join(s),encoding="utf-8")

# Figure 4: local one-at-a-time sensitivity around DOE 2026 target case
oat=j["one_at_a_time_sensitivity"]
w,h=820,520; left,right,top,bottom=230,55,55,55
baseline=float(oat[0]["baseline_lcoh_usd_kg"])
min_delta=min(min(float(r["low_delta_usd_kg"]),float(r["high_delta_usd_kg"])) for r in oat)
max_delta=max(max(float(r["low_delta_usd_kg"]),float(r["high_delta_usd_kg"])) for r in oat)
margin=0.12*(max_delta-min_delta)
lo=min_delta-margin; hi=max_delta+margin
XX=lambda d:left+(d-lo)/(hi-lo)*(w-left-right)
zero=XX(0.0)
s=svg_begin(w,h,"One-at-a-time LCOH sensitivity around DOE 2026 target scenario")
s.append(line(zero,top,zero,h-bottom,1.3))
rowh=(h-top-bottom)/len(oat)
for i,r in enumerate(oat):
    cy=top+(i+0.5)*rowh
    a=float(r["low_delta_usd_kg"]); b=float(r["high_delta_usd_kg"])
    xa,xb=XX(a),XX(b)
    s.append(line(xa,cy,xb,cy,5))
    s.append(circle(xa,cy,4,"white")); s.append(circle(xb,cy,4,"black"))
    s.append(text(left-12,cy+4,r["parameter"].replace("_"," "),10,"end"))
    s.append(text(xa-6,cy-8,f"{a:+.3f}",9,"end"))
    s.append(text(xb+6,cy-8,f"{b:+.3f}",9,"start"))
for d in [-0.5,0,0.5,1.0,1.5,2.0,2.5]:
    if lo<=d<=hi:
        xx=XX(d); s.append(text(xx,h-bottom+20,f"{d:+.1f}",9,"middle"))
s.append(text((left+w-right)/2,h-18,"Change from baseline modeled LCOH [USD/kg H2]",11,"middle"))
s.append(text(left,top-12,f"Baseline = {baseline:.3f} USD/kg H2; endpoints use the declared parameter bounds one at a time.",9))
s.append("</svg>")
(FIG/"publication_oat_tornado.svg").write_text("\n".join(s),encoding="utf-8")

# Figure 5: exact design-basis real-fluid validation (artifact produced in optional CoolProp venv)
cp=json.loads((ART/"coolprop_actual_basis_compressor_validation.json").read_text(encoding="utf-8"))
cs=cp["summary"]
vals=[
    ("Constant-k screen",float(cs["mini_feed_constant_k_specific_kwh_kg"])),
    ("CoolProp real-fluid",float(cs["coolprop_realfluid_specific_kwh_kg"])),
    ("CoolProp isentropic",float(cs["coolprop_isentropic_specific_kwh_kg_before_efficiency"])),
]
w,h=760,470; left,right,top,bottom=80,30,65,120
ymax=1.55; Y=lambda y:h-bottom-y/ymax*(h-top-bottom)
s=svg_begin(w,h,"Actual 31→351 bar three-stage compressor: simple vs real-fluid model")
barw=125; gap=65; start=105
for i,(lab,val) in enumerate(vals):
    x=start+i*(barw+gap); yy=Y(val)
    s.append(rect(x,yy,barw,h-bottom-yy,"#d9d9d9"))
    s.append(text(x+barw/2,yy-8,f"{val:.4f}",11,"middle","700"))
    parts=lab.split(" "); s.append(text(x+barw/2,h-bottom+22," ".join(parts[:2]),10,"middle")); s.append(text(x+barw/2,h-bottom+37," ".join(parts[2:]),10,"middle"))
for y in [0,0.3,0.6,0.9,1.2,1.5]:
    yy=Y(y); s.append(line(left,yy,w-right,yy,0.5,"3,4")); s.append(text(left-10,yy+4,f"{y:.1f}",10,"end"))
s.append(line(left,top,left,h-bottom,1.2)); s.append(line(left,h-bottom,w-right,h-bottom,1.2))
s.append(text(20,(top+h-bottom)/2,"Specific work [kWh/kg H2]",11,"middle"))
s.append(text(left,h-58,"Basis: 31→351 bar, 3 equal-ratio stages, 313.15 K intercooling, 75% isentropic efficiency.",9))
s.append(text(left,h-42,f"CoolProp 8.0.0 real-fluid result is {100*float(cs['relative_difference_coolprop_vs_minifeed']):+.2f}% vs constant-k screen.",9))
s.append(text(left,h-26,f"Stage outlet temperatures: {cp['stages'][0]['actual_outlet_temperature_K']:.1f}, {cp['stages'][1]['actual_outlet_temperature_K']:.1f}, {cp['stages'][2]['actual_outlet_temperature_K']:.1f} K.",9))
s.append("</svg>")
(FIG/"publication_actual_basis_realfluid.svg").write_text("\n".join(s),encoding="utf-8")

print("wrote",5,"publication SVG figures")
