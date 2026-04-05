from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import os
import sys
from typing import Any

_BOOTSTRAPPED = False
_DWSIM_DIR = None
_Automation3 = None
_SI = None

PROPERTY_MAP = {
    "temperature_K": ("PROP_MS_0", 1.0, 5000.0),
    "pressure_Pa": ("PROP_MS_1", 1.0, 1.0e9),
    "mass_flow_kg_s": ("PROP_MS_2", 0.0, 1.0e6),
    "molar_flow_kmol_s": ("PROP_MS_3", 0.0, 1.0e6),
}

def default_dwsim_home() -> Path:
    env = os.environ.get("DWSIM_HOME")
    if env:
        return Path(env)
    return Path.home() / "AppData" / "Local" / "DWSIM"

def bootstrap(dwsim_home: str | Path | None = None) -> dict[str, Any]:
    global _BOOTSTRAPPED, _DWSIM_DIR, _Automation3, _SI
    if _BOOTSTRAPPED:
        return {"dwsim_home": str(_DWSIM_DIR), "bootstrapped": True}

    dwsim_dir = Path(dwsim_home) if dwsim_home else default_dwsim_home()
    required = [
        dwsim_dir / "DWSIM.exe",
        dwsim_dir / "DWSIM.Automation.dll",
        dwsim_dir / "DWSIM.Interfaces.dll",
        dwsim_dir / "DWSIM.SharedClasses.dll",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing DWSIM files: {missing}")

    thermocs = dwsim_dir / "ThermoCS"
    os.environ["PATH"] = (
        str(dwsim_dir)
        + os.pathsep
        + str(thermocs)
        + os.pathsep
        + os.environ.get("PATH", "")
    )
    sys.path.insert(0, str(dwsim_dir))
    if thermocs.exists():
        sys.path.insert(0, str(thermocs))

    from pythonnet import load
    load("netfx")
    import clr

    clr.AddReference(str(dwsim_dir / "DWSIM.Automation.dll"))
    clr.AddReference(str(dwsim_dir / "DWSIM.Interfaces.dll"))
    clr.AddReference(str(dwsim_dir / "DWSIM.SharedClasses.dll"))
    if (thermocs / "ThermoCS.dll").exists():
        clr.AddReference(str(thermocs / "ThermoCS.dll"))

    from DWSIM.Automation import Automation3
    from DWSIM.SharedClasses.SystemsOfUnits import SI

    _DWSIM_DIR = dwsim_dir
    _Automation3 = Automation3
    _SI = SI
    _BOOTSTRAPPED = True
    return {"dwsim_home": str(dwsim_dir), "bootstrapped": True}

@contextmanager
def automation_session(dwsim_home: str | Path | None = None):
    bootstrap(dwsim_home)
    automation = _Automation3()
    try:
        yield automation
    finally:
        automation.ReleaseResources()

def _composition(stream: Any) -> list[dict[str, Any]]:
    result = []
    try:
        implementation = getattr(stream, "__implementation__", stream)
        compounds = implementation.Phases[0].Compounds.Values
        for comp in compounds:
            name = str(comp.ConstantProperties.Name)
            mole_raw = comp.MoleFraction
            mass_raw = comp.MassFraction
            mole = mole_raw.GetValueOrDefault() if hasattr(mole_raw, "GetValueOrDefault") else mole_raw
            mass = mass_raw.GetValueOrDefault() if hasattr(mass_raw, "GetValueOrDefault") else mass_raw
            result.append(
                {
                    "name": name,
                    "mole_fraction": float(mole),
                    "mass_fraction": float(mass),
                }
            )
    except Exception as exc:
        return [{"error": f"{type(exc).__name__}: {exc}"}]
    return result

def _extract(flowsheet: Any, units: Any) -> dict[str, Any]:
    objects = []
    material_streams = []
    energy_streams = []

    for obj in flowsheet.SimulationObjects.Values:
        tag = str(obj.GraphicObject.Tag)
        obj_type = str(obj.GraphicObject.ObjectType)
        objects.append({"name": str(obj.Name), "tag": tag, "object_type": obj_type})

        if obj_type == "MaterialStream":
            item = {"name": str(obj.Name), "tag": tag}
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
            item["composition"] = _composition(obj)
            material_streams.append(item)

        elif obj_type == "EnergyStream":
            item = {"name": str(obj.Name), "tag": tag}
            try:
                item["energy_flow_kw"] = float(obj.GetPropertyValue("PROP_ES_0", units))
            except Exception as exc:
                item["energy_flow_kw"] = None
                item["energy_flow_error"] = f"{type(exc).__name__}: {exc}"
            energy_streams.append(item)

    result = {
        "object_count": len(objects),
        "objects": objects,
        "material_stream_count": len(material_streams),
        "material_streams": material_streams,
        "energy_stream_count": len(energy_streams),
        "energy_streams": energy_streams,
    }

    water = next((s for s in material_streams if s["tag"] == "Water Feed"), None)
    products = [s for s in material_streams if s["tag"] in {"H2-rich", "O2+H2O"}]
    if water and len(products) == 2 and all(s.get("mass_flow_kg_s") is not None for s in products):
        inlet = float(water["mass_flow_kg_s"])
        outlet = sum(float(s["mass_flow_kg_s"]) for s in products)
        result["mass_balance"] = {
            "inlet_kg_s": inlet,
            "outlet_kg_s": outlet,
            "absolute_error_kg_s": outlet - inlet,
            "relative_error": (outlet - inlet) / inlet if inlet else None,
        }
    return result

def environment_status(dwsim_home: str | Path | None = None) -> dict[str, Any]:
    info = bootstrap(dwsim_home)
    with automation_session(dwsim_home) as automation:
        info["version"] = str(automation.GetVersion())
    return info

def inspect_and_solve(
    flowsheet_path: str | Path,
    *,
    dwsim_home: str | Path | None = None,
) -> dict[str, Any]:
    path = Path(flowsheet_path)
    if not path.exists():
        raise FileNotFoundError(str(path))
    with automation_session(dwsim_home) as automation:
        units = _SI()
        flowsheet = automation.LoadFlowsheet(str(path))
        errors = automation.CalculateFlowsheet4(flowsheet)
        result = {
            "dwsim_version": str(automation.GetVersion()),
            "flowsheet": str(path),
            "solve_error_count": int(errors.Count),
            "solve_errors": [str(e) for e in errors],
        }
        result.update(_extract(flowsheet, units))
        result["success"] = result["solve_error_count"] == 0
        return result

def set_stream_property_and_solve(
    flowsheet_path: str | Path,
    stream_tag: str,
    property_name: str,
    value: float,
    *,
    dwsim_home: str | Path | None = None,
) -> dict[str, Any]:
    if property_name not in PROPERTY_MAP:
        raise ValueError(f"Unsupported writable property: {property_name}")
    prop_code, low, high = PROPERTY_MAP[property_name]
    if not low <= float(value) <= high:
        raise ValueError(f"{property_name} must be between {low} and {high}")

    path = Path(flowsheet_path)
    if not path.exists():
        raise FileNotFoundError(str(path))

    with automation_session(dwsim_home) as automation:
        units = _SI()
        flowsheet = automation.LoadFlowsheet(str(path))
        matches = [
            obj
            for obj in flowsheet.SimulationObjects.Values
            if str(obj.GraphicObject.ObjectType) == "MaterialStream"
            and str(obj.GraphicObject.Tag) == stream_tag
        ]
        if len(matches) != 1:
            raise ValueError(f"Expected one material stream tagged {stream_tag!r}; found {len(matches)}")
        stream = matches[0]
        before = float(stream.GetPropertyValue(prop_code, units))
        changed = bool(stream.SetPropertyValue(prop_code, float(value), units))
        if not changed:
            raise RuntimeError(f"DWSIM rejected writable property {prop_code}")
        errors = automation.CalculateFlowsheet4(flowsheet)
        result = {
            "dwsim_version": str(automation.GetVersion()),
            "flowsheet": str(path),
            "changed_stream": stream_tag,
            "changed_property": property_name,
            "before": before,
            "requested_value": float(value),
            "solve_error_count": int(errors.Count),
            "solve_errors": [str(e) for e in errors],
        }
        result.update(_extract(flowsheet, units))
        after_stream = next(
            (s for s in result["material_streams"] if s["tag"] == stream_tag),
            None,
        )
        result["after"] = None if after_stream is None else after_stream.get(property_name)
        result["success"] = result["solve_error_count"] == 0
        return result

def run_stream_sweep(
    flowsheet_path: str | Path,
    stream_tag: str,
    property_name: str,
    values: list[float],
    *,
    dwsim_home: str | Path | None = None,
) -> dict[str, Any]:
    if not values:
        raise ValueError("values must not be empty")
    scenarios = []
    for value in values:
        try:
            scenarios.append(
                {
                    "requested_value": float(value),
                    "result": set_stream_property_and_solve(
                        flowsheet_path,
                        stream_tag,
                        property_name,
                        float(value),
                        dwsim_home=dwsim_home,
                    ),
                }
            )
        except Exception as exc:
            scenarios.append(
                {
                    "requested_value": float(value),
                    "result": {
                        "success": False,
                        "validation_or_runtime_error": f"{type(exc).__name__}: {exc}",
                    },
                }
            )
    return {
        "flowsheet": str(flowsheet_path),
        "stream_tag": stream_tag,
        "property_name": property_name,
        "scenario_count": len(scenarios),
        "success_count": sum(1 for s in scenarios if s["result"].get("success")),
        "failure_count": sum(1 for s in scenarios if not s["result"].get("success")),
        "scenarios": scenarios,
    }
