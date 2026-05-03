from pathlib import Path
import csv, json, re, xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/"reports"/"preprint-v2.md"
text=DOC.read_text(encoding="utf-8")
summary=json.loads((ROOT/"artifacts"/"publication_upgrade_summary.json").read_text(encoding="utf-8"))
cool=json.loads((ROOT/"artifacts"/"coolprop_actual_basis_compressor_validation.json").read_text(encoding="utf-8"))

checks=[]

def check(name, ok, detail):
    checks.append({"check":name,"pass":bool(ok),"detail":detail})

def contains_num(value, decimals):
    s=f"{value:.{decimals}f}"
    return s in text, s

# Headline numerical reconciliation
for name,val,dec in [
    ("constant_k_specific", summary["original_compressor_sanity"]["modeled_specific_kwh_kg"], 4),
    ("coolprop_specific", cool["summary"]["coolprop_realfluid_specific_kwh_kg"], 4),
    ("coolprop_difference_pct", 100*cool["summary"]["relative_difference_coolprop_vs_minifeed"], 2),
    ("target_base_lcoh", summary["target_component_decomposition"]["baseline_lcoh_usd_kg"], 4),
    ("target_full_lcoh", summary["target_component_decomposition"]["replacement_plus_degradation_lcoh_usd_kg"], 4),
    ("lhs_median", summary["bounded_sensitivity_summary"]["lcoh_median"], 3),
    ("lhs_p05", summary["bounded_sensitivity_summary"]["lcoh_p05"], 3),
    ("lhs_p95", summary["bounded_sensitivity_summary"]["lcoh_p95"], 3),
]:
    ok,s=contains_num(val,dec)
    check(name,ok,f"expected textual value {s}")

# DWSIM comparison
d=summary["dwsim_cross_validation"]
expected=f"{abs(100*d['mini_feed_vs_dwsim_relative_diff']):.2f}%"
check("dwsim_difference", expected in text, f"expected {expected}")

# Core/optional test counts
check("core_test_count", "27/27" in text, "27/27 must appear")
check("optional_test_count", "6/6" in text, "6/6 must appear")

# Figure existence and XML parsing
figrefs=re.findall(r"\]\(\.\./figures/([^\)]+\.svg)\)",text)
check("five_figure_refs", len(figrefs)==5, f"found {len(figrefs)} figure refs")
for f in figrefs:
    p=ROOT/"figures"/f
    ok=p.exists()
    if ok:
        try: ET.parse(p)
        except Exception: ok=False
    check(f"figure:{f}",ok,f"figures/{f}")

# Reference numbering completeness
cited=sorted(set(int(x) for x in re.findall(r"\[(\d+)\]",text.split("## References")[0])))
refs=sorted(set(int(x) for x in re.findall(r"^\[(\d+)\]",text.split("## References",1)[1],flags=re.M)))
check("reference_numbers_match", cited==refs, f"cited={cited}; refs={refs}")
check("reference_sequence_1_to_9", refs==list(range(1,10)), f"refs={refs}")

# Boundary language tests
for phrase in [
    "not a vendor design",
    "not equivalent to H2A",
    "not probabilities",
    "does not claim",
    "supplemental",
]:
    check(f"boundary:{phrase}", phrase.lower() in text.lower(), phrase)

# Ensure forbidden overclaims absent
for phrase in [
    "ISO compliant",
    "NFPA compliant",
    "bankable LCOH",
    "commercial compressor performance",
]:
    check(f"forbidden:{phrase}", phrase.lower() not in text.lower(), phrase)

# Cooling-duty wording is allowed only when explicitly negated/downgraded.
positive_cooling_patterns=[
    r"(?i)(?<!not )is (?:a )?validated (?:electrolyzer )?cooling duty",
    r"(?i)(?<!not )represents (?:a )?validated (?:electrolyzer )?cooling duty",
    r"(?i)(?<!not )treated as (?:a )?validated (?:electrolyzer )?cooling duty",
]
positive_hits=[]
for pat in positive_cooling_patterns:
    positive_hits.extend(m.group(0) for m in re.finditer(pat,text))
check("forbidden:affirmative validated cooling-duty claim", not positive_hits, f"hits={positive_hits}")

report={
    "document":"reports/preprint-v2.md",
    "checks":checks,
    "passed":sum(c["pass"] for c in checks),
    "failed":sum(not c["pass"] for c in checks),
    "all_pass":all(c["pass"] for c in checks),
}
(ROOT/"artifacts"/"preprint_v2_reconciliation.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
raise SystemExit(0 if report["all_pass"] else 1)
