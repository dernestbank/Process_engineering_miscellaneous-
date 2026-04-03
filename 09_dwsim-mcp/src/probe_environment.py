from pathlib import Path
import json
import platform
import sys

DWSIM_DIR = Path(r"C:\Users\derne\AppData\Local\DWSIM")
SAMPLE = DWSIM_DIR / "samples" / "Water Electrolyzer.dwxmz"

report = {
    "python": sys.version,
    "platform": platform.platform(),
    "dwsim_dir_exists": DWSIM_DIR.exists(),
    "dwsim_exe_exists": (DWSIM_DIR / "DWSIM.exe").exists(),
    "automation_dll_exists": (DWSIM_DIR / "DWSIM.Automation.dll").exists(),
    "interfaces_dll_exists": (DWSIM_DIR / "DWSIM.Interfaces.dll").exists(),
    "sample_exists": SAMPLE.exists(),
    "sample_path": str(SAMPLE),
}

try:
    import clr
    report["pythonnet_import"] = True
    try:
        import pythonnet
        report["pythonnet_version"] = getattr(pythonnet, "__version__", "unknown")
    except Exception as exc:
        report["pythonnet_version"] = f"unavailable: {type(exc).__name__}: {exc}"
except Exception as exc:
    report["pythonnet_import"] = False
    report["pythonnet_error"] = f"{type(exc).__name__}: {exc}"

out = Path(__file__).resolve().parents[1] / "artifacts" / "environment_probe.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
