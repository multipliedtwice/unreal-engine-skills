---
name: shipping-platform-validation
description: "Shipping and release validation in UE 5.9 (public info only) - build configurations, Shipping target flags, Data Validation in CI, automation tests, Gauntlet, crash reporting and symbols, GPU crash and TDR triage, Turnkey SDK setup, console platform access process. Load for \"Shipping build\", \"release build\", \"Shipping config\", \"Test build\", \"Target.cs\", \"packaging checklist\", \"Data Validation\", \"automation tests\", \"smoke test\", \"Gauntlet\", \"crash reporter\", \"crash symbols\", \"GPU crash\", \"TDR\", \"Aftermath\", \"DRED\", \"Turnkey\", \"platform SDK\", \"console access\", \"certification\"."
---

# Shipping and Platform Validation (UE 5.9)

Public information only. Console certification requirements come from each platform holder under NDA.
Cook, DDC, chunks and deterministic patches: cooking-packaging-zen. PSO caches: shader-compilation-pso.

## Build configurations and Target.cs
- LLM is compiled out of Test and Shipping (see memory-asset-streaming for the Test override).
- Check `bBuildDeveloperTools`, `bWithPerfCounters`, `bForceEnableExceptions` in your Shipping target.
- Logging is off in Test as well as Shipping: `bUseLoggingInShipping` covers both.
- `bUseAVX` is obsolete: set `MinCpuArchX64` instead. Raising it changes PC minspec: crash on CPUs without AVX.

## Data Validation (CI gate)
- Only C++ rules run by default. Blueprint validators auto-discover at startup (Fortnite disables this); Python ones must call `UEditorValidatorSubsystem::AddValidator`.
- Prove each required validator in CI with a known-bad asset. A green run can skip unregistered rules.

## Automation tests
- Frameworks: Automation Spec (BDD), CQTest (async, fixtures), Functional Testing (level tests in BP).
- CQTest asserts return `[[nodiscard]] bool` and keep running. Stop the test with `ASSERT_THAT(IsTrue(x))`.
- A CQTest latent step cannot queue more latent steps. Queue the whole chain up front as self-contained steps.

## Gauntlet
- Utilities parse logs, crashes and Saved data from devices.

## Crash reporting
- Configure `[CrashReportClient]` in ini: company name, server URL.

## GPU crash triage
- Narrow flags: `-gpubreadcrumbs`, `-dred`, `-lightdred`, `-nvaftermath`. `-nogpucrashdebugging` turns aids off.
- NVIDIA + Aftermath: log line "Writing Aftermath dump to:" gives a dump for Nsight Graphics.
- TDR from long passes (huge-res RT GI): tile them with `r.RayTracing.GlobalIllumination.RenderTileSize`, `r.RayTracing.Reflections.RenderTileSize`.

## Platform SDKs (Turnkey)
- Turnkey reads `TurnkeyManifest` and per-platform `*PlatformSDK` rules for valid SDK versions.
- It downloads and installs SDKs from your studio repository and picks the best valid one.

## Console access (public process)
- Platform extension files come from the Developer Portal and are copied into GitHub engine source.

## Release candidate checklist
1. Shipping and Test builds compile from a clean CI agent.
2. Smoke and functional tests pass; Gauntlet boot and soak pass on target hardware.
3. Deterministic cook diff clean for patch builds (cooking-packaging-zen).
4. Engineering gate (not from Epic docs), on real Shipping candidates: clean install, update from previous build, save migration.
5. Also: interrupted save write, storage full, suspend/resume, user switch, controller disconnect, offline launch, entitlement failure.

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
- https://dev.epicgames.com/documentation/en-us/unreal-engine/module-properties-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cqtest-test-framework-for-unreal-engine?application_version=5.9
