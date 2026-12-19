---
name: ue-release-overview
description: "Entry point for Unreal Engine 5.9 work - release status, feature maturity map, toolchain/SDK versions, upgrade breakers from 5.7/5.8, deprecations heading to UE6, and which skill to load next. Load for engine upgrades, version compatibility, feature maturity, SDK/toolchain choice, deprecations, licensing and migration blockers: \"upgrade to 5.9\", \"what's new in 5.9\", \"is X production ready\", \"SDK version\", \"Visual Studio version\", \"deprecated\", \"UE6\", \"EULA\"."
---

# Unreal Engine 5.9 overview

## Status
- UE 5.9.0 released December 10, 2026.
- Most 5.9 headline features are Experimental. Check maturity before shipping on one.

## Maturity map (as of 5.9)
- Production-ready: MegaLights (5.8), Iris (5.8), Chaos Cloth (5.8), Mutable (5.8; Beta label gone 5.9), Substrate (5.7), PCG Framework (5.7), Zen cooked output store (5.6).
- Beta: Lumen Lite/Medium (5.8), Incremental Cooking, Heterogeneous Volumes, Common UI input routing (5.9), Control Rig Physics, Markerless Motion Capture.
- Experimental: Unreal MCP, Unreal Assistant external agents, UAF, Mover, Mass Characters, MetaHuman Crowds, Gaussian Splats, Web platform, UBACloud, Mesh Terrain, FastGeo, Nanite Foliage/Assemblies, GaiA, DebugDraw.

## Toolchain (Windows)
- Visual Studio 2026 recommended; VS 2022 17.14 minimum. MSVC 14.50 recommended, 14.38 minimum.
- Windows SDK default 10.0.26100.0, minimum 10.0.22621.0.
- Clang 18.1.8 min, 20.1.8 preferred. `bNoStaticDestructors` needs Clang 20.1+.
- .NET 10.0 for VS 2026. Engine itself built with VS 2022 17.14 / 14.44.35211.
- Nintendo dev and AGDE below v26.1.102: VS 2022. GDK earlier than April 2026: VS 2022.
- GDK April 2026 Update 3; max October 2026.
- Xcode 26.1.1 recommended, 26.0 minimum (iOS). iOS min OS 17.0. iOS SM6 Beta: iOS 26+, A17 Pro+, not for production.
- Linux: Ubuntu 22.04, Rocky/RHEL 9+. Rocky/RHEL 8 still work; deprecated in UE6.

## Hardware baseline
- Lumen SWRT: DX12 SM6 GPU, documented NVIDIA baseline GTX 1070 or higher, plus mesh distance fields. Lumen HWRT and MegaLights: RTX 2000+ / RX 6000+. Nanite and VSM: DX12 SM 6.6 atomics or Vulkan 64-bit atomics.

## Upgrade breakers 5.8 to 5.9
- FileSystem DDC deprecated (warning). Migrate to Zen or Unreal Cloud DDC. `DDC.MountPak` removed; use `ReadPak` cache-graph nodes.
- Legacy RT AO, translucency, sky light need opt-in: `r.RayTracing.AmbientOcclusion.Supported`, `r.RayTracing.Translucency.Supported`, `r.RayTracing.Skylight.Supported`. Legacy RT shadows deprecated; `r.RayTracing.Shadows.Supported` off skips their shaders.
- Tone curve becomes a project setting. Volumes/cameras default to Project Default; existing content keeps Filmic.
- Mover: new callback signatures; old 5.8 overrides compile but are not called.
- MCP: SSE stream for `tools/call` when client sends progress token and accepts `text/event-stream`.
- `Editor.VertexSnapping.UseSkinnedPositions 0` restores reference-pose vertex snapping.
- GAS: `HasReceivedEffectWithPredictedKey` deprecated; use `HasReceivedEffectOfClassWithPredictedKey`.
- Mutable: MutablePopulation removed.
- LibOVR/OVRPlugin modules removed.
- Process EXR panel removed; use Transcode to EXR or TMV Transcoder.

## Earlier breakers to remember (5.7/5.8)
- 5.8: Zen cooked output store on by default (not for projects that disabled it). `AllowRemoteNetworkService` renamed `RemoteNetworkService`.
- 5.8: SSGI deprecated (Lumen GI supersedes).
- 5.8: `FastGeoStreaming.ini` renamed `DefaultFastGeoStreaming.ini`.

## C++ API breakers to remember
- 5.8 removed `UWorldSubsystem::UpdateStreamingState()` and `TWriteToString` (use `TStringBuilder`).
- 5.8 moved log category macros to `LogCategory.h`.
- 5.8 removed `FVisualLogger::ArrowLogf`, `CircleLogf`, `GeometryShapeLogf`.
- 5.6: `AGameModeBase::DispatchPostLogin` deprecated; override `OnPostLogin`.
- 5.5: busy-wait APIs replaced by oversubscription (fixes common deadlocks).
- `UTickableWorldSubsystem` subclasses must call `Super::Initialize` / `Deinitialize`, or ticking never starts or stops.
- 5.6: `HideAssetPicker` meta renamed `HidePinAssetPicker`.
- Thread-safe refcount base: `FRefCountedObject`. `FThreadSafeRefCountedObject` is now an empty subclass.
- `FHitResult` has no `Actor` member: use `GetActor()` or `HitObjectHandle`.
- `UCheatManager::DebugCameraControllerRef` is deprecated: use `FDebugCameraManager`.
- Module host type `Developer` is deprecated (ambiguous). Pick `DeveloperTool` (targets with `bBuildDeveloperTools`) or `UncookedOnly` (uncooked only).

## New platform targets
- Web (Experimental): WebAssembly + WebGPU; mobile deferred (desktop) and mobile forward tiers. No Nanite, VSM or HWRT.
- Web needs emsdk 6.0.10 (`WASM_EMSDK_ROOT`) and a Wasm-enabled engine. wasm64 with MEMORY64=2: heap capped at 4 GB. Launcher needs Python 3.
- Web details (tiers, headers, hosting, deploy): web-wasm-platform.
- OpenXR spatial anchors (Beta).

## EULA changes (effective Dec 10, 2026)
- Engine source (modified or not) may be shared publicly. Include the EULA; label forks as independently maintained.
- No seat license under $10M group gross revenue (last 12 months; counts advances and funds raised). Royalties unchanged: 5% after first $1M (3.5% for eligible Launch Everywhere with Epic).
- Summary only: check the current EULA with legal before distributing source or binaries.

## Known issues 5.9.0 (Epic release thread)
- Web on iOS 26.0.1: packaged games draw no UI (WebKit WebGPU vertex format). Set `ue-min-apple-version` meta in index.html to 26.3. Fix in 5.9.1.
- Launcher installs of 5.8/5.9 made with launcher < 0.132.0 contain Core Components only. Enable Engine Source + Templates & Feature Packs in Manage modules and plugins.

## UE6 roadmap (plan long projects around it)
- UE6 Early Access targeted end of 2027; full release 12-18 months later. Public UE6 stream on GitHub.
- Nov 2026 change: UE6, Early Access included, ships without Blueprints and the Actor gameplay framework.
- Gameplay moves to Verse + Scene Graph. Epic expects AI-assisted UE5-to-UE6 conversion; UE5 keeps getting targeted features and fixes.
- Do not assume Actor/Blueprint code carries over unchanged.

## Where to go next
- Rendering: nanite-geometry, lumen-lighting, megalights-shadows, substrate-materials, tsr-upscaling-post, shader-compilation-pso, procedural-material-authoring.
- World: world-partition-streaming, pcg-procedural, landscape-terrain, vegetation-foliage.
- Characters: animation-systems, metahuman-characters, chaos-cloth-physics, garment-authoring, sequencer-cinematics.
- Gameplay: gameplay-framework-networking, statetree-mover, gameplay-abilities, ai-navigation, ui-input-accessibility, audio-systems, niagara-vfx.
- Pipeline: cooking-packaging-zen, source-control-team-workflow, performance-profiling, memory-asset-streaming, shipping-platform-validation, editor-automation-mcp-python, mcp-toolset-authoring, content-import-data-driven.
- Platforms: web-wasm-platform.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine
- https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://forums.unrealengine.com/t/unreal-engine-5-9-released/2880274
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes?application_version=5.6
- https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9
- https://www.unrealengine.com/news/the-road-to-ue-6
- https://www.unrealengine.com/news/an-update-on-blueprints-and-the-path-to-ue6
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UWorldSubsystem?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UWorldSubsystem?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Core/TWriteToString?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FVisualLogger?application_version=5.7
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FVisualLogger?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UTickableWorldSubsystem
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-5-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Core/FRefCountedObject?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Core/FThreadSafeRefCountedObject?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FHitResult
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UCheatManager
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Projects/EHostType__Type
