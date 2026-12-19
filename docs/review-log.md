# Review log

## Topic list and rationale

The set targets the work an agent does on a AAA UE 5.9 project: what changed in 5.9, the rendering stack that sets the frame budget, open-world content, characters, gameplay and netcode, and the pipeline that builds and ships the game. Topics that a capable model already handles well (C++ basics, Blueprint basics, UMG basics) are not separate skills.

- `ue-release-overview`: entry point. Maturity of features and upgrade breakers change every release; models do not know 5.9.
- `editor-automation-mcp-python`: 5.9 ships Unreal MCP and Unreal Assistant external agents. Agents reading these skills will often drive the editor this way.
- `nanite-geometry`, `lumen-lighting`, `megalights-shadows`, `substrate-materials`, `tsr-upscaling-post`: the UE5 rendering stack. Most frame-budget decisions and most version churn (Lumen Lite, MegaLights production-ready, Substrate default, tone curve) live here.
- `shader-compilation-pso`: PSO hitches and shader permutation growth are a top AAA shipping risk on PC; 5.9 adds `.Supported` gating and DirectX Advanced Shader Delivery.
- `world-partition-streaming`, `pcg-procedural`, `landscape-terrain`, `vegetation-foliage`: open-world production. Heavy 5.7-5.9 change (FastGeo, HLOD rebuild policies, PCG GPU, Nanite Foliage, Dynamic Wind, Mesh Terrain).
- `animation-systems`, `metahuman-characters`, `chaos-cloth-physics`: character pipeline. Motion Matching, UAF, MetaHuman in-engine creator and crowds, Panel Cloth production-ready.
- `niagara-vfx`: VFX cost control (Effect Types, stateless emitters, Data Channels) is non-obvious and often wrong in generic advice.
- `gameplay-framework-networking`: Iris production-ready in 5.8, Mover, StateTree, Mass and Common UI input changes.
- `performance-profiling`: Insights, GPU Profiler 2.0, memory tooling and per-feature budgets; needed to verify every other skill's advice.
- `cooking-packaging-zen`, `source-control-team-workflow`: build and team infrastructure. Zen and DDC changes in 5.8/5.9 (FileSystem DDC deprecation) and UBACloud/Lore are new.

Merged or left out: audio/MetaSounds (thin 5.9 change for AAA runtime), mobile/XR (outside AAA console/PC focus), virtual production (not game work).

## Draft (round 0)

Sources: Epic release notes 5.5-5.9, the UE 5.9 launch post, and the official documentation pages for each feature (linked in each skill). Rules applied while drafting: claims without a source were cut; slugs that redirected to the docs home were replaced with the canonical URL.

Cut or fixed during drafting:
- Invented cvar `r.TSR.History.UpdateQuality` replaced with the documented `r.TSR.UpdateHistory`.
- Wrong reference slugs for PSO caches, TSR FAQ and thin geometry fixed from canonical links.
- Unverifiable items cut: OFPA folder name, landscape cave/resampling claims, an unsourced sg group list, ML cloth summary, Replication Graph migration claim, several opinion lines.

## Round 1: official docs not used in the draft

Method: each skill checked against at least one official Epic doc page it did not cite before. Claims were compared line by line; new facts were added only when the page states them.

Changes:
- `substrate-materials`: confirmed Nanite material limits and Lumen surface-cache behavior of view-dependent nodes; usage-flag line rewritten (extra shaders, auto-set on by default). Sources: [material properties](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-material-properties), [Nanite content](https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content), [Lumen technical details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine).
- `tsr-upscaling-post`: third-party upscaler line now names `ITemporalUpscaler`; added Automatic View Mip Bias and static secondary screen percentage. Source: [screen percentage](https://dev.epicgames.com/documentation/en-us/unreal-engine/screen-percentage-with-temporal-upscale-in-unreal-engine).
- `nanite-geometry`: hybrid LOD/fallback lines; exact hardware requirement (SM 6.6 atomics or Vulkan 64-bit atomics). Sources: hybrid workflow doc, [hardware specs](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine).
- `lumen-lighting`: SM6 and GPU floor; HWRT WPO, dynamic BLAS caps and per-type RT cvars. A WPO radius number was left out because the page gives two conflicting values. Source: [ray tracing performance guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/ray-tracing-performance-guide-in-unreal-engine).
- `megalights-shadows`: VSM Overview mode, visualize cvar overriding the menu, FarInterval default, 4-light Stationary overlap. Source: [debugging shadows](https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-shadows-in-unreal-engine).
- `world-partition-streaming`: HLOD commandlet steps that need `-AllowCommandletRendering`, SCC flags, other builders. Source: world partition builder commandlet doc.
- `pcg-procedural`: runtime generation debug cvars and GPU kernel profiling define. Source: PCG runtime generation debugging doc.
- `landscape-terrain`: collision mip levels (0-5) and the two collision view modes. Source: [landscape collision guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-collision-guide-in-unreal-engine).
- `vegetation-foliage`: Actor Foliage cost, grass is Landscape-only, cull fade via `PerInstanceFadeAmount`, Nanite ignores cull distance, `foliage.DensityScale`. Sources: [Foliage Mode](https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine), grass quick start.
- `shader-compilation-pso`: bundled-cache prerequisites (`NeedsShaderStableKeys`, `bSharedMaterialNativeLibraries`), empty `PipelineCaches` start, per-RHI caches. Source: [manual PSO caches](https://dev.epicgames.com/documentation/en-us/unreal-engine/manually-creating-bundled-pso-caches-in-unreal-engine).
- `performance-profiling`: `ContextSwitch`/`Task` trace channels need an elevated process. Source: [Timing Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/timing-insights-in-unreal-engine).
- `cooking-packaging-zen`: new Chunks section (chunk 0 default, Primary Asset Rules/Labels, Asset Audit). Source: [cooking and chunking](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-and-creating-chunks-in-unreal-engine).
- `editor-automation-mcp-python`: new "Running Python through MCP" section (`execute_python` rules, `call_tool`, Python toolset authoring). Source: [Python with AI agents](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-python-with-ai-agents-in-unreal-engine).
- `animation-systems`: motion matching debugging via Rewind Debugger, Channel Breakdown, `PoseReselectHistory`. Source: [motion matching debugging](https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-debugging-in-unreal-engine).
- `gameplay-framework-networking`: network emulation profiles, `NetEmulation.*`, `[PacketSimulationSettings]`. Source: [network emulation](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine).
- `metahuman-characters`: LODSync defaults (Body/Face Drive), Min LOD 1 switches to hair cards, manual extra LODs unsupported. Source: [LODSync](https://dev.epicgames.com/documentation/en-us/metahuman/lodsync-component-for-unreal-engine).
- `chaos-cloth-physics`: legacy cloth Max Distance paint scale. Source: [Clothing Tool](https://dev.epicgames.com/documentation/en-us/unreal-engine/clothing-tool-in-unreal-engine).
- `niagara-vfx`: Niagara Debugger HUD and `fx.Niagara.Debug.Hud`. Source: [Niagara Debugger](https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-debugger-for-unreal-engine).
- `source-control-team-workflow`: UGS precompiled binaries setup, engine stream copy rules, Horde CI is Perforce-only and optional. Sources: [UGS PCBs](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-precompiled-binaries-in-unreal-game-sync-for-unreal-engine), [Horde FAQ](https://dev.epicgames.com/documentation/en-us/unreal-engine/horde-frequently-asked-questions-for-unreal-engine). The Lore doc page only links to lore.org, so nothing new.
- `ue-release-overview`: hardware baseline section; Xcode wording fixed (26.1.1 recommended, 26.0 minimum). Source: hardware specs page.

Nothing found stale in round 1. All changes were additions or wording fixes.

## Round 2: Epic Developer Community (knowledge base, Epic-staff tutorials, Inside Unreal, Advances talk)

Method: searched dev.epicgames.com/community for Epic-written knowledge-base articles, tech notes and staff tutorials per topic. User-authored tutorials were read only to cross-check; no claim was taken from them alone.

Changes:
- `nanite-geometry`: new Shade binning section (1x1 vs quad, Custom HLSL derivative trap, `r.Nanite.Visualize NoDerivativeOps`, `abtest r.Nanite.ShadeBinningMode 0 1`). Source: [Nanite compute material optimizations](https://dev.epicgames.com/community/learning/knowledge-base/qBx7/unreal-engine-fortnite-nanite-compute-material-optimizations).
- `substrate-materials`: Coverage Weight cheaper than Horizontal Blend over a slab; transmissive coat Diffuse Albedo meaning; Specular 0.5 = F0 0.04. Source: [Substrate deep dive course](https://dev.epicgames.com/community/learning/courses/Emv/unreal-engine-a-deep-dive-on-substrate-materials).
- `world-partition-streaming`: grid promotion (legacy Spatial Hash) and its cvars, Hash Set avoids it; streaming query to stop actors falling; pre-pack at cell size; sub-world Level Instances; server streaming cvars; static lighting in WP; `s.UseUnifiedTimeBudgetForStreaming`. Sources: [World Building Guide](https://dev.epicgames.com/community/learning/knowledge-base/r6wl/unreal-engine-world-building-guide), [always-loaded tech note](https://dev.epicgames.com/community/learning/knowledge-base/kjGB/unreal-engine-tech-note-world-partition-spatially-loaded-actors-are-always-loaded), [falling-through KB](https://dev.epicgames.com/community/learning/knowledge-base/4yOE/unreal-engine-world-partition-how-to-handle-actors-falling-through-the-world).
- `landscape-terrain`: Mesh Terrain section size, editor-only channels, PCG Query/Write priority rule, build variants. Source: [Introduction to Mesh Terrain](https://dev.epicgames.com/community/learning/knowledge-base/nK7J/unreal-engine-introduction-to-mesh-terrain).
- `animation-systems`: nine Fortnite-derived perf rules (attribute-based root motion, spawn hitch fix, layer groups, Post Process LOD threshold, RBAN deferred sim, Control Rig copy cvar, frame stripping). UAF line now quotes Epic's FAQ: strongly advised against production use. Sources: [Animation perf tips](https://dev.epicgames.com/community/learning/knowledge-base/xBZp/unreal-engine-performance-tips-tricks-animation), [UAF FAQ](https://dev.epicgames.com/community/learning/knowledge-base/nWWx/unreal-engine-unreal-animation-framework-uaf-faq).
- `gameplay-framework-networking`: new server-cost section (dormancy, push-model skip cvar, placed vs spawned actors, 100,000 B/s default rate limits); Iris FAQ facts (opt-in, legacy can win at low player counts, no RepGraph nodes, NetSerializer rule). Sources: [Avoiding hitches in networking](https://dev.epicgames.com/community/learning/knowledge-base/eZyq/unreal-engine-avoiding-hitches-in-networking), [Iris FAQ](https://dev.epicgames.com/community/learning/tutorials/z08b/unreal-engine-iris-faq).
- `chaos-cloth-physics`: Dataflow Cloth Editor opt-in cvar, per-node Performance Data, constraints vs self-collision, CCD cost, collision config node. Sources: Chaos Cloth updates [5.6](https://dev.epicgames.com/community/learning/tutorials/LZZo/unreal-engine-epic-games-store-chaos-cloth-updates-5-6) and [5.7](https://dev.epicgames.com/community/learning/tutorials/1o0R/unreal-engine-chaos-cloth-updates-5-7).
- `cooking-packaging-zen`: deterministic cook check and common causes. Source: [Deterministic builds and cooking](https://dev.epicgames.com/community/learning/knowledge-base/oDGP/unreal-engine-deterministic-builds-and-cooking).
- `performance-profiling`: `LogMemory: Virtual Memory` headroom check; ReadOnly cvars vs `-ExecCmds`, `-ini:` and `-DPCVars` overrides, `abtest`. Source: [Find Every Byte part 3](https://dev.epicgames.com/community/learning/tutorials/XYBJ/unreal-engine-fortnite-find-every-byte-part-3-tuning-untracked-memory).
- `pcg-procedural`: new Custom Blueprint elements (5.7) section. Source: [PCG Blueprint elements in 5.7](https://dev.epicgames.com/community/learning/knowledge-base/l574/unreal-engine-pcg-blueprint-elements-in-5-7).
- `source-control-team-workflow`: Horde needs source builds and BuildGraph, JSON config and schema catalog, MongoDB/Redis. Source: [Setting up Horde](https://dev.epicgames.com/community/learning/tutorials/ywPj/unreal-engine-epic-for-indies-setting-up-horde-distribution-for-ci-cd-and-more) (Unreal Fest Stockholm 2025 write-up).
- `metahuman-characters`: live agent/Python editing of Collections and Instances (5.9). Source: [MetaHuman 5.9 released](https://forums.unrealengine.com/t/metahuman-5-9-released/2880278).

Confirmed with no change: `lumen-lighting` (10 cm walls, Lumen Scene view: KB articles 15Gl, 5kPY), `niagara-vfx` (Optimizing Niagara scalability tutorial matches every cost rule), `shader-compilation-pso` (Epic shader-stutter article matches; `-clearPSODriverCache` already present), `editor-automation-mcp-python` (5.9 MCP walkthroughs match setup lines), `megalights-shadows` (Advances 2025 abstract; Inside Unreal page has no text), `tsr-upscaling-post`, `vegetation-foliage`, `ue-release-overview` (no new Epic community text found).

## Round 3: Epic forums (staff answers, feedback threads, release thread) and Epic news

Method: searched forums.unrealengine.com per topic; kept only answers from accounts marked Staff (UDN mirror threads included) and Epic announcements. Community answers were not used.

Changes:
- `ue-release-overview`: 5.9.0 known issues (Web on iOS 26.0.1 UI, launcher Core Components installs) and new EULA section (public source sharing, $10M seat threshold, agents need no seat). Sources: [5.9 release thread](https://forums.unrealengine.com/t/unreal-engine-5-9-released/2880274), [EULA 5.9 news](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9).
- `cooking-packaging-zen`: cooked output does not propagate like DDC; keep it in the local Zen server and move it with snapshots; `-run=DerivedDataCache -fill`; farm local-DDC policy refined. Source: [build machines and Zen](https://forums.unrealengine.com/t/should-build-machines-launch-local-zen-servers/2734834). Same refinement applied to `source-control-team-workflow`.
- `source-control-team-workflow`: UBA cache keys include compiler version and absolute paths; UBT `-vfs`; Linux cache host. Source: [UBA cache service](https://forums.unrealengine.com/t/understanding-the-uba-cache-service/2690257).
- `gameplay-framework-networking`: Mover migration via ACharacter + `CMC_WithMover` (UEFN approach); GAS on any actor; replacements needed. Source: [Mover upgrade path](https://forums.unrealengine.com/t/mover-2-0-upgrade-path/2691288).
- `shader-compilation-pso`: KeepInMemory cvars for driver-cache hitches, D3D12 debug cvars, `ExcludePrecachePSO` behavior, post-process passes not precached and `r.PSOPrecache.GlobalShaders=2`. Sources: [PSO thread 5.7.3](https://forums.unrealengine.com/t/ue-5-7-3-d3d12-sm6-pso-cache-pipeline-compute-pso-bundling-and-late-pso-hitches-on-pc/2745197), [PSO precaching misses](https://forums.unrealengine.com/t/pso-precaching-misses/2686523).
- `lumen-lighting`: Epic staff recommend HWRT over SWRT (5.7/5.8 speedups). Source: [Lumen HWRT thread](https://forums.unrealengine.com/t/lumen-performance-less-relies-on-hwrt-in-5-7/2731297).
- `megalights-shadows`: supported light types; emissive and skylight stay on Lumen; BVH shadowing incl. skeletal meshes. Source: [MegaLights feedback thread](https://forums.unrealengine.com/t/megalights-feedback-thread/2051575).
- `tsr-upscaling-post`: check real render resolution (PIE screen % override) and whether ghosting exists in TSR inputs before tuning TSR. Source: [TSR feedback thread](https://forums.unrealengine.com/t/tsr-feedback-thread/883977) (TSR author).
- `niagara-vfx`: 5.7 Access Contexts, Gameplay Burst NDC, legacy context for Global/Island, Cell Size Override cost. Source: [NDC access contexts KB](https://dev.epicgames.com/community/learning/knowledge-base/6mKa/niagara-data-channels-update-new-access-contexts-in-unreal-engine-5-7) (found via its forum thread).
- `pcg-procedural`: GPU runtime generation regenerates after resolution changes (known, staff). Source: [forum thread](https://forums.unrealengine.com/t/5-8-runtime-generated-pcg-fully-regenerates-on-any-resolution-change-after-a-level-travel/2743126).

No staff-answered threads with new facts found for: `nanite-geometry`, `substrate-materials`, `landscape-terrain`, `vegetation-foliage`, `animation-systems`, `metahuman-characters`, `chaos-cloth-physics`, `editor-automation-mcp-python` (the MCP feedback thread only announces UEFN beta), `performance-profiling`, `world-partition-streaming`. A VSM cache regression thread (UE-380433) was too narrow to add. A Cloud DDC vs Zen thread was answered by a non-staff user and was not used.

## Round 4: vendor guides, studio and press write-ups, Epic roadmap posts

Method: searched vendor (Microsoft, AMD, Perforce), independent (Tom Looman), studio (CD Projekt Red) and press (TechPowerUp, Digital Foundry) coverage. Press claims were checked against Epic sources before use.

Changes:
- `shader-compilation-pso`: ASD available from the 5.8.4 hotfix, SODB goes to the Microsoft Store, EGS support planned early 2027, player driver minimums, keep precaching as fallback. Sources: [Microsoft ASD in UE 5.8.4](https://developer.microsoft.com/en-us/games/articles/2026/11/advanced-shader-delivery-support-is-available-in-unreal-engine-5-8-4/), [DirectX blog](https://devblogs.microsoft.com/directx/advanced-shader-delivery-is-available-now-across-hardware/). Also `stat PSOPrecache` only in non-editor builds with validation, Untracked = global shaders, keep `r.SkipDrawOnPSOPrecaching=0`. Source: [Tom Looman PSO guide](https://tomlooman.com/unreal-engine-psocaching/).
- `source-control-team-workflow`: Perforce's own UE typemap (`binary+l` assets, `binary+w` binaries, `binary+wS2` BuiltData) and the rule that a typemap only affects files added later. Source: [Perforce typemap docs](https://help.perforce.com/helix-core/cloud/current/Content/Cloud/admin-set-up-typemap.html). This closes the typemap gap from round 1.
- `nanite-geometry`: `r.Nanite.MinPixelsPerEdgeHW` HW/SW raster split with Raster Mode view. `performance-profiling`: `r.ShowMaterialDrawEvents 0` for external GPU captures. Source: [AMD GPUOpen UE performance guide](https://gpuopen.com/learn/unreal-engine-performance-guide/).
- `vegetation-foliage`: skeletal Nanite Assembly USD structure; SpeedTree exports unusable as assemblies (CDPR wrote a custom importer). Source: [Epic staff answer](https://forums.unrealengine.com/t/required-structure-for-skeletal-mesh-nanite-assembly-using-usd-and-the-future-roadmap-for-nanite-foliage/2701126).
- `editor-automation-mcp-python`: All Toolsets now on by default (5.9 Preview 1 QFE). Source: [QFE thread](https://forums.unrealengine.com/t/current-available-quick-fix-solutions/2829).
- `ue-release-overview`: new UE6 roadmap section (Early Access end 2027; Nov 2026 update: no Blueprints or Actor framework in UE6; Verse + Scene Graph). Sources: [The road to UE6](https://www.unrealengine.com/news/the-road-to-ue-6), [Blueprints and the path to UE6](https://www.unrealengine.com/news/an-update-on-blueprints-and-the-path-to-ue6). Found via [Digital Foundry](https://www.digitalfoundry.net/news/2026/06/unreal-engine-6-gets-q4-2027-early-access-release-date-full-release-by-mid-2029).

Not used:
- AMD's guide recommends software Lumen (1.2 ms saved on a 7900 XTX). Epic staff now recommend HWRT, and the AMD guide predates the 5.7/5.8 HWRT speedups (round 3), so the AMD advice was left out.
- TechPowerUp says the 5.9 web target needs a source build. That was a Mac/Linux Preview 1 issue, fixed by QFE, so it was not added.
- CD Projekt Red's Witcher 4 talks and the PS5 60 fps cvar files are video-only or attachments that could not be read, so nothing was taken from them.

## Round 5: official cross-checks (5.9 release-note upgrade/deprecation notes, cvar reference, QFE thread, issue tracker)

Method: diffed every backticked cvar in the skills against the 5.9 release notes and the official console variables reference; reread the 5.9 "Upgrade Notes", "Removed" and "Deprecated" items against each claim; scanned the issue tracker and the QFE thread.

Corrections:
- Legacy RT `.Supported` cvars: the draft said all four are off by default. The [5.9 release notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes) say AO, translucency and skylight need opt-in. `r.RayTracing.Shadows.Supported` is a switch to stop compiling legacy RT shadow shaders. Fixed in `megalights-shadows`, `shader-compilation-pso` and `ue-release-overview`.
- `tsr-upscaling-post`: the draft swapped `r.TSR.History.UpdateQuality` for `r.TSR.UpdateHistory` (TSR doc wording). The [console variables reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-console-variables-reference) and cvar indexes list `r.TSR.History.UpdateQuality`, so the TSR doc has a typo. Restored, with a note.

Additions:
- `animation-systems`: `a.AnimNode.ControlRig.LODThreshold` (5.9).
- `world-partition-streaming`: FastGeo with texture/mesh streaming needs `s.StreamableAssets.UseSimpleStreamableAssetManager`; no static lighting; 5.8 streaming deficit/residency view modes. Sources: [World Building Guide KB](https://dev.epicgames.com/community/learning/knowledge-base/r6wl/unreal-engine-world-building-guide), [5.8 release notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8).

Checked with no change: removed `DDC.MountPak`/`DDC.UnmountPak`, the Chaos edge-contact revert cvar, the single `r.Lumen.HardwareRayTracing` toggle, `r.TSR.PrefilteredAlpha`, CSM depth reuse and Memory Snapshot actor attribution all match the 5.9 notes.

Limits: the console variables reference page is stale. It has no MegaLights cvars and still lists `r.ManyLights.*`. It was used only to confirm names, never to cut a cvar. Issue tracker entries were single bugs, too narrow for skills.

Result: round 5 still found errors, so the review did not stop early. All 5 rounds ran.

## Astra round 1 (external GPT/Codex review)

Verdict received: CHANGES NEEDED, 11 high, 28 medium, 25 low, plus a missing-skills list. Every high and medium factual finding was rechecked against official docs or Epic-staff pages before the text changed.

Result: 11/11 high accepted. Medium: 22 accepted, 6 accepted in part. Low: 20 accepted, 3 accepted in part, 2 rejected.

High (all accepted):
- Iris subobject GC crash, Zen `-diffonly` determinism check, Runtime Data Layer filtering, RT fallback-mesh defaults, VSM Rigid vs Static, density scaling collision rule, TSR WPO previous-frame playbook, landscape black spots and Default pin, memory/trace diagnostics: fixed in the named skills.
- Substrate procedural gap: new skill `procedural-material-authoring`.
- Cloth garment pipeline gap: new skill `garment-authoring` (split, not merged, to keep `chaos-cloth-physics` under the line budget).
- Profiling memory gap: new skill `memory-asset-streaming`, with a pointer from `performance-profiling`.

Medium, accepted in part:
- Web target: the 5.9 release notes conflict on code-only vs content-only projects. The conflict is stated instead of claiming content-only works. Source: [5.9 release notes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes).
- Lumen SWRT/HWRT split applied. The GTX 1070 example was first left out as "not in the doc". That was wrong; see Astra round 2.
- Landscape Z scale conversion applied, but in a wrong form ("max height"). Fixed in Astra round 2, which also adds midpoint placement.
- PSO/ASD dated claims: kept the sourced numbers, marked "recheck" instead of removing them.
- EULA: kept a short summary, added the 3.5% Launch Everywhere rate and a "consult the EULA/legal" line. Source: [EULA changes with 5.9](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9).
- MCP shipping rule: added as a flagged engineering rule. No Epic source states one.

Low, rejected:
- "Replace per-skill References with a link to REFERENCES.md": rejected. Skills install standalone into `~/.claude/skills/` or `~/.codex/skills/`, where the repo file is absent. References were kept, one URL per line.
- "Move Claude/Codex install commands to references/agent-setup.md": rejected. The two lines hold non-obvious package names (`@agentclientprotocol/claude-agent-acp`, `@agentclientprotocol/codex-acp`). A side file is easy to miss when the skill installs alone. Source: [Unreal Assistant external agents](https://dev.epicgames.com/documentation/en-us/unreal-engine/run-external-ai-agents-in-the-unreal-assistant-panel-in-unreal-engine).

Low, accepted in part:
- UE6 roadmap: kept in `ue-release-overview` for planning and standalone installs. Only "valid choice" was cut.
- PCG: replaced the corrupted symbol with plain ASCII. The perf fact stays.
- Lumen: the absolute rule was replaced. The sourced post-process volume fact stays.

Missing skills, added (priorities 1-8): `memory-asset-streaming`, `procedural-material-authoring`, `gameplay-abilities`, `ai-navigation`, `ui-input-accessibility` (with a localization section for priority 9), `audio-systems`, `shipping-platform-validation`, `garment-authoring`. The platform skill uses public information only. Console cert checklists (TRC, XR, Lotcheck) are under NDA and not included.

Priority 10 expansions:
- Done: `lumen-lighting` fog and cloud budgets, from the [Volumetric Fog](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine), [Local Fog Volumes](https://dev.epicgames.com/documentation/en-us/unreal-engine/local-fog-volumes-in-unreal-engine) and [Volumetric Cloud](https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine) docs.
- Done: `landscape-terrain` weightmap and sampler pressure, from [Landscape Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine).
- Not done: lighting scenarios, foliage collision and interactive vegetation, landscape import alignment, RVT residency and biome transitions. The 5.9 Foliage Mode doc has no collision guidance. No other source was found in this round.

Could not verify (left out or flagged in text):
- Iris doc maturity banner; Lumen WPO radius; MegaLights talk PDF; Witcher 4 talk attachments.
- The console variables reference page is stale (no MegaLights cvars).
- Material sampler slot count: the docs say slots are limited but give no number.
- `ai-navigation` "new AI starts in StateTree" is an engineering rule, flagged as such.
- The platform audio doc still labels stream caching Experimental.
- The stream caching doc contradicts itself on `au.streamcache.DefaultSoundWaveLoadingBehavior` 2, so that value was left out.
- GAS docs still describe NonInstanced abilities. An Epic-staff tutorial says they are deprecated since 5.5. The skill states both.

## Astra round 2 (external GPT/Codex review)

Verdict received: CHANGES NEEDED, 8 high, 18 medium, 7 low. Every high and medium factual claim was rechecked with bsk against 5.9 docs before the text changed. Items Astra sourced only as "engineering" were added, labelled as engineering checks, not Epic facts.

Result: 33 of 33 accepted. 29 in full, 4 in part. None rejected. (Round 3 found that one partial, GAS executions, rested on a missed sentence.)

High:
- `gameplay-abilities` replication: removed the self-contradicting bullet. Mode now covers GE info only, per [EGameplayEffectReplicationMode](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/EGameplayEffectReplicationMode).
- `gameplay-abilities` prediction (in part): added predicted instant GEs as temporary infinite GEs, `REPNOTIFY_Always` + `GAMEPLAYATTRIBUTE_REPNOTIFY`, no multi-frame prediction, no chained-activation rollback, per [FPredictionKey](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/FPredictionKey). Round 2 also said "Executions do not predict" is not on that page. That was wrong: its "What do we currently predict?" list says "Executions do not currently predict, only attribute modifiers". Fixed in round 3.
- `shipping-platform-validation`: only C++ rules run by default; Python validators must call `AddValidator`. Source: [Data Validation](https://dev.epicgames.com/documentation/en-us/unreal-engine/data-validation-in-unreal-engine). Known-bad asset proof added as engineering rule.
- `gameplay-framework-networking` dormancy (in part): flush or wake before changing state, components/subobjects via owner, fast-array trap, Blueprint auto-flush. Source: [Actor Network Dormancy](https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-network-dormancy-in-unreal-engine). "Push-model dirty marking alone is insufficient" is not in the doc and was not added.
- `landscape-terrain`: Z scale = elevation span x 100 / 512; the result spans +/- half around actor Z, from the Mauna Kea example in the [landscape technical guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine). Round 1 was wrong here.
- `ui-input-accessibility`: Internationalization Support (ICU data) must overlap the staged cultures. Source: [Localization overview](https://dev.epicgames.com/documentation/en-us/unreal-engine/localization-overview-for-unreal-engine).
- `shipping-platform-validation` lifecycle tests and `memory-asset-streaming` budget/transition workflow: added as labelled engineering gates. Memory Insights A/B query grouping by LLM tag or callstack is sourced from [Memory Insights](https://dev.epicgames.com/documentation/en-us/unreal-engine/memory-insights-in-unreal-engine).

Medium:
- `vegetation-foliage`: dropped the unsourced "low quality removes collision"; now quotes Epic's "disable for anything important" from the [property reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/open-world-tools-property-reference-in-unreal-engine).
- `nanite-geometry`, `lumen-lighting`: fallback mesh is traced only with RT proxies off and Nanite RT off; check the traced representation before tuning Fallback Relative Error.
- `memory-asset-streaming`: Texture Pool breakdown and Safety Pool oscillation from [texture streaming metrics](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-metrics-in-unreal-engine); global VT residency bias from [VT memory pools](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-texture-memory-pools-in-unreal-engine).
- `procedural-material-authoring` NPOT (in part): the [Texture Asset Editor](https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-asset-editor-in-unreal-engine) says NPOT supports mips (import defaults to NoMipMap). The [Textures](https://dev.epicgames.com/documentation/en-us/unreal-engine/textures-in-unreal-engine) page still says NPOT never streams and gets no mips. The skill states both.
- `procedural-material-authoring` MIC wording fixed per [instanced materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine).
- `procedural-material-authoring` layers (in part): Use Material Attributes + Material Attribute Layers node from [Material Layers](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-layers-in-unreal-engine); HeightLerp and DetailTexturing from [texturing material functions](https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine). Slope and macro-variation recipes have no Epic source found, so none were added.
- `ai-navigation`: WP navmesh Experimental banner; Dynamic Modifiers Only never creates surfaces and caches collision (up to 50% cheaper) per [modifying the navmesh](https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-how-to-modify-the-navigation-mesh-in-unreal-engine); Forget Stale Actors per [AI Perception](https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-perception-in-unreal-engine); RVO vs Detour exclusive per [avoidance](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-avoidance-with-the-navigation-system-in-unreal-engine); stuck-agent checks labelled engineering.
- `ui-input-accessibility`: `CommonGameViewportClient`, Input Data asset, Get Desired Focus Target per [Common UI quickstart](https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-quickstart-guide-for-unreal-engine) and [focus API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/CommonUI/UCommonActivatableWidget/BP_GetDesiredFocusTarget); packaged accessibility tests labelled engineering.
- `gameplay-abilities`: `CommitAbilityCost` / `CommitAbilityCooldown` per [UGameplayAbility](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/UGameplayAbility); stacking options, ability tag lists, Lyra activation groups and pawn-ability revocation from the GE and Lyra docs.
- `audio-systems`: read-ahead chunk residency (Epic's 16 MB example in [stream caching](https://dev.epicgames.com/documentation/en-us/unreal-engine/an-overview-of-audio-stream-caching-in-unreal-engine)); Virtualization Mode values per [VirtualizationMode](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/VirtualizationMode); voice-stealing tests labelled engineering.
- `garment-authoring`: Force Next Update Teleport (keeps velocities) vs Teleport and Reset (resets) per [the cloth component API](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/ClothComponent/ForceNextUpdateTeleportandReset).

Low (all applied):
- Round 1 log correction: the [Lumen technical details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine) page does list GTX-1070 for SWRT. Log corrected; the requirement is now in `lumen-lighting`.
- `gameplay-framework-networking` description no longer advertises StateTree, input or UI.
- Bare triggers replaced: "NPC AI", "sound concurrency", "audio occlusion", "Shipping build", "crash symbols".
- `memory-asset-streaming`: new triggers; 120 ms vs 5 ms GC benchmark cut.
- `procedural-material-authoring`: noise table trimmed to representative costs; new triggers.
- `garment-authoring`: 5.6/5.7 limits moved to a labelled "unconfirmed for 5.9" section; new triggers.
- `shipping-platform-validation`: console line now says disabled by default plus the `bUseConsoleInShipping` switch.

## Astra round 3 (external GPT/Codex review)

Verdict received: CHANGES NEEDED, 2 high, 3 medium, 2 low. Result: 7 of 7 accepted, none rejected.

- High, YAML frontmatter: unquoted descriptions containing `: ` break strict YAML loaders. Every `description` is now a double-quoted scalar, and all 28 frontmatter blocks parse with PyYAML `safe_load`.
- High, `gameplay-abilities` prediction: [FPredictionKey](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayAbilities/FPredictionKey) does say "Executions do not currently predict, only attribute modifiers". It also lists GE removal and periodic effects as not predicted. The skill now says this, and the round 2 entry above is corrected.
- Medium, `gameplay-abilities` net execution: Local Only sends no replication to the server; Replication Policy is separate from activation replication. Source: [Using Gameplay Abilities](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-abilities-in-unreal-engine).
- Medium, `ue-release-overview` routing: the eight new skills are now listed under "Where to go next".
- Medium, `ui-input-accessibility`: C++ custom triggers override `UpdateState_Implementation`. Source: [Enhanced Input](https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine).
- Low, `procedural-material-authoring` slope mask: WorldAlignedBlend into the blend alpha with Blend Bias and Blend Sharpness, from [Creating Layered Materials](https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-layered-materials-in-unreal-engine). Round 2 missed this page.
- Low: removed the "anti-tiling" trigger. The body has no sourced anti-tiling recipe.

Packaging after round 3: `ue-5-9-release-overview` renamed to `ue-release-overview` (content still covers UE 5.9). Added MIT LICENSE, Claude plugin and marketplace manifests, a root Agent Plugins `plugin.json` and `gemini-extension.json`.


## Astra round 4 (external GPT/Codex review)

Verdict received: CHANGES NEEDED, 3 medium, 3 low. Result: 5 accepted. One item, a temporary file in `docs/`, was the coordinator's own scratch file, already deleted, so no change was needed.

- Medium, `ue-release-overview` EULA: added that engine code stays under the EULA and cannot be distributed under terms that require other licensing, and that the $10M threshold counts advances and funds raised. Source: [EULA changes with 5.9](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9).
- Medium, Lumen SWRT baseline: `ue-release-overview` now matches `lumen-lighting` (DX12 SM6 plus the documented GTX 1070-or-higher baseline). Source: [Lumen technical details](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine).
- Medium, `gameplay-abilities` PlayerController owner: the [ASC doc](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-ability-system-component-and-gameplay-attributes-in-unreal-engine) allows it "in rarer circumstances". The Epic-staff [best-practices tutorial](https://dev.epicgames.com/community/learning/tutorials/DPpd/unreal-engine-gameplay-ability-system-best-practices-for-setup) calls it invalid for multiplayer because it does not exist on all clients. The skill now states both and prefers PlayerState.
- Low, README: Codex skill paths are `$HOME/.agents/skills` and `.agents/skills` up to the repo root, per [Codex skills](https://developers.openai.com/codex/skills). Both copy commands now run `mkdir -p` first.
- Low, cross-references: "vegetation skill", "nanite skill" and "landscape skill" replaced with `vegetation-foliage`, `nanite-geometry` and `landscape-terrain`. Every remaining `<name> skill` reference was checked against the skill folders.

## Astra round 5 (external GPT/Codex review)

Verdict received: CHANGES NEEDED, 1 medium. Accepted.

- `cooking-packaging-zen` chunk ownership: referenced assets follow a Primary Asset only through recursive rules, and a higher-Priority Primary Asset takes precedence. `AlwaysCook` sets no chunk, so the startup map rule now sets `ChunkId=0,CookRule=AlwaysCook` explicitly, as in Epic's ShooterEntry example, and startup dependencies are checked with Asset Audit. Sources: [FPrimaryAssetRules](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FPrimaryAssetRules), [Cooking content and creating chunks](https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-and-creating-chunks-in-unreal-engine).

## Astra round 6 (converged)

Verdict received: CONVERGED, with one low nit. Accepted.

- `cooking-packaging-zen`: a chunk does not always produce exactly one `.pak`. With `bUseIoStore` the data goes into `.utoc/.ucas` containers, and `MaxChunkSize` caps the size per chunk. The skill now says a chunk produces one or more containers depending on settings. The Packaging Settings doc page URL returned no content, so the setting descriptions come from the 5.9 [UProjectPackagingSettings API](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Developer/DeveloperToolSettings/UProjectPackagingSettings) page.

## Aha prune (v1.1.0)

Rule (user decision): a line stays only if a frontier model gets it wrong or misses it closed-book. Process and tooling: `docs/MAINTAINING.md`, `tools/aha/`.

- Extracted 1703 content lines (frontmatter, headings and References excluded). 24 pure routing or scope lines were not quizzed; 1679 got one closed-book question each.
- Claude Opus 5.5 and GPT-6.3 Astra answered all 1679 blind, with the UE skills removed from `~/.agents/skills` and no plugin skills loaded. An Opus grader marked each answer correct, partial or wrong against the key.
- Grades (Opus/Astra): both correct 755; both partial 319; partial/correct 245; both wrong 128; wrong/correct 87; wrong/partial 58; correct/partial 54; partial/wrong 23; correct/wrong 10.
- Cut candidates: the 755 lines both models answered fully correctly. Astra reviewed the list (KEEP only for lenient grading or a leaked question, a costly trap models skip in practice, or needed context): KEEP 98, CUT 657, `VERDICT: AGREE`. Lead accepted.
- Applied: 657 lines cut, 1022 tested lines kept (39% of tested lines cut). Then hand cleanup: orphaned context fixed by merging or restoring a minimal fragment (no new facts), lists renumbered, empty headings and one-line sections merged, References trimmed to URLs that back kept lines, descriptions trimmed to covered topics. No skill fell below 10 content lines, so no merges.
- Version 1.1.0. README and manifests now state the test and its numbers.

Content lines per skill, before -> after (after includes routing lines and cleanup fragments):
- `ai-navigation`: 63 -> 27
- `animation-systems`: 53 -> 41
- `audio-systems`: 63 -> 25
- `chaos-cloth-physics`: 40 -> 26
- `cooking-packaging-zen`: 53 -> 36
- `editor-automation-mcp-python`: 58 -> 47
- `gameplay-abilities`: 85 -> 42
- `gameplay-framework-networking`: 58 -> 44
- `garment-authoring`: 68 -> 35
- `landscape-terrain`: 59 -> 38
- `lumen-lighting`: 85 -> 54
- `megalights-shadows`: 69 -> 51
- `memory-asset-streaming`: 84 -> 49
- `metahuman-characters`: 41 -> 33
- `nanite-geometry`: 67 -> 47
- `niagara-vfx`: 38 -> 21
- `pcg-procedural`: 53 -> 37
- `performance-profiling`: 46 -> 26
- `procedural-material-authoring`: 64 -> 16
- `shader-compilation-pso`: 65 -> 43
- `shipping-platform-validation`: 65 -> 20
- `source-control-team-workflow`: 52 -> 32
- `substrate-materials`: 63 -> 34
- `tsr-upscaling-post`: 52 -> 40
- `ue-release-overview`: 50 -> 44
- `ui-input-accessibility`: 82 -> 40
- `vegetation-foliage`: 51 -> 34
- `world-partition-streaming`: 76 -> 63
- Total: 1703 -> 1045

## Competitor-derived additions (v1.2.0)

Source of leads: github.com/kevinpbuckley/unreal-engine-skills (no license). Only facts were taken as leads; every kept fact was re-verified against Epic sources and written in our own words. No text was copied.

Method:
- Mined 287 claims from that skill set across 12 topics (sequencer/cinematics, StateTree/Mover, content import, data-driven, save/load, skin weights/grooms, MetaHuman, Niagara, editor Python/testing, C++ engine systems, web/Wasm, other areas). Each became one closed-book question.
- Claude Opus 5.5 and GPT-6.3 Astra answered blind, with our skills hidden. Opus graders marked each answer correct, partial or wrong against the key (strict: the non-obvious part decides).
- Candidates: claims where at least one model was partial or wrong. Claims both models got fully right were dropped as trivia.
- Each candidate was checked with bsk against official Epic sources only: dev.epicgames.com docs, release notes, C++ and Python API reference, Epic staff posts. A local 5.9.0 install was used only to find names; source-only claims were dropped.
- Verified facts went into existing skills where they fit and into four new skills: `sequencer-cinematics`, `statetree-mover`, `content-import-data-driven`, `web-wasm-platform`. Routing added to `ue-release-overview` and README.

Counts:
- Tested: 287.
- Both correct, dropped as trivia: 113. Candidates: 174.
- Verified against Epic sources: 136 (86 confirmed, 50 partly confirmed; only the confirmed part was used).
- Dropped as unverified: 34 (28 found only in engine source, 6 with no source found).
- Contradicted by Epic sources: 4 (below). Three were replaced by the Epic-backed fact; one was dropped.
- Verified but not added: 7 (already covered by our skills, or the confirmed part was not the missed fact).
- Added: 132 facts. 5.9 lines kept overall: 1154 of 1966 tested (41% cut).

Contradictions found in the competitor's claims:
- StateTree: claims C++ `AddTransition` cannot be called from Python, so transitions need `import_text`. The 5.9 Python API has `StateTreeState.add_transition(...)`.
- Mover: recommends `bAcceptExternalMovement`. It is deprecated; external movement is always accepted and `SetOperationalMode` hands control to other systems.
- Low-level tests: describes a hand-made Program target with a `LowLevelTestsRunner` dependency built in the Test configuration. Epic's docs use `TestModuleRules` / `TestTargetRules` and a normal Development build.
- Grooms: says a groom without width defaults to 0.01 cm. Epic's "Using Alembic for Grooms" page says 1 cm; engine source says 0.01 cm. Dropped as unresolved.
- Also found: their StateTree key treats `FinishTask` on a weak execution context as missing; `FStateTreeWeakExecutionContext::FinishTask` exists.

Conflict resolved in our own skills:
- `editor-automation-mcp-python` said embedded Python 3.11.8. The 5.9 release notes say "Upgraded Python to 3.13.17 (CY2026 VFX Reference Platform)" and "Retired 3.11 Python and packages"; the local 5.9.0 install ships `Python3/3.13`. Epic's "Scripting the Unreal Editor Using Python" page still says 3.11.8 (stale). Fixed to 3.13.17.

Version 1.2.0. README and manifests updated with the new numbers.

## Astra v1.2.0 round 1

Input: Astra review of v1.2.0 (3 high, 5 med, 1 low, `VERDICT: CHANGES NEEDED`). Each factual finding was checked with bsk against the cited Epic page.

Accepted (all 9):
- High, `statetree-mover`: layered moves were shown as the way to go. The Mover 5.9 upgrade guide says instanced movement modifiers replace layered moves and struct modifiers, and deprecates the `TSharedPtr` queue overloads for 6.0. Rewrote the section: `QueueInstancedMovementModifier(FQueueInstancedMovementModifierParams)`, `FQueueInstantMovementEffectParams`, layered-move API marked legacy. `SetOperationalMode` line now names `ExternalControl` / `Active` and `bWarnOnExternalMovement` (same guide).
- High, `statetree-mover`: `SetStateTreeReference` does nothing while logic runs (UStateTreeComponent API: "won't be set if the logic is running"). Added stop/set/start.
- High, `metahuman-characters`: depth processing also takes iPhone/iPad TrueDepth footage. The calibration and Generate Depth steps apply to stereo only (Animation from Depth Data page). Fixed.
- Med, `sequencer-cinematics`: `ForceRestoreState` takes effect only if set before the sequence starts playing (SetCompletionModeOverride API). Added.
- Med, `sequencer-cinematics`: `set_marked_frame_comment` sets Comment; Label is a separate field (FMovieSceneMarkedFrame API). Fixed.
- Med, `web-wasm-platform`: 5.9 notes list two tiers, mobile deferred (desktop) and mobile forward; full desktop deferred is under investigation. SM5 is now described as an exposed setting only.
- Med, `metahuman-characters`: the preview-toolset removal was cited from a page with "5-8" in its URL. Now cites the MetaHuman 5.9 release notes, which list the four removed plugins.
- Med, README/manifests: counts mixed facts and lines. Now: 1154 of 1966 tested items kept; the batch added 132 verified facts, about 157 content lines (1045 before, 1202 after, `extract_lines.py`). README now says all 174 candidates were checked against Epic sources: 132 added, 42 not added (34 unverified, 1 contradicted, 7 already covered or off-target).
- Low, `metahuman-characters`: dynamic montage line now states the trap: a matching Slot node must exist in the AnimGraph; montages play only through Slots (Animation Slots page).

Rejected: none.

REFERENCES.md regenerated. YAML check and `claude plugin validate .` pass.

## Second third-party batch (v1.3.0)

Source of leads: github.com/quodsoler/unreal-engine-skills (MIT, written for UE 5.8). Only facts were taken as leads. Every kept fact was re-verified against Epic sources for 5.9 and written fresh in our own words. No text was copied.

Method (same as v1.2.0):
- Mined 403 claims from that skill set across 11 topics (actors/framework/physics, AI/StateTree/Mass, animation/cameras/Mover, build/modules/editor, C++ core, data/save/streaming/Game Features, GAS/tags, networking, rendering/FX/audio/Sequencer, testing/debugging, UI/input). Each became one closed-book question.
- Claude Opus 5.5 and GPT-6.3 Astra answered blind, with our skills hidden. Opus graders marked each answer correct, partial or wrong against the key (strict: the non-obvious part decides).
- Candidates: claims where at least one model was partial or wrong. Claims both models got fully right were dropped as trivia.
- Each candidate was checked with bsk against official Epic sources only: dev.epicgames.com docs, 5.8 and 5.9 release notes, C++ and Python API reference. Each 5.8 claim was also checked against 5.9. A local 5.9.0 install was used only to find names; source-only claims were dropped.
- Partly confirmed claims were used only when the Epic-backed part was the part the models missed. The common case that failed this test: the API page lists the new name, but the deprecation (and its version) shows only in engine source.
- Verified facts went into 17 existing skills. No cluster without a home reached 10 lines, so no new skill. New sections: `animation-systems` (notifies, curves, warping), `sequencer-cinematics` (Movie Render Queue/Graph scripting; cameras), `audio-systems` (subtitles, submix volume, analysis), `content-import-data-driven` (Game Features and modular gameplay). Unhomed C++ renames went to "C++ API breakers to remember" in `ue-release-overview`.

Counts:
- Tested: 403.
- Both correct, dropped as trivia: 196. Candidates: 207.
- Verified against Epic sources: 157 (72 confirmed, 85 partly confirmed).
- Dropped as unverified: 47 (45 found only in engine source, 2 with no source found).
- Contradicted: 3 (below). Two were replaced by the Epic-backed fact; one was dropped.
- Verified but not added: 72 (the confirmed part was not the missed fact, already covered, or the models' answers matched Epic better than the key).
- Added: 87 facts, 83 content lines (`extract_lines.py`: 1202 before, 1285 after).

Contradictions found in the third-party claims:
- GAS: says applications past the stack limit are silently rejected. The 5.9 `UGameplayEffect` API: at the limit an application still refreshes duration and context and fires `OverflowEffects`; it fails only with `bDenyOverflowApplication`. Added the Epic version.
- Build: says `bUseAVX` maps to `MinCpuArchX64 = AVX2`. Epic's 5.9 Module Properties page describes both as AVX code generation; AVX2 would raise the minspec further. Added "use `MinCpuArchX64`" without the AVX2 value.
- Build: says `BuildSettingsVersion`/`EngineIncludeOrderVersion.Unreal5_6` is still supported. In 5.9 source, 5.1 to 5.6 are unsupported and 5.7 is the deprecated one. No Epic page states it: dropped.

Other key errors found (no Epic page either way, so not added):
- Server-side `SetViewTarget` does replicate: 5.9 `APlayerCameraManager::AssignViewTarget` calls `ClientSetViewTarget` for remote controllers.
- A Mass query that is never registered asserts in `AddRequirement` ("Modifying requirements before initialization"); it does not silently match nothing.
- `PreDuplicate` is not deprecated; the 5.6 deprecation is on `AActor::PopulatePIEDuplicationSeed` (use `PreDuplicateFromRoot`).
- A public override of a protected `FAnimInstanceProxy` virtual compiles; the claim said it does not.
- `TEXT()` around the tag name in `UE_DEFINE_GAMEPLAY_TAG_COMMENT` compiles; only the comment argument breaks.
- `OnGameFeatureActivating()` runs twice only if your context override calls `Super`.
- `RELIABLE_BUFFER` is 512 in 5.9 source; the SUSPICIOUS tag (256) was wrong. The allocator SUSPICIOUS tag resolved the other way: the 5.8 notes enable MallocBinned3 by default on Windows (added).

Epic pages that disagree with 5.9 source or each other (not cited for these facts): IWYU page ("disabled by default for games"), Plugins page (still lists `Developer` host type), Gameplay Modules page (old two-argument `IMPLEMENT_PRIMARY_GAME_MODULE`), Gameplay Cameras overview (three directors, the API has four), Asserts page vs `Build.h` on `ensure` in Test builds, `ElapsedProcessedTime` property doc vs `GetElapsedTime()` comment.

Credit: leads from github.com/quodsoler/unreal-engine-skills (MIT). Facts re-verified against Epic docs and written fresh.

Version 1.3.0. Skill count unchanged (32). REFERENCES.md regenerated. YAML check and `claude plugin validate .` pass (one existing warning: no plugin icon).

## Astra v1.3.0 round 1

Input: Astra review of v1.3.0 (2 high, 4 med, 3 low, `VERDICT: CHANGES NEEDED`). Each factual finding was checked with bsk against the cited Epic page.

Accepted:
- High, `ui-input-accessibility`: `GetRerouteTouchDelegate()` is listed under Protected on the UCommonGameViewportClient API page. Now points external callers to public `GetRerouteTouchRegistration()`.
- High, `gameplay-abilities`: the overflow line overstated the refresh. `bDenyOverflowApplication` blocks duration/context refresh; `bClearStackOnOverflow` has EditCondition `bDenyOverflowApplication`; accepted stacks follow `StackDurationRefreshPolicy` (`RefreshOnSuccessfulApplication`, `NeverRefresh`, `ExtendDuration`). Rewrote and merged the generic stacking-options line into it (low finding). Source: UGameplayEffect and EGameplayEffectStackingDurationPolicy API pages.
- Med, `sequencer-cinematics`: Python spellings now `soft_game_mode_override`, `add_layer_modifier`, `get_layer_modifiers`, `remove_layer_modifier` (Python API pages); `GetOverscannedResolution` labeled C++/BP.
- Med, `ue-release-overview`: `Developer` host type replacement now names both `DeveloperTool` and `UncookedOnly` (EHostType API page).
- Med, README and manifests: the "32 terse skills" count removed per MAINTAINING section 5 step 10. The v1.3.0 log line that called them count-free was corrected.
- Med, `sequencer-cinematics`: view-target line rewritten from "Cameras in Unreal Engine": default `AActor::CalcCamera` returns the first CameraComponent's view when `bFindCameraComponentWhenViewTarget` is true, else actor location and rotation. Astra's "first active" detail was not added: the Epic page says "first CameraComponent" only.
- Low, `animation-systems`: added triggers `AnimNotify`, `branching point`, `animation curves`, `motion warping`.
- Low, `sequencer-cinematics`: removed the "overview page lists only three" remark.

- Low, README skill-list summaries: first rejected under a narrower README rule, then accepted after the coordinator widened it. The one-liners of the 17 skills changed in v1.3.0 now match their content (no counts).

Rejected: none.

YAML check and `claude plugin validate .` pass.

## Astra v1.3.0 round 2

- 0 high, 1 med, 0 low. Accepted: `sequencer-cinematics` default `CalcCamera` fallback is `GetActorEyesViewPoint()` (Pawns return eye height and view rotation), not actor location and rotation. Source: APawn::GetActorEyesViewPoint API page. Fix applied; reference added.

## Astra v1.3.0 round 3

- 0 high, 1 med, 0 low. Accepted: `bDenyOverflowApplication` rejects only an application made at the stack limit; below the limit with `bClearStackOnOverflow` off, remaining stacks still apply (5.9 `FActiveGameplayEffectsContainer::HandleActiveGameplayEffectStackOverflow`, consistent with the UGameplayEffect API page). Line qualified.

## Astra v1.3.0 round 4

- 0 high, 1 med, 0 low. Accepted: per-request `bUseJustInTimeAsyncLoader` also needs `s.StreamableEnableJITAsyncLoading=1` (default 0); `s.StreamableEnableJITAsyncLoadingGlobally=1` is the alternative (5.9 `StreamableManager.cpp`, `FStreamableManager::RequestAsyncLoadInternal`). Line fixed.

## Epic plugin batch (v1.4.0)

Source of leads: github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin (Epic Games, MIT, last commit 2026-10-23). It counts as an official Epic source and is cited by file URL. It may predate 5.9.0, so every used fact was checked against the 5.9 docs (bsk, dev.epicgames.com) and the local 5.9.0 install (plugin source, `.uplugin` files, `Config/*.ini`). Facts were written fresh in our own words. No text was copied.

Method (as v1.3.0):
- Mined 66 claims from the plugin across 4 topics (MCP setup and ops, MCP agent usage, toolset authoring, agent skills and the plugin itself). Each became one closed-book question.
- Claude Opus 5.5 and GPT-6.3 Astra answered blind, with our skills hidden. Graded correct, partial or wrong against the key (strict).
- Candidates: claims where at least one model was partial or wrong.
- Opus: 17 correct, 38 partial, 11 wrong. Astra: 15 correct, 36 partial, 15 wrong.

Counts:
- Tested: 66. Both correct, dropped as trivia: 11. Candidates: 55.
- Used: 37 (new facts, or a stale-source note on a conflict).
- Not added: 18. Proxy details (5): the 5.9.0 launcher build ships no proxy binary. Plugin hook internals (4): trivia. Key stale for 5.9 (2): `ObjectTools` is `EditorToolset.ObjectToolset` (both models gave the 5.9 name); `GetDockedContext` is empty when the assistant is closed or detached, not only when undocked from an asset editor (5.9 `AIAssistantToolset.h`). Low value or already covered (7): zero tools without All Toolsets, `bEnableToolSearch=false` consumer, port-conflict fix, headless test command, `_` helper names, built-in JSON converters, spec test prefix.
- Content lines (`extract_lines.py`): 1285 before, 1317 after. `editor-automation-mcp-python` 66 before; after the split 67 plus 31 in `mcp-toolset-authoring`.

Conflicts with our skill (8) and resolutions:
1. All Toolsets default. Ours right for 5.9.0: `AllToolsets.uplugin` has `EnabledByDefault: true` (since Preview 1 QFE). The Epic plugin's "off" is pre-5.9.0 state. The 5.9 doc's setup steps still say to tick it (harmless). Added: editor-only aggregator; subset = single toolset plugins.
2. Server auto-start. Ours right in the editor: `BaseEditorPerProjectUserSettings.ini` sets `bAutoStartServer=True`, and the 5.9 doc says auto-start is on. The Epic plugin matches the C++ default (false). Added the per-user ini section and keys. The plugin's section `/Script/ModelContextProtocolEngine...` is the pre-5.9 name (redirected in `ConfigRedirects.ini`).
3. Tool-search meta-tools. Ours right: four (`list_toolsets`, `describe_toolsets`, `describe_tools`, `call_tool`) per the 5.9 doc and the `bEnableToolSearch` tooltip. The plugin's three-tool list is stale.
4. C++ toolset UCLASS. Both valid: the 5.9 doc uses `(BlueprintType, Hidden)`, the plugin example `(BlueprintType, MinimalAPI)`; 5.9 engine toolsets use both. One line added (cut in Astra v1.4.0 round 1).
5. Restart after C++ change. Ours right for new UFUNCTIONs (the 5.9 doc says so twice); the plugin is right for function bodies via Live Coding. Clarified in one line.
6. Python reload. Complementary. In-editor: reload the module, then `RefreshTools` (doc). From a shell: Python Remote Execution plus `reload_remote.py <package>` (plugin; script present in 5.9.0). Both added. (First draft also named the `toolset_registry.reload_module` helper; it is in 5.9.0 source only, cut in Astra v1.4.0 round 1.)
7. Batching tool calls in Python. Ours right for 5.9.0: no `ProgrammaticToolset` in the install; `execute_python` with `await call_tool(...)` is the documented path. Note added (cut in Astra v1.4.0 round 1: absence is source-only).
8. ModelContextProtocol default. Ours right: `ModelContextProtocol.uplugin` `EnabledByDefault: true`, and the doc says so. The plugin's "add it to the .uproject" step is harmless. No change.

Other stale plugin facts found in 5.9.0: async C++ tools return a `UAsyncFunctionResult` subclass (the plugin names `UToolCallAsyncResult`); C++ errors use `UE::ToolsetRegistry::RaiseScriptError` (it wraps the `UKismetSystemLibrary` call the plugin shows). Written with the 5.9 names.

Split: `editor-automation-mcp-python` would pass 150 lines. Toolset and agent-skill authoring moved to new `mcp-toolset-authoring`. Routing added in `ue-release-overview` and the README skill list.

Credit: leads and several facts from Epic's Claude Code plugin (Epic Games, MIT). Facts re-verified for 5.9.0 and written fresh.

Version 1.4.0. Skill count 33. REFERENCES.md regenerated. YAML check and `claude plugin validate .` pass (existing warnings: no plugin icon; root CLAUDE.md not loaded as plugin context).

## Astra v1.4.0 round 1

Input: Astra review of v1.4.0 (2 high, 6 med, 3 low, `VERDICT: CHANGES NEEDED`). Each finding was checked with bsk against 5.9 docs and against the local 5.9.0 install.

Accepted:
- High, `editor-automation-mcp-python` security: "localhost only" overstated. Loopback is the default via `[HTTPServer.Listeners] DefaultBindAddress` (`127.0.0.1`); `any` exposes MCP to the network (MCP doc, Limitations). Rewritten.
- High, `mcp-toolset-authoring` and security: tools registered with `IModelContextProtocolModule::AddTool()` also run in cooked builds and list in full (MCP doc, Register Tools Directly). Runtime lines and the Shipping audit now cover them.
- Med, instance check: `os.getpid()` against `processId` proves nothing if the session reached the wrong editor. Now: compare the metadata with an independently known project folder or PID. Rewritten in our own words.
- Med, reload: the docs give only "reload the module, then `RefreshTools`". The `toolset_registry.reload_module` helper is in 5.9.0 source only: cut. Review-log conflict 6 corrected.
- Med, C++ sync errors: `UE::ToolsetRegistry::RaiseScriptError` has no doc page: cut. Checking the plugin's alternative found a further error: the 5.9 `UKismetSystemLibrary::RaiseScriptError` API page and header take the message only, so the plugin's `EScriptExceptionType` call does not compile. Line now uses the documented one-argument form.
- Med, unsourced build details: cut the base-ini/C++-default line, the launcher proxy inventory line and the `ProgrammaticToolset` absence line. Local evidence stays here: `BaseEditorPerProjectUserSettings.ini` sets `bAutoStartServer=True` over a C++ default of false; `Extras/Proxy` holds only `.tps` files; no `ProgrammaticToolset` in the 5.9.0 install. Added the UModelContextProtocolSettings API page (Config=EditorPerProjectUserSettings, the three keys, module `ModelContextProtocol`), which backs the ini line.
- Med, Live Coding: added the ULiveCodingToolset API page (`CompileLiveCoding` returns `UAsyncFunctionResultString`; `IsLiveCodingReady`, `EnableLiveCoding`).
- Med, client config: only the entry name `unreal-mcp` is fixed; `"type": "http"` now applies to `.mcp.json` only.
- Low: cut the `MinimalAPI` alternative and the `UToolCallAsyncResult` note (absence is source-only). Condensed the toolset docstring line in our own words. Agent skill choice now lists all three forms (Markdown, Python, UAsset).

Rejected:
- Low, part: keep the "new UFUNCTION needs restart; Epic's plugin says no restart" note and the setup note on the plugin's stale defaults. Epic's plugin is in the official Claude Code marketplace. An agent can load it next to ours, so the conflict must be settled where the agent reads it. Both notes are backed by the 5.9 MCP doc and the settings API page.

YAML check and `claude plugin validate .` pass (same two existing warnings).

## JetBrains Rider skills batch (v1.4.1)

Source of leads: github.com/JetBrains/rider-skills (JetBrains, Apache-2.0), skills `ue-code-authoring`, `ue-live-debugging` and `ue-test-authoring`. Third-party, not an Epic source. Only facts were taken as leads. Every kept fact was re-verified against Epic sources for 5.9 and written fresh in our own words. No text was copied.

UE-only filter: only Unreal Engine facts were mined. Nothing about Rider, JetBrains tools, IDE features, Rider MCP or generic C++/debugging advice was quizzed or added, even where true.

Method (as v1.3.0):
- Mined 40 claims across 3 topics (automation testing 18, C++ runtime 10, debugging and crashes 12). Each became one closed-book question.
- Claude Opus 5.5 and GPT-6.3 Astra answered blind, with our skills hidden. Graded correct, partial or wrong against the key (strict).
- Opus: 36 correct, 3 partial, 1 wrong. Astra: 34 correct, 3 partial, 3 wrong.
- Candidates were checked with bsk against dev.epicgames.com (docs, API reference) and the local 5.9.0 install. Engine source alone was not enough to add a line.

Counts:
- Tested: 40. Both correct, dropped as trivia: 34 (all 10 C++ runtime claims). Candidates: 6.
- Verified against Epic sources: 2. Added: 1 content line (`extract_lines.py`: 1312 before, 1313 after), in `shipping-platform-validation`.
  - CQTest: a latent step cannot queue more latent steps (CQTest doc; `FTestCommandBuilder` destructor `checkf` in 5.9 source). Astra said it can.
- Dropped: 4.
  - Key wrong (2): `Accessed None` logs as `LogScript` Warning, not Error (5.9 `ScriptCore.cpp`; both models said Warning). Windows crash folders hold the minidump, log and `CrashContext.runtime-xml`; `Diagnostics.txt` is written only by the Unix crash path in 5.9 source. The Epic crash reporting page names no files either way.
  - Key unclear (1): "a bare simple automation test's `GetWorld()` is null". `FAutomationTestBase` has no `GetWorld()` in 5.9; Astra's "no built-in GetWorld" is closer. Opus was correct; low value.
  - No Epic page (1): packaged macOS log path `~/Library/Logs/<Project>/`. Only engine source and old forum threads.

Conflicts with our skills (2) and resolutions:
1. CQTest `ASSERT_THAT` inside `.Do()`. Rider says only the lambda returns and later commands still run. Wrong for 5.9: the CQTest doc says no further latent actions run after an assertion fails, but `AFTER_EACH` still runs. In 5.9 source, `FExecute` skips on `HasAnyErrors()` unless it is a teardown command. Ours was right. Both blind models agreed with Epic, so no line added (a refinement line was drafted and cut in Astra v1.4.1 review: fails the aha test).
2. GAS ability cost. Rider advises applying cost as a direct attribute modification instead of a cost GE. That is a workaround for bare test setups, not engine behaviour. The `UGameplayAbility` API (`GetCostGameplayEffect`: "the gameplay effect used to apply cost", `ApplyCost`, `CommitAbilityCost`) and the Gameplay Ability doc back ours. No change.

Credit: leads from JetBrains rider-skills (JetBrains, Apache-2.0). Facts re-verified against Epic sources and written fresh.

Version 1.4.1. Skill count unchanged (33). REFERENCES.md regenerated (no change: the CQTest doc was already cited).

## Astra v1.4.1 review

- 0 high, 1 med. Accepted: the drafted `ASSERT_THAT` builder-lambda line was cut; both blind models already knew it.

## UnrealXu skills batch (v1.4.2)

Source of leads: github.com/UnrealXu/UnrealEngine5-Skills (UnrealXu, MIT), targets UE 5.6-5.8. Third-party, not an Epic source. Only facts were taken as leads. Every kept fact was re-verified against Epic sources for 5.9 and written fresh in our own words. No text was copied.

UE-only filter: only Unreal Engine facts were mined. Nothing about their MCP tools, routers, module CSVs or invented PCG budgets was quizzed or added.

Method (as v1.4.1):
- Mined 23 claims across 3 topics (gameplay/UI/input 6, packaging/perf 5, PCG runtime 12). Each became one closed-book question.
- Claude Opus 5.5 and GPT-6.3 Astra answered blind, with our skills hidden. Graded correct, partial or wrong against the key (strict).
- Opus: 20 correct, 3 partial, 0 wrong. Astra: 19 correct, 4 partial, 0 wrong.
- Candidates were checked with bsk against dev.epicgames.com (docs, API reference, release notes) and the local 5.9 install. Engine source alone was not enough to add a line.

Counts:
- Tested: 23. Both correct, dropped as trivia: 19 (all packaging/perf claims). Candidates: 4.
- Verified against Epic sources: 2. Added: 2 content lines (`extract_lines.py`: 1313 before, 1315 after), both in `pcg-procedural`.
  - 5.8 moved the runtime-gen API to `IPCGGraphExecutionSource`: `RefreshRuntimeGenExecutionSource` / `RefreshAllRuntimeGenExecutionSources` (5.9 API reference, 5.8 release notes). Both models guessed `RefreshRuntimeGenSource`.
  - `DirtyRuntimeGenExecutionSources` defers burst refreshes to the next tick; `GenerationGrid` change type forces full cleanup (5.9 API reference). Both models guessed a wrong name.
- Dropped: 2.
  - Not aha (1): plain `DOREPLIFETIME` RepNotify does not fire on an unchanged value. Astra was partial only for omitting `REPNOTIFY_Always`, which the question did not ask for; Opus correct.
  - Low value (1): shape-grammar `GrammarSelection` replaced only `bGrammarAsAttribute` and `Grammar` (deprecated 5.5). Both models knew `GrammarSelection` and only added a non-existent third deprecated field.

Conflict with our skills (1, soft) and resolution:
1. Zen cooked output store default in 5.8. Theirs: on by default for all projects. Ours: default for new projects only. The 5.8 release notes say it is enabled by default, and existing projects that disabled Zen store in Project Settings stay off until re-enabled. Neither side was exact. Reworded `cooking-packaging-zen` and `ue-release-overview` to the release-note wording; no lines added.

Credit: leads from UnrealXu/UnrealEngine5-Skills (UnrealXu, MIT). Facts re-verified against Epic sources and written fresh.

Version 1.4.2. Skill count unchanged (33). REFERENCES.md regenerated (2 UPCGSubsystem API pages added).

## Astra v1.4.2 review

- CONVERGED, 1 low applied: `GenerationGrid` cleanup also covers local execution sources (UPCGSubsystem::RefreshRuntimeGenExecutionSource API page).
