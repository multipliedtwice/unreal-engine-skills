# Unreal Engine skills (UE 5.9)

[![Release](https://img.shields.io/github/v/release/multipliedtwice/unreal-engine-skills)](https://github.com/multipliedtwice/unreal-engine-skills/releases) [![UE](https://img.shields.io/badge/Unreal%20Engine-5.9-313131?logo=unrealengine)](https://dev.epicgames.com/documentation/en-us/unreal-engine) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Your agent's Unreal knowledge is stale. Most of the material models learned from predates 5.7–5.9, so they confidently give retired defaults, deprecated cvars and APIs that no longer behave as described. You find out at compile time, in a hitch on device, or in a cook that fails at 3 a.m.

These skills fix exactly that, and nothing else:

- **Only what models get wrong.** Every line was quizzed blind on Claude Opus 5.5 and GPT-6.3 Astra. If both already knew it, it was cut, unless it is a trap they still fall into in practice. No tutorials, no restated docs, no context wasted on things your agent already knows.
- **Verified, not generated.** Every number, cvar, default and version claim is checked against Epic's docs or release notes and linked. Example: Epic's Python page still says 3.11.8; 5.9 actually ships Python 3.13.17.
- **Production focus.** Budgets, traps and failure modes for Lumen, MegaLights, Nanite, Substrate, World Partition, PCG, MetaHumans, cloth, GAS, Iris, PSO hitches, cooking and shipping.
- **Small and loaded on demand.** 32 terse skills; the agent pulls in only the one the task needs.

Works in Claude Code, Codex, Gemini CLI and any agent that reads `SKILL.md` folders.

Start with `ue-release-overview`: it maps 5.9 feature maturity, toolchains, upgrade breakers and which skill to load next.

## Skills

- `ue-release-overview`: 5.9 status, maturity map, SDKs, upgrade breakers, routing.
- `editor-automation-mcp-python`: Unreal MCP, Unreal Assistant external agents, editor Python.
- `nanite-geometry`: Nanite setup, WPO, tessellation, streaming, Nanite ray tracing.
- `lumen-lighting`: Lumen budgets, Lumen Lite, HWRT/SWRT, content rules, exposure, fog and cloud budgets.
- `megalights-shadows`: MegaLights, Virtual Shadow Maps, legacy RT shadow deprecation.
- `substrate-materials`: Substrate GBuffer formats, authoring rules, permutations.
- `shader-compilation-pso`: PSO precaching, bundled PSO caches, Advanced Shader Delivery.
- `tsr-upscaling-post`: TSR, screen percentage, ghosting/flicker fixes, tone curve, exposure.
- `world-partition-streaming`: World Partition, Data Layers, HLOD, FastGeo, streaming cvars.
- `pcg-procedural`: PCG generation modes, GPU execution, runtime cost, debugging.
- `landscape-terrain`: Landscape sizing, edit layers, Nanite landscape, RVT, Mesh Terrain.
- `vegetation-foliage`: Nanite Foliage, Dynamic Wind, Procedural Vegetation Editor.
- `animation-systems`: AnimBP performance, Budget Allocator, Motion Matching, retargeting, UAF.
- `metahuman-characters`: MetaHuman LODs, grooms, required cvars, Crowds, Animator scripting, Live Link, Creator Python.
- `chaos-cloth-physics`: Panel Cloth, destruction, networked physics, substepping, CVD.
- `niagara-vfx`: Effect Types, stateless emitters, Data Channels, authoring rules, profiling.
- `gameplay-framework-networking`: Iris, Mover vs CMC, StateTree, Mass, Common UI input.
- `performance-profiling`: Insights, Trace, GPU Profiler 2.0, memory, budgets, scalability.
- `cooking-packaging-zen`: Zen DDC and cooked output, incremental and multi-process cooks.
- `source-control-team-workflow`: Perforce, OFPA submits, Virtual Assets, UGS, Horde, UBA, Lore.
- `memory-asset-streaming`: texture and VT pools, hard/soft refs, async loading, Asset Manager, GC, LLM, OOM triage.
- `procedural-material-authoring`: triplanar/local-aligned projection, Material Layers, permutations, noise cost, Custom node.
- `gameplay-abilities`: GAS ownership and init, replication modes, attributes, effects, ability instancing, prediction, cues.
- `ai-navigation`: WP navmesh builder, invokers, avoidance, StateTree vs BT, Smart Objects, perception.
- `ui-input-accessibility`: UMG performance, Common UI, MVVM, Enhanced Input remapping, accessibility, localization.
- `audio-systems`: MetaSounds, concurrency, voice budgets, stream caching, platform audio settings, WASAPI backend.
- `shipping-platform-validation`: Shipping config, data validation, Gauntlet, crash reporting, GPU crash debugging, Turnkey, public cert info.
- `garment-authoring`: CLO/Marvelous prep, sim vs render mesh, skin weight transfer and scripting, tethers, backstops, layered garments.
- `sequencer-cinematics`: Level Sequence Python, binding IDs, time units, 5.9 time warp and marked frame ranges, camera cuts, playback state.
- `statetree-mover`: StateTree execution contexts, component, Python asset editing; Mover backends, modes, effects, layered moves.
- `content-import-data-driven`: Interchange FBX settings, reimport rules, composite DataTables, gameplay tag queries, save games.
- `web-wasm-platform`: Web tiers, WasmTargetSettings, cross-origin isolation headers, deploy scripts, hosting limits.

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

All sources are in `REFERENCES.md` and in each skill's `## References`. How the set is tested and updated for a new engine version: `docs/MAINTAINING.md`.

Not affiliated with Epic Games. Unreal Engine is a trademark of Epic Games, Inc.

License: MIT.
