---
name: memory-asset-streaming
description: "Memory budgets and asset streaming in UE 5.9 - texture streaming pool, virtual texture pools, soft vs hard references, async loading, Asset Manager bundles, garbage collection hitches, LLM, OOM triage, transition memory peaks. Load for \"texture streaming pool over budget\", \"VT pool oversubscribed\", \"blurry textures\", \"OOM\", \"out of memory\", \"hard reference\", \"TSoftObjectPtr\", \"async load\", \"StreamableManager\", \"Asset Manager\", \"Primary Asset\", \"asset bundle\", \"GC hitch\", \"garbage collection\", \"incremental GC\", \"LLM\", \"memory leak\", \"level streaming hitch\", \"stat streaming\", \"NonStreaming Mips\", \"VT residency\", \"transition memory peak\"."
---

# Memory and Asset Streaming (UE 5.9)

Capture tools (Insights memory trace, Memory Leaks query, memreport) live in performance-profiling.
Nanite page streaming lives in nanite-geometry.

## Texture streaming pool
- Streamer computes an ideal mip per texture from bounds, texel size and visibility.
- Over budget: it drops one mip at a time until the plan fits.
- Mips kept first: landscape, forced-load, already-missing textures; then visible mips; then character and small textures.
- Non-visible mips drop least-recently-seen first.
- `STAT STREAMING`: compare Required Pool with Streaming Pool. Required can exceed 100%: content wants more than the pool holds.
- Texture Pool ~= Safety + Temporary + Streaming Pool + NonStreaming Mips fluctuation (up to Safety size).
- Budget oscillation: NonStreaming allocations (RTs, GPU particles, UI) swinging more than the Safety Pool make the streamer cycle textures. Shrink them or raise Safety before raising PoolSize.
- `r.Streaming.PoolSize`: 0 = unlimited. The pool also holds UI, NeverStream and cubemap textures.
- On some platforms the pool also holds non-texture resources.
- Temporary Pool must be at least the size of the largest streamed resource.
- `r.Streaming.LimitPoolSizeToVRAM` caps the pool to available VRAM.
- `r.Streaming.MipBias` has no effect on landscape. It does not limit HLOD. Lightmaps: only the max is limited.
- `r.Streaming.HLODStrategy`: 0 stream all mips; 1 stream only the last mip; 2 never stream HLOD mips.
- `r.Streaming.HiddenPrimitiveScale` scales wanted resolution for occluded components.
- `r.Streaming.FullyLoadUsedTextures` is the alternative to disabling streaming.
- `r.Streaming.UseAllMips` is for promo captures only.
- `r.Streaming.DropMips 1/2` is a debug view only.
- `r.Streaming.NumStaticComponentsProcessedPerFrame` default 50: raise if level-load streaming lags.
- `r.Streaming.CheckBuildStatus` warns in PIE when texture streaming data needs a rebuild.

## Virtual texture pools (SVT, RVT)
- SVT streams only tiles the GPU sees through visible pixels. Mip streaming loads whole mips per visible object.
- Converting a texture to VT invalidates materials that sample it until their sampler type is Virtual.
- Use Convert to Virtual Texture in the Content Browser: it fixes the referencing materials too.
- A texture parameter in a base material fixes the sampler type for all child instances.
- A VT cannot go into a non-Virtual parameter slot.
- Up to 8 VT samples sharing UVs and Sampler Source combine their stacks. Lowest mip is limited by tile size.
- UDIM imports as one VT. Smaller UDIM tiles stretch without extra memory.
- Residency 100% = pool oversubscribed; visible tiles drop.
- `r.VT.Residency.Show 1` graphs residency. `r.VT.Residency.Notify 1` prints oversubscription with any mip bias.
- `r.VT.DumpPoolUsage` lists textures per pool.
- Common oversubscription cause: negative mip bias or explicit mip level on a VT sample node.
- `r.VT.PoolSizeScale` scales pools via scalability. Fixed Pools min/max clamp after the scale.
- Fixed Pools match last to first; first match wins. An entry without a format sets the default pool size.
- `bEnableResidencyMipMapBias` on a pool lowers mips automatically when oversubscribed.
- That bias is global: the max bias of any pool applies to all VT sampling. Find the oversubscribed pool before cutting texture quality.
- Pool Auto Grow in Editor writes Transient Pool entries. Copy them into Fixed Pools to keep them.
- `r.VT.PoolAutoGrow` exists for cooked builds. Size the pools instead of relying on it.
- `stat virtualtexturing`: VT cost in ms and page table counters. `r.VT.Borders 1` draws the tile grid.

## References: hard vs soft
- Hard `UObject*`/`TObjectPtr` property loads its target when the owner loads. Chains can load the whole game at boot.
- Use `TSoftObjectPtr` / `TSoftClassPtr` / `FSoftObjectPath` for content that loads on demand.
- Soft paths survive cooking and redirectors.
- `TSoftObjectPtr.Get()` returns null if the asset is not in memory. It does not load.
- `LoadObject<>()` already does `FindObject` first.
- `ConstructorHelpers` only works in constructors and makes a hard reference.
- Audit with Reference Viewer and Size Map before shipping a character, weapon or level BP.

## Async loading
- `FStreamableManager::RequestAsyncLoad` for gameplay loads. `SynchronousLoad` can stall the game thread.
- Put one `FStreamableManager` in a long-lived singleton. The Asset Manager already contains one.
- Streamable Handles keep loaded objects in memory. Release the handle to let them unload.
- Asset Registry queries metadata of unloaded assets. Mark searchable properties `AssetRegistrySearchable`.
- Asset Registry queries plus loading the results during cook ensure those assets get cooked.

## Asset Manager
- Primary Assets have an `FPrimaryAssetId` via `GetPrimaryAssetId`. Everything else is Secondary.
- Primary Data Asset subclasses are the simple route for Blueprint primary assets.
- Asset Bundles: tag soft properties with `meta=(AssetBundles="UI,Game")`; load a bundle per state.
- Runtime bundles: override `UpdateAssetBundleData` or call `AddDynamicAsset`.
- Asset Manager drives chunk assignment and cook rules. Audit disk and memory with its tools.

## Garbage collection
- Measure GC only in packaged builds. Editor GC is far slower.
- `log LogGarbage Verbose` prints phase times. `obj gc` forces a collection.
- Mark, reachability and gather run in one frame. Purge is time-sliced at 2 ms per frame.
- Loading a new map (not streaming) forces a full purge.
- Settings: Project Settings > Engine > Garbage Collection. Parallel GC, clustering, incremental BeginDestroy.
- Max UObjects in cooked game: keep it as small as the game allows.
- Disregard-for-GC pool settings work only in cooked builds.
- Manual GC only where a spike is tolerable: loading screens, or before a big allocation that OOMs otherwise.
- Pool frequently spawned actors (projectiles). Pooling actors pays more than pooling components or structs.

### Incremental reachability (Experimental)
- `gc.AllowIncrementalReachability=1`, `gc.AllowIncrementalGather=1`, `gc.IncrementalReachabilityTimeLimit=0.002`.
- Requires `TObjectPtr` for every UPROPERTY. Raw pointers miss the write barrier; objects get freed early.
- Not fully thread safe. Epic recommends single-threaded builds only, e.g. dedicated servers.
- Stress test with `gc.DelayReachabilityIteration` and `gc.VerifyNoUnreachableObjects 1`.

### World Partition streaming GC
- `wp.Runtime.LevelStreamingContinuouslyIncrementalGCWhileLevelsPendingPurgeForWP` default 64 streamed-out levels before GC.
- Lower it to collect smaller batches and avoid one huge GC hitch.
- Game-thread streaming budgets: `s.AsyncLoadingTimeLimit`, `s.LevelStreamingActorsUpdateTimeLimit`.
- `s.LevelStreamingComponentsRegistrationGranularity` default 10: one heavy component can still hitch.
- `p.Chaos.AsyncPhysicsStateTask.TimeBudgetMS` default 0 = no limit. The guide suggests 3-5 ms.

## LLM (Low-Level Memory Tracker)
- Run with `-llm`; `-trace=memory` enables it too. Without the flag LLM shuts down with no overhead.
- `stat LLM`, `stat LLMFULL` in game. `-LLMCSV` writes to `Saved/Profiling/LLM/`.
- Compiled out in Test and Shipping. `ALLOW_LOW_LEVEL_MEM_TRACKER_IN_TEST` enables it in Test.
- Overhead can be 100 MB or more. Use large-memory mode on dev kits.
- Custom tags: `LLM_DECLARE_TAG`, `LLM_DEFINE_TAG`, `LLM_SCOPE_BYTAG`. Use `_` not `/` in define names.
- Stat-based scope macros such as `LLM_SCOPED_TAG_WITH_STAT` are deprecated.
- Tag Sets (`LLM_ALLOW_ASSETS_TAGS`) add memory and CPU overhead.

## Budgets and transition peaks
- Engineering workflow (not from Epic docs): record usable RAM/VRAM (or unified) budget per target.
- Capture worst transitions: traversal, fast travel, respawn, cinematics. Peaks include old+new residency overlap, temp allocations, delayed purge.
- Memory Insights: query with timestamps A and B; group by LLM tag or callstack to read the B - A delta.
- Gate transition peaks against measured headroom, not steady state.

## OOM triage
1. Read the crash log for the allocating tag and the platform's real free memory.
2. Capture LLM CSV over the session. Find the tag that grows.
3. Textures: `STAT STREAMING`, VT residency, `r.VT.DumpPoolUsage`.
4. UObjects: Memory Insights leak query across a load/unload loop.
5. Hard-reference chains: Size Map on the offending map or BP.
6. Fix content or budget first. Raise pools only with measured headroom.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-overview-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-configuration-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-streaming-metrics-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/streaming-virtual-texturing-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-texture-memory-pools-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/referencing-assets-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/asynchronous-asset-loading-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/asset-management-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/garbage-collection-settings-in-the-unreal-engine-project-settings
- https://dev.epicgames.com/documentation/en-us/unreal-engine/incremental-garbage-collection-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/common-memory-and-cpu-performance-considerations-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-the-low-level-memory-tracker-in-unreal-engine
- https://dev.epicgames.com/community/learning/knowledge-base/xaY1/unreal-engine-primer-debugging-garbage-collection-performance
- https://dev.epicgames.com/community/learning/tutorials/qpll/unreal-engine-level-streaming-hitching-guide
- https://dev.epicgames.com/community/learning/tutorials/opWW/unreal-engine-profiling-game-memory-and-performance
- https://dev.epicgames.com/documentation/en-us/unreal-engine/memory-insights-in-unreal-engine
