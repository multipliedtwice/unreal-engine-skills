---
name: landscape-terrain
description: "Terrain in UE 5.9 - Landscape sizing and components, edit layers and batched merge, Nanite landscape, landscape materials and layer blending, Runtime Virtual Texturing for terrain, landscape grass, Mesh Terrain (Experimental). Load for \"Landscape\", \"terrain\", \"heightmap\", \"edit layers\", \"Nanite landscape\", \"RVT\", \"runtime virtual texture\", \"Mesh Terrain\", \"landscape material\", \"landscape grass\"."
---

# Landscape and terrain (UE 5.9)

## Heightfield or Mesh Terrain
- Landscape: production heightfield. No overhangs, caves or vertical cliffs.
- Mesh Terrain (Experimental, 5.8): mesh partition, overhangs/tunnels, variable resolution, modifiers, Nanite.
- Mesh Terrain is Experimental. Use caution shipping it.
- Mesh Terrain: weight channels bake to Texture2DArray; editor preview sections differ from runtime compiled sections.
- Keep Mesh Terrain sections small: any modifier change rebuilds its whole section.
- Channels not in the definition stay editor-only; they are not baked for runtime.
- PCG: MeshPartition Query + Write nodes; wire the same PriorityLayer/Sub-Priority into both to avoid feedback loops.
- Build variants per platform (e.g. HighEnd/LowEnd + Common collision transformer). Collision is decoupled from the visual mesh.

## Landscape sizing
- Component = render, visibility and collision unit. Each section = draw call.
- Collision Mip Level and Simple Collision Mip Level: 0 (default, exact, most memory) to 5. Common mix: complex 0, simple 2.
- Check with Player Collision (simple) and Visibility Collision (complex) view modes.
- Max 1024 components recommended for largest landscapes.
- Prefer 2x2 sections per component over 4x more components (fewer components = faster).
- Section size max 256x256 vertices (power of two).
- Vertices = A*Quads+1. Example: 32x32 components of 126 quads = 4033x4033.
- Largest recommended: 8129x8129 = 32x32 components of 254x254 quads, 2x2 sections.
- Z scale 100 = about +/-256 m. Full-range 16-bit heightmap: Z scale = (max - min elevation, m) x 100 / 512.
- Result spans +/- half the range around the actor Z. Doc example: 4207 m span gives Z scale 821.68, -2103.5 m to +2103.5 m.
- To keep real elevations, place the landscape at the source midpoint elevation.
## Edit layers
- Default max 8 edit layers (Project Settings > Landscape > Max Number of Layers).
- Splines and Patches edit layers: procedural only, no hand sculpt/paint.
- Locked layers block sculpt, paint, collapse, brush edits.
- 5.6: batched (local) merge default. Fixes GPU OOM on big landscapes.
- `landscape.EditLayersLocalMerge.Enable` 0 off, 2 on. Batch `landscape.EditLayersLocalMerge.MaxResolutionPerRenderBatch` (1024x1024 default).
- Landmass and water BP brushes still force global merge.
- 5.9: `ULandscapeEditorSubsystem` Python API for edit layers (create, reorder, alpha, lock).
- 5.9: "No tool" mode lets you select actors without leaving Landscape mode.

## Nanite landscape
- Main win: VSM performance. Visual result should match non-Nanite.
- Nanite data + texture streaming both resident: about double streamed data.
- Out-of-date proxies render non-Nanite in editor and rebuild at cook. Slows cooks: save proxies often.
- Build: Landscape Details > Nanite > Build Data, or Build > Build Landscape.
- Keep `Landscape.LiveRebuildNaniteOnModification 0` while sculpting. `Landscape.Nanite.MultithreadedBuild` default 1.
- Tessellation shows only on up-to-date proxies. See nanite-geometry skill for displacement.
- Proxy borders: uneven vertices; tiny seam holes far away, usually hidden by TAA/TSR.
- 5.9: Nanite skirts excluded from streaming bounds; avoids promotion to higher WP cell.
- 5.7: generic World Partition Landscape Builder commandlet builds grass maps, physical materials, Nanite.

## Landscape material
- Layer names without a target layer read weight 0.
- LB Weight Blend: order independent. LB Alpha Blend: ordered overlay (snow). LB Height Blend: weight + height detail.
- Weight blend: painting one layer to 100% zeroes others; erasing reveals nothing.
- Each active layer adds samplers and instructions per pixel. Use RVT to pay once per texel.
- Every 4 target layers add one RGB8 weightmap texture, so one more sampler.
- Most RHIs share samplers: no hard layer cap. ES3.1 (mobile) keeps a hard 16-sampler limit; keep layers few there.
- Landscape Visibility Mask needs Masked blend mode. Costly; avoid it on the global landscape material.
- 5.9: legacy LandscapeLayerBlend behavior kept; new blend behavior opt-in per node. Default pin sets output when layer weights sum below 1.
- Black spots: overlapping LB Height Blend layers can all hit 0 weight; blended normals become (0,0,0). Fix: one LB Alpha Blend base layer or paint non-zero weight.
- Landscape does not support delayed PSO proxy creation. Wait for precache in loading screen.

## RVT for terrain
- RVT caches shading over large areas. Best for landscape + decal meshes + splines (roads).
- Objects writing RVT should be Static. Disable collision on RVT-only primitives.
- Draw in Main Pass: Never for decal-only meshes; From Virtual Texture fallback for roads; Always for landscape.
- Virtual Texture Skip Mips / Min Coverage culls small writers. Landscape LODs into RVT 0 = cheapest.
- Sort Priority orders writers (higher on top).
- Large worlds: stream low mips (Streaming Levels + Build on RVT volume). Saves keeping far actors resident.
- World-space normals recommended. BaseColor YCoCg avoids banding (+25% memory).
- Provide Virtual Texture Feature Switch fallback for platforms without VT.
- Minimap and PCG RVT sampling need VT support enabled.

## Grass and scatter
- Landscape grass types or PCG GPU grass (samples RVT and grass maps on GPU, 5.6+).
- 5.9: PCG node extracts Landscape Grass Types from a landscape.
- 5.8: grass weight shader per-channel layout; less shader code.
- See vegetation-foliage and pcg-procedural skills.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-collision-guide-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-technical-guide-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-edit-layers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-nanite-with-landscapes-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/mesh-terrain-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes?application_version=5.6
- https://dev.epicgames.com/community/learning/knowledge-base/nK7J/unreal-engine-introduction-to-mesh-terrain
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-and-exporting-landscape-heightmaps-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/landscape-materials-in-unreal-engine
