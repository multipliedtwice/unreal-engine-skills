---
name: cooking-packaging-zen
description: "Cooking, packaging and the Derived Data Cache in UE 5.9 - Zen Storage Server (local/shared DDC, cooked output store, streaming to target), Unreal Cloud DDC, 5.9 FileSystem DDC deprecation, incremental and multi-process cooking, cook commandlet flags, IoStore containers. Load for \"cook\", \"packaging\", \"DDC\", \"Derived Data Cache\", \"Zen\", \"Zenserver\", \"Cloud DDC\", \"incremental cook\", \"IoStore\", \"pak\", \"staging\", \"Zen streaming\", \"chunk IDs\", \"PrimaryAssetLabel\", \"patch size\", \"cook determinism\", \"Asset Audit\"."
---

# Cooking, packaging, DDC and Zen (UE 5.9)

## DDC layout
- Local DDC = Zen Storage Server since 5.4 (`%LOCALAPPDATA%\UnrealEngine\Common\Zen\Data` on Windows).
- 5.9: FileSystem DDC deprecated with warning. Migrate shared fileshare DDC to Zen shared or Unreal Cloud DDC.
- 5.9: file system cache redirection removed; `DDC.MountPak` / `DDC.UnmountPak` removed.
- 5.9: mount pak DDCs with `ReadPak` nodes in the cache graph, before read/write caches.
- Docs still show FileSystem shared DDC examples. They predate 5.9; do not copy for new setups.
- S3 DDC no longer recommended. Use Unreal Cloud DDC.
- Multi-region studio: local + Zen shared per office + Cloud DDC on top.
- Zen shared DDC is unauthenticated HTTP (port 8558 default). LAN/VPN only. Never internet-exposed.
- No load balancer in front of Zen shared. One instance serves a studio location.
- Keep Zen data on a non-system SSD. Epic office spec: 64 GB RAM, 4 TB SSD, 10 Gbps.
- Buildfarm cooks: Epic disables local DDC and leans on shared DDC. Epic staff: agents that run the same platform often keep a local Zen DDC; generic agents do not.
- DDC fills on miss and writes to every writable cache. Prefill: `UnrealEditor.exe <Project> -run=DerivedDataCache -fill`.
- Use the zenserver binary from your engine release. Test newer GitHub builds off production first.
- Never copy whole DDCs across the internet or restore DDC backups. Regenerating is faster.
- Paths: editor global local DDC path, `UE-LocalDataCachePath`, or `UE-ZenDataPath` / `-ZenDataPath=`.
- 5.9: DXC toolchain versioning lets hosts share shader cache entries.

## Zen as cooked output store
- 5.8: default for new projects. Projects with Zen store disabled keep loose files until switched.
- Needs Use Io Store on (default).
- Removes 1M+ loose-file overhead (slow deletes, antivirus scans per file).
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
- `[CookSettings] CookProcessCount=N` in `*Editor.ini`, or `-cookprocesscount=N` (UAT: `-AdditionalCookerOptions`).
- Trades RAM for parallelism. Out of RAM = GC thrash, slower than fewer workers.
- Small projects gain little. Tune N per machine.
- Plugins aggregating data across packages must use `IMPCollector`.
- Worker crash shows "can only be cooked by a now-disconnected CookWorker": debug the earlier crash.

## Cook commandlet
- `UnrealEditor-Cmd.exe <Project> -run=cook -targetplatform=<Plat> -map=<A>+<B>`.
- Useful: `-RunAssetValidation`, `-RunMapValidation`, `-ValidationErrorsAreFatal`, `-SKIPEDITORCONTENT`, `-UnVersioned`.
- WP maps: streaming generation (cell transformers, HLOD partitions) runs during cook.
- Nanite landscape out of date = rebuilt at cook. Keep proxies saved.
- Cooking Insights traces cook timers (`CookByTheBook`, `SaveCookedPackage`).

## Chunks (DLC and patches)
- Each chunk > 0 gets its own container files: `.pak`, or `.utoc/.ucas` with `bUseIoStore`. One or more per chunk, depending on settings.
- `MaxChunkSize` > 0 caps size per chunk. Unassigned or negative IDs go to chunk 0 (base game).
- Assign via Asset Manager Primary Asset Rules (`[/Script/Engine.AssetManagerSettings] +PrimaryAssetRules=...` in DefaultGame.ini) or Primary Asset Labels.
- References follow their Primary Asset (rules with `bApplyRecursively`) unless a higher-Priority Primary Asset manages them.
- Startup map: set chunk and cook rule explicitly, e.g. `+PrimaryAssetRules=(PrimaryAssetId="Map:/Game/Maps/Entry",Rules=(Priority=-1,ChunkId=0,CookRule=AlwaysCook))`. `AlwaysCook` alone sets no chunk.
- Verify startup dependencies land in chunk 0 with Asset Audit.
- Inspect with Asset Audit window: Size Map and Reference Viewer per chunk. Editor sizes differ from shipped disk size.

## Deterministic cooks (patch size)
- Non-deterministic cooks bloat patches. Check before first release: full recook, then `-diffonly` cook, no sync between.
- Some indeterminism is intermittent: a clean run is not proof. Repeat.
- Zen cooked output store keeps no `.uasset/.uexp/.ubulk` in `Saved/Cooked/<Platform>`: diffing that folder proves nothing.
- First fix for a differing asset: resave it (stale versions rerun upgrade code on load).
- Common causes: custom serialize code, GUIDs regenerated per load, non-deterministic C++ nodes called from construction scripts (run during cook).

## Packaging gotchas
- PSO cache `.spc` must be in `Build/<Platform>/PipelineCaches` before cook. See shader-compilation-pso.
- ASD needs `bShareMaterialShaderCode=True` (default).
- 5.8: `FastGeoStreaming.ini` renamed `DefaultFastGeoStreaming.ini`.
- 5.8: Nanite streaming bulk data can go in an optional pak (project setting).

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
