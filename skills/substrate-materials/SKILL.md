---
name: substrate-materials
description: "Material authoring in UE 5.9 with Substrate (default since 5.7) - GBuffer formats, slabs, operators, parameter blending, closure budgets, metalness conversion, translucency, material instances and permutations. Load for \"Substrate\", \"material\", \"shader graph\", \"slab\", \"clear coat\", \"translucency\", \"material instance\", \"static switch\", \"F0\", \"mean free path\". Procedural/triplanar/layer authoring: procedural-material-authoring."
---

# Substrate and material authoring (UE 5.9)

## Status and migration
- Substrate production-ready and enabled by default for new projects since 5.7.
- Projects upgraded to 5.7+ stay on legacy path unless they opt in.
- New projects default to Blendable GBuffer. Automotive/Architecture templates default to Adaptive.
- Legacy materials compile to Substrate at compile time. Assets are not modified.
- Root node > Convert to Substrate is permanent. Converted materials break in non-Substrate projects.
- Substrate materials render black if the project disables Substrate.
- Enabling Substrate material layering auto-upgrades legacy layer assets one way. Revert is manual.
- Mixed-version team or plugin content: decide Substrate on/off once, at project start.

## GBuffer format choice
- Blendable: fixed memory, legacy-parity cost, one closure per pixel. Use for 60 Hz games.
- Adaptive: per-pixel topology, multiple closures. Cost scales with on-screen complexity.
- Adaptive: ~15% longer cook vs Blendable, slower runtime even for simple materials.
- Adaptive only on PS5/PS5 Pro, Xbox Series, SM6 PC/Mac/Linux. Others fall back to Blendable.
- Adaptive supports only DBuffer decals (auto-enabled). Blendable supports both decal types.
- `r.Substrate.BlendableGBuffer` forces legacy single-shading-model GBuffer on low-end.
- `r.Substrate.BytesPerPixel` default 80. `r.Substrate.MaxClosureCount` caps closures.
- Over budget = automatic simplification (slabs merged by parameter blending). Inspect Window > Substrate panel.

## Authoring rules
- Slab BSDF is the main node. Only Slab and Simple Clear Coat accept operators.
- Other BSDFs (Unlit, Hair, Eye, SingleLayerWater, Volumetric Fog Cloud) stand alone.
- No Metallic input. Use Metalness-To-DiffuseAlbedo-F0 helper for BaseColor/Specular/Metallic content.
- Interface inputs: Diffuse Albedo (diffuse/medium scatter), F0 (normal-incidence specular), F90 (grazing tint). Energy conserved: higher F0 cuts diffuse.
- Diffuse Albedo default 0.18.
- Horizontal Mix = blend surfaces side by side. Vertical Layer = coat over base (car paint, varnish, wet puddles).
- Coverage Weight sets coverage/transparency in layering.
- Coverage Weight on the top slab = same look as Horizontal Blend over it, slightly cheaper (fewer BSDFs evaluated).
- Transmissive coat slab: Diffuse Albedo = multiple scattering inside the coat, not Lambert. Get MFP from `Transmittance-To-MeanFreePath`.
- Legacy Default Lit Specular 0.5 = F0 0.04 (IOR 1.5). Common dielectrics sit at F0 0-8%. Metals need colored F0.
- Each extra slab without parameter blending costs almost linearly (2 BSDFs = 2x lighting).
- Enable Use Parameter Blending on the rightmost operator before root. Merges into one slab, one lighting eval.
- Select operator forces one slab out: cheap stochastic choice (blue noise) between paths.
- Mobile forces parameter blending automatically.
- Sub-Surface Type: Wrap = legacy Subsurface; Two-Sided Wrap = legacy Two-Sided Foliage; Diffusion = SSS Profile.
- Vertically layered slabs: only Simple Volume subsurface valid.
- Translucent materials: no Screen Space SSS.
- Glints need `r.Substrate.Glints=1` in ConsoleVariables.ini.
- Opaque rough refraction (blur under coats) is a costly project setting. Off unless needed.
- Bottom layer thickness fixed 0.01 cm. Thin surfaces: enable Is Thin Surface; set thickness on root.
- Colored glass: Transmittance-To-MeanFreePath helper into SSS MFP.
- MI Shading Model override only works when material uses SubstrateShadingModel nodes, not Slabs.
- Material Layers UI cannot access Substrate parameter blending. Material Attributes have a fixed parameter list.
- Substrate on DX11 and Mac has known issues. Path Tracer support is Beta.

## Blend modes (Substrate)
- TranslucentGreyTransmittance: cheaper; fallback on platforms without dual-source blending.
- TranslucentColoredTransmittance: full colored transmittance; extra buffer cost post-DOF.
- ColoredTransmittanceOnly = legacy Multiply. Opaque/Masked/Additive/AlphaComposite/AlphaHoldout map to legacy.
- Surface ForwardShading lighting = most expensive translucency; use only for hero glass/water.

## 5.8 / 5.9 additions
- 5.8: X-Rite AxF import as Substrate (Pantora exports).
- 5.8: Substrate Toon/NPR shading (Experimental), Blendable GBuffer only. Toon BSDF + Toon Profile asset.
- 5.8: rough diffuse switched to EON model. Sheen always LTC.
- 5.8: Enable Exec Wire deprecated (hidden in 5.9).
- 5.9: CustomHLSL has a `Preamble` property for helper functions.
- 5.9: Masked and PDO materials excluded only from hardware VRS, not Nanite software VRS.

## Instances and permutations
- MIC: authored variants, no recompile. MID: runtime values only.
- Every used static switch / component mask combination = a new shader set. Audit used combinations.
- Static parameters are immutable at runtime. Editor Python can set them on MICs: `SetMaterialInstanceStaticSwitchParameterValue` (triggers compile).
- Each usage flag (Skeletal Mesh, mesh particles, ...) compiles extra shaders. Automatically Set Usage in Editor (default on) adds flags as artists apply materials; audit masters.
- See shader-compilation-pso skill for DDC and PSO caching.

## Procedural and Nanite-friendly materials
- Nanite supports Opaque/Masked only. Masked costs near opaque per pixel; prefer geometry.
- Custom HLSL / POM may artifact on Nanite (no analytic derivatives).
- WPO: always set Max World Position Offset Displacement. Disable at distance.
- Nanite tessellation displacement: see nanite-geometry skill.
- Large terrains/decal blends: write to Runtime Virtual Texture instead of per-pixel layer stacks (landscape-terrain).
- RVT objects should be Static mobility. Animated/skinned primitives are poor RVT writers.
- RVT BaseColor default BC1 bands on gradients. YCoCg fixes it at +25% memory.
- View-dependent nodes (Pixel Depth, Camera Position, Camera Vector) look wrong in Lumen surface cache. Use Ray Tracing Quality Switch for a cache-safe branch.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-material-properties
- https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/community/learning/courses/Emv/unreal-engine-a-deep-dive-on-substrate-materials
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Editor/MaterialEditor/UMaterialEditingLibrary/SetMaterialInsta-_6
