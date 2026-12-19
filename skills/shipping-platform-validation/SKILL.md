---
name: shipping-platform-validation
description: "Shipping and release validation in UE 5.9 (public info only) - build configurations, Shipping target flags, packaging must-haves, Data Validation in CI, automation tests, Gauntlet, crash reporting and symbols, GPU crash and TDR triage, Turnkey SDK setup, console platform access process. Load for \"Shipping build\", \"release build\", \"Shipping config\", \"Test build\", \"Target.cs\", \"packaging checklist\", \"Data Validation\", \"automation tests\", \"smoke test\", \"Gauntlet\", \"crash reporter\", \"crash symbols\", \"GPU crash\", \"TDR\", \"Aftermath\", \"DRED\", \"Turnkey\", \"platform SDK\", \"console access\", \"certification\"."
---

# Shipping and Platform Validation (UE 5.9)

Public information only. Console certification requirements come from each platform holder under NDA.
Cook, DDC, chunks and deterministic patches: cooking-packaging-zen. PSO caches: shader-compilation-pso.

## Build configurations
- Debug: engine and game unoptimized. Opening the editor with it needs `-debug`.
- DebugGame: game modules unoptimized, engine optimized. Best for gameplay debugging.
- Development: editor default. All but the slowest optimizations.
- Test: Shipping plus some console commands, stats and profiling tools. Profile release perf here.
- Shipping: strips console commands, stats and profiling tools.
- Shipping disables the console by default. Keep `bUseConsoleInShipping` off for distribution; the game needs a UI way to quit.
- Client/Server targets need `<Game>Client.Target.cs` / `<Game>Server.Target.cs`.
- LLM is compiled out of Test and Shipping (see memory-asset-streaming for the Test override).

## Target.cs switches for release builds
- `bUseLoggingInShipping`: logs in Test/Shipping builds.
- `bUseChecksInShipping`: asserts in Test/Shipping.
- `bUseConsoleInShipping`: console in Shipping. Keep off for release.
- `bEnableTrace`: Trace module for profiling and diagnostics.
- `bCompileWithAccessibilitySupport`: screen reader code in Slate and OS layer.
- `bBuildDeveloperTools`, `bWithPerfCounters`, `bForceEnableExceptions` also exist. Check each in your Shipping target.

## Packaging must-haves
- Set Game Default Map. Without it the build shows a black screen (templates set one).
- Cooked content goes into .pak files (or IoStore containers); chunks split paks for DLC and streaming installs.
- Package Development first to debug; Shipping only for distribution candidates.

## Data Validation (CI gate)
- Data Validation plugin ships enabled by default.
- Runs on asset save (default on), from Content Browser menus, and in CI.
- CI: `UnrealEditor-Cmd.exe <Project>.uproject -run=DataValidation`.
- Rules: `UEditorValidatorBase` subclasses (C++, Blueprint or Python), or `IsDataValid` overrides.
- Only C++ rules run by default. Blueprint validators auto-discover at startup (Fortnite disables this); Python ones must call `UEditorValidatorSubsystem::AddValidator`.
- Prove each required validator in CI with a known-bad asset. A green run can skip unregistered rules.
- `IsDataValid` sees private data; validators do not. Results go to Message Log and CI console.
- Encode cert-style rules as validators: missing LODs, oversize textures, forbidden references, bad naming.

## Automation tests
- Automation System: unit, feature and content stress tests over the Message Bus.
- Smoke tests must finish within 1 second. Mark only unit or fast feature tests as Smoke.
- Frameworks: Automation Spec (BDD), CQTest (async, fixtures), Functional Testing (level tests in BP).
- Screenshot Comparison Tool catches rendering regressions.
- Low-Level Tests for pure unit tests without the engine.

## Gauntlet
- Runs Unreal sessions (client, server, editor roles) on devices and validates results.
- Test nodes implement `ITestNode` in C#. `RunUnreal` (a UAT BuildCommand) builds and runs the test list.
- Device and AppInstance implementations cover PC, Mac, consoles, iOS, Android.
- Utilities parse logs, crashes and Saved data from devices.

## Crash reporting
- Enable Include Crash Reporter in packaging settings.
- Configure `[CrashReportClient]` in ini: company name, server URL.
- You need a server that receives reports and symbolicates them. Third parties: Bugsplat, Sentry.
- Archive symbols for every build you distribute. Crashes without matching symbols cannot be symbolicated.

## GPU crash triage
- Reproduce with `-gpucrashdebugging` (all aids on; cvar `r.GPUCrashDebugging=1`).
- Narrow flags: `-gpubreadcrumbs`, `-dred`, `-lightdred`, `-nvaftermath`. `-nogpucrashdebugging` turns aids off.
- Combine: `-gpucrashdebugging -gpubreadcrumbs=0` = all but RHI breadcrumbs.
- RHI breadcrumbs show which passes were active. DRED can also report the page-fault address.
- NVIDIA + Aftermath: log line "Writing Aftermath dump to:" gives a dump for Nsight Graphics.
- TDR from long passes (huge-res RT GI): tile them with `r.RayTracing.GlobalIllumination.RenderTileSize`, `r.RayTracing.Reflections.RenderTileSize`.
- TdrDelay / TdrDiDelay registry keys raise the Windows timeout (doc example: 60). Workaround only; the doc prefers splitting work.

## Platform SDKs (Turnkey)
- Turnkey reads `TurnkeyManifest` and per-platform `*PlatformSDK` rules for valid SDK versions.
- It downloads and installs SDKs from your studio repository and picks the best valid one.

## Console access (public process)
- Register as a developer with the platform holder first.
- Request UE console access through Epic. Permissions attach to an organization on the Epic Developer Portal.
- Org admins assign console permissions to individual members.
- Platform extension files come from the Developer Portal and are copied into GitHub engine source.
- The platform NDA cannot be redlined.
- Cert requirement lists (TRC, XR, Lotcheck and similar) are NDA. Never paste them into public repos or prompts.

## Release candidate checklist
1. Shipping and Test builds compile from a clean CI agent.
2. Data Validation commandlet passes.
3. Smoke and functional tests pass; Gauntlet boot and soak pass on target hardware.
4. PSO cache collected and bundled (shader-compilation-pso).
5. Crash reporter endpoint live; symbols archived per build ID.
6. Deterministic cook diff clean for patch builds (cooking-packaging-zen).
7. Memory peak under platform budget with headroom (memory-asset-streaming).
8. Platform holder checklist walked by the cert owner (NDA material stays internal).
9. Engineering gate (not from Epic docs), on real Shipping candidates: clean install, update from previous build, save migration.
10. Also: interrupted save write, storage full, suspend/resume, user switch, controller disconnect, offline launch, entitlement failure.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/build-configurations-reference-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-build-tool-target-reference
- https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project
- https://dev.epicgames.com/documentation/en-us/unreal-engine/data-validation-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/gauntlet-automation-framework-overview-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/crash-reporting-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/dealing-with-a-gpu-crash-when-using-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/automating-platform-and-sdk-management-with-unreal-turnkey
- https://dev.epicgames.com/documentation/en-us/unreal-engine/consoles-development-in-unreal-engine
- https://dev.epicgames.com/community/learning/knowledge-base/B9xk/getting-started-with-console-development-for-unreal-engine-and-epic-online-services
