---
name: metahuman-characters
description: "MetaHumans in UE 5.9 production - in-engine MetaHuman Creator, Mesh to MetaHuman, unbaked textures, LODSync and groom LODs, platform specs, required skinning cvars, MetaHuman Crowds (Mass), MetaHuman Animator scripting (audio, depth, mono, export), Live Link neutral capture, Creator Python, groom import/binding/LOD. Also markerless mocap. Load for \"MetaHuman\", \"MHC\", \"Mesh to MetaHuman\", \"groom\", \"hair strands\", \"LODSync\", \"RigLogic\", \"DNA\", \"MetaHuman Animator\", \"Live Link Face\", \"MetaHuman crowd\", \"MetaHuman Animator python\", \"CaptureNeutrals\", \"groom binding\", \"groom LOD\", \"Alembic groom\"."
---

# MetaHuman characters (UE 5.9)

## Status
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
- 5.8: DNA LODs and skeletal mesh LODs must map 1-to-1 (`FMetaHumanLODProperties.FaceLODs` / `BodyLODs`).

## LODSync
- Crowds: avoid Forced LOD 0/1. Strip unused high LODs.
- Sync options: Drive (priority, last = highest), Passive, Disabled. Custom LOD Mapping per component.
- Defaults: Body + Face Drive, others Passive. Epic recommends keeping default sync and mapping.
- Min LOD 1 skips LOD0 (floor only; screen size still switches). Default mapping: sparser mesh, hair cards. Check Custom LOD Mapping per component.
- Adding extra LODs manually is unsupported. Tune existing LOD screen sizes instead.

## Grooms
- No strands needed: set groom Minimum LOD 3 (best card LOD). Override per platform.
- Hair quality cvars (more GPU time/memory) in `<Platform>Engine.ini`:
  `r.HairStrands.Voxelization.Raymarching.SteppingScale=1` (+ `.Shadow`, `.RayTracing`), `r.HairStrands.Voxelization.Virtual.VoxelWorldSize=0.1`, `r.HairStrands.Voxelization.Virtual.VoxelPageCountPerDim=4`.
- `fx.Niagara.ForceLastTickGroup` avoids hair collision one frame behind physics asset.
- `r.HairStrands.LODMode` default 1 = Auto LOD. Per groom set LOD Mode Manual to keep authored LODs, or raise Auto LOD Bias to delay curve reduction.
- Alembic groom attributes must use the `groom_` prefix (`groom_width`, `groom_color`, `groom_id`). Maya width is converted to `groom_width`.
- Groom import options are per-user config (`EditorPerProjectUserSettings`): a teammate's import can differ. Set options explicitly in scripts.
- Binding transfer uses a shared UV mapping between source and target meshes. Matching Section limits it to one section; ~100 RBF interpolation points is enough.
- Python: `GroomBindingAsset.build(completion_delegate)` needs an `OnGroomBindingAssetBuildComplete` delegate.
- Set material usage from C++ with `UMaterial::SetMaterialUsage(EMaterialUsage)`; read with `GetUsageByFlag`.

## MetaHuman Animator scripting (5.9)
- `MetaHumanAnimatorScriptingSubsystem`: `generate_animation_from_audio(audio, params, output_location)` (async), `export_performance_animation_sequence(performance, options)`.
- 5.9 removed the Preview plugins MetaHumanAnimatorToolset, MetaHumanCalibrationProcessingToolset, MetaHumanDepthGeneratorToolset, MetaHumanToolsetCore. Toolsets now ship inside MHA.
- Input types: `DepthFootage` (needs an Identity), `MonoFootage` (footage only), `Audio` (SoundWave only).
- Depth sources: iPhone/iPad TrueDepth (Live Link Face) or a stereo HMC. Stereo only: calibration take, then Generate Depth from the stereo pair + CameraCalibration asset.
- Processing is async. Block with `performance.set_blocking_processing(True)` or chain on `on_processing_finished_dynamic`.
- One performance processes at a time. MHA on Windows needs a DX12 GPU with default RHI DX12.
- Depth `MinDistance` / `MaxDistance` are in cm; depth outside is ignored.
- Mono head limits: `HeadAllowedRotationLeftRight` (yaw), `HeadAllowedRotationUpDown` (pitch), degrees. Frames past them follow `HeadRotationHandler`.
- Audio mood enum: `HAPPINESS`, `SADNESS` (UI labels Happy/Sad).
- `visualization_object` sets the preview; `control_rig_asset_reference` replaces deprecated `ControlRigClass`.
- Export: `target_skeleton_or_skeletal_mesh` sets the target; `show_export_dialog` defaults true (turn off for batch). `enable_head_movement` drives the HeadControlSwitch control.
- 5.7 moved `UMetaHumanCaptureSource`, `UMetaHumanCaptureSourceSync`, `FMetaHumanTakeInfo` to CaptureManager/CaptureManagerDevices (old ones deprecated).
- Play a face animation without dropping the AnimBP: `play_slot_animation_as_dynamic_montage(asset, slot_node_name)`. Needs a matching Slot node in the AnimGraph: montages play only through Slots.

## Live Link (video and Live Link Face)
- Neutral pose: `CaptureNeutrals()`, `CaptureNeutralFrame()`, `CaptureNeutralHeadPose()` on subject settings. No `Calibrate` function exists.
- Head translation and angle are measured from the captured neutral head pose.
- Turn off `head_orientation` / `head_translation` when the head is tracked elsewhere or static.
- Live Link Face source port: 14785.
- Mono pipeline runtime: `nne_backend` selects the NNE runtime (e.g. `NNERuntimeORTCpu`, `NNERuntimeCoreML`).

## MetaHuman Creator Python
- Export needs a rigged character with high-res textures. `request_texture_sources` does nothing while a request is pending.
- `request_auto_rigging(character, params)`: `rig_type` `JOINTS_ONLY` or `JOINTS_AND_BLENDSHAPES`. Call `TryAddObjectToEdit` first.
- Body from DNA as a whole rig sets `fixed_body_type`: fixed, non-editable body. C++ `ResetParametricBody` exists.

## Required project settings
- `r.GPUSkin.UnlimitedBoneInfluences` (not runtime-changeable).
- `r.SkinCache.CompileShaders` + `r.SkinCache.DefaultBehavior`: MetaHuman meshes opt in to skin cache.
- Mobile: `Compat.MAX_GPUSKIN_BONES=75`. `SkeletalMesh.UseExperimentalChunking` can show neck/torso seams.
- 8K textures: cap with TextureLODGroups in device profiles; mobile uses MaxLODSize.
- Plugins: Groom, RigLogic, Live Link, Live Link Control Rig, Control Rig.
- Cooked DNA Asset serializes minimal RigLogic state; no extra init copies at runtime.

## MetaHuman Crowds (Experimental)
- Pipeline builds optimized assets, spawns via Mass Spawner, manages LOD and animation.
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
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-console-variables-reference?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-level-of-detail-for-grooms-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-alembic-for-grooms-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/HairStrandsCore/UGroomImportOptions
- https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-bindings-for-grooms-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GroomBindingAsset?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UMaterial/SetMaterialUsage
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanAnimatorScriptingSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/metahuman/metahuman-5-9-release-notes-in-unreal-engine
- https://dev.epicgames.com/documentation/metahuman/animation-from-depth-data
- https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-slots-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/DataInputType?application_version=5.9
- https://dev.epicgames.com/documentation/metahuman/process-and-export-metahuman-animation-with-blueprints-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/metahuman/generate-depth?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanPerformance?application_version=5.9
- https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MetaHumanPerformance/UMetaHumanPerformance?lang=en-US
- https://dev.epicgames.com/documentation/metahuman/metahuman-hardware-requirements-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AudioDrivenAnimationMood?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanPerformanceExportAnimationSettings?application_version=5.9
- https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MetaHumanPerformance/UMetaHumanPerformanceExportUtils?lang=en-US
- https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/MetaHumanCaptureSource/UMetaHumanCaptureSource?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AnimInstance?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanLiveLinkSubjectSettings?application_version=5.9
- https://dev.epicgames.com/documentation/metahuman/configuring-a-metahuman-video-subject?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanVideoBaseLiveLinkSubjectSettings?application_version=5.9
- https://dev.epicgames.com/documentation/metahuman/using-a-live-link-face-source?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MonocularAnimationPipelineModels?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanCharacterEditorSubsystem?application_version=5.9
- https://dev.epicgames.com/documentation/metahuman/metahuman-creator-python-scripting-in-unreal-engine?lang=en-US
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/MetaHumanCharacter?application_version=5.9
