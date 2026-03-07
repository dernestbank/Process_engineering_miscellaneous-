# DWSIM Environment Setup

## Active desktop installation
- Version: DWSIM 10.2.3
- Executable: D:\Apps\DWSIM\10.2.3\DWSIM.UI.Desktop.Avalonia.exe
- Verified product version: 10.2.3.0
- Official release commit: cffec26703b532620db8db97bc3f76742ad29a8e
- Installer: D:\Apps\DWSIM\installers\DWSIM-10.2.3-win-x64-setup.exe
- Installer SHA256: 646d1dc61db1568b2efdff833ac24cff9884085f00d72cc3f257389713e40b2e
- Official release API size: 206,217,230 bytes
- Active drive: D:

## Upgrade / rollback record
- Previous version: DWSIM 9.0.3 at C:\Users\derne\AppData\Local\DWSIM
- Backup before upgrade:
  - D:\Apps\DWSIM\backups\DWSIM-9.0.3-before-upgrade\LocalDWSIM
  - D:\Apps\DWSIM\backups\DWSIM-9.0.3-before-upgrade\RoamingDWSIM
- Old application files removed from C: after backup and new-version launch verification.
- The old AppData\Local\DWSIM directory may remain as an empty runtime folder/locked directory and is not a material storage burden.
- A stale 9.0.3 uninstall registry listing may remain because registry deletion was blocked by the automation safety layer. Do not treat it as an active installation.

## Official source checkout
- D:\Apps\DWSIM\source\dwsim10
- Tag: v10.2.3
- Commit: cffec26703b532620db8db97bc3f76742ad29a8e
- .NET SDK: 10.0.303
- Git: 2.44.0.windows.1
- Python: 3.13.5

## Official MCP capability
DWSIM 10 includes an official MCP server in tools/DWSIM.MCPServer, built on the DWSIM automation and fluent APIs.

### Verified Docker deployment, 2026-08-29
- official image: ghcr.io/danwbr/dwsim-mcp:10.2
- integrated service: dwsim-mcp in the existing mcp-stack_default network
- internal port: 5901
- authenticated Caddy gateway: 127.0.0.1:8049
- persistent project mount: D:\\Apps\\DWSIM\\projects -> /workspace
- live tool count: **28** from tools/list and container logs
- MCP initialize: PASS
- authenticated health route: PASS
- real flowsheet create/solve/result/save/close smoke test: PASS

The earlier 27-tool assumption is superseded by the live 10.2 image, which exposes 28 tools. The portfolio project integrates and validates the official server rather than inventing a redundant MCP implementation.

## Storage decision
Keep application binaries, source, installers, backups and simulation cases under D:\Apps\DWSIM to minimize C: usage. Portfolio evidence remains in the Obsidian project workspace and should link to simulation files rather than duplicating large binaries.

## Safety / evidence boundary
- Never use private employer flowsheets or operating data.
- Build portfolio simulations from public, synthetic or literature-derived design bases.
- DWSIM outputs are approximate engineering simulation results and require independent reconciliation before evidence promotion.
- Preserve failed convergence cases when they teach a real modeling limitation.
