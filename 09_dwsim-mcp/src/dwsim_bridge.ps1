param(
  [Parameter(Mandatory=$true)][string]$Operation,
  [string]$Flowsheet = "C:\Users\derne\AppData\Local\DWSIM\samples\Water Electrolyzer.dwxmz",
  [double]$PanelArea = 5.0,
  [double]$WaterFeed = 0.01,
  [string]$Areas = "2.5,5,10"
)

$ErrorActionPreference = "Stop"
$DwsimDir = "C:\Users\derne\AppData\Local\DWSIM"
Set-Location $DwsimDir
[System.Reflection.Assembly]::LoadFrom("$DwsimDir\ThermoCS\ThermoCS.dll") | Out-Null
[System.Reflection.Assembly]::LoadFrom("$DwsimDir\DWSIM.Automation.dll") | Out-Null

function Read-SimProp($obj, [string]$prop, $su) {
  $iface=[DWSIM.Interfaces.ISimulationObject]
  $m=$iface.GetMethod("GetPropertyValue")
  return $m.Invoke($obj,@($prop,$su))
}

function Set-SimProp($obj, [string]$prop, $value, $su) {
  $iface=[DWSIM.Interfaces.ISimulationObject]
  $m=$iface.GetMethod("SetPropertyValue")
  return [bool]$m.Invoke($obj,@($prop,[object]$value,$su))
}

$a = New-Object DWSIM.Automation.Automation3
try {
  if ($Operation -eq "version") {
    @{version=$a.GetVersion(); automation="Automation3"} | ConvertTo-Json -Compress
    exit 0
  }

  [DWSIM.Interfaces.IFlowsheet]$f = $a.LoadFlowsheet2($Flowsheet)
  $su = $f.FlowsheetOptions.SelectedUnitSystem

  if ($Operation -eq "inspect") {
    $rows=@()
    foreach($kv in $f.SimulationObjects.GetEnumerator()) {
      $obj=$kv.Value
      $iface=[DWSIM.Interfaces.ISimulationObject]
      $go=$iface.GetMethod("get_GraphicObject").Invoke($obj,@())
      $tag=[DWSIM.Interfaces.IGraphicObject].GetMethod("get_Tag").Invoke($go,@())
      $name=$iface.GetMethod("get_Name").Invoke($obj,@())
      $rows += @{id=$kv.Key;tag=$tag;name=$name}
    }
    @{flowsheet=$Flowsheet;object_count=$rows.Count;objects=$rows} | ConvertTo-Json -Compress -Depth 6
    exit 0
  }

  [DWSIM.Interfaces.ISimulationObject]$feed=$f.GetFlowsheetSimulationObject("Water Feed")
  [DWSIM.Interfaces.ISimulationObject]$h2=$f.GetFlowsheetSimulationObject("H2-rich")
  [DWSIM.Interfaces.ISimulationObject]$other=$f.GetFlowsheetSimulationObject("O2+H2O")
  [DWSIM.Interfaces.ISimulationObject]$sp=$f.GetFlowsheetSimulationObject("Solar Panel")
  [DWSIM.Interfaces.ISimulationObject]$el=$f.GetFlowsheetSimulationObject("4")

  if ($Operation -eq "run") {
    $okArea=$sp.SetPropertyValue("Panel Area",[object]$PanelArea,$su)
    $okFeed=Set-SimProp $feed "PROP_MS_2" $WaterFeed $su
    $a.CalculateFlowsheet3($f,60)
    $in=[double](Read-SimProp $feed "PROP_MS_2" $su)
    $h=[double](Read-SimProp $h2 "PROP_MS_2" $su)
    $o=[double](Read-SimProp $other "PROP_MS_2" $su)
    $p=[double]$sp.GetPropertyValue("Generated Power",$su)
    $eff=[double]$el.GetPropertyValue("Efficiency",$su)
    $cur=[double]$el.GetPropertyValue("Current",$su)
    $wh=[double]$el.GetPropertyValue("Waste Heat",$su)
    @{set_panel_area=$okArea;set_water_feed=$okFeed;panel_area_m2=$PanelArea;water_feed_kg_s=$in;
      generated_power_kW=$p;h2_kg_s=$h;other_outlet_kg_s=$o;mass_balance_residual_kg_s=($in-$h-$o);
      electrolyzer_efficiency=$eff;current_A=$cur;waste_heat_kW=$wh;solved=$f.Solved} | ConvertTo-Json -Compress
    exit 0
  }

  if ($Operation -eq "sweep") {
    $vals=$Areas.Split(",") | ForEach-Object {[double]$_.Trim()}
    $rows=@()
    foreach($area in $vals) {
      $ok=$sp.SetPropertyValue("Panel Area",[object]$area,$su)
      if(-not $ok){ throw "DWSIM rejected Panel Area write: $area" }
      $a.CalculateFlowsheet3($f,60)
      $in=[double](Read-SimProp $feed "PROP_MS_2" $su)
      $h=[double](Read-SimProp $h2 "PROP_MS_2" $su)
      $o=[double](Read-SimProp $other "PROP_MS_2" $su)
      $p=[double]$sp.GetPropertyValue("Generated Power",$su)
      $rows += @{panel_area_m2=$area;power_kW=$p;h2_kg_s=$h;mass_balance_residual_kg_s=($in-$h-$o)}
    }
    @{flowsheet=$Flowsheet;rows=$rows} | ConvertTo-Json -Compress -Depth 5
    exit 0
  }

  if ($Operation -eq "negative-write") {
    $ok=$el.SetPropertyValue("Cell Voltage",[object]1.4,$su)
    @{property="Cell Voltage";attempted_value=1.4;write_accepted=$ok} | ConvertTo-Json -Compress
    exit 0
  }

  throw "Unknown operation: $Operation"
}
finally {
  if ($a) { $a.ReleaseResources() }
}
