---
name: metahuman-characters
description: "MetaHumans in UE 5.9 production - in-engine MetaHuman Creator, Mesh to MetaHuman, unbaked textures, LODSync and groom LODs, platform specs, required skinning cvars, MetaHuman Crowds (Mass), MetaHuman Animator automation and markerless mocap. Load for \"MetaHuman\", \"MHC\", \"Mesh to MetaHuman\", \"groom\", \"hair strands\", \"LODSync\", \"RigLogic\", \"DNA\", \"MetaHuman Animator\", \"Live Link Face\", \"MetaHuman crowd\"."
---

# MetaHuman characters (UE 5.9)

## Status
- MetaHuman Creator runs inside Unreal Editor. Migrate web-app characters with the migration guide. Linux/macOS since 5.7.
- 5.7: Python/Blueprint API automates nearly all edit and assembly operations.
- 5.8: Mesh to MetaHuman conforms head + body from any topology in one step. Humanoid only; output takes MetaHuman topology/rig.
- 5.8: unbaked textures/materials as overrides; custom lighting scenes in Creator; Lumen in Creator viewport.
- 5.8: MetaHuman Crowd plugin (Experimental), Mass-based.
- 5.9: every MetaHuman Animator stage scriptable by Python or AI agents (ingest, solve, export).
- 5.9: agents/Python edit MetaHuman Collections and Instances live in editor; edits visible before save.
- 5.9: Markerless Motion Capture (Fab plugin) Beta: one performer, static camera, Windows only.
- 5.9 markerless: tilt correction on by default (mono); SMPL-FN skeleton; default retargeter `RTG_SMPLFN_MH`.
- 5.8: MetaHuman Animator facial on Linux/macOS. Body features Windows only.

## Platform and LOD specs
- PC Epic/Cinematic: ray tracing, strands + cards, LOD0, 8K textures.
- PC Medium and lower: no RT, strands + cards, LOD0, 8K.
- Mac: cards only. iOS/Android: cards, best LOD 3, 2K textures.
- Head LOD0 ~24,000 verts, 669 blendshapes, 713 joints. LOD7 ~130 verts.
- Face and grooms up to 8 LODs; body parts 4 LODs.
- 5.8: DNA LODs and skeletal mesh LODs must map 1-to-1 (`FMetaHumanLODProperties.FaceLODs` / `BodyLODs`).

## LODSync
- LODSync component in `BP_<Name>` keeps all parts switching together.
- Num LODs default 8 (-1 = compute). Forced LOD default -1.
- Crowds: avoid Forced LOD 0/1. Strip unused high LODs.
- Sync options: Drive (priority, last = highest), Passive, Disabled. Custom LOD Mapping per component.
- Defaults: Body + Face Drive, others Passive. Epic recommends keeping default sync and mapping.
- Min LOD 1 skips LOD0 (floor only; screen size still switches). Default mapping: sparser mesh, hair cards. Check Custom LOD Mapping per component.
- Adding extra LODs manually is unsupported. Tune existing LOD screen sizes instead.

## Grooms
- Geometry: strands, cards, mesh. Strands are the expensive tier.
- No strands needed: set groom Minimum LOD 3 (best card LOD). Override per platform.
- Hair quality cvars (more GPU time/memory) in `<Platform>Engine.ini`:
  `r.HairStrands.Voxelization.Raymarching.SteppingScale=1` (+ `.Shadow`, `.RayTracing`), `r.HairStrands.Voxelization.Virtual.VoxelWorldSize=0.1`, `r.HairStrands.Voxelization.Virtual.VoxelPageCountPerDim=4`.
- `fx.Niagara.ForceLastTickGroup` avoids hair collision one frame behind physics asset.

## Required project settings
- `r.GPUSkin.Support16BitBoneIndex` True (>256 bones per section).
- `r.GPUSkin.UnlimitedBoneInfluences` (not runtime-changeable).
- `r.SkinCache.CompileShaders` + `r.SkinCache.DefaultBehavior`: MetaHuman meshes opt in to skin cache.
- Mobile: `Compat.MAX_GPUSKIN_BONES=75`. `SkeletalMesh.UseExperimentalChunking` can show neck/torso seams.
- 8K textures: cap with TextureLODGroups in device profiles; mobile uses MaxLODSize.
- Plugins: Groom, RigLogic, Live Link, Live Link Control Rig, Control Rig.
- Cooked DNA Asset serializes minimal RigLogic state; no extra init copies at runtime.

## MetaHuman Crowds (Experimental)
- Pipeline builds optimized assets, spawns via Mass Spawner, manages LOD and animation.
- Crowd hair = card skeletal meshes. No strands, no hair physics.
- High LODs stripped. Adjust retained LOD indices in Collection build settings for close crowds.
- Far characters: Instanced Skinned Mesh. No post-process AnimBP, no correctives.
- Near/far swap between actors and instanced meshes by camera distance. Far anim via UAF or simple sequences.
- Pair with Mass Characters (5.9) for replicated crowds.

## References
- https://dev.epicgames.com/documentation/en-us/metahuman/platform-support-and-lod-specifications-for-metahumans
- https://dev.epicgames.com/documentation/en-us/metahuman/controlling-metahuman-levels-of-detail-lods-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/metahuman/lodsync-component-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/metahuman/requirements-and-configuration-settings-for-metahumans-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/metahuman/performance-and-scalability-settings-for-metahumans
- https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-crowds-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://forums.unrealengine.com/t/metahuman-5-9-released/2880278
