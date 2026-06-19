# OpenClaw Workspace Capabilities

Generated: 2026-06-06T16:31:20.945910+00:00

All project content is physically stored under `openclaw/workspace/`. Root compatibility symlinks were removed by request, so the project root now contains only `openclaw/`. MCP filesystem access is restricted to OpenClaw control roots and intentionally excludes `openclaw/workspace/`.

Workspace root: `/home/lofy/Desktop/xhacker agent`
Files indexed: 643060
Bytes indexed: 55705916340
Managed workspace manifest: `openclaw/managed_workspace.json`
Unmanaged top-level items: `0`
Physical workspace root: `openclaw/workspace`
Root compatibility links: `0`
MCP filesystem scope: `openclaw_control_only`

## Project Organization

Current organization strategy: `metadata_first_no_runtime_moves`

- Operator guide: `openclaw/workspace/docs/organization/PROJECT_ORGANIZATION.md`
- Control manifest: `openclaw/control/project_organization.json`
- Report: `openclaw/reports/project_organization_report.json`
- Top-level items classified: `200`
- Runtime/output items: `34`
- Reference-only or manual-review items: `166`

This organization pass does not execute, install, move, or promote imported content.

## Hard Denials

- `no_runtime_promotion_without_manual_review`
- `no_dependency_install_from_reference_projects`
- `no_startup_path_service_mutation`
- `no_imported_code_execution`
- `no_raw_shell_or_direct_command_execution`

## Top-Level Capability Domains

- `voice-ai-redcode`: legacy_voice_security_reference / reference_only / files=261119 / bytes=26630482821
- `archive`: external_project_reference / reference_only / files=244247 / bytes=16064046986
- `.venv`: local_environment_cache / ignored_runtime_cache / files=52270 / bytes=6152079925
- `openclaw`: openclaw_control_plane / active / files=27226 / bytes=2114024595
- `frameworks`: framework_reference / reference_only / files=17844 / bytes=663534915
- `security`: security_reference / reference_only / files=13708 / bytes=1485250186
- `development`: development_services_reference / reference_only / files=7222 / bytes=646421621
- `claude-code-sourcemap`: workspace_reference / reference_only / files=4522 / bytes=256799870
- `open-gpu-kernel-modules`: workspace_reference / reference_only / files=3838 / bytes=259452806
- `OpenHands`: agent_framework_reference / reference_only / files=2560 / bytes=326555393
- `claude-code`: workspace_reference / reference_only / files=2043 / bytes=41698852
- `claude-source-leaked`: workspace_reference / reference_only / files=1957 / bytes=40439072
- `Anthropic-Leaked-Source-Code`: workspace_reference / reference_only / files=1931 / bytes=40204322
- `ai`: ai_workflow_reference / reference_only / files=1555 / bytes=199120785
- `claudecode`: workspace_reference / reference_only / files=210 / bytes=11829711
- `sara`: sara_runtime / active / files=138 / bytes=350731
- `models`: sara_models_and_integrations / active / files=80 / bytes=633095
- `__pycache__`: python_cache / ignored_runtime_cache / files=58 / bytes=895082
- `redcode-repo`: workspace_reference / reference_only / files=48 / bytes=123798
- `claude-leaked-files`: workspace_reference / reference_only / files=47 / bytes=1520021
- `Exploit.DB`: workspace_reference / reference_only / files=41 / bytes=97729
- `cve-2026-31431`: workspace_reference / reference_only / files=39 / bytes=154586
- `open-claude-code`: workspace_reference / reference_only / files=38 / bytes=117403
- `tests`: verification / active / files=35 / bytes=163378
- `awesome-claude-code-postleak-insights`: workspace_reference / reference_only / files=32 / bytes=58434
- `intel-leak-checker`: workspace_reference / reference_only / files=31 / bytes=83975
- `copy-fail-CVE-2026-31431`: workspace_reference / reference_only / files=30 / bytes=33458
- `New Folder`: workspace_reference / reference_only / files=12 / bytes=373298
- `docs`: documentation / active_reference / files=7 / bytes=18181825
- `scripts`: automation / active / files=7 / bytes=85278
- `.codex`: workspace_reference / reference_only / files=6 / bytes=39174364
- `Kimi_Agent_أرشيفات استخراج آمن`: workspace_reference / reference_only / files=6 / bytes=38063
- `.pytest_cache`: workspace_reference / reference_only / files=5 / bytes=214192
- `Content Missing or Unclear`: workspace_reference / reference_only / files=5 / bytes=44623
- `xhacker agent`: workspace_reference / reference_only / files=4 / bytes=25775
- `.mcp`: workspace_reference / reference_only / files=2 / bytes=2816
- `.dockerignore`: workspace_reference / reference_only / files=1 / bytes=847
- `.editorconfig`: workspace_reference / reference_only / files=1 / bytes=486
- `.env.example`: workspace_reference / reference_only / files=1 / bytes=302
- `.gitignore`: workspace_reference / reference_only / files=1 / bytes=656
- `.pre-commit-config.yaml`: workspace_reference / reference_only / files=1 / bytes=1886
- `ARCHIVE_DOCUMENTATION.md`: workspace_reference / reference_only / files=1 / bytes=0
- `ASUSSupportAgent_1.1.0.0.zip`: workspace_reference / reference_only / files=1 / bytes=34025808
- `Agent Prompt v1.2.txt`: workspace_reference / reference_only / files=1 / bytes=9438
- `COMPLETE_PROJECT_MAP.md`: workspace_reference / reference_only / files=1 / bytes=18681
- `COMPLETION_REPORT.md`: workspace_reference / reference_only / files=1 / bytes=12496
- `CURRENT_STATUS.md`: workspace_reference / reference_only / files=1 / bytes=1711
- `Content Missing or Unclear.zip`: workspace_reference / reference_only / files=1 / bytes=52177
- `Cursor-2.6.22-x86_64.AppImage`: workspace_reference / reference_only / files=1 / bytes=290411712
- `DETAILED_FILE_INVENTORY.md`: workspace_reference / reference_only / files=1 / bytes=59608
- `EXTREME_DETAILED_CODE_DOCUMENTATION.md`: workspace_reference / reference_only / files=1 / bytes=26658
- `FINAL_INTEGRATION_SUMMARY.md`: workspace_reference / reference_only / files=1 / bytes=19232
- `Frontier_AI_Dataset_Pipeline_TPU_v5e.ipynb`: workspace_reference / reference_only / files=1 / bytes=52511
- `HMS-DELIVERY.md`: workspace_reference / reference_only / files=1 / bytes=9784
- `IMPLEMENTATION_COMPLETE_PHASES_7_8_9.md`: workspace_reference / reference_only / files=1 / bytes=12212
- `INSTALL_PHASES_7_8_9.md`: workspace_reference / reference_only / files=1 / bytes=10121
- `INTEGRATION_SUCCESS.md`: workspace_reference / reference_only / files=1 / bytes=5967
- `Kimi_Agent_WORM-AI Activation Directive.zip`: workspace_reference / reference_only / files=1 / bytes=83462
- `Kimi_Agent_أرشيفات استخراج آمن.zip`: workspace_reference / reference_only / files=1 / bytes=20745
- `LICENSE`: workspace_reference / reference_only / files=1 / bytes=817
- `OpenDevin.OpenDevin-main.zip`: workspace_reference / reference_only / files=1 / bytes=1662715
- `OpenManus-main.zip`: workspace_reference / reference_only / files=1 / bytes=646872
- `PHASE10_SUMMARY.txt`: workspace_reference / reference_only / files=1 / bytes=5070
- `PHASE3_DONE.txt`: workspace_reference / reference_only / files=1 / bytes=4878
- `PHASE5_SUMMARY.txt`: workspace_reference / reference_only / files=1 / bytes=9197
- `PHASE6_DONE.txt`: workspace_reference / reference_only / files=1 / bytes=6770
- `PHASE6_SUMMARY.txt`: workspace_reference / reference_only / files=1 / bytes=10128
- `PHASE7_8_9_SUMMARY.txt`: workspace_reference / reference_only / files=1 / bytes=5654
- `PHASES_7_8_9_DONE.txt`: workspace_reference / reference_only / files=1 / bytes=6457
- `PROJECT_INDEX.md`: workspace_reference / reference_only / files=1 / bytes=2373
- `PROJECT_STATUS.md`: workspace_reference / reference_only / files=1 / bytes=2643
- `PROJECT_SUMMARY.md`: workspace_reference / reference_only / files=1 / bytes=4793
- `PowerTrader-AI-Binance-Version-main.zip`: workspace_reference / reference_only / files=1 / bytes=306841
- `Prompt.txt`: workspace_reference / reference_only / files=1 / bytes=10209
- `QUICK_REFERENCE.md`: workspace_reference / reference_only / files=1 / bytes=6742
- `QUICK_START_GUIDE.md`: workspace_reference / reference_only / files=1 / bytes=1631
- `README.md`: workspace_reference / reference_only / files=1 / bytes=12002
- `README_PHASES_7_8_9.md`: workspace_reference / reference_only / files=1 / bytes=13117
- `README_old.md`: workspace_reference / reference_only / files=1 / bytes=6080
- `REFACTORING_PLAN.md`: workspace_reference / reference_only / files=1 / bytes=6963

## Merge Queue

Project candidates: `openclaw/imported_archives/audit/project_merge_candidates.json`
Archive manifest: `openclaw/imported_archives/manifest.json`
