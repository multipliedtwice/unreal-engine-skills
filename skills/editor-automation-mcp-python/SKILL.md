---
name: editor-automation-mcp-python
description: "Driving Unreal Editor 5.9 from AI agents and scripts - Unreal MCP server (setup, defaults, ini keys, tool search, call_tool, instance checks, security), Unreal Assistant external agents (Claude Code, Codex via ACP), Epic's Claude Code plugin, Live Coding and automation tests over MCP, editor Python (3.13, commandlets, init_unreal.py, 5.9 load_level policy, container edits, subsystems, missing bindings), automation test resume and settings. Load for \"Unreal MCP\", \"Unreal Assistant\", \"editor Python\", \"execute_python\", \"call_tool\", \"editor scripting\", \"Python commandlet\", \"Claude Code in Unreal\", \"Codex in Unreal\", \"automation test\", \"ShellToolset\", \"WidgetFinder\", \"bAutoStartServer\"."
---

# Editor automation: Unreal MCP, Assistant, Python (UE 5.9)

Writing toolsets or engine agent skills: mcp-toolset-authoring.

## Status
- Unreal MCP: Experimental. Plugin `ModelContextProtocol`, shown as Unreal MCP. Enabled by default.
- Unreal Assistant (formerly Epic Developer Assistant) can host external agents (Experimental).

## Unreal MCP setup
- All Toolsets plugin (loads every default toolset): on by default in 5.9 (since Preview 1 QFE). Upgraded projects: check it is enabled, restart. Toolset Registry auto-enables.
- All Toolsets is an editor-only aggregator. For a subset, enable single toolset plugins instead.
- Server auto-starts: `http://127.0.0.1:8000/mcp`. Port/path in Editor Preferences > Agentic Workflows > Model Context Protocol.
- Per-user ini: `EditorPerProjectUserSettings.ini`, `[/Script/ModelContextProtocol.ModelContextProtocolSettings]`: `bAutoStartServer`, `ServerPortNumber`, `ServerUrlPath`.
- Epic's Claude Code plugin (Oct 2026) says All Toolsets off, server stopped, section `/Script/ModelContextProtocolEngine...`: wrong for 5.9.0.
- Manual: `ModelContextProtocol.StartServer [port]`. Stop or reset: `ModelContextProtocol.StopServer`.
- Commandlets do not auto-start. Pass `-ModelContextProtocolStartServer`.
- Agent-launched editors: `-ModelContextProtocolPort=<port>` to avoid port clash.
- Config: `ModelContextProtocol.GenerateClientConfig <ClaudeCode|Cursor|VSCode|Gemini|Codex|All>`.
- It always names the entry `unreal-mcp` and points it at the editor it runs in. Second editor: own port plus a differently named entry, by hand (`.mcp.json`: `"type": "http"`).
- `.mcp.json` lands in project root (installed builds) or engine root (source builds).
- Codex TOML is write-once. Existing `.codex/config.toml`: edit `[mcp_servers.unreal-mcp]` by hand.
- Launch agent from the folder holding the config, after the editor server is up.
- Project-wide agent instructions: Project Settings > Agentic Workflows > Model Context Protocol > Instructions (DefaultGame.ini).
- `initialize` returns `_meta["com.epicgames.unrealengine/instance"]`: instance ID, process ID, engine version/branch/changelist, project name, engine and project folders. Check before editing.
- Compare it with something known independently: the project folder you expect, or the PID of the editor you launched.

## Using the tools as an agent
- Default tool-search mode: `tools/list` returns only `list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`. Epic's Claude Code plugin lists three (`describe_toolset`): stale.
- Discover: list_toolsets, then describe_toolsets, then describe_tools for schemas, then call_tool.
- `call_tool(toolset_name, tool_name, arguments)`. Omit `toolset_name` only for top-level MCP tools.
- Failure often arrives as a normal result (`false`, empty string, status field), not an MCP error. Read it; stop unless success.
- Tool names: `<Toolset>.<Tool>`; C++ toolsets `<Plugin>.<Class>` (e.g. `GASToolsets.AttributeSetToolset`).
- Toolset name filters (allow/block): `/pattern/` = regex, else case-insensitive substring. Block beats allow. A match on the toolset name toggles the whole toolset.
- Block shell access: `ShellToolset.ShellToolset` (Win64; `RunProcess`, `RunShellCommand` via Windows PowerShell).
- AnimBP editing: `AnimBlueprintToolset.AnimBlueprintDslToolset` (Read, Write, Edit, Schema, Docs).
- `InputToolset.apply_input` / `is_input_applied` take one request struct (entries, durationSeconds, optional World), not a list.
- UI automation: `WidgetFinder.WidgetFinderSubsystem` `start_service()`, `query(request)` returns Refs; pass a Ref to `SlateInspectorToolset` (Click, Hover, Scroll, Drag).
- Recompile C++: `LiveCodingToolset` `CompileLiveCoding` (async; status, LogLiveCoding output, UBT diagnostics). Poll `IsLiveCodingReady` first; `EnableLiveCoding` if launched with Live Coding off.
- `AutomationTestToolset`: call `DiscoverTests` once before `ListTests`/`RunTests` (takes seconds). After reloading Python tests: `DiscoverTests(bForceRediscover=true)`.
- `ListTests(NameFilter, TagFilter, Limit)`: Limit default 200, 0 = unlimited. `RunTests` takes full test paths from `ListTests`.
- 5.9 toolsets: source control, World Partition/Data Layers, Game Features, Input, Navigation, MetaSounds, texture graphs, media, Fab, UI (UMG/MVVM/Common UI), Perf.
- Supports Tools and Resources. No Prompts. Engine ships no resource providers.

## Running Python through MCP
- `EditorToolset.PythonScriptingTools`: `execute_python` (Execute mode); API lookup via `search_symbols`, `get_symbol`, `grep_stubs`. Call `read_me` once per conversation.
- `execute_python` rejects non-top-level imports and star imports. Error names the line.
- Returns the final expression value (awaited if `await`). `print` goes to Output Log (`LogPython`), not the result.
- Chain tools inside a script: `await call_tool(name, **arguments)`. Reading a missing field raises `KeyError` listing real fields.

## Unreal Assistant external agents
- Claude Code: `npm install -g @agentclientprotocol/claude-agent-acp`; login `claude-agent-acp --cli auth login`.
- Codex: `npm install -g @agentclientprotocol/codex-acp`; login `codex-acp cli login`.

## Epic's Claude Code plugin
- `/plugin install unreal-engine-skills-for-claude-code@claude-plugins-official`. Team: commit it under `enabledPlugins` in project `.claude/settings.json`.
- Skills `unreal-mcp`, `create-toolset`, `unreal-skill`. Ships no `.mcp.json`: run `GenerateClientConfig ClaudeCode`.
- Its only hook is a bash SessionStart script. Windows needs Git Bash or WSL; else the hook silently does not run (MCP tools still work).

## Security
- MCP server: no auth, Origin allow-list (localhost, 127.0.0.1, [::1]). Loopback only by default: `[HTTPServer.Listeners] DefaultBindAddress` (default `127.0.0.1`). A project or plugin setting it to `any` exposes MCP to the network. Check before starting.
- Shipping default: no MCP. If required, audit the `AIRuntimeCallable` manifest plus every direct `IModelContextProtocolModule::AddTool()` registration, and test local unauthorized access on the packaged build.

## Editor Python
- 5.9.0 embeds Python 3.13.17 (CY2026 VFX Reference Platform); 3.11 Python and packages retired. The Python scripting doc page still says 3.11.8: stale. Rebuild binary wheels for 3.13. Other version: `UE_PYTHON_DIR` + source rebuild.
- Full editor + script after load: `UnrealEditor-Cmd.exe <uproject> -ExecutePythonScript="<file>"`.
- Headless commandlet: `-run=pythonscript -script=<file|code>`. Loads no level: call `LevelEditorSubsystem.load_level` first.
- Never run scripts via `ExecCmd` at startup: runs before editor is ready.
- `init_unreal.py` on Python paths runs automatically. Project Settings startup scripts run after startup level loads.
- Extra paths: `UE_PYTHONPATH` env var or `IPythonAdditionalPaths` (absolute, existing paths).
- BP to Python: Execute Python Script node (supersedes Python BPFL).
- 5.9 `LevelEditorSubsystem.load_level(path, unsaved_changes_policy)` defaults to `DISCARD`: unsaved edits are lost. Pass `FAIL` or `SAVE`.
- Subsystems: `unreal.get_world_subsystem(world, cls)`, `get_game_instance_subsystem`, `get_local_player_subsystem`, `get_engine_subsystem`, `get_editor_subsystem`. `SubsystemBlueprintLibrary` getters are BlueprintInternalUseOnly.
- 5.9 containers: `Array`/`Map` `edit(i)` context manager, `modify(i, func)`, `edit_each()`; objects/structs `edit_property(name)`, `modify_property(name, func)`. RuntimeError and discard if the value changed meanwhile.
- `set_editor_property(name, value, notify_mode)`: `PropertyAccessChangeNotifyMode.NEVER` skips change notifications; `DEFAULT` notifies only on change.
- Python names differ from headers: `unreal.WidgetLibrary` = `WidgetBlueprintLibrary.h`; `unreal.SlateLibrary` = `SlateBlueprintLibrary.h`.
- Not in Python: `UserWidget` `widget_tree` / `get_widget_from_name`; `GameplayStatics` deferred spawn (`begin_deferred_actor_spawn_from_class`, `finish_spawning_actor`).
- `LevelEditorSubsystem.get_play_settings()` returns a copy of Editor Preferences > Play. Editing it changes nothing.
- Log access: `LogSubsystem` (engine subsystem): `get_log_entries`, `get_log_categories`.
- Static to skeletal: `SkeletalMeshConversionSubsystem.convert_static_mesh_to_skeletal_mesh(mesh, options)` binds to one bone, returns new asset paths.

## Automation tests
- Resume a crashed run: `-ResumeRunTest` with `-ReportExportPath`. Resumes at the first not-run test; in-progress tests count as failed.
- `UAutomationControllerSettings`: `bElevateLogWarningsToErrors` default true; `bSuppressLogWarnings` default false; `SuppressedLogCategories` do not affect results.
- Low-level tests: module `.Build.cs` inherits `TestModuleRules`, `.Target.cs` inherits `TestTargetRules`. Build like any target, e.g. `MyTestsTarget Development Win64`.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ModelContextProtocol/UModelContextProtocolSettings
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/LiveCodingToolset/ULiveCodingToolset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/run-external-ai-agents-in-the-unreal-assistant-panel-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available
- https://forums.unrealengine.com/t/current-available-quick-fix-solutions/2829
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ToolsetRegistry/FToolset/SetNameFilters
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ToolsetRegistry/UToolsetRegistrySettings
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ShellToolset/UShellToolset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/AnimBlueprintToolset/UAnimBlueprintDslToolset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InputToolset?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/WidgetFinderSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SlateInspectorToolset?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/AutomationTestToolset/UAutomationTestToolset/DiscoverTests
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/AutomationTestToolset/UAutomationTestToolset/ListTests
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorUnsavedChangesPolicy?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/module/unreal?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/USubsystemBlueprintLibrary
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Array?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Map?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StructBase?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/_ObjectBase?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PropertyAccessChangeNotifyMode?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/WidgetLibrary?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SlateLibrary?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/UserWidget?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GameplayStatics?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LogSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkeletalMeshConversionSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/run-automation-tests-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Developer/AutomationController/UAutomationControllerSettings
- https://dev.epicgames.com/documentation/en-us/unreal-engine/types-of-low-level-tests-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/build-and-run-low-level-tests-in-unreal-engine?application_version=5.9
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/README.md
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/skills/unreal-mcp/references/setup.md
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/skills/unreal-mcp/SKILL.md
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/hooks/hooks.json
