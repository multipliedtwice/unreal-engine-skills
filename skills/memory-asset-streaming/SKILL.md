---
name: memory-asset-streaming
description: "Memory budgets and asset streaming in UE 5.9 - texture streaming pool, virtual texture pools, soft vs hard references, async loading, Asset Manager bundles, garbage collection hitches, LLM, OOM triage, transition memory peaks. Load for \"texture streaming pool over budget\", \"VT pool oversubscribed\", \"blurry textures\", \"OOM\", \"out of memory\", \"hard reference\", \"TSoftObjectPtr\", \"async load\", \"StreamableManager\", \"Asset Manager\", \"Primary Asset\", \"asset bundle\", \"GC hitch\", \"garbage collection\", \"incremental GC\", \"LLM\", \"memory leak\", \"level streaming hitch\", \"stat streaming\", \"NonStreaming Mips\", \"VT residency\", \"transition memory peak\"."
---

# Memory and Asset Streaming (UE 5.9)

Capture tools (Insights memory trace, Memory Leaks query, memreport) live in performance-profiling.
Nanite page streaming lives in nanite-geometry.

## Texture streaming pool
- Over budget: streamer drops one mip at a time until the plan fits.
- Mips kept first: landscape, forced-load, already-missing textures; then visible mips; then character and small textures.
- Non-visible mips drop least-recently-seen first.
- Texture Pool ~= Safety + Temporary + Streaming Pool + NonStreaming Mips fluctuation (up to Safety size).
- Budget oscillation: NonStreaming allocations (RTs, GPU particles, UI) swinging more than the Safety Pool make the streamer cycle textures. Shrink them or raise Safety before raising PoolSize.
- `r.Streaming.PoolSize`: 0 = unlimited. The pool also holds UI, NeverStream and cubemap textures.
- Temporary Pool must be at least the size of the largest streamed resource.
- `r.Streaming.MipBias` has no effect on landscape. It does not limit HLOD. Lightmaps: only the max is limited.
- `r.Streaming.HLODStrategy`: 0 stream all mips; 1 stream only the last mip; 2 never stream HLOD mips.
- `r.Streaming.UseAllMips` is for promo captures only.

## Virtual texture pools (SVT, RVT)
- SVT streams only tiles the GPU sees through visible pixels. Mip streaming loads whole mips per visible object.
- Converting a texture to VT invalidates materials that sample it until their sampler type is Virtual.
- Up to 8 VT samples sharing UVs and Sampler Source combine their stacks. Lowest mip is limited by tile size.
- UDIM imports as one VT. Smaller UDIM tiles stretch without extra memory.
- Residency 100% = pool oversubscribed; visible tiles drop.
- `r.VT.DumpPoolUsage` lists textures per pool.
- Common oversubscription cause: negative mip bias or explicit mip level on a VT sample node.
- That bias is global: the max bias of any pool applies to all VT sampling. Find the oversubscribed pool before cutting texture quality.
- Fixed Pools match last to first; first match wins. An entry without a format sets the default pool size.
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

## Async loading and Asset Manager
- Asset Registry queries plus loading the results during cook ensure those assets get cooked.
- Runtime bundles: override `UpdateAssetBundleData` or call `AddDynamicAsset`.
- 5.8 JIT async loading for streamable handles is opt-in: `UE_ENABLE_STREAMABLE_JIT_ASYNC_LOADING=1`, plus either `s.StreamableEnableJITAsyncLoading=1` with per-request `bUseJustInTimeAsyncLoader=true`, or `s.StreamableEnableJITAsyncLoadingGlobally=1`. Both cvars default 0: the per-request flag alone does nothing.

## Garbage collection
- `log LogGarbage Verbose` prints phase times. `obj gc` forces a collection.
- Mark, reachability and gather run in one frame. Purge is time-sliced at 2 ms per frame.
- Manual GC only where a spike is tolerable: loading screens, or before a big allocation that OOMs otherwise.

### Incremental reachability (Experimental)
- `gc.AllowIncrementalReachability=1`, `gc.AllowIncrementalGather=1`, `gc.IncrementalReachabilityTimeLimit=0.002`.
- Requires `TObjectPtr` for every UPROPERTY. Raw pointers miss the write barrier; objects get freed early.
- Not fully thread safe. Epic recommends single-threaded builds only, e.g. dedicated servers.
- Stress test with `gc.DelayReachabilityIteration` and `gc.VerifyNoUnreachableObjects 1`.

### World Partition streaming GC
- `wp.Runtime.LevelStreamingContinuouslyIncrementalGCWhileLevelsPendingPurgeForWP` default 64 streamed-out levels before GC.
- Game-thread streaming budgets: `s.AsyncLoadingTimeLimit`, `s.LevelStreamingActorsUpdateTimeLimit`.
- `p.Chaos.AsyncPhysicsStateTask.TimeBudgetMS` default 0 = no limit. The guide suggests 3-5 ms.

## LLM (Low-Level Memory Tracker)
- Run with `-llm`; `-trace=memory` enables it too. Without the flag LLM shuts down with no overhead.
- Compiled out in Test and Shipping. `ALLOW_LOW_LEVEL_MEM_TRACKER_IN_TEST` enables it in Test.
- Overhead can be 100 MB or more. Use large-memory mode on dev kits.
- Custom tags: `LLM_DECLARE_TAG`, `LLM_DEFINE_TAG`, `LLM_SCOPE_BYTAG`. Use `_` not `/` in define names.

## Budgets and transition peaks
- Engineering workflow (not from Epic docs): record usable RAM/VRAM (or unified) budget per target.
- Capture worst transitions: traversal, fast travel, respawn, cinematics. Peaks include old+new residency overlap, temp allocations, delayed purge.
- Memory Insights: query with timestamps A and B; group by LLM tag or callstack to read the B - A delta.
- Windows default allocator is MallocBinned3 since 5.8 (was Binned2).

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
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
