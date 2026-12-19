---
name: garment-authoring
description: "Garment and clothing asset pipeline for Chaos Cloth in UE 5.9 - DCC prep (CLO/Marvelous Designer), render vs sim mesh, Panel Cloth / Cloth Asset Dataflow setup, skin weight transfer (Inpaint Weights), Max Distance, Long Range Attachments, backstops, Anim Drive, Proxy Deformer, layered garments, sim budgets, Skeletal Mesh clothing data, Outfit Assets, scripted skin weights (SkinWeightModifier, Geometry Script, weight profiles). Load for \"garment\", \"clothing\", \"fabric\", \"Marvelous Designer\", \"CLO\", \"cloth clipping\", \"cloth skin weights\", \"Transfer Skin Weights\", \"Max Distance\", \"backstop\", \"Long Range Attachment\", \"Anim Drive\", \"self-collision\", \"sim mesh\", \"Proxy Deformer\", \"Outfit Asset\", \"cloth teleport\", \"cloth LOD\", \"seam import\", \"SkinWeightModifier\", \"skin weights python\", \"skin weight profile\"."
---

# Garment Authoring for Chaos Cloth (UE 5.9)

Solver, physics, destruction and networking: chaos-cloth-physics. MetaHuman bodies: metahuman-characters.

## Pipeline (Panel Cloth / Cloth Asset)
- Assign Physics Asset; add a Chaos Cloth Component to the character; test in motion.
- Cloth Asset renders as a separate component: slightly more expensive than legacy skeletal mesh cloth.

## DCC prep (CLO / Marvelous Designer)
- Switch pattern pieces to quad mesh: fewer polygons, better Chaos performance.
- Clean quad topology is most stable. Heavy decimation makes attachments splay or pull.
- Some CLO density-reduction operations are not reversible. Keep a source copy.
- Add sim mesh density at form boundaries (collars, cuffs, hems) to keep edges and wrap quality.
- Layers meant to collide must be large enough to resolve against the layer beneath.
- 5.7 USD import: turned seams (pockets) supported; zipper exports from Marvelous Designer not yet.
- 5.8: non-destructive round-trip editing with CLO/Marvelous Designer.

## Render mesh vs sim mesh
- Game sim meshes: under about 1000 triangles, per platform and project (Epic community guide).
- Remove rigid parts (buttons, buckles, belt loops) from the sim mesh. Weld triangles where they sit.

## Skin weight transfer
- Use the Transfer Skin Weights Tool to align body and garment (Transform parameter).
- Closest Point On Surface: fast; like Maya Copy Smooth Skin Weights. Bad for loose garments.
- Inpaint Weights: copies only matches within RadiusPercentage and NormalThreshold; solves the rest.
- Low-res sim mesh gives poor weights: pass a denser Transfer Weights Collection (two-stage transfer).

## Skin weights by script (Python / Geometry Script)
- `SkinWeightModifier.set_vertex_weights(v, weights, replace_all=False)`: to drop an influence pass `replace_all=True` (Epic's example).
- Weights stay as supplied until `CommitWeightsToSkeletalMesh()` or `NormalizeVertexWeights()` / `NormalizeAllWeights()`.
- Transfer with `OutputTargetMeshBones.TARGET_BONES`: weights on bones missing from the target are skipped, with an Output Log error. Make target bones a superset.
- `compute_smooth_bone_weights` options: `distance_weighing_type` `DIRECT_DISTANCE` or `GEODESIC_VOXEL` (uses `voxel_resolution`), `stiffness`, `max_influences`.
- Layered garments: `layered_mesh_support` retries a failed normal test with a flipped normal (inner/outer layers face opposite ways).
- Alternate weight profiles: import with `FSkinWeightsUtilities::ImportAlternateSkinWeight(Mesh, Path, LOD, ProfileName, bIsReimport)`; switch at runtime with `SetSkinWeightProfile(Name, Layer)`.

## Constraints that stop clipping and stretch
- Wire Max Distance kinematic vertices into LRA Fixed End Set. Supports several zero-distance islands.
- Backstops: per-vertex spheres on the anim mesh. Cheap collision when budget is tight.
- 5.7: Sim Accessory Mesh node lets backstops use custom-sculpted meshes (Experimental).

## Collision and layering
- Garments that must collide with each other (belt and coat, scarf and jacket) belong in one mesh.
- Cloth-to-cloth constraints between parts are cheaper than self-collision (5.6+).

## Solver settings
- Damping: per-vertex coefficient map; local linear/angular damping for global motion.
- 5.7: ReferenceBone node sets the sim reference bone (Velocity Scale space). Set it after skin transfer.
- 5.7: SimulationResolveExtremeDeformationConfig resets vertices past an edge-ratio threshold (default 5). Last resort.

## Skeletal Mesh integration
- 5.7: Skeletal Mesh Clothing Data lets Cloth and Outfit Assets deform render sections without a Cloth Component.
- Use it for backward compatibility with skeletal-mesh workflows. Conversion goes through an Outfit Asset.
- 5.9: utility Blueprints can create clothing data from a cloth asset.

## MetaHuman outfits
- Outfit Assets with resizing target MetaHuman bodies. Resizing generates a Wardrobe Item.

## Teleport and reset
- Chaos Cloth Component Force Next Update Teleport: moves particles to the new reference bone, keeps pose and velocities.
- Validate sim-to-skinned LOD transitions, extreme poses and distant LODs (engineering check).

## Older limits (unconfirmed for 5.9; recheck)
- 5.7 notes: Pause/Resume/Reset Clothing anim notifies do not work with Cloth Assets. Use the component calls above.

## Debug checklist
1. Clipping in motion: Physics Asset coverage, backstops, substeps.
2. Stretching or sag: LRA and Max Distance gradient.
3. Jitter: damping, Anim Drive, sim mesh quality.
4. Render mesh distortion: Proxy Deformer mapping, sim density at boundaries.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cloth-simulation-in-unreal-engine
- https://dev.epicgames.com/community/learning/tutorials/Dl20/unreal-engine-panel-cloth-transfer-skin-weights
- https://dev.epicgames.com/community/learning/tutorials/MZeq/unreal-engine-fortnite-chaos-cloth-demystified-a-zero-to-hero-guide-to-chaos-cloth
- https://dev.epicgames.com/community/learning/tutorials/1o0R/unreal-engine-chaos-cloth-updates-5-7
- https://dev.epicgames.com/community/learning/tutorials/LZZo/unreal-engine-epic-games-store-chaos-cloth-updates-5-6
- https://dev.epicgames.com/community/learning/tutorials/9Xjd/unreal-engine-chaos-cloth-outfit-asset-resizing-addendum
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/ClothComponent/ForceNextUpdateTeleportandReset
- https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/ClothComponent/ForceNextUpdateTeleport
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SkinWeightModifier?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/OutputTargetMeshBones?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScript_BoneWeights?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScriptSmoothBoneWeightsOptions?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GeometryScriptTransferBoneWeightsOptions?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Editor/UnrealEd/FSkinWeightsUtilities/ImportAlternateSkinWeight
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/USkinnedMeshComponent/SetSkinWeightProfile
