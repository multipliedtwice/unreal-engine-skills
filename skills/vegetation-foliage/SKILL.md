---
name: vegetation-foliage
description: "Forests and foliage in UE 5.9 - Nanite Foliage (Assemblies, Voxels, Skinning), Dynamic Wind force-based simulation, Procedural Vegetation Editor (PVE), WPO vs skinning, foliage performance and scatter choices. Load for \"foliage\", \"trees\", \"forest\", \"grass\", \"Nanite Foliage\", \"Nanite Assemblies\", \"voxels\", \"Dynamic Wind\", \"PVE\", \"Procedural Vegetation Editor\", \"wind\"."
---

# Vegetation and foliage (UE 5.9)

## Status
- Nanite Foliage: Experimental (5.7+). Use caution shipping it.
- Dynamic Wind plugin: Experimental. 5.9 adds force-based simulation as default mode.
- PVE plugin: Experimental. 5.7 assets do not open in 5.8+.
- All three off by default. Enable per project, restart editor.

## Why Nanite Foliage
- WPO wind forces per-vertex work, loose cluster bounds, programmable raster bins per material.
- Many WPO materials = many raster bins = GPU cost. VSM invalidates with WPO motion.
- Nanite Skinning (bone-driven wind) keeps tight bounds and fixed-function raster.
- Project Settings > Rendering > Nanite Foliage (sets `r.Nanite.Foliage`). Restart.

## Nanite Assemblies
- Parts (branches, fronds) micro-instanced on a base mesh (trunk). Static or skeletal base.
- Far away, parts merge into base: no per-instance data in part materials.
- Skeletal assemblies: parts bound to bones, animate rigidly in bind pose. Part vertices not skinned.
- One level only: no assemblies of assemblies.
- Parts not shared across assemblies: each assembly stores its own part copy.
- Author via USD (`NaniteAssemblyRootAPI`, `NaniteAssemblyExternalRefAPI`, `NaniteAssemblySkelBindingAPI`) or PVE.
- Skeletal assembly USD: root prim with `NaniteAssemblyRootAPI` (meshType skeletalMesh) + trunk SkelRoot/Skeleton; branch PointInstancer with `NaniteAssemblySkelBindingAPI` (bindJoints/weights). Schemas: USDCore `schema.usda`.
- SpeedTree exports bake leaves/twigs into geometry: unusable as assemblies. Custom XML-to-USD or importer needed (CDPR did this for Witcher 4 demo).
- Editor build API: Nanite Assembly Editor Utilities plugin (`UNaniteAssemblyStaticMeshBuilder`, `UNaniteAssemblySkeletalMeshBuilder`).
- 5.9: warning when max visible assembly parts exceeded.

## Nanite Voxels
- Distant aggregate geometry (leaves, needles) becomes near-pixel voxels; keeps silhouette and animation.
- Mesh Nanite settings: Shape Preservation = Voxelize.
- Leave other voxel sub-settings default. Epic says some are unfinished.
- Voxel clusters rasterized separately, front to back.

## Nanite Skinning cost rules
- Disable animation at distance for VSM performance.
- Component Animation Min Screen Size: global default 0.1 (`r.Skinning.DefaultAnimationMinScreenSize`).
- Disabled instances render in bind pose as static.

## Dynamic Wind
- Needs SM6 and Nanite Foliage. Below SM6 plants do not move. Disabled on ES3.1 (5.9).
- Without Nanite Foliage, PVE assemblies fall back to non-Nanite and wind skips them.
- `DynamicWind.Mode` 1 (default) = force-based per-plant sim; 0 = cheap stateless parametric for low-end.
- Force mode: explosions, push capsules, events (Friedlander/Pulse/Burst), up to 4 external velocity volumes.
- Per-mesh cap on individually simulated instances overrides project default 256.
- Wind data from USD (Interchange, Dynamic Wind schema) or JSON import. Pre-setup meshes: import again, not reimport.
- Drive weather from BP: Dynamic Wind subsystem > Update Wind Parameters.
- Debug: `DynamicWind.Debug.Bone.Enable`, `DynamicWind.Flutter.DebugIsolate`, `DynamicWind.OverrideSpeed`.
- Enabling PVE enables Dynamic Wind (brings Interchange/USD plugins).

## Procedural Vegetation Editor
- PCG-based graph in editor. Output: Nanite Foliage asset (assemblies, skinning, voxels).
- 5.8: Growth node (grow without imported recipes), seed generation, skeleton extraction from mesh/image.
- 5.8: grafting, object avoidance/carving, trunk material compositor.
- Only exported assets go in the world. Never place graph output directly.
- Grower foliage in viewport = low-poly proxies, never exported.

## Scatter choice
- Hand-placed / small sets: Foliage tool (ISM/HISM).
- Large procedural worlds: PCG partitioned + HiGen + runtime generation. See pcg-procedural skill.
- Dense ground cover: landscape grass or PCG GPU scatter (5.8 perf parity). GPU instances not saved, no HLOD.
- Actor Foliage costs the same as normal actors. Use Static Mesh foliage types for density.
- Landscape grass works only on Landscape actors.
- Non-Nanite foliage: End Cull Distance pops whole clusters. Add Start Cull Distance + `PerInstanceFadeAmount` in the material.
- Nanite foliage ignores cull distance and instance fading.
- Scalability: Enable Density Scaling per foliage type, then `foliage.DensityScale` at runtime.
- Density Scaling only on cosmetic, collision-free meshes (grass). Epic: disable for anything important (trees, cover, blockers).
- Test lowest Foliage quality for invisible blockers, missing cover and nav mismatch.
- Trees in HLOD: Instancing layer type. See world-partition-streaming skill.
- Thin foliage shimmer: TSR thin geometry detection auto-on with Nanite Foliage. See tsr-upscaling-post.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/foliage-mode-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-foliage
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-assemblies
- https://dev.epicgames.com/documentation/en-us/unreal-engine/dynamic-wind-for-nanite-foliage-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/procedural-vegetation-editor-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://forums.unrealengine.com/t/required-structure-for-skeletal-mesh-nanite-assembly-using-usd-and-the-future-roadmap-for-nanite-foliage/2701126
- https://dev.epicgames.com/documentation/en-us/unreal-engine/open-world-tools-property-reference-in-unreal-engine
