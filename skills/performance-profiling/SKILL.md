---
name: performance-profiling
description: "Profiling and frame budgets in UE 5.9 - finding the bottleneck, Unreal Insights and Trace channels, GPU Profiler 2.0, Memory Insights and LLM asset budgets, memreport, stat commands, device profiles, per-feature GPU budgets, Insights MCP and PerfToolset. Load for \"profiling\", \"performance\", \"Insights\", \"trace\", \"stat unit\", \"frame time\", \"GPU cost\", \"memory budget\", \"memreport\", \"hitch\", \"optimization\", \"60 fps\", \"ProfileGPU\", \"VRAM\", \"LLM\", \"Memory Insights\"."
---

# Performance and profiling (UE 5.9)

## Workflow
1. Development build on target hardware, not editor.
2. `stat unit`: Frame near Game = game thread bound. Near Draw = render thread. GPU = GPU bound.
3. Insights trace for the scope. A/B on an identical path.
4. Hitches: separate PSO (shader-compilation-pso), streaming (world-partition-streaming), GC, loading.

## Unreal Insights / Trace
- Trace data stored as `.utrace` (+ `.ucache`). Trace Server shared across projects.
- Store: `%LOCALAPPDATA%/UnrealEngine/Common/UnrealTrace` on Windows.
- Default channels: Bookmark, Cpu, Frame, Gpu, Log, Region, Screenshot.
- MemAlloc, MemTag, Module only from command line at startup.
- Memory capture: `-trace=default,memory`. Per-asset/class cost: add `metadata,assetmetadata`.
- More CPU scopes: `-statnamedevents` or Stat Named Events channel.
- Context switches and task graph: `-trace=default,ContextSwitch,Task`. Run elevated or the channels do nothing.
- Named events add overhead. Find the hotspot with them, then re-measure without.
- Launch: `-trace=default -tracehost=<ip>` or `-tracefile=<path>`. Live console: `Trace.Send <host> [channels]`, `Trace.File [file] [channels]`, `Trace.Start [channels]`.
- Console: `trace.bookmark`, `trace.screenshot`, `Trace.Status`.
- Tail buffer default 4 MB, `-tracetailmb=X`.
- Custom presets: `[Trace.ChannelPresets]` in config.
- Context switches on Windows need admin.
- Asset Loading Insights works only for pak/IoStore runtime loads.

## GPU profiling
- 5.6 GPU Profiler 2.0: Stats, ProfileGPU and Insights share one timestamp stream. Async queue visible.
- `stat GPU` for live per-pass costs. Insights GPU track for frame detail.
- External GPU captures (RGP etc.): set `r.ShowMaterialDrawEvents 0` after startup. Per-material markers add CPU/GPU cost (AMD).

## Memory
- Memory Leaks query: allocated between A and B, not freed until after C (e.g. level transition). Leak candidates only: caches can be intentional. Repeat load/unload cycles.
- Needs matching `.pdb`; set `UE_INSIGHTS_SYMBOLPATH` for symbol paths.
- 5.6 (Experimental): LLM asset tracing with per-platform budgets per asset type; TagSets System/AssetClass/Asset.
- 5.9: Memory snapshots attribute cost to every referencing actor, not only nearest. On by default.
- `Memreport -full` on device (Development build). Output under `Saved/Profiling/Memreports/`.
- VRAM: 5.9 Movie Render Graph Debug node can take RHI Resource Snapshot (also on VRAM OOM).
- Texture pools, VT pools and streaming triage: see memory-asset-streaming skill.
- Real memory headroom: search the target device log for `LogMemory: Virtual Memory`. Recheck after OS/system software updates.

## Testing cvars from the command line
- `ECVF_ReadOnly` cvars ignore console and `-ExecCmds`. Check with `<cvar> ?`.
- Override any config/cvar: `-ini:Engine:[ConsoleVariables]:r.RayTracing=0` (one per `-ini`, no chaining as of 5.6).
- `-DPCVars=r.ShadowQuality=5,r.MotionBlurQuality=4` sets cvars with chaining. `-ExecCmds` is for commands.
- A/B a cvar's speed in game: `abtest <cmdA> <cmdB>`, `abtest stop`.

## Feature budgets (Epic guidance, see feature skills)
- Lumen GI + reflections: ~8 ms at 30 fps console, ~4 ms at 60 fps (lumen-lighting).
- TSR: ~0.79 ms at 100%, ~0.43 ms at 50% screen percentage on console example (tsr-upscaling-post).
- 60 Hz: start from engine device profiles. 5.6 ships Fortnite-tuned 60 fps profiles for all platforms.

## Scalability and device profiles
- `sg.*` groups (e.g. `sg.ShadowQuality`, `sg.PostProcessQuality`, `sg.GlobalIlluminationQuality`) map to cvar sets in `Engine/Config/BaseScalability.ini`. 0 = Low, 3 = Epic.
- `r.ViewDistanceScale` multiplies per-actor max draw distance (default 1.0).
- Override per platform in Device Profiles.
- 5.8: `IsGlobalIlluminationAllowed` on GameUserSettings for GI on/off menus.
- Low effects quality sets `r.SeparateTranslucency 0` = TSR ghosting. Check after scalability edits.

## AI-assisted profiling (5.9, Experimental)
- Unreal Insights MCP: AI client starts/stops traces on a live session and analyzes them.
- PerfToolset plugin: exposes CPU cycle stats and GPU profiler to Unreal MCP, mapped to project assets.
- See editor-automation-mcp-python skill.

## Debug draw
- 5.9 DebugDraw plugin (Experimental): debug shapes drawn after tonemapping, cheap at high volume.
- Visual Logger recording and debug rendering both off in Shipping.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/timing-insights-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/measuring-performance-in-niagara
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/trace-in-unreal-engine-5
- https://dev.epicgames.com/documentation/en-us/unreal-engine/memory-insights-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-reference-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes?application_version=5.6
- https://dev.epicgames.com/community/learning/tutorials/XYBJ/unreal-engine-fortnite-find-every-byte-part-3-tuning-untracked-memory
- https://gpuopen.com/learn/unreal-engine-performance-guide/
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-reference-in-unreal-engine-5
