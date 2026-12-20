# Unreal Engine skills (UE 5.9)

[![Release](https://img.shields.io/github/v/release/multipliedtwice/unreal-engine-skills)](https://github.com/multipliedtwice/unreal-engine-skills/releases) [![UE](https://img.shields.io/badge/Unreal%20Engine-5.9-313131?logo=unrealengine)](https://dev.epicgames.com/documentation/en-us/unreal-engine) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Your agent's Unreal knowledge is stale. Most of the material models learned from predates 5.7–5.9, so they confidently give retired defaults, deprecated cvars and APIs that no longer behave as described. You find out at compile time, in a hitch on device, or in a cook that fails at 3 a.m.

These skills fix exactly that, and nothing else:

- **Only what models get wrong.** Every line was quizzed blind on Claude Opus 5.5 and GPT-6.3 Astra. If both already knew it, it was cut, unless it is a trap they still fall into in practice. No tutorials, no restated docs, no context wasted on things your agent already knows.
- **Verified, not generated.** Every number, cvar, default and version claim is checked against Epic's docs or release notes and linked. Example: Epic's Python page still says 3.11.8; 5.9 actually ships Python 3.13.17.
- **Production focus.** Budgets, traps and failure modes for Lumen, MegaLights, Nanite, Substrate, World Partition, PCG, MetaHumans, cloth, GAS, Iris, PSO hitches, cooking and shipping.
- **Small and loaded on demand.** Terse skills; the agent pulls in only the one the task needs.

Works in Claude Code, Codex, Gemini CLI and any agent that reads `SKILL.md` folders.

Start with `ue-release-overview`: it maps 5.9 feature maturity, toolchains, upgrade breakers and which skill to load next.

## Example prompts

- "Which UE 5.9 features are production-ready, and which should I not ship on?" loads `ue-release-overview`.
- "My packaged UE 5.9 build stutters the first time effects appear. Find the PSO misses and fix them." loads `shader-compilation-pso`.
- "Switch this level from ray-traced shadows to MegaLights and list what it does not support." loads `megalights-shadows`.

## Skills

- [`ue-release-overview`](skills/ue-release-overview/SKILL.md): 5.9 status, maturity map, SDKs, upgrade breakers, C++ API renames, routing.
- [`editor-automation-mcp-python`](skills/editor-automation-mcp-python/SKILL.md): Unreal MCP setup and defaults, tool search, Unreal Assistant external agents, Epic's Claude Code plugin, editor Python.
- [`mcp-toolset-authoring`](skills/mcp-toolset-authoring/SKILL.md): Python and C++ toolsets, error and async reporting, hot reload, runtime manifest, toolset tests, engine agent skills.
- [`nanite-geometry`](skills/nanite-geometry/SKILL.md): Nanite setup, WPO, tessellation, streaming, Nanite ray tracing.
- [`lumen-lighting`](skills/lumen-lighting/SKILL.md): Lumen budgets, Lumen Lite, HWRT/SWRT, content rules, exposure, fog and cloud budgets.
- [`megalights-shadows`](skills/megalights-shadows/SKILL.md): MegaLights, Virtual Shadow Maps, legacy RT shadow deprecation.
- [`substrate-materials`](skills/substrate-materials/SKILL.md): Substrate GBuffer formats, authoring rules, permutations.
- [`shader-compilation-pso`](skills/shader-compilation-pso/SKILL.md): PSO precaching, bundled PSO caches, Advanced Shader Delivery.
- [`tsr-upscaling-post`](skills/tsr-upscaling-post/SKILL.md): TSR, screen percentage, ghosting/flicker fixes, tone curve, exposure.
- [`world-partition-streaming`](skills/world-partition-streaming/SKILL.md): World Partition, Data Layers, HLOD, FastGeo, streaming source priority, level instances in multiplayer, streaming cvars.
- [`pcg-procedural`](skills/pcg-procedural/SKILL.md): PCG generation modes, GPU execution, runtime cost, networked generation, API deprecations, debugging.
- [`landscape-terrain`](skills/landscape-terrain/SKILL.md): Landscape sizing, edit layers, Nanite landscape, RVT, Mesh Terrain.
- [`vegetation-foliage`](skills/vegetation-foliage/SKILL.md): Nanite Foliage, Dynamic Wind, Procedural Vegetation Editor.
- [`animation-systems`](skills/animation-systems/SKILL.md): AnimBP performance, Budget Allocator, Motion Matching, retargeting, UAF, native notifies, curve and motion-warping API changes.
- [`metahuman-characters`](skills/metahuman-characters/SKILL.md): MetaHuman LODs, grooms, required cvars, Crowds, Animator scripting, Live Link, Creator Python.
- [`chaos-cloth-physics`](skills/chaos-cloth-physics/SKILL.md): Panel Cloth, destruction, networked physics, substepping, CVD.
- [`niagara-vfx`](skills/niagara-vfx/SKILL.md): Effect Types, stateless emitters, Data Channels, authoring rules, audio data interfaces, profiling.
- [`gameplay-framework-networking`](skills/gameplay-framework-networking/SKILL.md): Iris, push model and net conditions, Mover vs CMC, CMC movement bases, StateTree, Mass API, Common UI input.
- [`performance-profiling`](skills/performance-profiling/SKILL.md): Insights, Trace and bookmarks, GPU Profiler 2.0, memory, budgets, scalability.
- [`cooking-packaging-zen`](skills/cooking-packaging-zen/SKILL.md): Zen DDC and cooked output, incremental and multi-process cooks.
- [`source-control-team-workflow`](skills/source-control-team-workflow/SKILL.md): Perforce, OFPA submits, Virtual Assets, UGS, Horde, UBA, Lore.
- [`memory-asset-streaming`](skills/memory-asset-streaming/SKILL.md): texture and VT pools, hard/soft refs, async and JIT loading, Asset Manager, GC, LLM, allocator, OOM triage.
- [`procedural-material-authoring`](skills/procedural-material-authoring/SKILL.md): triplanar/local-aligned projection, Material Layers, permutations, MID parameters, noise cost, Custom node.
- [`gameplay-abilities`](skills/gameplay-abilities/SKILL.md): GAS ownership and init, replication modes, loose tag replication, attributes, effects and stacking overflow, ability instancing, prediction, cues.
- [`ai-navigation`](skills/ai-navigation/SKILL.md): WP navmesh builder, invokers, avoidance, StateTree vs BT, Smart Objects, perception, AI API renames.
- [`ui-input-accessibility`](skills/ui-input-accessibility/SKILL.md): UMG performance, Common UI input config, MVVM, Enhanced Input remapping, key profiles and filtering, accessibility, localization.
- [`audio-systems`](skills/audio-systems/SKILL.md): MetaSounds, concurrency, voice budgets, stream caching, platform audio settings, WASAPI backend, subtitles, submix volume, Synesthesia.
- [`shipping-platform-validation`](skills/shipping-platform-validation/SKILL.md): Shipping config and Target.cs flags, data validation, CQTest, Gauntlet, crash reporting, GPU crash debugging, Turnkey, public cert info.
- [`garment-authoring`](skills/garment-authoring/SKILL.md): CLO/Marvelous prep, sim vs render mesh, skin weight transfer and scripting, tethers, backstops, layered garments.
- [`sequencer-cinematics`](skills/sequencer-cinematics/SKILL.md): Level Sequence Python, binding IDs, time units, 5.9 time warp and marked frame ranges, camera cuts, playback events, Movie Render Queue/Graph scripting, camera shakes, Gameplay Cameras.
- [`statetree-mover`](skills/statetree-mover/SKILL.md): StateTree execution contexts, component, Python asset editing, 5.8 renames; Mover backends, modes, sim state, instanced modifiers.
- [`content-import-data-driven`](skills/content-import-data-driven/SKILL.md): Interchange FBX settings, reimport rules, composite DataTables, Data Registries, gameplay tag queries, save games, Game Features and modular components.
- [`web-wasm-platform`](skills/web-wasm-platform/SKILL.md): Web tiers, WasmTargetSettings, cross-origin isolation headers, deploy scripts, hosting limits.

## Install

Claude Code, as a plugin:

```sh
claude plugin marketplace add multipliedtwice/unreal-engine-skills
claude plugin install aaa-gamedev-skills@aaa-gamedev-skills
```

Claude Code, plain skills (or use `<project>/.claude/skills/` for one project):

```sh
mkdir -p ~/.claude/skills && cp -r skills/* ~/.claude/skills/
```

Codex reads `~/.agents/skills/` for the user and `.agents/skills/` in a repository:

```sh
mkdir -p ~/.agents/skills && cp -r skills/* ~/.agents/skills/
```

Any agent supported by the skills CLI:

```sh
npx skills add multipliedtwice/unreal-engine-skills
```

Gemini CLI:

```sh
gemini extensions install https://github.com/multipliedtwice/unreal-engine-skills
```

## Sources

All sources are in `REFERENCES.md` and in each skill's `## References`. How the set is tested and updated for a new engine version: [`MAINTAINING.md`](https://github.com/multipliedtwice/unreal-engine-skills-dev/blob/main/docs/MAINTAINING.md).

## Privacy and support

The skills are text files. They collect no data, send nothing anywhere and contain no scripts. Your agent's own privacy policy covers what it does with your project. Report mistakes or security problems in [GitHub Issues](https://github.com/multipliedtwice/unreal-engine-skills/issues).

Not affiliated with Epic Games. Unreal Engine is a trademark of Epic Games, Inc.

License: MIT.
