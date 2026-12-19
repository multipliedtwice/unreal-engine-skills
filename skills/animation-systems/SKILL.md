---
name: animation-systems
description: "Character animation runtime and tools in UE 5.9 - Animation Blueprint performance (Fast Path, URO, Budget Allocator), Motion Matching / Pose Search, Choosers, IK Retargeter, Control Rig physics, Unreal Animation Framework (UAF/AnimNext), Mutable, 5.9 GaiA and quad skeletal meshes. Load for \"animation blueprint\", \"AnimBP\", \"motion matching\", \"pose search\", \"chooser\", \"retarget\", \"IK Rig\", \"Control Rig\", \"UAF\", \"AnimNext\", \"anim budget\", \"URO\", \"Mutable\", \"anim performance\", \"AnimNotify\", \"branching point\", \"animation curves\", \"motion warping\"."
---

# Animation systems (UE 5.9)

## Status by version
- UAF (Unreal Animation Framework; C++ types use the `AnimNext` prefix): Experimental in 5.9. APIs may change.
- UAF 5.9 has Motion Matching, Choosers, StateTree, Montages, Layer Stacks, RigLogic, Anim Tree editor.
- Ship on Animation Blueprints today. Prototype UAF in isolation. Epic FAQ: strongly advises against production use; several years to production-ready.
- UAF runs on RigVM, CPU worker threads (not GPU). Graphs can be scheduled post-physics (IK fixup). Works with CMC and Mover.
- Mutable: production ready in 5.8; 5.9 drops Beta label and removes MutablePopulation.
- Control Rig Physics: Beta in 5.8. Control Rig Dynamics: lightweight particle solver for cosmetic secondary motion.
- Motion Matching + Chooser integration: Experimental since 5.7.
- 5.9: GaiA plugin (Experimental) generates animation in Sequencer; NVIDIA Kimodo first generator.
- 5.9: Skeletal mesh import with Retain Polygons keeps quads; quads survive FBX export.
- 5.9: ML Deformer gains AI agent and Python support.

## AnimBP performance rules
- Root motion for movement blocks parallel update (character movement is not multi-threaded). Use `AttributeBasedRootMotionComponent` (Motion Warping plugin): applies last frame's root motion.
- Spawn hitch: initial anim update runs on game thread. Turn off Tick Animation On Skeletal Mesh Init; hide mesh for its first frame (Fortnite practice).
- Offscreen: Only Tick Montages When Not Rendered keeps montage notifies (needed on servers).
- Skeletal meshes for doors/props: avoid; per-mesh game-thread cost. Merge parts (`FSkeletalMeshMerge`, no morph targets) or Leader Pose.
- Anim Layer Interface: one anim instance per layer group. Put layers in the same group.
- Post Process AnimBP / Pose Drivers: disable at higher LODs (LOD Threshold, 5.5+).
- Control Rig node copy cost: `controlrig.EnableAnimNodePerformanceOptimizations` (5.5+).
- 5.9: `a.AnimNode.ControlRig.LODThreshold` caps the Control Rig anim node LOD threshold per scalability level.
- Memory: `a.StripFramesOnCompression` (~20-30% smaller); `r.FreeSkeletalMeshBuffers` when not mesh-merging.
- Conditions for worker-thread update: `UAnimInstance::NeedsImmediateUpdate`.
- Break Transform breaks Fast Path (AnimGraph pins bound straight to variables). Enable Warn About Blueprint Usage to catch VM calls.
- Notifies: native, not Blueprint (avoids BP VM). Run on game thread (can change actor lifetime): keep them cheap.
- URO: target 15 Hz or less at distance, interpolation off. Epic recommends Budget Allocator instead.

## Animation Budget Allocator
- Enable Auto Calculate Significance + Auto Register. Call Enable Animation Budget at BeginPlay.
- Set per platform via DefaultScalability.ini `[ViewDistanceQuality@N]` sections.

## Motion Matching (Pose Search)
- Use as few channels and samples as possible. Cost = sum of channel costs. More samples can distort results.
- Default Pose channel uses `foot_l`/`foot_r`. Replace for non-Mannequin skeletons.
- Add Data Padding aligns to 16 bytes: faster search, more memory.
- 5.8: databases built for Chooser columns default to BruteForce; KD-Tree usually fails with external filtering.
- 5.8: disabled database animations stripped at cook. `MaxDatabaseEditorPreviewActors` default 50.
- 5.8: `MotionMatchMulti` (Experimental) for multi-character searches without frame delay.
- `a.PoseSearchTrajectory.UseWarpedMontage` also affects Mover predictors (5.8).
- Debug: Tools > Debug > Rewind Debugger + Rewind Debugger Details. Pose Search track shows picks; enable Channel Breakdown for per-channel cost.
- `PoseReselectHistory` flag = pose used recently and skipped. Explains "why not that clip".

## Retargeting
- 5.7: FBIK ~20% faster. Stretch Limb solver + FK rotation mode Copy Local for cheap runtime retarget.
- 5.7: crotch height + floor constraint stop pelvis/feet sinking on odd proportions.
- 5.8: foot plane/toe definition; Retarget Override Sets swap op setups in one asset at runtime.
- 5.8: RigMapper (Beta) for facial curves (ARKit to MetaHuman).
- Modular Control Rig: `UControlRig::GetRigModulePrefix()` (e.g. `Arm/`). `GetRigModuleNameSpace` removed in 5.8.

## Mutable
- Dataless customizable objects: parameters at runtime, faster compiles, normal packaging/encryption.
- 5.8: parallel updates for crowds, less game-thread work.
- 5.9: LOD settings moved to Skeletal Mesh Object Make node. Anim Slot on Skeletal Mesh node deprecated.

## Notifies, curves, warping (C++)
- Frame-accurate native notify: set `bIsNativeBranchingPoint` on the `UAnimNotify`, override `BranchingPointNotify(FBranchingPointNotifyPayload&)`. Montage Tick Type Queued is async, not frame-accurate.
- 5.8 deprecated `FSmartName`, `FSmartNameMapping`, `FSmartNameContainer`. Curves are keyed by plain `FName`.
- 5.8 deprecated `EMotionWarpRotationType::OppositeFacing` / `OppositeDefault`. Use `URootMotionModifier_Warp::AdditionalRotationOffset` (180° yaw); old data auto-converts.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-optimization-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-budget-allocator-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/motion-matching-debugging-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/game-animation-sample-project-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/community/learning/knowledge-base/xBZp/unreal-engine-performance-tips-tricks-animation
- https://dev.epicgames.com/community/learning/knowledge-base/nWWx/unreal-engine-unreal-animation-framework-uaf-faq
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ControlRig/UControlRig
- https://dev.epicgames.com/documentation/en-us/unreal-engine/animation-notifies-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UAnimNotify?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/USkeleton?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/MotionWarping/URootMotionModifier_Warp?application_version=5.9
