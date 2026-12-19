---
name: garment-authoring
description: "Garment and clothing asset pipeline for Chaos Cloth in UE 5.9 - DCC prep (CLO/Marvelous Designer), render vs sim mesh, Panel Cloth / Cloth Asset Dataflow setup, skin weight transfer (Inpaint Weights), Max Distance, Long Range Attachments, backstops, Anim Drive, Proxy Deformer, layered garments, sim budgets, Skeletal Mesh clothing data, Outfit Assets. Load for \"garment\", \"clothing\", \"fabric\", \"Marvelous Designer\", \"CLO\", \"cloth clipping\", \"cloth skin weights\", \"Transfer Skin Weights\", \"Max Distance\", \"backstop\", \"Long Range Attachment\", \"Anim Drive\", \"self-collision\", \"sim mesh\", \"Proxy Deformer\", \"Outfit Asset\", \"cloth teleport\", \"cloth LOD\", \"seam import\"."
---

# Garment Authoring for Chaos Cloth (UE 5.9)

Solver, physics, destruction and networking: chaos-cloth-physics. MetaHuman bodies: metahuman-characters.

## Pipeline (Panel Cloth / Cloth Asset)
1. DCC: author render mesh; build a separate low-res sim mesh; export FBX (or USD from Marvelous Designer).
2. UE: import, create Cloth Asset with a Dataflow graph.
3. Transfer skin weights from the body skeletal mesh.
4. Configure Max Distance, tethers, backstops, Anim Drive, collisions.
5. Assign Physics Asset; add a Chaos Cloth Component to the character; test in motion.
- Cloth Asset renders as a separate component: slightly more expensive than legacy skeletal mesh cloth.

## DCC prep (CLO / Marvelous Designer)
- Switch pattern pieces to quad mesh: fewer polygons, better Chaos performance.
- Clean quad topology is most stable. Heavy decimation makes attachments splay or pull.
- Some CLO density-reduction operations are not reversible. Keep a source copy.
- Add sim mesh density at form boundaries (collars, cuffs, hems) to keep edges and wrap quality.
- Increase collision thickness in the DCC to separate folds and overlaps before export.
- Layers meant to collide must be large enough to resolve against the layer beneath.
- 5.7 USD import: turned seams (pockets) supported; zipper exports from Marvelous Designer not yet.
- 5.8: non-destructive round-trip editing with CLO/Marvelous Designer.

## Render mesh vs sim mesh
- Sim (phys) mesh = low-res proxy of the parts that simulate. Render mesh follows it.
- Game sim meshes: under about 1000 triangles, per platform and project (Epic community guide).
- Cinematic garments cached in Sequencer can go much higher.
- Remove rigid parts (buttons, buckles, belt loops) from the sim mesh. Weld triangles where they sit.
- Map rigid render parts to those triangles with the Proxy Deformer.
- After sim resolution, substeps and iterations drive cost and quality most.

## Skin weight transfer
- Dataflow `TransferSkinWeights`: source = body skeletal mesh, LOD 0 preferred.
- Use the Transfer Skin Weights Tool to align body and garment (Transform parameter).
- Closest Point On Surface: fast; like Maya Copy Smooth Skin Weights. Bad for loose garments.
- Inpaint Weights: copies only matches within RadiusPercentage and NormalThreshold; solves the rest.
- Epic tutorial verdict: Inpaint Weights beats Closest Point in almost every case. Make it the default.
- Smoothing iterations fix armpits and crotch on inpainted vertices.
- Inpaint Mask (weight map) forces inpainting: collars, creases, capes near the legs.
- Low-res sim mesh gives poor weights: pass a denser Transfer Weights Collection (two-stage transfer).
- Visualize Matched Vertices: white = copied, black = inpainted.

## Constraints that stop clipping and stretch
- Max Distance: 0 = kinematic (pinned) vertex; larger values let vertices move farther from the anim mesh.
- Long Range Attachment (tethers): shortest path from each dynamic vertex to the nearest kinematic one.
- Wire Max Distance kinematic vertices into LRA Fixed End Set. Supports several zero-distance islands.
- Custom tethers override auto layouts that misbehave.
- LRA prevents sag and stretch at the low substep/iteration counts real time needs.
- Backstops: per-vertex spheres on the anim mesh. Cheap collision when budget is tight.
- Anim Drive: spring from each sim vertex to its anim vertex. Stiffness and damping per weight map.
- Order: Max Distance, LRA, backstops, then Anim Drive, then Proxy Deformer cleanup.
- 5.7: Sim Accessory Mesh node lets backstops use custom-sculpted meshes (Experimental).

## Collision and layering
- Physics Asset capsules are the main kinematic colliders for cloth.
- A Cloth Asset self-collides only within its own mesh.
- Garments that must collide with each other (belt and coat, scarf and jacket) belong in one mesh.
- Self-collision cost scales with triangles. Enable it only on regions that fold onto themselves.
- Cloth-to-cloth constraints between parts are cheaper than self-collision (5.6+).
- 5.8: procedural interactions between skin, muscle and garment layers.

## Solver settings
- Substeps raise stability and collision precision. Iterations repeat constraints within a substep.
- Both cost CPU. Tune per garment against the frame budget.
- PBD stiffness depends on frame rate and iterations; XPBD compliance does not.
- Damping: per-vertex coefficient map; local linear/angular damping for global motion.
- 5.7: ReferenceBone node sets the sim reference bone (Velocity Scale space). Set it after skin transfer.
- 5.7: SimulationResolveExtremeDeformationConfig resets vertices past an edge-ratio threshold (default 5). Last resort.

## Skeletal Mesh integration
- 5.7: Skeletal Mesh Clothing Data lets Cloth and Outfit Assets deform render sections without a Cloth Component.
- Use it for backward compatibility with skeletal-mesh workflows. Conversion goes through an Outfit Asset.
- 5.9: utility Blueprints can create clothing data from a cloth asset.
- 5.9: reloading or rebuilding a Cloth Asset updates Skeletal Meshes that use it.
- 5.9: PSO precaching added for `UChaosClothComponent`.

## MetaHuman outfits
- Outfit Assets with resizing target MetaHuman bodies. Resizing generates a Wardrobe Item.
- Num Resizing Interpolation Points: higher = better resize, more cost and disk.

## Teleport and reset
- Chaos Cloth Component Force Next Update Teleport: moves particles to the new reference bone, keeps pose and velocities.
- Force Next Update Teleport and Reset: same, but resets pose and velocities. Use on respawn, cuts, big warps.
- Validate sim-to-skinned LOD transitions, extreme poses and distant LODs (engineering check).

## Older limits (unconfirmed for 5.9; recheck)
- 5.7 notes: Pause/Resume/Reset Clothing anim notifies do not work with Cloth Assets. Use the component calls above.
- 5.6: Outfit resizing did not support sim meshes.

## Debug checklist
1. Clipping at rest: skin weights (inpaint mask) before sim settings.
2. Clipping in motion: Physics Asset coverage, backstops, substeps.
3. Stretching or sag: LRA and Max Distance gradient.
4. Jitter: damping, Anim Drive, sim mesh quality.
5. Render mesh distortion: Proxy Deformer mapping, sim density at boundaries.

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
