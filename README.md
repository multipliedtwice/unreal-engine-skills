# Unreal Engine skills (UE 5.9)

[![skills.sh](https://skills.sh/b/multipliedtwice/unreal-engine-skills)](https://skills.sh/multipliedtwice/unreal-engine-skills)

Agent skills for AAA game development in Unreal Engine 5.9. They follow the Agent Skills format and work in Claude Code, Codex, Gemini CLI and other agents that read `SKILL.md` folders.

Each skill holds only what frontier models get wrong. Every skill line was turned into a closed-book question and answered blind by Claude Opus 5.5 and GPT-6.3 Astra, with the skills hidden. Lines that both models answered fully correctly were cut as trivia; an external Astra review kept back 98 of them as traps or unreliable facts. Result: 1022 lines kept of 1679 tested, 657 cut (39%). Version 1.2.0 added a second batch: 287 claims mined from another public UE skill set got the same blind test. 113 both-correct claims were dropped as trivia. The other 174 were checked against Epic sources: 132 verified facts were added (about 157 skill lines); 42 were not (34 unverified, 1 contradicted, 7 already covered or off-target). Total: 1154 of 1966 tested items kept (41% cut). What remains is version-specific defaults, cvars, budgets, traps and failure modes, each backed by a source. Start with `ue-release-overview`: it maps 5.9 feature maturity, toolchains, upgrade breakers and which skill to load next.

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

## Sources and review

Claude Opus researched and wrote the skills from Epic's 5.9 documentation, release notes, Epic Developer Community articles, forums and vendor guides. Five source review rounds checked each claim against a different source tier, and external GPT review rounds (Astra) audited accuracy until convergence. Then the aha test pruned everything both models already knew. Every source is listed in `REFERENCES.md`; the review history is in `docs/review-log.md`. To update the set for a new engine version, follow `docs/MAINTAINING.md`; the test tooling is in `tools/aha/`.

Not affiliated with Epic Games. Unreal Engine is a trademark of Epic Games, Inc.

License: MIT.
