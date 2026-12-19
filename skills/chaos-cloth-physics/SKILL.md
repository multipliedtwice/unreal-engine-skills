---
name: chaos-cloth-physics
description: "Chaos physics in UE 5.9 - Panel Cloth / Cloth Asset vs legacy skeletal mesh cloth, Dataflow, Chaos Destruction and caching, networked physics replication modes (Predictive Interpolation, Resimulation), substepping, Chaos Visual Debugger, 5.9 ghost-collision fix. Load for \"Chaos\", \"cloth\", \"Panel Cloth\", \"Dataflow\", \"destruction\", \"Geometry Collection\", \"fracture\", \"physics replication\", \"resimulation\", \"networked physics\", \"substepping\", \"CVD\", \"Chaos Visual Debugger\", \"Chaos cache\", \"cloth solver\", \"self-collision\", \"Max Distance\". Garment asset pipeline: garment-authoring."
---

# Chaos cloth and physics (UE 5.9)

## Status
- Chaos Cloth (Panel Cloth / Cloth Asset): production ready in 5.8.
- Dataflow: node-based procedural setup for cloth, destruction, hair, flesh, MetaHumans. 5.8 adds runtime graph evaluation, in-graph caching.
- Chaos Modular Vehicles (5.8): scene-graph built vehicles, client-predicted + server-authoritative.
- Chaos Core 5.8: moving off the monolithic physics thread to job graph; 64-bit collision channels and channel masks.

## Cloth: Panel Cloth vs legacy
- Same Chaos solver. Panel editor adds optional XPBD constraints.
- Cloth Asset is separate from the Skeletal Mesh. Any number of render materials.
- Cost: slightly more rendering than legacy (separate component, extra draw calls).
- Panel editor does not bake cloth metrics into the draped pose. Better sim with correct setup.
- Legacy cloth: paint in Skeletal Mesh Editor Clothing panel per LOD section. Max Distance paint 0 = pinned, 100 = vertex may move 1 m.
- 5.8: round-trip with CLO/Marvelous Designer; USD constraint/attribute import; panel structure preserved.
- 5.8: Cloth Interactor asset sets property groups from Blueprints.
- Dataflow: toggle Performance Data to see ms per node.
- Cheaper than self-collision: constraints bound between cloth parts (5.6+).
- CCD stops fast particles tunneling through colliders. Costs performance; enable only where needed.
- Collision vs Physics Asset: SimulationCollisionConfig node (not SimulationSelfCollisionConfig).
- 5.8: layered interactions (skin, muscle, garment); shared-memory solver gains.
- 5.9: create clothing data from a cloth asset in a utility Blueprint; reloading a Cloth Asset updates dependent Skeletal Meshes.

## Destruction
- Geometry Collection from static/skeletal meshes; fracture + cluster in Fracture Mode.
- Clusters = one rigid body until connection strain breaks. Fields and collisions apply strain.
- Large set pieces: record with Chaos Cache, replay at runtime cheaply.
- 5.8: default Dataflow template on new assets; per-transform damping; `GetCurrentTransforms` BP.
- 5.8 caching: per-component caching in Sequencer, editor bake + runtime playback, versioning/trim tools.
- Niagara Destruction data interface spawns debris FX; audio hooks via Audio Mixer.

## Networked physics
- Default mode (legacy): client velocity forced to server. Interactions correct badly.
- Predictive Interpolation: server-authoritative actors; blends local + server velocity; client can push objects.
- Resimulation: client fully forward predicted (half RTT ahead). Caches history; rewinds and resims on divergence.
- Resim costs more CPU and bandwidth. Use it for physics Pawns; Predictive Interpolation for the rest. They mix.
- Network Physics Component: low-level, C++ only. Handles history, input resim, custom states.
- Tune in Project Settings > Physics, or per actor with Network Physics Settings component.
- Console: `np2.PredictiveInterpolation`, `np2.Resim`, `p.Resim` prefixes list options.
- Higher latency or velocity degrades all modes.

## Substepping
- Project Settings > Physics: Substepping, Substepping Async, Max Substep Delta Time, Max Substeps.
- Improves ragdoll jitter and complex assets. Costs CPU. Not supported on mobile.
- Forces applied for one frame are applied every substep automatically.
- Collision callbacks delay until the last substep. Expect duplicate callbacks for one contact.

## 5.9 changes
- Ghost collisions on triangle mesh internal edges fixed. Revert: `p.Chaos.MeshContactGenerator.GuaranteeEdgeContactClassification 0`.
- `p.Dataflow.FilterDeprecatedNodes` (true default) hides deprecated Dataflow nodes.

## Debugging
- Chaos Visual Debugger: in-editor or standalone. Record to file or live.
- Multi-source: load server + client recordings together for netcode bugs.
- 5.8: camera tracking, geometry panel, multi-select, trimesh complexity view.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/panel-cloth-editor-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cloth-simulation-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/clothing-tool-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/destruction-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/networked-physics-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/physics-substepping-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/chaos-visual-debugger-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/community/learning/tutorials/LZZo/unreal-engine-epic-games-store-chaos-cloth-updates-5-6
- https://dev.epicgames.com/community/learning/tutorials/1o0R/unreal-engine-chaos-cloth-updates-5-7
