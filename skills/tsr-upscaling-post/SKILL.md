---
name: tsr-upscaling-post
description: "Temporal Super Resolution, anti-aliasing, screen percentage, ghosting/flicker fixes, motion vectors, translucency velocity, tone curve and exposure in UE 5.9. Load for \"TSR\", \"upscaler\", \"anti-aliasing\", \"SMAA\", \"screen percentage\", \"ghosting\", \"flickering\", \"moire\", \"tonemapper\", \"tone curve\", \"exposure\", \"post process\", \"temporal upscaler debugging\", \"upscaler inputs\", \"motion vectors\"."
---

# TSR, upscaling and post (UE 5.9)

## AA choice
- TSR (`r.AntiAliasingMethod=4`) = UE5 default. SM5+ desktop and current consoles.
- TSR quality identical on all platforms; optimized for RDNA (PS5/Xbox Series) 16-bit packed math.
- SMAA (Experimental, 5.7): `r.AntiAliasingMethod=5` desktop, `r.Mobile.AntiAliasing=5` mobile.
- SMAA knobs: `r.SMAA.Quality`, `r.SMAA.EdgeMode` (color vs luminance).
- TAAU quality `r.TemporalAA.Quality` (2 = default). FXAA `r.FXAA.Quality`.
- Third-party temporal upscalers plug in through `ITemporalUpscaler` plugins. Inspect any upscaler with Show > Visualize > Temporal Upscaler I/O.

## Screen percentage rules
- 50% needs (50/100)^-2 = 4 frames for 1 sample/pixel. Disocclusion recovers 4x slower.
- Below 50%: only for >4K output or console dynamic resolution.
- Post after TSR (motion blur, tonemapper, bloom) runs at output resolution. Budget for it.
- TSR shaders handle 25%-200% input. `r.TSR.History.ScreenPercentage=200` accepts 50-200.
- Supersampling >100%: match `r.TSR.History.ScreenPercentage` to `r.ScreenPercentage` or history blurs.
- TSR cost example: ~0.79 ms at 100%, ~0.43 ms at 50% (doc figure).
- Texture Sample Automatic View Mip Bias (default) keeps textures sharp at low screen %. Keep it on.
- Secondary screen % (`r.SecondaryScreenPercentage.GameViewport`) is static; for high-DPI. Keep `r.SetRes` at native so UI stays crisp.

## Scalability
- `sg.AntiAliasingQuality` drives `r.TSR.History.UpdateQuality`: 0 low ... 3 epic. The TSR doc misnames it `r.TSR.UpdateHistory`.
- Epic/Cinematic: history at 200% (Nyquist). History update 4x cost. Use High for tight budgets.
- Resurrection (`r.TSR.Resurrection 1`) keeps extra persistent frames: more VRAM.
- Reprojection field `r.TSR.ReprojectionField` on High+.
- Async compute: TSR overlaps later passes on consoles (~0.5 ms offset in Fortnite).
- 5.8: `r.Translucency.EarlyVelocityPass 2` default; lets TSR async overlap earlier.

## Ghosting / flicker playbook
1. Check the real render resolution: PIE may use editor screen % (`r.Editor.Viewport.OverridePIEScreenPercentage`). TSR draw events in ProfileGPU/DumpGPU show resolutions.
2. Ghost already in TSR inputs (Visualize > Temporal Upscaler)? Isolate upstream temporal passes first: Lumen GI, reflections, translucency (TSR author).
3. Confirm motion vectors. Wrong velocities mislead every other fix.
4. Visualize: `r.TSR.Visualize` (0 = accumulated samples, 6 = spatial AA, 15 = thin geometry).
5. WPO velocities: project setting "Output velocities due to vertex deformation" (default on). Time-only WPO then works.
6. WPO driven by other animated parameters: feed previous-frame values through Previous Frame Switch. Else motion vectors are wrong.
7. Animated opaque pixels without motion (panning UVs, screens): enable material Has Pixel Animation.
8. Translucency drawing no velocity ghosts. Keep Translucency Pass After DOF (default).
9. Clouds/translucency overwriting velocity: test with `r.Translucency.Velocity 0`.
10. Low effects quality sets `r.SeparateTranslucency 0` = translucency ghosting. Use `r.TSR.ForceSeparateTranslucency`.
11. Moire/flicker: `r.TSR.ShadingRejection.Flickering 1` (High+). Tune `.Flickering.Period` (default 2).
12. `r.TSR.ShadingRejection.Flickering.FrameRateCap` default 60. Doc says match target fps, but its 30 Hz capture is more stable with 60: compare both.
13. Never disable `r.TSR.ShadingRejection.Flickering.AdjustToFrameRate`.
14. 5.8: `r.TSR.ShadingRejection.Mode` default 1 improves shading flicker.
15. Outlines/post edges: draw inline on geometry so they get motion vectors.
- Sharpen after upscale: `r.Tonemapper.Sharpen` (Fortnite uses 0.5). TSR itself does not sharpen.

## Thin geometry (foliage, cables, fences)
- 5.7: `r.TSR.ThinGeometryDetection 1`. Auto-on when Nanite Foliage enabled; disable with value < 0.
- `.Coverage.ShadingRange`: foliage-only modes cheaper. Mode 3 = all but unlit.
- `.Coverage.MaxRelaxationWeight` default 0.037. `.RejectTranslucency` default 0.6.
- 5.8: bright sub-pixel line detection and `r.TSR.ThinGeometryDetection.AntiFlickering` (default on).
- Temporal Responsiveness material output: forces strict rejection. Needs `r.Velocity.TemporalResponsiveness.Supported 1`.

## Alpha output (compositing, Movie Render)
- `r.TSR.AlphaChannel` for alpha in TSR. 5.9 cut Guide buffer memory ~37%.
- 5.9: opt-in prefiltered fractional alpha (`r.TSR.PrefilteredAlpha`).

## Motion blur at output res
- `r.MotionBlur.AllowExternalVelocityFlatten` (on), `r.MotionBlur.HalfResInput` (on), `r.MotionBlur.HalfResGather 1`.

## Exposure and tone curve
- 5.9: Project Settings > Rendering > Default Settings > Tone Curve. PPVs/cameras default to Project Default.
- Existing content keeps Filmic after upgrade. Check look before changing.
- 5.8: `r.EyeAdaptation.CachedLightingPreExposure` replaces two Lumen/skylight pre-exposure cvars. Default 4.
- 5.8: on-screen warning when exposure leaves supported range (lighting clipped).
- Histogram auto exposure is default metering. Manual mode for locked camera EV.
- Physical light values: enable "Extend default luminance range" (EV100). See lumen-lighting skill.
- Local Exposure: always set up with Lumen GI.
- 5.8: tonemap LUT compute + 3D only; 2D/pixel-shader LUT removed.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/screen-percentage-with-temporal-upscale-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-frequently-asked-questions-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/thin-geometry-detection-with-temporal-super-resolution
- https://dev.epicgames.com/documentation/en-us/unreal-engine/anti-aliasing-and-upscaling-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/auto-exposure-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://forums.unrealengine.com/t/tsr-feedback-thread/883977
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-console-variables-reference
