# Sample Manufacturing Controls — Synthetic Manufacturing Case

These are illustrative quality-engineering documents for a simulated electrode coating/drying/calendering line. They are not copied from or approved for any commercial battery plant.

## PFMEA excerpt
| Process step | Failure mode | Effect | Cause | Prevention/detection | Reaction |
|---|---|---|---|---|---|
| Coating | coating thickness high/low | nonuniform loading | pump/web-speed variation | recipe limits + thickness measurement | hold lot; verify gauge/pump; adjust setpoint |
| Drying | under-dry electrode | residual solvent/moisture risk | low oven temperature or excess line speed | oven-temperature and line-speed limits | stop release; verify oven zones and residence time |
| Calendering | thickness outside 80–84 µm screening spec | density/porosity inconsistency | gap drift/roll condition | thickness SPC + gap check | segregate; inspect rolls; re-center gap |
| Slitting | edge damage | downstream winding defect | excessive tension/tool wear | tension monitoring + edge inspection | stop; inspect blade; correct tension |

No RPN values are asserted because severity/occurrence/detection rankings require a real organization's definitions and process evidence.

## Control plan excerpt
- Synthetic CTQ: post-calender thickness, screening specification 80–84 µm.
- Monitor: lot thickness and yield; calculate capability and 3-sigma statistical limits from the simulated run.
- Process inputs tracked: coating thickness, oven temperature, line speed, calender gap, web tension.
- Reaction: if CTQ is outside specification or a control-chart rule triggers, place affected synthetic lot on hold, verify measurement system, inspect upstream settings, identify assignable cause, and only then reset/restart the simulated process.

## Operating-window recommendation
The quadratic screening model is evaluated at coating=100 µm, calender gap=82 µm and tension=22 N while oven temperature and line speed vary over the committed 5x5 grid. Grid points with predicted synthetic defect <=1.0% are flagged in `artifacts/operating_window.csv`. This is a model-screening window, not a plant recipe.

## Work-instruction excerpt
1. Confirm synthetic run ID and parameter units.
2. Verify coating, oven, line-speed, calender-gap and tension values are populated.
3. Record post-calender thickness and calculated yield/defect response.
4. Compare thickness with 80–84 µm screening limits and yield with the calculated control limits.
5. If a trigger occurs, flag/segregate the simulated lot and document the suspected cause before changing a setpoint.
6. Re-run validation after any model or data-generation change.
