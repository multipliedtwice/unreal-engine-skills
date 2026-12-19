---
name: shader-compilation-pso
description: "Shader compilation, permutation control and PSO hitch prevention in UE 5.9 - PSO precaching, bundled PSO caches, DirectX Advanced Shader Delivery (SODB), .Supported cvars, UBA shader distribution, validation and first-launch testing. Load for \"PSO\", \"shader hitch\", \"stutter\", \"shader compile\", \"permutation\", \"ShaderPipelineCache\", \"precache\", \"Advanced Shader Delivery\", \"SODB\"."
---

# Shader compilation and PSOs (UE 5.9)

## Decision rule
- Add bundled cache if `stat PSOPrecache` still shows misses, or if you ship ASD.
- Add ASD for Windows D3D12 SM6 Microsoft Store builds. Epic Games Store support planned early 2027.
- Fixed-hardware consoles: follow platform docs; higher-level PSO cache usually not needed.

## PSO precaching
- `r.PSOPrecaching` on. `r.PSOPrecache.Components` on. `r.PSOPrecache.GlobalShaders` on.
- Post-process passes were not precached (Epic staff, 2025). Validate on your 5.9 build. Options: bundled cache, or `r.PSOPrecache.GlobalShaders=2` (all global PSOs at startup; long first launch).
- `r.PSOPrecache.Resources` off by default (mesh-level, may have wrong render state).
- `r.PSOPrecache.ProxyCreationDelayStrategy` 0 = skip draw; 1 = default material until ready.
- Landscape does not support delayed proxy. Expect pop/hitch if loading screen ends early.
- Hitches from slow driver-cache reads: `r.PSOPrecache.KeepInMemoryUntilUsed=2` + tune `r.PSOPrecache.KeepInMemoryGraphicsMaxNum` / `...ComputeMaxNum` (Epic staff). Costs memory.
- `D3D12.PSOPrecache.KeepLowLevel`, `D3D12.PSO.KeepUsedPSOsInLowLevelCache`: debug only (large memory).
- Thread pool: `r.pso.PrecompileThreadPoolPercentOfHardwareThreads` default 75. Min 2.
- Each PSO compile thread can use up to 2 GB. Cap `r.pso.PrecompileThreadPoolSizeMax` on many-core low-RAM PCs.
- Custom component: override `CollectPSOPrecacheData`. Custom vertex factory: `EVertexFactoryFlags::SupportsPSOPrecaching`.
- Custom mesh pass: implement `CollectPSOInitializers`. Non-mesh-pass shaders: `IPSOCollector`.

## Validation
- `r.PSOPrecache.Validation=1`: light stats, OK in shipped titles. `=2`: logs every miss.
- `stat PSOPrecache`: Missed, Too late, Untracked, Hit. Packaged (non-editor) builds only; needs Validation on.
- Untracked causes: validation off, global material, unsupported vertex factory or mesh pass. Shipping reports them as Missed. Cover with a bundled cache.
- Keep `r.SkipDrawOnPSOPrecaching=0`: skipping at command-list level can render partial passes (Epic quote via Tom Looman).
- Insights: add timers PSOPrecache: Missed / Too Late to frame track.
- Debug: break in `LogPSOMissInfo`. Narrow with `r.PSOPrecache.BreakOnMaterialName`, `BreakOnPassName`, `BreakOnShaderHash`.
- Test first launch with `-clearPSODriverCache` on every smoothness run. Driver cache masks hitches.
- Many-core dev PCs: test with `-corelimit=8` and `-processaffinity=8`.

## Bundled PSO cache
- Prereqs: `[DevOptions.Shaders] NeedsShaderStableKeys=true` (prefer `<Platform>Engine.ini`) and `bSharedMaterialNativeLibraries=True` in packaging settings.
- Enable `r.ShaderPipelineCache.Enabled=1`. Run packaged build with `-logPSO`.
- Copy `.shk` from `Saved/Cooked/<Platform>/<Project>/Metadata/PipelineCaches`.
- `.spc` (from `ShaderPipelineCacheTools expand`) name must contain exact project name and shader format (e.g. `PCD3D_SM6`).
- Put `.spc` in `Build/<Platform>/PipelineCaches`. Recook.
- Verify cook log "Wrote N binary PSOs": graphics count must be > 0.
- Compute PSOs added at cook automatically (`r.ShaderPipelineCacheTools.IncludeComputePSODuringCook`).
- `r.ShaderPipelineCache.ExcludePrecachePSO=1`: bundle holds only PSOs precaching misses. Before 5.8 it also dropped TooLate PSOs (Epic staff).

## Advanced Shader Delivery (DirectX ASD)
- ASDTool needs source engine: `Engine\Build\BatchFiles\Build.bat ASDTool Win64 Development`.
- Needs `bShareMaterialShaderCode=True` (default) so cook writes `.ushaderbytecode`.
- `ASDTool.exe generatesodb -ShaderCodeDir= -OutputDir= -Name= -ExeFilename= -Engine= -AllCompute -BundleDir=`.
- `-Engine` uses major.minor only (e.g. `UnrealEngine5.8`). `-ExeFilename` must match shipped exe.
- Graphics PSOs enter SODB only through a PSO cache. Cache quality = ASD coverage.
- Available since 5.8.4 hotfix. Submit SODB to the Microsoft Store; Epic Games Store support planned early 2027 (Microsoft).
- Player drivers (Microsoft, Nov 2026; recheck before submit): NVIDIA RTX 621.01+, AMD RDNA1-4 Adrenalin 26.6.1+, Intel Arc B / Core Ultra 2-3 32.0.101.9150+, Snapdragon X2 2026.08.3+.

## Permutation control
- Each used static switch combo, usage flag and quality level = more shaders. Cut at the source.
- 5.7: asset registry tag finds material instances causing permutations.
- 5.8: Mask node tooltips show which choices create permutations.
- 5.9: legacy RT AO/translucency/skylight compile only when their `r.RayTracing.*.Supported` cvar is set. Set `r.RayTracing.Shadows.Supported` off to drop legacy RT shadow raygen shaders.
- 5.9: DXC/ShaderConductor versioned by toolchain. Shader cache shareable across hosts.
- UBA distributes shader jobs (macOS/Linux hosts since 5.6).

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/optimizing-rendering-with-pso-caches-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/manually-creating-bundled-pso-caches-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/generating-a-state-object-database-for-advanced-shader-delivery
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes?application_version=5.6
- https://forums.unrealengine.com/t/ue-5-7-3-d3d12-sm6-pso-cache-pipeline-compute-pso-bundling-and-late-pso-hitches-on-pc/2745197
- https://forums.unrealengine.com/t/pso-precaching-misses/2686523
- https://developer.microsoft.com/en-us/games/articles/2026/11/advanced-shader-delivery-support-is-available-in-unreal-engine-5-8-4/
- https://devblogs.microsoft.com/directx/advanced-shader-delivery-is-available-now-across-hardware/
- https://tomlooman.com/unreal-engine-psocaching/
