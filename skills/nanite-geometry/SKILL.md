---
name: nanite-geometry
description: "Nanite virtualized geometry in UE 5.9 - enabling, fallback meshes, WPO limits, tessellation/displacement, splines, streaming pool, culling, Nanite ray tracing, disk size. Load when working on Nanite meshes, high-poly import, \"Nanite\", \"fallback mesh\", \"tessellation\", \"displacement\", \"NaniteStats\", missing or blinking geometry."
---

# Nanite (UE 5.9)

## Defaults and decision rules
- Enable Nanite on every supported mesh by default. Exceptions are rare (sky sphere: big triangles, no occlusion).
- Requires DX12 with SM 6.6 atomics, or Vulkan `VK_KHR_shader_atomic_int64`; SM6 enabled in Project Settings (default for new projects). Test non-Nanite paths with `r.Nanite 0`.
- Supported blend modes: Opaque and Masked only. Translucent gets a default material plus log warning.
- Masked pixels cost nearly as much as drawn pixels. Prefer real geometry over masked cards.
- Card-based foliage can be slower with Nanite than without. Profile before converting.
- Hard cap: 16 million instances in scene (all streamed-in instances count, Nanite or not).
- Not supported: Forward Shading, MSAA, VR stereo, Min Screen Radius and distance culling per view, Lighting Channels, mesh decals (translucent).
- Morph targets: not supported on Nanite.
- Custom expression nodes (e.g. ParallaxOcclusionMapping) may artifact: no analytic derivatives.
- Vertex Interpolator / Custom UVs evaluate 3x per pixel (UV0/UV1 hardware-interpolated in HW raster).

## Import and asset settings
- No baked lighting: disable Generate Lightmap UVs on import. Saves build time and a dense UV channel.
- Faceted normals kill vertex sharing. Target verts < tris. Ratio 2:1+ hits slow paths and bloats data.
- Watch DCC exports with hard-normal thresholds on dense organic meshes.
- Preserve Area: foliage meshes only, nothing else. Nanite Foliage uses Shape Preservation = Voxelize instead (see vegetation-foliage).
- Explicit Tangents: +~10% storage. Use only when implicit tangents show seams.
- Lerp UVs: keep on, except UVs that store indices/non-interpolable data.
- Modular kits: same Position Precision on all pieces, offsets in multiples of it. Else cracks.
- Max Edge Length Factor: keep 0 unless WPO or spline deformation over-simplifies.

## Disk size (main real cost)
- ~14.4 bytes per input triangle (Valley of the Ancients). 1M tris ~13.8 MB.
- Defaults keep 100% of source triangles. Trim with Keep Triangle Percent or Trim Relative Error.
- Trimming reduces disk/download size. It does not speed rendering.
- Replace unique 4k normal maps with shared tiling detail normals on dense Nanite meshes.
- 5.8+: project setting packages Nanite streaming bulk data as optional pak files.

## Fallback mesh
- Used for: non-Nanite platforms, complex collision, lightmap baking. Ray tracing only if Generate Ray Tracing Proxies is off and Nanite RT is off.
- Custom fallback/LOD chain: Fallback Triangle Percent 0, import LOD1+, set Minimum LOD 1.
- Collision LOD: General Settings > LOD for Collision.
- Ctrl+N toggles fallback view in Static Mesh Editor.
- Hybrid: import a hi-res Nanite source onto an existing mesh; its LOD chain becomes the fallback.
- Per-actor Disallow Nanite mixes Nanite and non-Nanite instances of one asset.
- Nanite Override Material: simpler material for Nanite passes. Not inherited by instances (forced None).
- `r.Nanite.ProxyRenderMode`: 0 fallback (default), 1 hide Nanite meshes, 2 hide but allow editor fallback view. Use 1/2 to open huge maps on non-Nanite hardware.

## WPO and pixel-programmable cost
- WPO forces per-cluster bounds padding and programmable raster bins. Limit it.
- Always set Max World Position Offset Displacement on WPO materials. Unclamped WPO breaks culling bounds.
- Use component WPO Disable Distance. Foliage types: Nanite Pixel Programmable Distance (5.8+).
- Check with Nanite Visualization > Evaluate WPO, Pixel Programmable, Overdraw.

## Shade binning (compute materials, 5.4+)
- Nanite shades 1x1 when the shader has no quad ops; else 2x2 quads with helper lanes (slower).
- Custom HLSL with `ddx/ddy/Sample/SampleBias/GetLOD`, or HLSL-computed UVs, forces quad mode. Graph nodes stay 1x1.
- Find offenders: `r.Nanite.Visualize NoDerivativeOps` (blue 1x1, red quad). `NaniteStats` Helper% = waste.
- Estimate gain: `abtest r.Nanite.ShadeBinningMode 0 1`, then `abtest stop`. Watch Nanite BasePass in `stat gpu`.

## Culling (5.9 change)
- 5.9 splits culling into simple and complex classes, separate dispatches. No content changes needed.
- Complex class: skeletal, spline, Nanite Assembly, first-person, active WPO with Max Displacement > 0, displacement, moved this frame.
- Keep static content static and WPO off at distance to stay in the cheap class.
- `r.Nanite.Culling.Classification` (default 1). `r.Nanite.Culling.AdaptiveFanoutThreadBudget` (default 6144).

## Tessellation and displacement (Experimental)
- Config only: `r.Nanite.AllowTessellation=1` (read-only). Runtime toggle: `r.Nanite.Tessellation=1`.
- Material: Nanite > Enable Tessellation, feed Displacement (0-1). Set Magnitude and Center.
- Magnitude bounds culling. Keep it minimal; use the full 0-1 range. Large Magnitude hurts VSM badly.
- Landscape displacement: use ~64x smaller Magnitude (landscape mesh scale).
- Displacement is object space, along vertex normal, scalar only. No crack-free mode: UV seams and hard edges crack.
- Pixel Depth Offset is ignored with tessellation. Opacity mask runs per diced triangle.
- Displacement maps: BC4 (Alpha compression) or BC3 alpha. Avoid packing height with normals.
- Use Displacement Fade (Start/End Fade Size in pixels) to stop far tessellation.
- 5.8+: `r.Shadow.Virtual.Nanite.AllowTessellationDirectional` / `...AllowTessellationLocal` drop tessellation from VSM for scalability.
- Static Displacement (offline, Experimental): Trim Relative Error 0.04 good default, keep > 0.02.

## Splines
- Nanite spline meshes default since 5.4. LODs ignore deformation: raise Max Edge Length Factor if stretched pieces degrade.
- Restore pre-5.4 fallback rendering: `r.SplineMesh.RenderNanite 0`.

## Streaming and buffers
- `r.Nanite.Streaming.StreamingPoolSize`: too small = thrashing, detail never settles.
- Missing or blinking geometry = cluster buffer overflow. Check `NaniteStats` (ClustersSW/HW).
- Raise `r.Nanite.MaxCandidateClusters` / `r.Nanite.MaxVisibleClusters` in .ini only, not runtime.
- `NaniteStats List` shows views; `NaniteStats VirtualShadowMaps` for shadow pass.
- Advanced visualizations: `r.Nanite.Visualize.Advanced 1`.
- HW vs SW raster split: `r.Nanite.MinPixelsPerEdgeHW`; check with Raster Mode view. AMD found 32 good on 7900 XTX; tune per platform.

## Ray tracing against Nanite
- Check Project Settings > Generate Ray Tracing Proxies first (new-project default on): Nanite uses a dedicated RT proxy. Off: Fallback Mesh.
- See traced geometry: Show > Nanite > Meshes off. Mismatch shows in Lumen HWRT reflections/shadows.
- `r.RayTracing.Nanite.Mode 1`: native Nanite RT (Experimental), less memory than zero-error fallbacks.
- Mode 2 uses cluster acceleration structures (CLAS); needs GPU/driver cluster-op support, else falls back.
- CLAS pool `r.RayTracing.Nanite.CLASBufferSize` default 512 MB, max 2048. Auto quality scaling (85/70% thresholds, min 0.3). Watch `stat NaniteRayTracing`.
- 5.9: Nanite RT works across multiple views (split-screen).

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-technical-details
- https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content
- https://dev.epicgames.com/documentation/en-us/unreal-engine/hybrid-nonnanite-and-nanite-content-workflows
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/community/learning/knowledge-base/qBx7/unreal-engine-fortnite-nanite-compute-material-optimizations
- https://gpuopen.com/learn/unreal-engine-performance-guide/
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine
