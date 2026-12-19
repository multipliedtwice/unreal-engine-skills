---
name: editor-automation-mcp-python
description: "Driving Unreal Editor 5.9 from AI agents and scripts - Unreal MCP server (setup, tool search, toolsets, AICallable, runtime manifest, security), Unreal Assistant external agents (Claude Code, Codex via ACP), agent skills in projects, editor Python (commandlets, init_unreal.py, paths). Load for \"Unreal MCP\", \"Unreal Assistant\", \"editor Python\", \"execute_python\", \"Unreal toolset\", \"editor scripting\", \"Python commandlet\", \"Claude Code in Unreal\", \"Codex in Unreal\"."
---

# Editor automation: Unreal MCP, Assistant, Python (UE 5.9)

## Status
- Unreal MCP: Experimental. Plugin `ModelContextProtocol`, shown as Unreal MCP. Enabled by default.
- Unreal Assistant (formerly Epic Developer Assistant) can host external agents (Experimental).
- Python editor APIs expanded in 5.9 (Experimental). Long operations can be awaited.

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
- Calls run one at a time on the game thread. Never send overlapping calls.
- 5.9 toolsets: source control, World Partition/Data Layers, Game Features, Input, Navigation, MetaSounds, texture graphs, media, Fab, UI (UMG/MVVM/Common UI), Perf.
- Supports Tools and Resources. No Prompts. Engine ships no resource providers.

## Writing toolsets
- Python: subclass `unreal.ToolsetDefinition`, decorate with `@toolset_registry.tool_call` + `@staticmethod`, register in plugin `init_unreal.py`.
- C++: subclass `UToolsetDefinition`, `UCLASS(BlueprintType, Hidden)`, `UFUNCTION(meta=(AICallable))`, register via `UToolsetRegistry::RegisterToolsetClass()`.
- Always set `AIAccessMode` Read/Write/Execute (default Execute). Python: `mode=unreal.ToolAccessMode.<Mode>`.
- `AIRuntimeCallable`: only these tools exist in cooked/runtime builds (build-time manifest).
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
- Off by default; select under Editor Preferences. Agent runs locally over Agent Client Protocol (ACP).
- Claude Code: `npm install -g @agentclientprotocol/claude-agent-acp`; login `claude-agent-acp --cli auth login`.
- Codex: `npm install -g @agentclientprotocol/codex-acp`; login `codex-acp cli login`.
- Install/login as the same Windows account that runs the editor, non-elevated. Restart editor after install.
- macOS: launch editor from Terminal so it finds Node and adapters.
- One editor per panel. Terminal agents can attach to several editors.

## Security
- MCP server: no auth, localhost only, Origin allow-list (localhost, 127.0.0.1, [::1]).
- Any local process or allowed-origin web page can call editor tools. Each added origin widens exposure.
- Never expose the port off-machine.
- Shipping default: no MCP. If required, audit the `AIRuntimeCallable` manifest and test local unauthorized access on the packaged build.

## Editor Python
- Embedded Python 3.11.8 (VFX Reference Platform). Other version: `UE_PYTHON_DIR` + source rebuild.
- Editor only. Not in PIE, Standalone or cooked games. Not a gameplay language.
- Full editor + script after load: `UnrealEditor-Cmd.exe <uproject> -ExecutePythonScript="<file>"`.
- Headless commandlet: `-run=pythonscript -script=<file|code>`. Loads no level: call `LevelEditorSubsystem.load_level` first.
- Never run scripts via `ExecCmd` at startup: runs before editor is ready.
- `init_unreal.py` on Python paths runs automatically. Project Settings startup scripts run after startup level loads.
- Extra paths: `UE_PYTHONPATH` env var or `IPythonAdditionalPaths` (absolute, existing paths).
- BP to Python: Execute Python Script node (supersedes Python BPFL).
- Enable Editor Scripting Utilities plugin for simpler APIs.
- Heavy batch jobs (resave, HLOD, nav): use World Partition builder commandlets, not one giant script.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/run-external-ai-agents-in-the-unreal-assistant-panel-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available
- https://forums.unrealengine.com/t/current-available-quick-fix-solutions/2829
