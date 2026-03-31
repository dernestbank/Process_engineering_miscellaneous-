# Docker + MCP Setup Record

## Verified environment
- DWSIM desktop: 10.2.3.0 at D:\Apps\DWSIM\10.2.3
- Official source checkout: tag v10.2.3, commit cffec26703b532620db8db97bc3f76742ad29a8e
- Official MCP image: ghcr.io/danwbr/dwsim-mcp:10.2
- Container: dwsim-mcp
- Docker network: mcp-stack_default
- Internal MCP port: 5901
- Authenticated Caddy route: 127.0.0.1:8049
- Persistent case mount: D:\Apps\DWSIM\projects -> /workspace

## Security architecture
The DWSIM container itself is not host-published after integration into the main MCP stack. Caddy is the only host-facing route and applies the same shared-secret authentication used by the existing MCP stack.

## Live protocol validation
- GET /health through authenticated Caddy: PASS
- MCP initialize protocol 2024-11-05: PASS
- tools/list: 28 tools returned
- Official server identifies as dwsim-mcp-server version 1.0.0
- Live logs report: "Registered 28 tools"

## Engineering smoke test
A real headless flowsheet was created and solved through MCP:
- flowsheet name: MCP Smoke Test
- compound: Water
- property package selected from the server: CoolProp
- stream: FEED
- T = 298.15 K
- P = 101325 Pa
- mass flow = 1.0 kg/s
- solver: ok=true, error_count=0
- diagnostics: 0 unsolved, 0 warnings
- returned molar flow = 55.5084350618 mol/s
- case saved to /workspace/mcp-smoke-test.dwxmz and verified on D: at D:\Apps\DWSIM\projects\mcp-smoke-test.dwxmz

## Observed integration issue
The flowsheet summary returned a null property-package display name after selecting CoolProp, even though the solve succeeded and the tool call returned CoolProp. Treat this as a server/API reporting quirk to reproduce and isolate in the validation suite.

## Next validation targets
1. Create a unit operation and connect inlet/outlet streams.
2. Verify property-package selection/reporting for Peng-Robinson, SRK and NRTL cases.
3. Run an intentionally invalid/non-converged case and preserve diagnostics.
4. Build a parameter sweep and independent balance reconciliation.
5. Use the Green Hydrogen Mini-FEED BOP as the first engineering demonstration.
