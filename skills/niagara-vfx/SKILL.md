---
name: niagara-vfx
description: "Niagara VFX performance and architecture in UE 5.9 - Effect Types budgets and culling, lightweight (stateless) emitters, Data Channels for burst effects, pooling, CPU vs GPU sims, bounds, sorting, Heterogeneous Volumes, profiling with Insights and the Niagara Debugger. Load for \"Niagara\", \"VFX\", \"particles\", \"effect type\", \"stateless emitter\", \"lightweight emitter\", \"data channel\", \"NDC\", \"GPU particles\", \"heterogeneous volumes\", \"particle performance\"."
---

# Niagara VFX (UE 5.9)

## Cost model
- Instances of one system batch per tick group in the Niagara World Manager.
- GPU vs CPU changes only Particle Spawn/Update/Simulation Stages. Small emitters often better on CPU.

## Effect Types (set for every system)
- Budget Scaling: Max Global Budget Usage (0-1, 1.5 = permissive). Over it: culled.
- Curves: Max Distance Scale, Max Instance Count Scale, Max System Instance Count Scale by Global Budget Use.
- Epic: set up core Effect Types first and give every system one.

## Lightweight (stateless) emitters
- Since 5.4. Minimal or zero tick. No compile. Cuts sim/tick cost only: still budget pixels, overdraw, material cost, mesh triangles, sorting.
- Convert stateless to stateful and back inside the system.

## Data Channels (NDC)
- Listener system: Infinite loop behavior + Complete if Unused module.
- 5.7: Access Contexts replace Search Parameters. Gameplay Burst NDC type: one asset, per-write system override and handler user params.
- Global and Island NDCs still use the legacy path: `NDCAccess Context Legacy`.
- Every unique Cell Size Override creates a new data bucket and handler system. Keep overrides rare.

## Authoring rules
- Pool spawns (Spawn System at Location / Attached pooling). Prime pools only for preloaded assets: priming dynamically loaded assets hitches.
- Fixed bounds beat dynamic bounds. Exception: small effects travelling far (tracers).
- Bounds cvars: `fx.Niagara.EmitterBounds.DynamicSnapValue`, `.DynamicExpandMultiplier`, `.FixedExpandMultiplier`.
- Sorting off by default. When on, runs on GPU and costs index-buffer memory.
- CPU sort/cull thresholds: `Niagara.GPUSorting.CPUToGPUThreshold`, `Niagara.GPUCulling.CPUToGPUThreshold`.
- Audio DIs `AudioSpectrum` and `AudioOscilloscope` derive straight from `UNiagaraDataInterface`; each reads a `USoundSubmix`.

## Heterogeneous Volumes
- Beta since 5.7. Directional cascade shadows, Beer Shadow Maps at Epic scalability.
- Shadow casting toggle no longer needs editor restart or shader compile.

## Profiling
- Timers: Niagara Manager Tick [GT], System Simulation Tick [GT], System Simulation Tick [CNC], Emitter Tick [CNC].
- Judge over a time window, not one frame. Scalability changes averages.
- Niagara Debugger (attach to PIE or console session): Debug HUD totals (systems, emitters, particles, memory), culled-by-scalability reasons, missing Effect Type. Console: `fx.Niagara.Debug.Hud`.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-and-best-practices-for-niagara
- https://dev.epicgames.com/documentation/en-us/unreal-engine/performance-budgeting-using-effect-types-in-niagara-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-lightweight-emitters-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-data-channels-overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/measuring-performance-in-niagara
- https://dev.epicgames.com/documentation/en-us/unreal-engine/niagara-debugger-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/community/learning/knowledge-base/6mKa/niagara-data-channels-update-new-access-contexts-in-unreal-engine-5-7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Niagara/UNiagaraDataInterfaceAudioSpectr-
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Niagara/UNiagaraDataInterfaceAudioOscill-
