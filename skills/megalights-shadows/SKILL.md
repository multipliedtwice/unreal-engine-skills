---
name: megalights-shadows
description: "Direct lighting and shadows in UE 5.9 - MegaLights (production ready since 5.8), Virtual Shadow Maps caching and invalidation, CSM depth reuse, ray tracing scene quality, legacy RT shadow deprecation. Load for \"MegaLights\", \"VSM\", \"virtual shadow maps\", \"shadow cost\", \"many lights\", \"light noise\", \"shadow cache invalidation\", \"CSM\", \"contact shadows\"."
---

# MegaLights and shadows (UE 5.9)

## Status
- MegaLights: Beta 5.7, Production Ready 5.8 (60 fps target, lower noise).
- 5.9 deprecates legacy RT shadows in favor of MegaLights. Likely removed in UE6.
- 5.9 legacy RT AO, translucency and skylight need opt-in: set `r.RayTracing.AmbientOcclusion.Supported`, `r.RayTracing.Translucency.Supported`, `r.RayTracing.Skylight.Supported` if still used.
- `r.RayTracing.Shadows.Supported`: turn off to skip compiling legacy RT shadow raygen shaders once on MegaLights.

## MegaLights setup
- Project Settings > Rendering > Direct Lighting. Needs Support Hardware Ray Tracing, SM6, wave ops.
- Not supported: Forward renderer, mobile, Switch, previous-gen consoles.
- Lights only: point, spot, sphere, rect. Emissive meshes and skylight stay on Lumen (MegaLights authors, feedback thread).
- Shadows trace the RT BVH: anything in it (incl. skeletal meshes) casts. Software DF fallback exists mainly for scalability/RenderDoc debugging.
- Not supported yet: Water, Volumetric Clouds, Heterogeneous Volumes, Local Volumetrics.
- When on, all local lights go through MegaLights. Opt out per light: Allow MegaLights.
- Per scalability/device profile kill switch: `r.MegaLights.Allowed 0`. PPV can toggle per area.
- Shadow method per light: Ray Tracing (default, recommended) or VSM.
- VSM method: full Nanite detail but only approximate area shadows. Big per-light memory/CPU/GPU cost. Use sparingly.
- Directional lights off by default (`r.MegaLights.DirectionalLights 1`). Sun: keep deferred + VSM. MegaLights only for dim/soft directionals (moonlight).
- Strong directional makes indoors noisy (samples wasted). Dim it indoors with PPVs.
- Niagara particle lights: opt-in per Light Renderer (Allow Mega Lights, Mega Lights Cast Shadows). `r.MegaLights.SimpleLightMode 2` handles all particle lights.
- Light functions only via Light Function Atlas (enable in project settings).

## Cost model
- Constant cost per pixel. Quality, not cost, drops as light overlap per pixel rises.
- Shadowed vs unshadowed cost nearly equal. Enable shadows on all lights.
- Main knobs: internal resolution, `r.MegaLights.DownsampleMode`, `r.MegaLights.NumSamplesPerPixel` (modes 1/2/4 since 5.8).
- Tighten light influence: attenuation radius, spot cone, rect barn doors, source size. Never place lights inside geometry.
- Merge clusters of small lights into larger area lights. Reduces denoiser blur/ghosting.
- 5.9 renamed: `r.MegaLights.MinSampleWeight` -> `r.LightCulling.MinSampleWeight`; `r.MegaLights.LightAttenuationFalloff` -> `r.LightCulling.LightAttenuationFalloff`. Energy culling now shared with Lumen.
- `r.Visibility.LocalLightPrimitiveInteraction` default 2 skips per-light CPU primitive tracking when MegaLights is on. 0 skips always.
- Pair with Lumen HWRT: shared ray tracing scene.
- Alpha-masked shadows only via screen traces. `r.MegaLights.HardwareRayTracing.EvaluateMaterialMode 1` supports masks in RT at notable cost. Avoid masks.
- Front-layer translucency lighting is expensive. Scale with `r.MegaLights.FrontLayerTranslucency.SpecularOnly`, disable `...SoftShadows`, `...TexturedRectLights`.
- Volume (fog/translucency) grid: `r.MegaLights.Volume.GridPixelSize`, `r.MegaLights.Volume.GridSizeZ`.
- Async options off by default (`r.MegaLights.AsyncCompute.Volume`, `...GenerateSamples`). Lumen async usually wins the compute queue.
- Measure single features with `r.RDG.AsyncCompute 0`. Profiling only, never ship it.

## Ray tracing scene quality (shadow fidelity)
- RT shadows trace RT proxies (Generate Ray Tracing Proxies, new-project default) or Nanite Fallback Meshes, plus aggressive culling. Missing/wrong shadows usually come from here.
- Inspect traced geometry (Show > Nanite > Meshes off) before tuning. Fallback case: Fallback Target = Relative Error, lower Fallback Relative Error, Apply.
- Distant shadows vanish: tune `r.RayTracing.Culling.*` (mode, radius, solid angle). Group small parts with Ray Tracing Group Id.
- Far shadows past TLAS range: `r.MegaLights.HardwareRayTracing.FarField` (DefaultEngine.ini), needs WP HLOD1 built.
- Expensive rays: skeletal meshes without RT LODs, big hollow objects, off-axis rotated objects. Find with `r.MegaLights.VisualizeRays`.
- Screen traces hide RT mismatches. Disable via `ShowFlag.MegaLightsScreenTraces 0` when debugging.
- Invisible shadow-only casters may break screen traces (they don't write depth).
- `r.RayTracing.Nanite.Mode 1` for full-detail RT: offline only. Large cost and BVH rebuild hitches.

## Debugging MegaLights
- `r.MegaLights.Debug 1` shows rays from selected pixel. `r.ShaderPrint.Lock 1` freezes them.
- View Modes > MegaLights: overview, shadow caster, shadow caster mismatch (5.8), Light Complexity list + heatmap.
- Light Complexity finds hidden strong lights stealing samples. Freeze with `r.MegaLights.Visualize.LightComplexity.Freeze 1`.

## Virtual Shadow Maps
- Default in new projects. Designed for Nanite. Without Nanite, VSM is a poor fit.
- Non-Nanite geometry is far more expensive in VSM. Big shadow casters (buildings) must be Nanite.
- Invalidations fully in Nanite shadow are skipped; non-Nanite ones are not.
- Caching is the performance. Invalidators: light move/rotate, caster move/add/remove, WPO, PDO, skeletal animation, tessellation.
- Blueprints setting primitive properties can invalidate render state without moving.
- Use WPO Disable Distance. Shadow Cache Invalidation Behavior: Rigid ignores WPO invalidation, keeps transform invalidation.
- Static also ignores transform changes. Never on moved/animated primitives: result undefined.
- Shadows corrupt or missing across lights: `r.Shadow.Virtual.Stats 1` for physical page pool overflow. Raise `r.Shadow.Virtual.MaxPhysicalPages` (VRAM) or cut resolution/casting lights.
- Static vs dynamic cache split is automatic. Static Mobility + unchanged = static cache. "Invalidated static pages" should be ~0; switch offenders to Movable.
- Debug: View Modes > Virtual Shadow Map > Cached Page (green cached, red new, blue static-only) and Shadow Casters. `r.Shadow.Virtual.Visualize.Advanced 1`.
- Clipmaps levels 6-22 (64 cm to ~40 km). `r.Shadow.Virtual.Clipmap.FirstLevel/LastLevel`.
- Resolution: `r.Shadow.Virtual.ResolutionLodBiasDirectional/Local`. Moving lights: `...LocalMoving`/`...DirectionalMoving`.
- Soft shadows (SMRT): `r.Shadow.Virtual.SMRT.RayCountLocal/Directional`, `...SamplesPerRayLocal/Directional` (4-8 good). Local lights default Source Radius 0.
- Coarse pages cost with non-Nanite dynamic geometry: `r.Shadow.Virtual.MarkCoarsePagesLocal/Directional`.
- Non-Nanite still uses CPU culling (`r.Shadow.RadiusThreshold`). Distance Field Shadows take over beyond Dynamic Shadow Distance MovableLight.
- Contact shadows unneeded with VSM, except for non-shadow-casting grass.
- Stationary-light preshadows/inset shadows don't work with Nanite.
- `r.Nanite.VSMInvalidateOnLODDelta` throttled since 5.8 via `r.Shadow.Virtual.DeferredInvalidationBudget`.

## 5.9 shadow additions
- Stochastic PCSS for directional VSM: faster, lower quality than SMRT. Default for Shadow Quality Low/Medium.
- `r.Shadow.Virtual.ProjectionResolutionScale` (1.0, range 0.1-1): lower-res projection with depth-aware upsample.
- `r.Shadow.Virtual.AsyncProjection` (default 0) runs projection on async compute.
- CSM depth reuse (non-VSM paths): `r.Shadow.CSMShadowDepthReuse`, `...Interval`, `...FarInterval`, `...SeparateDynamic`, `...DynamicCascadeMask`.
- Debug: `r.Shadow.VisualizeCSMOverlay 1`, `r.Shadow.VisualizeCSMDepthBuffers 1`, `ShowFlag.VisualizeFarShadowCasters 1`.
- VSM Overview view mode: six panels (mask, clipmap, page, cached, Nanite overdraw, SMRT rays). Start there.
- `r.Shadow.Virtual.Visualize` overrides the menu choice. Set `none` to hand control back.
- `...FarInterval` defaults to the near interval. Raise it: far cascades rarely need refresh.
- Stationary lights: max 4 overlapping. Extras lose precomputed shadows (Stationary Light Overlap view).
- Visualization modes cost GPU. Turn off before profiling.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/debugging-shadows-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://forums.unrealengine.com/t/megalights-feedback-thread/2051575
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine
