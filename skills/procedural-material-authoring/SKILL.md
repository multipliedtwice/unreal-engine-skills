---
name: procedural-material-authoring
description: "Procedural and reusable material authoring in UE 5.9 - world/local aligned (triplanar) projection, Material Layers and Layer Blends, instances vs static switches, noise cost, Custom node, Material Analyzer. Load for \"triplanar\", \"world aligned texture\", \"texture swimming\", \"material layers\", \"layer blend\", \"material function\", \"noise node\", \"Custom node\", \"HLSL in material\", \"Material Analyzer\", \"master material\", \"procedural shader\", \"weathering\", \"detail normal\", \"material masks\", \"slope mask\", \"snow\"."
---

# Procedural Material Authoring (UE 5.9)

Substrate slabs, operators and closure budgets: substrate-materials.
PSO and shader compile cost: shader-compilation-pso.

## Projection (triplanar)
- LocalAlignedTexture tiles in local space instead of world space: moves with the object, still scale-independent.
- Inputs: TextureSize in world units per axis, WorldPosition offset, World Space Normal (default 0,0,1).
- Nanite and Custom HLSL/POM: see substrate-materials (no analytic derivatives on Nanite).

## Material Layers
- Material Function parameters are not instanceable unless duplicated in the base material. Layers avoid this.
- Substrate: enabling Substrate layering upgrades legacy layer assets one way (substrate-materials).

## Parameters, instances, permutations
- MIC scalar/vector/texture edits need no recompile. Static parameters and base property overrides make new permutations. MID: runtime changes from BP/C++.
- Material Analyzer lists base property overrides, static switches and static component masks per instance.
- MID double vectors: `SetDoubleVectorParameterValue`. `SetVectorParameterValue` FVector overloads are FLinearColor conveniences.
- Enable Exec Wire (`bEnableExecWire`) deprecated in 5.8; 5.9 hides it in the material editor.

## Noise (Noise node, approximate cost per level)
- Cheapest: Fast Gradient (3D Texture) about 16 instructions, 1 lookup; bad for bumps, tiles every 16.
- Mid: Simplex (Texture Based) about 77, 4 lookups. Gradient (Computational) about 80 non-tiled / 143 tiled.
- Vector Noise Perlin Curl about 162. Cellnoise about 10.

## Variation and detail (Texturing material functions)
- Slope mask: WorldAlignedBlend into the Layer Blend alpha; expose Blend Bias, Blend Sharpness. Epic example: snow on upward faces.
- HeightLerp: lerp two textures by heightmap plus Transition Phase; CheapContrast sharpens the edge. Good for wear and grime masks.

## Custom node (HLSL)
- Structs with member functions cannot read the node's function-local inputs. Pass them explicitly.
- 5.9: CustomHLSL has a `Preamble` property for helper functions.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-layers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-material-analyzer-tool
- https://dev.epicgames.com/documentation/en-us/unreal-engine/custom-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-layered-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UMaterialInstanceDynamic
