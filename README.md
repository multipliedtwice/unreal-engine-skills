# Unreal Engine skills (UE 5.9)

[![skills.sh](https://skills.sh/b/multipliedtwice/unreal-engine-skills)](https://skills.sh/multipliedtwice/unreal-engine-skills)

Agent skills for AAA game development in Unreal Engine 5.9. They follow the Agent Skills format and work in Claude Code, Codex, Gemini CLI and other agents that read `SKILL.md` folders.

Each skill holds only current, non-obvious knowledge: defaults and traps, version changes, cvars, budgets, decision rules and failure modes. Every version-specific claim links to a source. Basics a capable model already knows are left out. Start with `ue-release-overview`: it maps 5.9 feature maturity, toolchains, upgrade breakers and which skill to load next.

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
- `metahuman-characters`: MetaHuman LODs, grooms, required cvars, Crowds, Animator.
- `chaos-cloth-physics`: Panel Cloth, destruction, networked physics, substepping, CVD.
- `niagara-vfx`: Effect Types, stateless emitters, Data Channels, authoring rules, profiling.
- `gameplay-framework-networking`: Iris, Mover vs CMC, StateTree, Mass, Common UI input.
- `performance-profiling`: Insights, Trace, GPU Profiler 2.0, memory, budgets, scalability.
- `cooking-packaging-zen`: Zen DDC and cooked output, incremental and multi-process cooks.
- `source-control-team-workflow`: Perforce, OFPA submits, Virtual Assets, UGS, Horde, UBA, Lore.
- `memory-asset-streaming`: texture and VT pools, hard/soft refs, async loading, Asset Manager, GC, LLM, OOM triage.
- `procedural-material-authoring`: triplanar/world-aligned projection, Material Layers, MPCs, samplers, noise cost, quality switches.
- `gameplay-abilities`: GAS ownership and init, replication modes, attributes, effects, ability instancing, prediction, cues.
- `ai-navigation`: navmesh generation, WP navmesh builder, invokers, avoidance, StateTree vs BT, EQS, Smart Objects.
- `ui-input-accessibility`: UMG performance, invalidation, Common UI, MVVM, Enhanced Input remapping, accessibility, localization.
- `audio-systems`: MetaSounds, concurrency, voice budgets, stream caching, platform audio settings, submixes.
- `shipping-platform-validation`: Shipping config, data validation, Gauntlet, crash reporting, GPU crash debugging, Turnkey, public cert info.
- `garment-authoring`: CLO/Marvelous prep, sim vs render mesh, skin weight transfer, tethers, backstops, layered garments.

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

Claude Opus researched and wrote the skills from Epic's 5.9 documentation, release notes, Epic Developer Community articles, forums and vendor guides. Five source review rounds checked each claim against a different source tier, and external GPT review rounds (Astra) audited accuracy, routing and gaps. Every source is listed in `REFERENCES.md`; the review history is in `docs/review-log.md`.

Not affiliated with Epic Games. Unreal Engine is a trademark of Epic Games, Inc.

License: MIT.
