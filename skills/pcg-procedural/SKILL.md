---
name: pcg-procedural
description: "Procedural Content Generation (PCG) framework in UE 5.9 - generation modes (partitioned, hierarchical, runtime), GPU execution and Custom HLSL, GPU static mesh spawner, FastGeo interop, World Partition/Data Layer integration, caching, debugging cvars, 5.7-5.9 features. Load for \"PCG\", \"PCG generation\", \"procedural scattering\", \"PCG biome\", \"hierarchical generation\", \"HiGen\", \"runtime generation\", \"PCG graph\", \"Custom HLSL PCG\"."
---

# PCG framework (UE 5.9)

## Status
- Production Ready since 5.7. GPU Static Mesh Spawner path still Experimental.
- 5.7: PCG Editor Mode (draw spline, paint, volume tools; each tool = editable graph).
- 5.7: custom data types, Polygon2D type and operators (union/intersect/offset/clip paths).
- 5.8: manual non-destructive edits (Data Overrides window), complex attributes (arrays/structs/sets/maps).
- 5.8: embedded subgraphs, parameter hierarchy editor, contextual node filtering.
- 5.8: componentless GPU runtime scatter, about Landscape Grass speed (Epic). Benchmark on target.
- 5.9: NavMesh Sampler, Editor Switch node (culls editor-only branches at cook), Execute Python Script overhaul.
- 5.9: Find Closest Point on Spline, Trapezoidal Decomposition, extract Landscape Grass Types node.

## Generation mode choice
- Non-partitioned (default): small areas only. All output in component bounds.
- Hierarchical (HiGen): needs partitioning. Grid Size node before samplers per branch.
- Expensive one-time ops: put on Unbounded grid, then apply Grid Size downstream.
- Large-to-small grid passes replicate parent points in every child cell. Add Cull Points Outside Actor Bounds before spawning.
- Pre-5.5 content: lower Direction Weight in scheduling policy (HiGen exponential change).
- Use Frustum Culling + Generate/Cleanup Bounds Modifiers to avoid visible pop-in.

## Runtime cost control
- Partition actors pooled. Pool exhaustion doubles size: expensive hitch. Set `pcg.RuntimeGeneration.BasePoolSize`.
- `pcg.RuntimeGeneration.FramesBeforeFirstGenerate` (default 0): delay first generation so virtual textures can populate.
- `pcg.RuntimeGeneration.NumGeneratingComponents` caps cells executing at once (GPU dispatch storms skew perf).
- GPU kernel profiling: enable `PCG_GPU_KERNEL_PROFILING` in PCG.Build.cs.
- Runtime graph cache off by default: `pcg.Cache.Runtime.Enabled`, budget `pcg.Cache.Runtime.MemoryBudgetMB`.
- RVT sampling at runtime: `pcg.VirtualTexturePriming.Enable` primes VT before sampling.
- Componentless primitives: PCG FastGeo Interop plugin + `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives 1`.
- Known (Epic staff, 5.8): GPU runtime-generated PCG fully regenerates after resolution changes; GPU resources are transient.
- `GenerateLocal` is not replicated. Networked generation: `Generate(bForce)` (NetMulticast, reliable).
- 5.8 moved runtime-gen API from `UPCGComponent` to `IPCGGraphExecutionSource`: `UPCGSubsystem::RefreshRuntimeGenExecutionSource` / `RefreshAllRuntimeGenExecutionSources`, not `...RuntimeGenComponent`.
- Burst events (viewport resize): `DirtyRuntimeGenExecutionSources` defers to one refresh next tick. `ChangeType` `GenerationGrid` = full cleanup of partition actors and local sources.

## GPU execution
- Custom HLSL node: kernels Point Processor / Point Generator / Custom. Source editor via Window > HLSL Source Editor.
- Debug HLSL: Print Shader Debug Values + `WriteDebugValue`. `pcg.GPU.FuzzMemory` catches uninitialized writes.
- GPU Static Mesh Spawner: Procedurally Instanced SM Component. Instances runtime-only, not saved.
- GPU spawner: no baked lighting, no HLOD, no CPU instance access (collision, queries).

## World Partition integration
- Spawn Actor / Create Target Actor: Data Layer Source Type Self or Data Layer References.
- 5.9: in sub-levels, Editor Mode tools spawn working actor in current level.

## Attributes (non-obvious)
- `$` = static attribute. Swizzle `$Position.ZYX`. Domains: `@Points`, `@ControlPoints`, `@Vertices`, `@Elements`.
- `ToPointData()` is deprecated: use the `...WithContext` variants, preferably `ToBasePointDataWithContext`.
- Geometry Script `ApplyPerlinNoiseToMesh` is 5.6-compatibility only (squared frequency): use `ApplyPerlinNoiseToMesh2`.

## Custom Blueprint elements (5.7+)
- Old PCG Blueprint Elements deprecated in 5.7. Read via PCG Base Point Data; create PCG Point Array Data.
- Point loops are multi-threaded. Input data is const; `PointIndex` only indexes input.
- Range variant processes chunks (default 64 points); return count written. Use range sizes, not data size.
- Declare which point properties/metadata entries get allocated in Class Defaults.

## Debugging
- `pcg.GraphExecution.DebugDrawGeneratedCells 1`.
- Editor: Debug Object, Inspect (A), Debug Display (D), Determinism and Profiling tabs.

## Biome and vegetation
- Biome Core V2 plugin (5.6, Experimental) for rule-based biomes on PCG.
- Procedural Vegetation Editor: see vegetation-foliage skill.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-framework-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-content-generation-overview-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-pcg-generation-modes-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-pcg-with-gpu-processing-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-pcg-with-world-partition-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/pcg-runtime-generation-debugging-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/community/learning/knowledge-base/l574/unreal-engine-pcg-blueprint-elements-in-5-7
- https://forums.unrealengine.com/t/5-8-runtime-generated-pcg-fully-regenerates-on-any-resolution-change-after-a-level-travel/2743126
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/PCG/UPCGComponent/GenerateLocal
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/PCG/UPCGComponent/Generate
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/PCG/UPCGSubsystem/RefreshRuntimeGenExecutionSource
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/PCG/UPCGSubsystem/DirtyRuntimeGenExecutionSources
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/PCGSpatialData?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScript_MeshDeformers?application_version=5.9
