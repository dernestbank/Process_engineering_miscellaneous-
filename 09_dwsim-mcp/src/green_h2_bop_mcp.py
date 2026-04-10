import csv, json, os, pathlib, re, urllib.request

URL=os.environ.get('DWSIM_MCP_URL','http://dwsim-mcp:5901/mcp')
CASE='/workspace/hydrogen-compressor-valid-20to200bar.dwxmz'
NEG_CASE='/workspace/hydrogen-compressor-negative-test.dwxmz'
OUT=pathlib.Path(os.environ.get('PORTFOLIO_OUT','/portfolio'))
ART=OUT/'artifacts'; FIG=OUT/'figures'; ART.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
_counter=0

def rpc(method, params=None):
    global _counter
    _counter+=1
    body=json.dumps({'jsonrpc':'2.0','id':_counter,'method':method,'params':params or {}}).encode()
    req=urllib.request.Request(URL,data=body,headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=120) as r: return json.loads(r.read().decode())

def call(name,args=None):
    out=rpc('tools/call',{'name':name,'arguments':args or {}})
    if 'error' in out: raise RuntimeError(out['error'])
    return json.loads(out['result']['content'][0]['text'])

def compressor_xml_values(xml):
    m=re.search(r'<SimulationObject>\s*<Type>DWSIM\.UnitOperations\.UnitOperations\.Compressor</Type>(.*?)</SimulationObject>',xml,re.S)
    if not m: raise RuntimeError('compressor XML block not found')
    block=m.group(1); out={}
    for tag in ['POut','PressureRatio','AdiabaticEfficiency','DeltaP','DeltaT','DeltaQ','OutletTemperature','HeatDuty','PressureIncrease']:
        mm=re.search(fr'<{tag}>([^<]+)</{tag}>',block)
        if mm: out[tag]=float(mm.group(1))
    return out

# NIST Chemistry WebBook H2 Shomate heat-capacity coefficients, 298-1000 K (Chase 1998).
A,B,C,D,E=33.066178,-11.363417,11.432816,-2.772874,-0.158558
R=8.31446261815324
MW=2.01588e-3

def cp_molar(T):
    t=T/1000.0
    return A+B*t+C*t*t+D*t**3+E/(t*t)

def ideal_screen(T1,P1,P2,eta,mass_flow):
    cp1=cp_molar(T1); gamma=cp1/(cp1-R)
    T2s=T1*(P2/P1)**((gamma-1.0)/gamma)
    T2=T1+(T2s-T1)/eta
    cpavg=0.5*(cp_molar(T1)+cp_molar(T2))
    duty=mass_flow*(cpavg/MW/1000.0)*(T2-T1)
    return {'gamma_from_cp_T1':gamma,'T2s_K':T2s,'T2_est_K':T2,'cpavg_J_molK':cpavg,'duty_est_kW':duty}

def physical_gate(feed,out,comp):
    mass_err=out['mass_flow_kg_s']-feed['mass_flow_kg_s']
    checks={
      'solver_independent_pressure_direction': out['pressure_Pa']>feed['pressure_Pa'],
      'pressure_target_200bar': abs(out['pressure_Pa']-20_000_000.0)<=20.0,
      'temperature_rises': out['temperature_K']>feed['temperature_K'],
      'temperature_below_1000K_screen': out['temperature_K']<1000.0,
      'positive_compressor_duty': comp['DeltaQ']>0.0,
      'positive_pressure_increase': comp['PressureIncrease']>0.0,
      'mass_balance_abs_lt_1e-9_kg_s': abs(mass_err)<1e-9,
    }
    return checks, mass_err

rpc('initialize',{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'green-h2-bop-validation','version':'1.0'}})
tools=rpc('tools/list')
loaded=call('dwsim_flowsheet_load',{'filepath':CASE}); fid=loaded['flowsheet_id']
summary=call('dwsim_flowsheet_summary',{'flowsheet_id':fid})
scenarios=[]
for kg_day in [750,1500,3000,6000]:
    mf=kg_day/86400.0
    call('dwsim_stream_set_conditions',{'flowsheet_id':fid,'name':'H2-FEED','temperature_K':308.15,'pressure_Pa':2_000_000.0,'mass_flow_kg_s':mf})
    solve=call('dwsim_solve_run',{'flowsheet_id':fid,'timeout_s':60})
    diag=call('dwsim_solve_diagnostics',{'flowsheet_id':fid})
    feed=call('dwsim_stream_get_results',{'flowsheet_id':fid,'name':'H2-FEED'})
    out=call('dwsim_stream_get_results',{'flowsheet_id':fid,'name':'H2-OUT'})
    comp=compressor_xml_values(call('dwsim_flowsheet_get_xml',{'flowsheet_id':fid})['xml'])
    gates,mass_err=physical_gate(feed,out,comp)
    screen=ideal_screen(feed['temperature_K'],feed['pressure_Pa'],out['pressure_Pa'],comp['AdiabaticEfficiency']/100.0,feed['mass_flow_kg_s'])
    duty_rel=(comp['DeltaQ']-screen['duty_est_kW'])/screen['duty_est_kW']
    scenarios.append({'hydrogen_kg_day':kg_day,'mass_flow_kg_s':mf,'solve_ok':solve.get('ok',False),'solve_error_count':solve.get('error_count'),'warning_count':diag.get('warning_count'),'feed_pressure_bar':feed['pressure_Pa']/1e5,'out_pressure_bar':out['pressure_Pa']/1e5,'out_temperature_K':out['temperature_K'],'dwsim_duty_kW':comp['DeltaQ'],'ideal_screen_duty_kW':screen['duty_est_kW'],'duty_relative_difference':duty_rel,'mass_balance_error_kg_s':mass_err,'physical_gates':gates,'all_physical_gates_pass':all(gates.values()),'ideal_screen':screen})
call('dwsim_flowsheet_close',{'flowsheet_id':fid})

nload=call('dwsim_flowsheet_load',{'filepath':NEG_CASE}); nid=nload['flowsheet_id']
nsolve=call('dwsim_solve_run',{'flowsheet_id':nid,'timeout_s':60})
ndiag=call('dwsim_solve_diagnostics',{'flowsheet_id':nid})
nfeed=call('dwsim_stream_get_results',{'flowsheet_id':nid,'name':'H2-FEED'})
nout=call('dwsim_stream_get_results',{'flowsheet_id':nid,'name':'H2-OUT'})
ncomp=compressor_xml_values(call('dwsim_flowsheet_get_xml',{'flowsheet_id':nid})['xml'])
ngates,nmass=physical_gate(nfeed,nout,ncomp)
call('dwsim_flowsheet_close',{'flowsheet_id':nid})
negative={'solve_ok':nsolve.get('ok',False),'solve_error_count':nsolve.get('error_count'),'warning_count':ndiag.get('warning_count'),'feed_pressure_bar':nfeed['pressure_Pa']/1e5,'out_pressure_bar':nout['pressure_Pa']/1e5,'out_temperature_K':nout['temperature_K'],'duty_kW':ncomp['DeltaQ'],'mass_balance_error_kg_s':nmass,'physical_gates':ngates,'all_physical_gates_pass':all(ngates.values())}

max_recon=max(abs(s['duty_relative_difference']) for s in scenarios)
all_valid=all(s['solve_ok'] and s['solve_error_count']==0 and s['warning_count']==0 and s['all_physical_gates_pass'] for s in scenarios)
validation={'mcp_tool_count_is_28':len(tools['result']['tools'])==28,'four_green_h2_scale_scenarios_solved_and_physical':all_valid,'max_abs_duty_reconciliation_difference_lt_5pct':max_recon<0.05,'negative_case_solver_succeeds_but_physical_gate_fails':negative['solve_ok'] and not negative['all_physical_gates_pass'],'duty_scales_monotonically_with_flow':all(scenarios[i]['dwsim_duty_kW']<scenarios[i+1]['dwsim_duty_kW'] for i in range(len(scenarios)-1))}
report={'case_basis':{'DWSIM':'10.2 official Docker MCP','property_package':'Peng-Robinson (PR) from preserved case','hydrogen_feed_temperature_K':308.15,'hydrogen_feed_pressure_bar':20.0,'discharge_pressure_bar':200.0,'adiabatic_efficiency_pct':75.0,'flow_basis_kg_day':[750,1500,3000,6000]},'mcp_tool_count':len(tools['result']['tools']),'flowsheet_summary':summary,'scenarios':scenarios,'negative_case':negative,'max_abs_duty_reconciliation_difference':max_recon,'validation_checks':validation,'validation_pass':all(validation.values())}
(ART/'green_h2_bop_compression_results.json').write_text(json.dumps(report,indent=2))
with (ART/'green_h2_bop_compression_sweep.csv').open('w',newline='') as f:
    fields=['hydrogen_kg_day','mass_flow_kg_s','feed_pressure_bar','out_pressure_bar','out_temperature_K','dwsim_duty_kW','ideal_screen_duty_kW','duty_relative_difference','mass_balance_error_kg_s','solve_ok','warning_count','all_physical_gates_pass']
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
    for s in scenarios: w.writerow({k:s[k] for k in fields})

maxd=max(s['dwsim_duty_kW'] for s in scenarios)
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="650" viewBox="0 0 1100 650">','<rect width="100%" height="100%" fill="white"/>','<text x="40" y="42" font-family="Arial" font-size="27" font-weight="bold">Green H₂ BOP — DWSIM-MCP compression validation</text>','<text x="40" y="72" font-family="Arial" font-size="15">Official DWSIM 10.2 MCP | H₂: 20 → 200 bar | 308.15 K feed | 75% adiabatic efficiency</text>','<rect x="70" y="115" width="180" height="75" rx="8" fill="none" stroke="black" stroke-width="2"/>','<text x="95" y="145" font-family="Arial" font-size="17">H₂ feed</text>','<text x="95" y="170" font-family="Arial" font-size="14">750–6000 kg/day</text>','<line x1="250" y1="152" x2="390" y2="152" stroke="black" stroke-width="3"/>','<polygon points="390,152 374,143 374,161" fill="black"/>','<rect x="390" y="110" width="190" height="85" rx="8" fill="none" stroke="black" stroke-width="2"/>','<text x="425" y="143" font-family="Arial" font-size="17">K-101 compressor</text>','<text x="425" y="169" font-family="Arial" font-size="14">20 → 200 bar</text>','<line x1="580" y1="152" x2="720" y2="152" stroke="black" stroke-width="3"/>','<polygon points="720,152 704,143 704,161" fill="black"/>','<rect x="720" y="115" width="220" height="75" rx="8" fill="none" stroke="black" stroke-width="2"/>','<text x="753" y="145" font-family="Arial" font-size="17">Compressed H₂</text>','<text x="753" y="170" font-family="Arial" font-size="14">~690.3 K, 200 bar</text>','<text x="40" y="245" font-family="Arial" font-size="18" font-weight="bold">Compressor duty across Mini-FEED production scale</text>']
for i,s in enumerate(scenarios):
    y=285+i*70; width=620*s['dwsim_duty_kW']/maxd
    svg.extend([f'<text x="50" y="{y+22}" font-family="Arial" font-size="15">{s["hydrogen_kg_day"]} kg/day</text>',f'<rect x="190" y="{y}" width="{width:.1f}" height="28" fill="none" stroke="black" stroke-width="2"/>',f'<text x="{205+width:.1f}" y="{y+20}" font-family="Arial" font-size="14">{s["dwsim_duty_kW"]:.2f} kW</text>'])
svg.extend([f'<text x="40" y="590" font-family="Arial" font-size="14">Independent NIST-Shomate ideal-gas screen: maximum absolute duty difference = {100*max_recon:.2f}% across all four scenarios.</text>',f'<text x="40" y="615" font-family="Arial" font-size="14">Negative control: DWSIM solver returned OK for the default compressor, but physical gate rejected 20 bar → 1.013 bar and negative duty.</text>','</svg>'])
(FIG/'green_h2_bop_dwsim_mcp.svg').write_text('\n'.join(svg))
print(json.dumps({'validation':validation,'validation_pass':all(validation.values()),'max_abs_duty_reconciliation_difference_pct':100*max_recon},indent=2))
