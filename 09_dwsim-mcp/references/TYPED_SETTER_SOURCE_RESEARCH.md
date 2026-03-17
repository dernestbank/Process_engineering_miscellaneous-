# Source Code Research — Typed Setters

All items below are from the locally verified DWSIM v10.2.3 source checkout at commit cffec26703b532620db8db97bc3f76742ad29a8e.

| File | Finding | Intended use |
|---|---|---|
| engine/DWSIM.FluentAPI/Builders/CompressorBuilder.cs | Typed outlet pressure, pressure increase, power, adiabatic and polytropic efficiency setters already exist | Safe compressor MCP wrapper |
| engine/DWSIM.FluentAPI/Builders/CoolerBuilder.cs | Typed outlet temperature, heat removal, dT, pressure drop and efficiency setters | Interstage-cooler MCP wrapper |
| engine/DWSIM.FluentAPI/Builders/HeatExchangerBuilder.cs | Typed pressure drop, UA and area setters | Heat-integration automation |
| engine/DWSIM.FluentAPI/Builders/DistillationColumnBuilder.cs | Typed stage count, pressure and condenser/reboiler specification methods | NMP-water recovery column automation |
| engine/DWSIM.FluentAPI/Builders/UnitOpBuilder.cs | Configure(Action<TObject>) generic escape hatch exists | Explicitly NOT recommended for direct generic MCP exposure |

## Design conclusion
The MCP gap is an interface gap, not a missing DWSIM simulation capability. Extend the server with a few narrow typed tools that delegate to the existing FluentAPI builders.
