---
name: lumen-lighting
description: "Lumen GI and reflections plus scene lighting setup in UE 5.9 - scalability targets, Lumen Lite (Medium), HWRT vs SWRT, surface cache, far field, emissive, sky light, light units, exposure, volumetric fog, local fog volumes and cloud budgets, troubleshooting leaks/black reflections. Load for \"Lumen\", \"global illumination\", \"reflections\", \"light leaking\", \"surface cache\", \"sky light\", \"exposure\", \"lux\", \"60 fps lighting budget\", \"volumetric fog\", \"local fog volume\", \"volumetric clouds\"."
---

# Lumen and scene lighting (UE 5.9)

## Budgets and scalability
- Lumen GI+reflections target: 8 ms (30 fps, Epic) or 4 ms (60 fps, High) on consoles, 1080p internal.
- Console baseline: ~1080p internal, TSR to 4k. Profile native 4k separately.
- Each scalability level costs ~half the one above.
- Cinematic = MRQ. Epic = 30 fps console. High = 60 fps console. Medium = Lumen Lite (Switch 2, mid PC). Low = Lumen off.
- Engine defaults target 30 fps on consoles. For 60 fps set in `Platforms/<Console>/Config/<Console>DeviceProfiles.ini`:
  - `+CVars=sg.GlobalIlluminationQuality=2`
  - `+CVars=sg.ReflectionQuality=2`
- Reference values: `Engine/Config/BaseScalability.ini`, `Engine/Platforms/<Console>/Config/Base<Console>DeviceProfiles.ini`.

## Lumen Lite / Medium (5.8+, Beta)
- `sg.GlobalIlluminationQuality 1` uses Irradiance Field Gather (`r.Lumen.FinalGatherMethod 0`). ~2x faster than High.
- `sg.ReflectionQuality 1`: no reflection rays. SSR on smooth surfaces, rough specular from GI probes.
- Default for current-gen handhelds. Works on PC. Relies on TAA/TSR to reconstruct.
- Probes stuck in geometry show red in debug view and are ignored.
- Below Medium: DFAO + SSAO, then unshadowed sky only (`r.SkylightIntensityMultiplier=0.8` on Low).
- SSGI deprecated in 5.8; superseded by Lumen GI. Do not build new fallbacks on it.

## HWRT vs SWRT
- SWRT: DX12 SM6 GPU, NVIDIA GTX 1070 or higher; needs Generate Mesh Distance Fields. HWRT (and MegaLights): RTX 2000+ / RX 6000+.
- New projects: Lumen + Generate Mesh Distance Fields + Support Hardware Ray Tracing on. UE4-converted projects: off.
- Epic staff (5.7/5.8): HWRT path got big speedups and is the intended default; recommended over SWRT.
- HWRT recommended default on consoles at 30 and 60 fps. All passes use HWRT or none; no per-pass mix.
- 5.9: `r.Lumen.HardwareRayTracing` is the only SWRT/HWRT toggle. Per-subsystem HWRT cvars removed. Inline RT (DXR 1.1) required.
- HWRT console target: < 100,000 RT instances after culling. Check `stat SceneRendering` > Ray tracing active instances.
- HWRT cost scales with mesh overlap. Disable Visible In Ray Tracing on skyboxes, grass, layered kitbash.
- RT culling (DefaultEngine.ini): `r.RayTracing.Culling=3`, `r.RayTracing.Culling.Radius=15000`, `r.RayTracing.Culling.Angle=0.5`.
- 15000 cm (150 m) is below the 200 m default Max Trace Distance: far field leaves a 50 m gap. Match them.
- HWRT-only shipping, no SWRT fallback memory: `r.DistanceFields.SupportEvenIfHardwareRayTracingSupported=0`. Then runtime HWRT toggle is lost.
- SWRT: best for heavy instance overlap. Default Software Ray Tracing Mode = Global Tracing. Detail Tracing is extremely costly with kitbash.
- SWRT: WPO not represented. Only static/ISM/HISM/landscape. Foliage needs Affect Distance Field Lighting.
- SWRT static-cache trap: moving Static-mobility actors invalidates the global DF cache. Debug `r.GlobalDistanceField.Debug.LogModifiedPrimitives`.
- Remove unimportant meshes: SWRT Affect Distance Field Lighting off / DF Resolution Scale 0; HWRT Visible In Ray Tracing off.
- Hit Lighting for Reflections: too expensive for games unless materials are trivial (use Ray Tracing Quality Switch). Cap with `r.Lumen.HardwareRayTracing.MaxIterations`.
- Nanite in HWRT: Generate Ray Tracing Proxies (new-project default) or fallback mesh. Identify the traced representation first. Self-intersection: raise Fallback Relative Error only when fallback meshes are traced; else Nanite RT (see nanite-geometry).
- HWRT and WPO: static meshes need Evaluate World Position Offset in Ray Tracing; works only near camera (`r.RayTracing.Geometry.StaticMeshes.WPO.CullingRadius`). ISM WPO in RT off by default: each instance gets its own BLAS.
- Dynamic BLAS cost: cap with `r.RayTracing.DynamicGeometry.MaxUpdatePrimitivesPerFrame` (doc start 10k-30k); `r.RayTracing.Scene.UseTracingFeedback` builds only hit geometry.
- Isolate RT cost per type with `r.RayTracing.Geometry.*` (StaticMeshes, SkeletalMeshes, Landscape, NiagaraSprites...). GPU profiler: `RayTracingDynamicGeometryUpdate`.

## Content rules
- Walls, floors, ceilings: separate meshes. Whole room in one mesh fails surface cache.
- Walls >= 10 cm thick for SWRT. Watch window meshes: they drive interior brightness.
- Mesh DF resolution comes from imported scale. Mesh imported tiny and scaled up = poor DF. Raise Distance Field Resolution Scale.
- Pink in Surface Cache view = no coverage (black in reflections, no bounce). Raise Max Lumen Mesh Cards (default 12) or split mesh.
- Skeletal meshes get 6 cards on pre-skinned bounds. Limited quality.
- Foliage/ISM surface cache only works with Nanite meshes. Non-Nanite high-poly = slow captures.
- View-dependent material nodes (Camera Vector, Pixel Depth) break surface cache. Use Ray Tracing Quality Switch.
- Static-mobility lights do nothing with Lumen. Lumen GI cannot combine with lightmaps.
- Not supported: Forward Shading, VR, previous-gen consoles, Mobile renderer.
- Large Indirect Lighting Scale on lights causes view-dependent GI (screen traces ignore it).

## Range and large worlds
- SWRT Lumen Scene covers 200 m; Lumen Scene View Distance up to 800 m. Beyond: screen traces only.
- Far Field (HWRT): `r.LumenScene.FarField=1`, needs World Partition HLOD1 built. Traces to `r.LumenScene.FarField.MaxTraceDistance` (10 km default).
- Match `r.RayTracing.Culling.Radius` to Max Trace Distance (200 m default) or near field gaps appear.
- Fast camera = lighting lag. Raise radiance cache `...NumProbesToTraceBudget` if pops.

## Performance knobs
- Reflections trace below roughness 0.4 by default. Set Max Roughness To Trace in PPV; clamp `r.Lumen.Reflections.MaxRoughnessToTraceClamp`.
- Foliage reflections: `r.Lumen.Reflections.MaxRoughnessToTraceForFoliage 0`. Big win, rarely visible.
- `r.Lumen.Reflections.DownsampleFactor 2` or `r.Lumen.Reflections.DownsampleCheckerboard` for cheaper reflections.
- Replace with SSR on weak targets: `r.Lumen.Reflections.Allow=0` (~1 ms on Series S).
- Surface cache update rate: `r.LumenScene.DirectLighting.UpdateFactor`, `r.LumenScene.Radiosity.UpdateFactor`.
- Screen probes: `r.Lumen.ScreenProbeGather.DownsampleFactor`, `...TracingOctahedronResolution`.
- 5.8 removed `r.Lumen.ScreenProbeGather.IntegrateDownsampleFactor 2` from High (noise). Opt in per title only.
- Profile with `stat GPU`, `ProfileGPU`. Set `r.Lumen.AsyncCompute 0` to measure Lumen alone.
- Full async option: `r.LumenScene.Lighting.AsyncCompute=1`, `r.Lumen.DiffuseIndirect.AsyncCompute=1`, `r.Lumen.Reflections.AsyncCompute=1`.
- 5.8: `r.Lumen.HeightFog 1` default (fog on reflection hits). `r.Lumen.HeightFogOnGI` stays 0.

## Troubleshooting
- Splotchy mirror reflections indoors: raise PPV Lumen Scene Lighting Quality.
- Small meshes black in reflections: raise Lumen Scene Detail.
- GI/sky occlusion gone past 200 m: raise Lumen Scene View Distance.
- Cave leaking: raise Lumen Scene Detail and Max Trace Distance.
- Slow GI response to light toggles: raise Final Gather Lighting Update Speed, then restore.
- Small emissives flicker/noisy: enable Emissive Light Source on the actor, or use real lights. Tiny bright emissives always noise.
- Interiors too black: Skylight Leaking (art knob, non-physical). Diffuse Color Boost keep < 2.

## Light units and exposure
- Directional: lux. Sky light/emissive: cd/m2. Point/Spot/Rect: candela default; lumens, EV, nits selectable.
- Lumen-unit spots get brighter as cone narrows. Candela ignores cone angle.
- Inverse Squared Falloff off = Unitless only.
- Keep instanced child lights on the parent's unit. Changing units on used lights breaks propagation.
- Image white after placing real-unit lights: widen Max EV100 and Histogram Max EV100.
- No PPV in level: default post settings still apply.
- Switching project to extended luminance range breaks existing exposure setups. Decide at project start.
- Histogram flicker: narrow Histogram Min/Max EV100 to the used range (HDR Eye Adaptation show flag).

## Fog and cloud budgets
- Volumetric Fog cost follows volume texture resolution, set by the Shadow scalability level. Off at Low and Medium.
- Doc reference costs: 1 ms on PS4 High; 3 ms on GTX 970 Epic (8x the voxels).
- `r.VolumetricFog.GridSizeZ`: more Z slices = better quality, more cost.
- Shadow-casting point/spot lights cost about 3x in volumetric fog. Disable Cast Volumetric Shadow where unneeded.
- Static lights reach fog for free through the Volumetric Lightmap.
- Volume-domain particles can cost a lot (3D overdraw, instructions). Check with `profilegpu`.
- Local Fog Volumes: cheaper option; with volumetric fog on they are voxelized, not sorted. Non-uniform scale unsupported.
- `r.LocalFogVolume.GlobalStartDistance` default 10 m. Translucency: `r.LocalFogVolume.ApplyOnTranslucent 1` (per-vertex only). Debug: `r.LocalFogVolume.TileDebug 1`.
- Clouds: `r.VolumetricRenderTarget.Mode` 0 = ground-to-space and fly-through, fast, can look low-res.
- Mode 1 = ground views, more expensive, higher quality. Mode 2 = ground views, sharp, no intersection with opaque meshes.
- Cloud material: drive Conservative Density so empty samples skip the full material.
- Sample caps: `r.VolumetricCloud.ViewRaySampleMaxCount`, `r.VolumetricCloud.ReflectionRaySampleMaxCount`.
- Alpha holdout on fog/cloud/atmosphere with `r.PostProcessing.PropagateAlpha` forces the expensive cloud path.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ray-tracing-performance-guide-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-physical-lighting-units-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://forums.unrealengine.com/t/lumen-performance-less-relies-on-hwrt-in-5-7/2731297
- https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-fog-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/local-fog-volumes-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/volumetric-cloud-component-in-unreal-engine
