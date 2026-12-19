---
name: mcp-toolset-authoring
description: "Writing Unreal MCP tools and engine agent skills for UE 5.9 - Python and C++ toolsets (ToolsetDefinition, tool_call, AICallable, AIAccessMode), registration and hot reload, sync and async error reporting (RaiseScriptError, UAsyncFunctionResult), AIRuntimeCallable runtime manifest for cooked builds, instance tools, toolset tests, agent skills (SKILL.md folders, AgentSkill, @agent_skill, CreateSkill/UpdateSkill). Load for \"toolset\", \"ToolsetDefinition\", \"Toolset Registry\", \"AICallable\", \"AIRuntimeCallable\", \"tool_call\", \"custom MCP tool\", \"agent skill\", \"AgentSkill\", \"agent_skill\", \"UAsyncFunctionResult\"."
---

# Unreal MCP toolsets and agent skills (UE 5.9)

Server setup, using tools, `execute_python`: editor-automation-mcp-python.

## Writing toolsets
- Python: subclass `unreal.ToolsetDefinition`, decorate with `@toolset_registry.tool_call` + `@staticmethod`.
- Python registration is never automatic: `unreal.ToolsetRegistry.register_toolset_class(Cls)` in plugin `init_unreal.py`; `unregister_toolset_class` removes.
- C++: subclass `UToolsetDefinition`, `UCLASS(BlueprintType, Hidden)`, `UFUNCTION(meta=(AICallable))`, register via `UToolsetRegistry::RegisterToolsetClass()`.
- Always set `AIAccessMode` Read/Write/Execute (default Execute). Python: `mode=unreal.ToolAccessMode.<Mode>`.
- `AIRuntimeCallable`: only these registry tools exist in cooked/runtime builds (build-time manifest). Direct `IModelContextProtocolModule::AddTool()` tools also work there, listed in full.
- `ToolsetRegistry.enable_cooked_runtime_support` is deprecated: cooked support is inferred from `AIRuntimeCallable` tools. Remove the call.
- Cooked games can host MCP, even Shipping. Not read-only: the tag (plus any direct `AddTool` registration) is the only limit.
- Instance tools: `UsesInstanceDispatch()` or `UsesInstanceArgument()` (reserved `instance` arg). One per class.
- Use C++ for unexposed engine APIs, USTRUCT-heavy signatures or hot tools.

## Errors and async (C++)
- Sync failure: `UKismetSystemLibrary::RaiseScriptError(Msg)`, then return a default value. No bool or error-string returns. 5.9 takes the message only: Epic's Claude Code plugin's `EScriptExceptionType` argument does not compile.
- Async tool: return a `UAsyncFunctionResult` subclass with a typed `Value` (e.g. `UAsyncFunctionResultString`, `UToolCallAsyncResultImage`). Call `SetValue()` on success, `SetError()` on failure.

## Reload after changes
- `ModelContextProtocol.RefreshTools`, then clients may need to reconnect.
- C++: Live Coding (`CompileLiveCoding`) picks up function bodies only. New UFUNCTION needs editor restart; Epic's Claude Code plugin says no restart: wrong there.
- Python in-editor: reload the module, then `RefreshTools`.
- Python from a shell: enable Python Remote Execution, run `Engine/Plugins/Experimental/ToolsetRegistry/Content/Python/toolset_registry/tests/reload_remote.py <package>`.

## Python toolset rules
- `@unreal.uclass()` class; docstring = when to use; type hints = JSON schema (`T | None` optional); Google-style `Args:`/`Returns:`.
- Containers: annotate `list[str]`, `dict[str, str]`, not `unreal.Array[str]`; `tool_call` converts.
- Class docstring says when to pick the toolset: discovery may show only its name and this text.
- Long work: `async def` tools. Tests: `<package>/tests/` + `register_test_runner(...)` in `init_unreal.py`.
- Test base `ToolCallTestCase` (`toolset_registry/tests/toolset_testcase.py`). Error paths: `with self.assertToolRaisesRuntimeError():`.

## Agent skills inside Unreal
- A folder with `SKILL.md` (frontmatter `name`, `description`) is an engine agent skill.
- Search roots: `<Plugin>/Skills/`, `<Project>/Skills/`, `Engine/Extras/AgentTools/Skills/`.
- Agents: `AgentSkillToolset.ListSkills` (descriptions), then `GetSkills` (full instructions). Relative links rewritten to absolute paths.
- Python: `from toolset_registry.agent_skill import agent_skill`; `@agent_skill` on an `unreal.AgentSkill` subclass. Docstring = description; `instructions` class attribute = instructions.
- Python skills register on import. Engine layout: `<package>/skills/` modules, imported from `init_unreal.py`.
- C++: `UAgentSkill`, discovered through the Asset Registry.
- Pick: `SKILL.md` folder (Markdown, no code); Python class (ships and versions with plugin code); UAsset (made or edited at runtime through tools).
- UAsset skills: `CreateSkill(FolderPath, AssetName, Description, Details)`; `UpdateSkill(SkillPath, Description, Details)` with `/Game/Skills/MySkill.MySkill_C`. Call only with user permission.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/ToolsetRegistry?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/AsyncFunctionResult/UAsyncFunctionResult
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ToolsetRegistry/UAgentSkillToolset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UKismetSystemLibrary/RaiseScriptError
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/skills/create-toolset/SKILL.md
- https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin/blob/main/skills/unreal-skill/SKILL.md
