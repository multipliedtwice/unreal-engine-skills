---
name: procedural-material-authoring
description: "Procedural and reusable material authoring in UE 5.9 - world/local aligned (triplanar) projection, Material Layers and Layer Blends, Material Parameter Collections, instances vs static switches, sampler slots and shared samplers, noise cost, Custom node, derivatives, Material Analyzer. Load for \"triplanar\", \"world aligned texture\", \"texture swimming\", \"material layers\", \"layer blend\", \"material function\", \"MPC\", \"material parameter collection\", \"sampler limit\", \"shared wrap\", \"noise node\", \"Custom node\", \"HLSL in material\", \"DDX\", \"mip bias\", \"Material Analyzer\", \"master material\", \"procedural shader\", \"weathering\", \"detail normal\", \"material masks\", \"slope mask\", \"snow\"."
---

# Procedural Material Authoring (UE 5.9)

Substrate slabs, operators and closure budgets: substrate-materials.
Landscape layer blends and RVT: landscape-terrain. PSO and shader compile cost: shader-compilation-pso.

## Projection (triplanar)
- WorldAlignedTexture tiles in world space, independent of object size or rotation.
- It swims on anything that moves, rotates or animates. Never use it on skinned or moving meshes.
- LocalAlignedTexture tiles in local space: moves with the object, still scale-independent.
- WorldAlignedNormal: same world projection for normal maps.
- Inputs: TextureSize in world units per axis, WorldPosition offset, World Space Normal (default 0,0,1).
- ProjectionTransitionContrast sets the seam blend between planes.
- Outputs: XY (world X and Y), Z, XYZ. Wire only the output you need.
- ExportFloat 4 (default false) enables the alpha channel.
- Nanite and Custom HLSL/POM: see substrate-materials (no analytic derivatives on Nanite).

## Material Layers
- Base material: enable Use Material Attributes; add a Material Attribute Layers node to evaluate the stack.
- Layer Blend assets get Input Top/Bottom plus `BlendMaterialAttributes`; a mask drives its alpha.
- Material Layer asset = one surface. Material Layer Blend asset = mask that blends Top over Bottom.
- Without a blend asset, the topmost layer without a blend overrides all layers below it.
- Each layer can use its own blend asset.
- Layer and blend parameters show in the instance's Layer Parameters tab. They are unique per layer slot.
- Overriding a parameter in one slot does not change the same layer asset in other slots.
- Instances can toggle visibility, swap blends and reorder layers without editing the base.
- Material Function parameters are not instanceable unless duplicated in the base material. Layers avoid this.
- Substrate: enabling Substrate layering upgrades legacy layer assets one way (substrate-materials).

## Parameters, instances, permutations
- MIC scalar/vector/texture edits need no recompile. Static parameters and base property overrides make new permutations. MID: runtime changes from BP/C++.
- A new shader set compiles for every static parameter combination used by instances.
- Keep static switches few. Prefer them only where the cut branch saves real cost.
- Values nobody should change stay constants, not parameters.
- Material Analyzer lists base property overrides, static switches and static component masks per instance.
- It groups instances with matching permutations. Create Local Collection to review and merge them.

## Material Parameter Collections (MPC)
- Global values shared by many materials: wind, wetness, time of day, gameplay-driven effects.
- Max 1024 scalar and 1024 vector parameters per MPC.
- A material can reference at most 2 MPCs.
- Changing the parameter count recompiles every material that references the MPC. Add slots early.
- Per-object variation belongs in instances, not in an MPC.

## Samplers
- Sampler Source From Texture Asset: every unique texture uses one sampler slot. Slots are limited.
- Shared: Wrap and Shared: Clamp use no slot. They take filtering from the World texture group.
- Use shared samplers in layered, landscape and master materials that hit the slot limit.
- Shared samplers ignore the texture's own address and filter settings. Recheck tiling and filtering after switching.

## Textures
- NPOT textures import with Mip Gen Settings = NoMipMap. Mips can be enabled per texture.
- Textures doc: NPOT textures never stream. Use power of two for streamed content.
- VT textures need Virtual sampler types. Conversion and pools: memory-asset-streaming.

## Noise (Noise node, approximate cost per level)
- Cheapest: Fast Gradient (3D Texture) about 16 instructions, 1 lookup; bad for bumps, tiles every 16.
- Mid: Simplex (Texture Based) about 77, 4 lookups. Gradient (Computational) about 80 non-tiled / 143 tiled.
- Voronoi: about 20 per searched cell; Quality 1/2/3 searches 8/16/27 cells.
- Vector Noise Perlin Curl about 162. Cellnoise about 10.
- Multiply by levels. Bake static noise into textures; keep runtime noise for animated or world-space variation.

## Variation and detail (Texturing material functions)
- Slope mask: WorldAlignedBlend into the Layer Blend alpha; expose Blend Bias, Blend Sharpness. Epic example: snow on upward faces.
- HeightLerp: lerp two textures by heightmap plus Transition Phase; CheapContrast sharpens the edge. Good for wear and grime masks.
- DetailTexturing: higher-tiled diffuse+normal over the base for close-range detail.

## Custom node (HLSL)
- Code must be valid HLSL. Output type must be set.
- It prevents constant folding. An equal node graph can compile to far fewer instructions.
- Use it only for features the built-in nodes cannot express.
- Structs with member functions cannot read the node's function-local inputs. Pass them explicitly.
- Additional Defines need Define Name and Define Value. Extra outputs need Output Name and Type.
- 5.9: CustomHLSL has a `Preamble` property for helper functions.

## Mips and derivatives
- Texture Sample MipValueMode overrides hardware mip selection.
- Derivative mode takes DDX(UVs)/DDY(UVs). Use it only when UVs are computed in a way hardware derivatives break.
- Derivative mode with plain DDX/DDY of the same UVs gives the same output as None, only slower.
- Explicit mip bias on VT samples can oversubscribe VT pools.

## Quality scaling
- QualitySwitch selects networks per material quality level. Cut layers and noise octaves on Low.
- FeatureLevelSwitch selects networks per feature level for platform splits.

## Review checklist
1. Static switch combinations used: Material Analyzer.
2. Sampler slot use in layered and landscape masters.
3. World-aligned projections only on static geometry.
4. No Custom node where nodes would fold.
5. At most 2 MPCs per material; parameter slots reserved.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texturing-material-functions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-layers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/instanced-materials-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-material-analyzer-tool
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-material-parameter-collections-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/SamplerSourceMode
- https://dev.epicgames.com/documentation/en-us/unreal-engine/textures-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-asset-editor-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/utility-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/custom-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/texture-material-expressions-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-layered-materials-in-unreal-engine
