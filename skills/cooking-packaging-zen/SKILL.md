---
name: cooking-packaging-zen
description: "Cooking, packaging and the Derived Data Cache in UE 5.9 - Zen Storage Server (local/shared DDC, cooked output store, streaming to target), Unreal Cloud DDC, 5.9 FileSystem DDC deprecation, incremental and multi-process cooking, cook commandlet flags, IoStore containers. Load for \"cook\", \"packaging\", \"DDC\", \"Derived Data Cache\", \"Zen\", \"Zenserver\", \"Cloud DDC\", \"incremental cook\", \"IoStore\", \"pak\", \"staging\", \"Zen streaming\", \"chunk IDs\", \"PrimaryAssetLabel\", \"patch size\", \"cook determinism\", \"Asset Audit\"."
---

# Cooking, packaging, DDC and Zen (UE 5.9)

## DDC layout
- 5.9: FileSystem DDC deprecated with warning. Migrate shared fileshare DDC to Zen shared or Unreal Cloud DDC.
- 5.9: file system cache redirection removed; `DDC.MountPak` / `DDC.UnmountPak` removed.
- 5.9: mount pak DDCs with `ReadPak` nodes in the cache graph, before read/write caches.
- Docs still show FileSystem shared DDC examples. They predate 5.9; do not copy for new setups.
- Zen shared DDC is unauthenticated HTTP (port 8558 default). LAN/VPN only. Never internet-exposed.
- No load balancer in front of Zen shared. One instance serves a studio location.
- Keep Zen data on a non-system SSD. Epic office spec: 64 GB RAM, 4 TB SSD, 10 Gbps.
- Buildfarm cooks: Epic disables local DDC and leans on shared DDC. Epic staff: agents that run the same platform often keep a local Zen DDC; generic agents do not.
- DDC fills on miss and writes to every writable cache. Prefill: `UnrealEditor.exe <Project> -run=DerivedDataCache -fill`.
- Never copy whole DDCs across the internet or restore DDC backups. Regenerating is faster.
- 5.9: DXC toolchain versioning lets hosts share shader cache entries.

## Zen as cooked output store
- 5.8: Zen cooked output store on by default. Projects that disabled Zen store in Project Settings keep loose files until re-enabled.
- Needs Use Io Store on (default).
- Persistent build-agent Zen: `[Zen.AutoLaunch] LimitProcessLifetime=false` in DefaultEngine.ini.
- 5.8: `AllowRemoteNetworkService` renamed `RemoteNetworkService`: None / Unsecured / GeneratedStaticKey (default).
- Zen streaming docs still show `AllowRemoteNetworkService=true`. Use the 5.8+ key.
- Zen streaming: trusted networks and non-shipping configs only. Otherwise stage `.pak/.utoc/.ucas`.
- Cooked data does not propagate through a server hierarchy like DDC. Keep it in the cooker's local Zen server; move it with cook snapshots (Epic staff advice).

## Incremental cooking
- Beta (5.7, 5.8). Compares assets against cooked output in Zen; recooks changes only.
- Covers Blueprints and World Partition cells. Requires Zen cooked output store.
- 5.8: better determinism, fewer needless recooks.

## Multi-process cook
- Multi-process cook trades RAM for parallelism. Out of RAM = GC thrash, slower than fewer workers.
- Plugins aggregating data across packages must use `IMPCollector`.

## Cook commandlet
- Useful: `-RunAssetValidation`, `-RunMapValidation`, `-ValidationErrorsAreFatal`, `-SKIPEDITORCONTENT`, `-UnVersioned`.
- Cooking Insights traces cook timers (`CookByTheBook`, `SaveCookedPackage`).

## Chunks (DLC and patches)
- Assign via Asset Manager Primary Asset Rules (`[/Script/Engine.AssetManagerSettings] +PrimaryAssetRules=...` in DefaultGame.ini) or Primary Asset Labels.
- References follow their Primary Asset (rules with `bApplyRecursively`) unless a higher-Priority Primary Asset manages them.
- Startup map: set chunk and cook rule explicitly, e.g. `+PrimaryAssetRules=(PrimaryAssetId="Map:/Game/Maps/Entry",Rules=(Priority=-1,ChunkId=0,CookRule=AlwaysCook))`. `AlwaysCook` alone sets no chunk.
- Verify startup dependencies land in chunk 0 with Asset Audit.

## Deterministic cooks (patch size)
- Non-deterministic cooks bloat patches. Check before first release: full recook, then `-diffonly` cook, no sync between.
- Some indeterminism is intermittent: a clean run is not proof. Repeat.
- Zen cooked output store keeps no `.uasset/.uexp/.ubulk` in `Saved/Cooked/<Platform>`: diffing that folder proves nothing.
- First fix for a differing asset: resave it (stale versions rerun upgrade code on load).
- Common causes: custom serialize code, GUIDs regenerated per load, non-deterministic C++ nodes called from construction scripts (run during cook).

## Packaging gotchas
- DirectX Advanced Shader Delivery (ASD, see shader-compilation-pso) needs `bShareMaterialShaderCode=True` (default).
- 5.8: `FastGeoStreaming.ini` renamed `DefaultFastGeoStreaming.ini`.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-derived-data-cache-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/zen-storage-server-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/set-up-zen-storage-server-as-shared-ddc-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-zen-storage-server-as-cooked-output-store-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-use-zenserver-streaming-to-play-on-target-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-multiprocess-cooking-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cooking-content-and-creating-chunks-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes?application_version=5.7
- https://dev.epicgames.com/community/learning/knowledge-base/oDGP/unreal-engine-deterministic-builds-and-cooking
- https://forums.unrealengine.com/t/should-build-machines-launch-local-zen-servers/2734834
- https://dev.epicgames.com/documentation/en-us/unreal-engine/cplusplus-cooking-development-reference
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FPrimaryAssetRules
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Developer/DeveloperToolSettings/UProjectPackagingSettings
