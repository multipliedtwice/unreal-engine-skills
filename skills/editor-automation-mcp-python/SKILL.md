---
name: editor-automation-mcp-python
description: "Driving Unreal Editor 5.9 from AI agents and scripts - Unreal MCP server (setup, tool search, toolsets, AICallable, runtime manifest, security), Unreal Assistant external agents (Claude Code, Codex via ACP), agent skills in projects, editor Python (3.13, commandlets, init_unreal.py, 5.9 load_level policy, container edits, subsystems, missing bindings), toolset filters, automation test resume and settings. Load for \"Unreal MCP\", \"Unreal Assistant\", \"editor Python\", \"execute_python\", \"Unreal toolset\", \"editor scripting\", \"Python commandlet\", \"Claude Code in Unreal\", \"Codex in Unreal\", \"automation test\", \"ShellToolset\", \"WidgetFinder\"."
---

# Editor automation: Unreal MCP, Assistant, Python (UE 5.9)

## Status
- Unreal MCP: Experimental. Plugin `ModelContextProtocol`, shown as Unreal MCP. Enabled by default.
- Unreal Assistant (formerly Epic Developer Assistant) can host external agents (Experimental).

## Unreal MCP setup
- All Toolsets plugin (loads every default toolset): on by default in 5.9 (since Preview 1 QFE). Upgraded projects: check it is enabled, restart. Toolset Registry auto-enables.
- Server auto-starts: `http://127.0.0.1:8000/mcp`. Port/path in Editor Preferences > Agentic Workflows > Model Context Protocol.
- Manual: `ModelContextProtocol.StartServer [port]`.
- Commandlets do not auto-start. Pass `-ModelContextProtocolStartServer`.
- Agent-launched editors: `-ModelContextProtocolPort=<port>` to avoid port clash.
- Config: `ModelContextProtocol.GenerateClientConfig <ClaudeCode|Cursor|VSCode|Gemini|Codex|All>`.
- `.mcp.json` lands in project root (installed builds) or engine root (source builds).
- Codex TOML is write-once. Existing `.codex/config.toml`: edit `[mcp_servers.unreal-mcp]` by hand.
- Launch agent from the folder holding the config, after the editor server is up.
- Project-wide agent instructions: Project Settings > Agentic Workflows > Model Context Protocol > Instructions (DefaultGame.ini).
- `initialize` returns instance info in `_meta["com.epicgames.unrealengine/instance"]`. Check before editing.

## Using the tools as an agent
- Default tool-search mode: `tools/list` returns only `list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`.
- Discover: list_toolsets, then describe_toolsets, then describe_tools for schemas, then call_tool.
- Tool names: `<Toolset>.<Tool>`; C++ toolsets `<Plugin>.<Class>` (e.g. `GASToolsets.AttributeSetToolset`).
- Toolset name filters (allow/block): `/pattern/` = regex, else case-insensitive substring. Block beats allow. A match on the toolset name toggles the whole toolset.
- Block shell access: `ShellToolset.ShellToolset` (Win64; `RunProcess`, `RunShellCommand` via Windows PowerShell).
- AnimBP editing: `AnimBlueprintToolset.AnimBlueprintDslToolset` (Read, Write, Edit, Schema, Docs).
- `InputToolset.apply_input` / `is_input_applied` take one request struct (entries, durationSeconds, optional World), not a list.
- UI automation: `WidgetFinder.WidgetFinderSubsystem` `start_service()`, `query(request)` returns Refs; pass a Ref to `SlateInspectorToolset` (Click, Hover, Scroll, Drag).
- `AutomationTestToolset` `ListTests(NameFilter, TagFilter, Limit)`: Limit default 200, 0 = unlimited.
- 5.9 toolsets: source control, World Partition/Data Layers, Game Features, Input, Navigation, MetaSounds, texture graphs, media, Fab, UI (UMG/MVVM/Common UI), Perf.
- Supports Tools and Resources. No Prompts. Engine ships no resource providers.

## Writing toolsets
- Python: subclass `unreal.ToolsetDefinition`, decorate with `@toolset_registry.tool_call` + `@staticmethod`, register in plugin `init_unreal.py`.
- C++: subclass `UToolsetDefinition`, `UCLASS(BlueprintType, Hidden)`, `UFUNCTION(meta=(AICallable))`, register via `UToolsetRegistry::RegisterToolsetClass()`.
- Always set `AIAccessMode` Read/Write/Execute (default Execute). Python: `mode=unreal.ToolAccessMode.<Mode>`.
- `AIRuntimeCallable`: only these tools exist in cooked/runtime builds (build-time manifest).
- `ToolsetRegistry.enable_cooked_runtime_support` is deprecated: cooked support is inferred from `AIRuntimeCallable` tools. Remove the call.
- Cooked games can host MCP, even Shipping. Tag runtime tools carefully: they are the only limit.
- Instance tools: `UsesInstanceDispatch()` or `UsesInstanceArgument()` (reserved `instance` arg). One per class.
- Reload: `ModelContextProtocol.RefreshTools`. New C++ UFUNCTION needs editor restart. Python: reload module + refresh.
- Use C++ for unexposed engine APIs, USTRUCT-heavy signatures or hot tools.

## Running Python through MCP
- `EditorToolset.PythonScriptingTools`: `execute_python` (Execute mode); API lookup via `search_symbols`, `get_symbol`, `grep_stubs`. Call `read_me` once per conversation.
- `execute_python` rejects non-top-level imports and star imports. Error names the line.
- Returns the final expression value (awaited if `await`). `print` goes to Output Log (`LogPython`), not the result.
- Chain tools inside a script: `await call_tool(name, **arguments)`. Reading a missing field raises `KeyError` listing real fields.
- Python toolset rules: `@unreal.uclass()` class; docstring = when to use; type hints = JSON schema (`T | None` optional); Google-style `Args:`/`Returns:`.
- Long work: `async def` tools. Tests: `<package>/tests/` + `register_test_runner(...)` in `init_unreal.py`.

## Agent skills inside Unreal
- A folder with `SKILL.md` (frontmatter `name`, `description`) is an engine agent skill.
- Search roots: `<Plugin>/Skills/`, `<Project>/Skills/`, `Engine/Extras/AgentTools/Skills/`.
- Agents fetch via `AgentSkillToolset.GetSkills`. Relative links rewritten to absolute paths.
- Also `unreal.AgentSkill` + `@agent_skill` (Python) or `UAgentSkill` (C++).

## Unreal Assistant external agents
- Claude Code: `npm install -g @agentclientprotocol/claude-agent-acp`; login `claude-agent-acp --cli auth login`.
- Codex: `npm install -g @agentclientprotocol/codex-acp`; login `codex-acp cli login`.

## Security
- MCP server: no auth, localhost only, Origin allow-list (localhost, 127.0.0.1, [::1]).
- Shipping default: no MCP. If required, audit the `AIRuntimeCallable` manifest and test local unauthorized access on the packaged build.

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
- https://dev.epicgames.com/documentation/en-us/unreal-engine/run-external-ai-agents-in-the-unreal-assistant-panel-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available
- https://forums.unrealengine.com/t/current-available-quick-fix-solutions/2829
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ToolsetRegistry/FToolset/SetNameFilters
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ToolsetRegistry/UToolsetRegistrySettings
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ToolsetRegistry?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ShellToolset/UShellToolset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/AnimBlueprintToolset/UAnimBlueprintDslToolset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InputToolset?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/WidgetFinderSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SlateInspectorToolset?application_version=5.9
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
