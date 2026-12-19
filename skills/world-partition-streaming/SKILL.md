---
name: world-partition-streaming
description: "Open-world layout and streaming in UE 5.9 - World Partition Runtime Hash Set, cell size and loading range, streaming sources, Data Layers, HLOD layers and rebuild policies, One File Per Actor, Level Instances, Fast Geometry Streaming, runtime cell transformers, streaming hitch cvars. Load for \"World Partition\", \"level streaming\", \"streaming source\", \"World Partition cell\", \"Runtime Hash Set\", \"Spatial Hash\", \"streaming hitch\", \"HLOD\", \"Data Layer\", \"OFPA\", \"level instance\", \"open world\", \"FastGeo\", \"loading range\"."
---

# World Partition and streaming (UE 5.9)

## Setup facts
- New streamed worlds use World Partition Runtime Hash Set. Legacy Runtime Spatial Hash still selectable.
- Default partition: Loose Hierarchical Grid, cell 12,800 cm, loading range 25,600 cm, Is 2D on.
- Turn off Is 2D for vertical/3D worlds (cities, space).
- Small levels: WP adds cost. Do not enable streaming where not needed.
- Streaming warning appears past `wp.Editor.WorldExtentToEnableStreaming` (400,000 cm).
- Convert: Tools > Convert Level or `-run=WorldPartitionConvertCommandlet Map.umap -AllowCommandletRendering`.
- OFPA on by default with WP. Each actor saved in its own file with an encoded name.

## Actor rules
- Hard actor references bundle actors into one load. They also block cell transformers. Prefer soft references.
- Level Blueprint references make actors Always Loaded. Use Blueprint classes.
- Blueprint actors with logic are excluded from cell transformers.
- Is Spatially Loaded off: ignores streaming sources, but Runtime Data Layers still gate it. Keep persistent managers out of unloadable layers. Budget always-loaded memory.
- Runtime Grid names a partition; `PartitionName:HLODLayerName` targets an HLOD partition.
- Partition names cannot be `None` or contain `.` or `:`.
- Legacy Spatial Hash: big or axis-crossing actors get promoted to high cells; top level = always loaded, no HLOD. Fix: `wp.Runtime.RuntimeSpatialHashPlaceSmallActorsUsingLocation` / `...PlacePartitionActorsUsingLocation`; rebuild HLODs.
- Hash Set (loose hierarchical grid) avoids most promotion; those placement cvars do not apply.
- Pre-pack content at grid-cell size (Packed Level Actors, PCG partitioned ISMs). Better than relying on cell transformers.
- Sub-worlds: Level Instance with Level Behavior Standalone pointing at a WP level streams its own content. HLODs without loading (5.6).
- Dedicated server: `wp.Runtime.EnableServerStreaming`, `wp.Runtime.EnableServerStreamingOut`, `wp.Runtime.ServerDisallowStreamingOutDataLayers` (DefaultEngine.ini).
- Static lighting in WP: Allow Static Lighting + `r.AllowStaticLightingInWorldPartitionMaps=1`; bake with the WP Static Lighting builder.
- Physics actors falling through unloaded cells: gate activation on an `FWorldPartitionStreamingQuerySource` + `IsStreamingCompleted` check. Example: `UMassRepresentationSubsystem::IsCollisionLoaded`.

## Streaming sources
- Player controller is a source by default. Follows pawn.
- `wp.Runtime.PlayerController.ForceUsingCameraAsStreamingSource 1` for camera-driven games.
- Blocking sources stall game thread when cells lag. Use only for teleports/cinematics.
- Cell priority per partition; source priority per source. Separate settings.
- `wp.Runtime.MaxLoadingStreamingCells` default 4.

## Data Layers
- Editor Data Layers: organization only. Absent in PIE and cooked builds.
- Runtime Data Layers: Unloaded / Loaded (in memory, hidden, no tick) / Activated.
- Each unique Runtime Data Layer combination on actors in a cell = its own streaming level. Many layers on shared actors multiply levels.
- Each runtime layer gets its own HLODs.
- Multi-layer actors: per-world logic operator Or (default) or And.
- Nested child state = minimum of its state and Runtime ancestors.
- Client Only / Server Only layers cannot be in a hierarchy. Editor layers cannot be children of Runtime layers.
- External Data Layers: owned by Game Feature Plugins. Always root, Activated by default. Need Experimental editor pref.
- Private Data Layers: per-world, simplest Level Instance actor filters.

## HLOD
- Layer types: Instancing, Merged Mesh, Simplified Mesh, Approximated Mesh, Custom Builder, Custom HLOD Actor.
- Instancing: best for foliage/imposters and Nanite meshes (keep full quality).
- Instancing Disallow Nanite: needed to use last LOD of a Nanite mesh (Nanite ignores forced LOD).
- Parent layer cannot be Instancing or a non-material-merging Merged Mesh.
- Hash Set: each HLOD setup doubles cell size and loading range by default.
- 5.7: Custom HLOD actors (hand-made proxies). Standalone HLODs for repeated sub-WP levels.
- 5.8: HLOD rebuild policies: hash compare or SSIM image compare (perceptual diff). Skips useless rebuilds.
- 5.8: Build HLOD for selection / selected region. Compare HLOD vs Source wipe tool.
- 5.8: `bForceRayTracingFarField` on HLOD layer: spatially loaded last HLOD still feeds RT far field.
- 5.8: per-layer editor loading behavior (Always / Never Loaded).
- Commandlet: `-run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder -AllowCommandletRendering`.
- `-AllowCommandletRendering` needed only for the Build step; `-SetupHLODs`, `-DeleteHLODs`, `-FinalizeHLODs`, `-DumpStats` run without it.
- Farm runs: `-SCCProvider=Perforce -AutoSubmit` (or `-SCCProvider=None`). Builders load region by region where possible.
- Other builders: Navigation, Foliage, Landscape, MiniMap, ResaveActors, RuntimeVirtualTexture, SmartObjectCollection, StaticLighting, PCG.
- Debug: `wp.Runtime.HLOD 0` hides HLODs. `wp.Runtime.HLOD.ForceDisableShadows`.
- Lumen far field uses HLOD1. See lumen-lighting skill.

## Fast Geometry Streaming (Experimental, plugin)
- For immutable static geometry without gameplay. Lighter render/physics registration.
- Enable plugin, add `FastGeoWorldPartitionRuntimeCellTransformer` in World Settings. Applies at PIE and cook.
- Non-destructive: source actors unchanged.
- 5.8: lights, decals, mesh paint supported. Config renamed `DefaultFastGeoStreaming.ini`.
- 5.7: PCG GPU interop: PCG FastGeo Interop plugin + `pcg.RuntimeGeneration.ISM.ComponentlessPrimitives 1`.
- ISM cell transformer: merges eligible static mesh actors into ISMs.
- FastGeo + texture/mesh streaming requires Simple Streamable Asset Manager: `s.StreamableAssets.UseSimpleStreamableAssetManager=True`.
- FastGeo: no static lighting. Dynamic navmesh updates work.
- 5.8 streaming view modes (Texture/Mesh Deficit, Residency) work with legacy streaming and SSAM.

## Streaming hitch tuning (Epic City Sample console values, 5.6)
- `s.LevelStreamingActorsUpdateTimeLimit` 1 ms. `s.UnregisterComponentsTimeLimit` 1 ms.
- `LevelStreaming.MaximumMakingVisibleLevels` 2.
- `s.UseUnifiedTimeBudgetForStreaming 1`: one budget for async loading + level streaming.
- `FastGeo.AsyncRenderStateTask.TimeBudgetMS` 1. `FastGeo.AsyncRenderStateTask.ParallelWorkerCount` 4.
- Experimental async options (test per project):
- `wp.runtime.UpdateStreaming.EnableAsyncUpdate`.
- `p.Chaos.EnableAsyncInitBody` + `LevelStreaming.AllowIncrementalPreRegisterComponents` / `PreUnregisterComponents`.
- `LevelStreaming.AsyncRegisterLevelContext.Enabled`.
- `r.Streaming.AllowParallelRenderAssetStreamingManagerIncrementalUpdate`.

## Debugging
- 5.8: World Partition Insights: per-cell streaming analysis and session playback.
- `wp.Runtime.ToggleDrawRuntimeHash2D`, `wp.Runtime.ToggleDrawStreamingSources`, `wp.Runtime.ToggleDrawStreamingPerfs`.
- `wp.Runtime.DumpStreamingSources`. `wp.Runtime.OverrideRuntimeLoadingRange -grid= -range=` (Hash Set, non-shipping).
- Check For Errors / Repair Errors via World Partition Subsystem (Python/BP). Repairs cannot be undone.
- Minimap builder needs virtual texture support enabled.

## Team workflow
- OFPA: submit actor files from editor View Changelist. Encoded names unreadable in P4V.
- Editor changelist validation only with Perforce.
- Partial submits break worlds (actor files vs level). Validate before submit.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-builder-commandlet-reference
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-hierarchical-level-of-detail-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-data-layers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/one-file-per-actor-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes?application_version=5.6
- https://dev.epicgames.com/community/learning/knowledge-base/kjGB/unreal-engine-tech-note-world-partition-spatially-loaded-actors-are-always-loaded
- https://dev.epicgames.com/community/learning/knowledge-base/4yOE/unreal-engine-world-partition-how-to-handle-actors-falling-through-the-world
- https://dev.epicgames.com/community/learning/knowledge-base/r6wl/unreal-engine-world-building-guide
