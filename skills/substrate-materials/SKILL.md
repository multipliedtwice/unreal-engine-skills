---
name: substrate-materials
description: "Material authoring in UE 5.9 with Substrate (default since 5.7) - GBuffer formats, slabs, operators, parameter blending, closure budgets, translucency blend modes. Load for \"Substrate\", \"material\", \"shader graph\", \"slab\", \"clear coat\", \"translucency\", \"material instance\", \"static switch\", \"F0\", \"mean free path\". Procedural/triplanar/layer authoring: procedural-material-authoring."
---

# Substrate and material authoring (UE 5.9)

## Status and migration
- Substrate production-ready and enabled by default for new projects since 5.7.
- Projects upgraded to 5.7+ stay on legacy path unless they opt in.
- New projects default to Blendable GBuffer. Automotive/Architecture templates default to Adaptive.
- Root node > Convert to Substrate is permanent. Converted materials break in non-Substrate projects.
- Substrate materials render black if the project disables Substrate.
- Enabling Substrate material layering auto-upgrades legacy layer assets one way. Revert is manual.

## GBuffer format choice
- Adaptive: ~15% longer cook vs Blendable, slower runtime even for simple materials.
- Adaptive only on PS5/PS5 Pro, Xbox Series, SM6 PC/Mac/Linux. Others fall back to Blendable.
- Adaptive supports only DBuffer decals (auto-enabled). Blendable supports both decal types.
- `r.Substrate.BlendableGBuffer` forces legacy single-shading-model GBuffer on low-end.
- `r.Substrate.BytesPerPixel` default 80. `r.Substrate.MaxClosureCount` caps closures.

## Authoring rules
- Slab BSDF is the main node. Only Slab and Simple Clear Coat accept operators.
- Other BSDFs (Unlit, Hair, Eye, SingleLayerWater, Volumetric Fog Cloud) stand alone.
- Transmissive coat slab: Diffuse Albedo = multiple scattering inside the coat, not Lambert. Get MFP from `Transmittance-To-MeanFreePath`.
- Legacy Default Lit Specular 0.5 = F0 0.04 (IOR 1.5). Common dielectrics sit at F0 0-8%. Metals need colored F0.
- Enable Use Parameter Blending on the rightmost operator before root. Merges into one slab, one lighting eval.
- Select operator forces one slab out: cheap stochastic choice (blue noise) between paths.
- Vertically layered slabs: only Simple Volume subsurface valid.
- Glints need `r.Substrate.Glints=1` in ConsoleVariables.ini.
- Bottom layer thickness fixed 0.01 cm. Thin surfaces: enable Is Thin Surface; set thickness on root.
- Colored glass: Transmittance-To-MeanFreePath helper into SSS MFP.
- MI Shading Model override only works when material uses SubstrateShadingModel nodes, not Slabs.
- Material Layers UI cannot access Substrate parameter blending. Material Attributes have a fixed parameter list.
- Substrate on DX11 and Mac has known issues. Path Tracer support is Beta.
- TranslucentColoredTransmittance blend mode: full colored transmittance; extra buffer cost post-DOF.

## 5.8 / 5.9 additions
- 5.8: Substrate Toon/NPR shading (Experimental), Blendable GBuffer only. Toon BSDF + Toon Profile asset.
- 5.8: rough diffuse switched to EON model. Sheen always LTC.
- 5.8: Enable Exec Wire deprecated (hidden in 5.9).
- 5.9: CustomHLSL has a `Preamble` property for helper functions.
- 5.9: Masked and PDO materials excluded only from hardware VRS, not Nanite software VRS.

## Nanite-friendly materials
- Nanite supports Opaque/Masked only. Masked costs near opaque per pixel; prefer geometry.
- Nanite tessellation displacement: see nanite-geometry skill.
- RVT BaseColor default BC1 bands on gradients. YCoCg fixes it at +25% memory.
- Permutations, DDC and PSO caching: see shader-compilation-pso skill.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-substrate-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-material-properties
- https://dev.epicgames.com/documentation/en-us/unreal-engine/working-with-naniteenabled-content
- https://dev.epicgames.com/documentation/en-us/unreal-engine/runtime-virtual-texturing-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/community/learning/courses/Emv/unreal-engine-a-deep-dive-on-substrate-materials
