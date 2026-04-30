from pathlib import Path
import hashlib, json, re

ROOT=Path(__file__).resolve().parents[1]

INCLUDE=[
    "src/mini_feed.py",
    "src/publication_upgrade.py",
    "src/generate_publication_figures.py",
    "src/coolprop_compressor_validation.py",
    "tests/run_validation.py",
    "tests/test_mini_feed.py",
    "tests/test_artifacts.py",
    "tests/test_publication_upgrade.py",
    "publication_validation/test_coolprop_compressor_validation.py",
    "requirements-publication-validation.txt",
    "docs/ENGINEERING_BASIS.md",
    "docs/PUBLICATION_METHODS.md",
    "docs/LITERATURE_POSITIONING.md",
    "docs/LITERATURE_COMPARISON.md",
    "docs/SAFETY_STANDARDS_CONTEXT.md",
    "references/PUBLICATION_SOURCES.md",
    "artifacts/publication_upgrade_summary.json",
    "artifacts/publication_doe_lifecycle_scenarios.csv",
    "artifacts/publication_oat_sensitivity.csv",
    "artifacts/publication_lhs_sensitivity.csv",
    "artifacts/coolprop_actual_basis_compressor_validation.json",
    "artifacts/publication_claim_ledger.csv",
    "artifacts/publication_clean_environment.json",
    "figures/publication_lifecycle_lcoh.svg",
    "figures/publication_oat_tornado.svg",
    "figures/publication_sensitivity_rank.svg",
    "figures/publication_compressor_validation.svg",
    "figures/publication_actual_basis_realfluid.svg",
    "reports/preprint-v2.md",
    "references/publication.bib",
    "PUBLICATION_README.md",
    "PUBLICATION_RELEASE_CHECKLIST.md",
    "docs/DATA_CODE_AVAILABILITY.md",
    "artifacts/preprint_v2_reconciliation.json",
]

def sha256(p:Path):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):
            h.update(b)
    return h.hexdigest()

entries=[]
missing=[]
for rel in INCLUDE:
    p=ROOT/rel
    if not p.exists():
        missing.append(rel); continue
    entries.append({
        "path":rel.replace("\\","/"),
        "bytes":p.stat().st_size,
        "sha256":sha256(p),
    })

patterns={
    "windows_drive_path":re.compile(r"\b[A-Za-z]:\\"),
    "secret_assignment":re.compile(r"(?i)\b(api[_-]?key|password|passwd|token|secret)\s*[:=]\s*[^\s,;]+"),
    "private_key":re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}
scan=[]
for e in entries:
    p=ROOT/e["path"]
    if p.suffix.lower() not in {".md",".py",".txt",".csv",".json",".svg"}: continue
    try:
        text=p.read_text(encoding="utf-8",errors="replace")
    except Exception:
        continue
    for name,pat in patterns.items():
        hits=[m.group(0)[:160] for m in pat.finditer(text)]
        if hits:
            scan.append({"path":e["path"],"pattern":name,"count":len(hits),"samples":hits[:3]})

manifest={
    "generated":"2026-08-30",
    "scope":"Green Hydrogen publication-candidate release artifacts",
    "files":entries,
    "missing":missing,
    "release_scan":{
        "patterns_checked":list(patterns),
        "findings":scan,
        "pass":not missing and not scan,
    },
}
(ROOT/"artifacts"/"publication_release_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
print(json.dumps({
    "file_count":len(entries),
    "missing":missing,
    "scan_findings":scan,
    "pass":manifest["release_scan"]["pass"]
},indent=2))
