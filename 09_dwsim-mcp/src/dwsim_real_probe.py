from pathlib import Path
import json
import os
import sys
import traceback

ROOT = Path(__file__).resolve().parents[1]
DWSIM_DIR = Path(r"C:\Users\derne\AppData\Local\DWSIM")
SAMPLE = DWSIM_DIR / "samples" / "Water Electrolyzer.dwxmz"
OUT = ROOT / "artifacts" / "dwsim_real_probe.json"

result = {
    "success": False,
    "dwsim_dir": str(DWSIM_DIR),
    "sample": str(SAMPLE),
    "automation_class": "DWSIM.Automation.Automation3",
}

automation = None
try:
    thermocs_dir = DWSIM_DIR / "ThermoCS"
    os.environ["PATH"] = str(DWSIM_DIR) + os.pathsep + str(thermocs_dir) + os.pathsep + os.environ.get("PATH", "")
    sys.path.insert(0, str(DWSIM_DIR))
    sys.path.insert(0, str(thermocs_dir))
    os.chdir(DWSIM_DIR)

    from pythonnet import load
    load("netfx")
    import clr

    clr.AddReference(str(DWSIM_DIR / "DWSIM.Automation.dll"))
    clr.AddReference(str(DWSIM_DIR / "DWSIM.Interfaces.dll"))
    clr.AddReference(str(DWSIM_DIR / "DWSIM.SharedClasses.dll"))
    if (thermocs_dir / "ThermoCS.dll").exists():
        clr.AddReference(str(thermocs_dir / "ThermoCS.dll"))

    from DWSIM.Automation import Automation3
    from DWSIM.SharedClasses.SystemsOfUnits import SI

    automation = Automation3()
    result["automation_instantiated"] = True

    try:
        result["dwsim_version"] = str(automation.GetVersion())
    except Exception as exc:
        result["dwsim_version"] = f"GetVersion unavailable: {type(exc).__name__}: {exc}"

    flowsheet = automation.LoadFlowsheet(str(SAMPLE))
    result["flowsheet_loaded"] = True

    objects = []
    for obj in flowsheet.SimulationObjects.Values:
        tag = str(obj.GraphicObject.Tag)
        obj_type = str(obj.GraphicObject.ObjectType)
        objects.append({
            "name": str(obj.Name),
            "tag": tag,
            "object_type": obj_type,
        })
    result["object_count"] = len(objects)
    result["objects"] = objects

    errors = automation.CalculateFlowsheet4(flowsheet)
    result["solve_error_count"] = int(errors.Count)
    result["solve_errors"] = [str(e) for e in errors]

    units = SI()
    streams = []
    for obj in flowsheet.SimulationObjects.Values:
        if str(obj.GraphicObject.ObjectType) != "MaterialStream":
            continue
        item = {
            "name": str(obj.Name),
            "tag": str(obj.GraphicObject.Tag),
        }
        for key, prop in [
            ("temperature_K", "PROP_MS_0"),
            ("pressure_Pa", "PROP_MS_1"),
            ("mass_flow_kg_s", "PROP_MS_2"),
            ("molar_flow_kmol_s", "PROP_MS_3"),
            ("molar_weight_kg_kmol", "PROP_MS_6"),
            ("specific_enthalpy_kj_kg", "PROP_MS_7"),
        ]:
            try:
                item[key] = float(obj.GetPropertyValue(prop, units))
            except Exception as exc:
                item[key] = None
                item[f"{key}_error"] = f"{type(exc).__name__}: {exc}"
        streams.append(item)
    result["material_stream_count"] = len(streams)
    result["material_streams"] = streams

    energy_streams = []
    for obj in flowsheet.SimulationObjects.Values:
        if str(obj.GraphicObject.ObjectType) != "EnergyStream":
            continue
        item = {"name": str(obj.Name), "tag": str(obj.GraphicObject.Tag)}
        try:
            item["energy_flow_kw"] = float(obj.GetPropertyValue("PROP_ES_0", units))
        except Exception as exc:
            item["energy_flow_kw"] = None
            item["energy_flow_error"] = f"{type(exc).__name__}: {exc}"
        energy_streams.append(item)
    result["energy_stream_count"] = len(energy_streams)
    result["energy_streams"] = energy_streams

    if streams:
        inlet = next((s for s in streams if s["tag"] == "Water Feed"), None)
        outlets = [s for s in streams if s["tag"] in {"H2-rich", "O2+H2O"}]
        if inlet and all(s.get("mass_flow_kg_s") is not None for s in outlets):
            inlet_mass = inlet["mass_flow_kg_s"]
            outlet_mass = sum(s["mass_flow_kg_s"] for s in outlets)
            result["mass_balance"] = {
                "inlet_kg_s": inlet_mass,
                "outlet_kg_s": outlet_mass,
                "absolute_error_kg_s": outlet_mass - inlet_mass,
                "relative_error": (outlet_mass - inlet_mass) / inlet_mass if inlet_mass else None,
            }
    result["success"] = result["solve_error_count"] == 0

except Exception as exc:
    result["exception"] = f"{type(exc).__name__}: {exc}"
    result["traceback"] = traceback.format_exc()
finally:
    try:
        if automation is not None:
            automation.ReleaseResources()
            result["resources_released"] = True
    except Exception as exc:
        result["release_error"] = f"{type(exc).__name__}: {exc}"

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
raise SystemExit(0 if result.get("success") else 1)
