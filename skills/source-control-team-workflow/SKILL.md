---
name: source-control-team-workflow
description: "Team infrastructure for a UE 5.9 studio - Perforce setup rules, One File Per Actor submits, Virtual Assets, UnrealGameSync, Horde (CI, remote execution, analytics), Unreal Build Accelerator and UBACloud, Lore VCS plugin, shared DDC placement. Load for \"Perforce\", \"P4\", \"source control\", \"OFPA submit\", \"changelist\", \"virtual assets\", \"UGS\", \"UnrealGameSync\", \"Horde\", \"UBA\", \"UBACloud\", \"distributed build\", \"Lore\", \"build farm\", \"typemap\", \"P4V\", \"exclusive checkout\", \"virtualized payloads\", \"precompiled binaries\"."
---

# Source control and team workflow (UE 5.9)

## Perforce
- Binary assets (`.uasset`, `.umap`) cannot merge. Editor checks out = exclusive lock.
- Use a case-insensitive Perforce server. Case-sensitive servers break UGS integration.
- Set the P4 typemap before the first add. It applies only to files added after the change.
- Perforce's UE example: `binary+l` for `.uasset .umap .upk .udk .ubulk`; `binary+w` for `.exe .dll .lib .app .dylib .stub .ipa`; `binary+wS2 //..._BuiltData.uasset` (keep 2 revisions).
- `+l` exclusive lock, `+w` always writable, `+S<n>` keep only n revisions.
- Add `.p4ignore` (`P4IGNORE` syntax, not Perforce syntax).
- Initial add: project source/config/content. Binaries optional: add only if non-coders sync prebuilt editors.

## One File Per Actor (OFPA) submits
- OFPA is editor only. Cook embeds actors back into levels.
- External actor filenames are encoded. Review with the editor View Changelists window.
- Submit OFPA content from inside the editor. Partial submits leave dangling references.
- Editor changelist support exists only with Perforce.
- Convert sublevels one by one, or use the conversion commandlet (`-nosourcecontrol` to skip SCC).

## Virtual Assets
- Moves editor bulk data (raw texture source etc.) out of `.uasset`; editor pulls on demand.
- Epic: 5x or greater disk reduction is common. Big win for long-lived live-service projects.
- Requires Perforce. Use the editor check-in workflow so files virtualize on submit.
- Disabled by default. Enable in DefaultEngine.ini (`SystemName=Default`, persistent + cache hierarchies).
- Lookup order: CacheStorageHierarchy (fast, e.g. DDC) then PersistentStorageHierarchy (Perforce).
- DDC is cache only. Never use DDC as persistent payload storage.
- Failed payload pull = retry or quit. Editor never continues (corruption risk).
- Not recommended for teams without reliable connections.

## UnrealGameSync (UGS)
- Front end to sync code + content to a changelist, then build or grab CI editor binaries.
- Artists get compressed CI editor builds; no Visual Studio needed.
- Updates `Version.h` / `Build.version` to synced CL. Local-build content stays versioned.
- Flags CLs good/bad; "fixing" flag for broken builds; surfaces CI results per CL.
- Metadata server: Horde provides it.
- Precompiled binaries (PCBs): zip in a separate stream; point `Build/UnrealGameSync.ini` `ZippedBinariesPath` at it.
- Engine in P4: copy an Epic release stream with its `.p4ignore.txt`. Keep file types and writable flags identical, or builds hit Access Denied.
- UGS projects must be native (same stream as the engine, found via `.uprojectdirs`).

## Horde
- Horde: UBA remote execution, BuildGraph CI for large Perforce repos, Gauntlet tests, analytics, UGS metadata, device farm.
- Self-hosted; no telemetry to Epic; OIDC auth. Config lives in source control.
- Every feature optional; CI off by default. Cloud not required.
- Horde CI is Perforce-only (no Git/SVN): it assumes linear changelist order.
- Horde needs an engine source build (no launcher builds). All CI steps are BuildGraph; start from `BuildAndTestProject.xml`.
- Config is JSON (`globals.json`, `<project>.project.json`, `<stream>.stream.json`). Load the schema catalog `<server>/api/v1/schema/catalog.json` in your IDE.
- Server deps: MongoDB + Redis (Docker compose) or the Windows MSI. Agents install from the dashboard Tools > Downloads.
- Installer via EpicGames GitHub access.
- 5.8: performance reporting (Experimental).

## Unreal Build Accelerator (UBA)
- Distributes C++ compiles (and shader compiles) to helper machines via Horde.
- 5.6: UBA cache server; UBA shader compile on Mac/Linux.
- UBA cache keys include exact compiler version and absolute paths (PCH). Different workspace roots = cache misses.
- Fix: UBT `-vfs` (or BuildConfiguration.xml) maps SDKs and sync root to `z:\uevfs`, so paths match. Epic farm uses it; Android breakpoints unsupported.
- Host a shared UBA cache server on Linux (Windows `DeleteFile` is slow). Latency tolerant (Epic devs use it cross-continent).
- 5.9: UBACloud (Experimental) runs UBA helpers as Spot VMs in your own GCP/AWS account.
- UBACloud setup once: `Engine\Extras\UBACloud\UBACloud.bat setup gcp` (or `aws`).
- Developers need only the `BuildConfiguration.xml` from `UBACloud.bat token add`.
- UBACloud helpers removed after 5 idle minutes. Broker is Horde-compatible; stock UBT works.
- 5.9: `r.UbaController.UseTraceChannel` attaches visualizers to per-process channels.

## Lore (5.9)
- Lore plugin brings Epic's open-source VCS (from UEFN) into Unreal Editor.
- Connects to local or self-hosted Lore server. Scriptable via Python and Unreal MCP.
- UE integration is new in 5.9. Editor changelist features documented for Perforce only (see OFPA).

## Shared caches
- Shared Zen DDC: office LAN/VPN. Unreal Cloud DDC: built for remote users; can run on the public internet with OIDC auth. See cooking-packaging-zen.
- Build farm: shared DDC. Local Zen DDC only on agents that repeat the same platform (Epic practice).

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-perforce-as-source-control-for-unreal-engine
- https://help.perforce.com/helix-core/cloud/current/Content/Cloud/admin-set-up-typemap.html
- https://dev.epicgames.com/documentation/en-us/unreal-engine/one-file-per-actor-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-virtual-assets-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-game-sync-ugs-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/horde-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/horde-frequently-asked-questions-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-precompiled-binaries-in-unreal-game-sync-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes?application_version=5.6
- https://lore.org
- https://dev.epicgames.com/community/learning/tutorials/ywPj/unreal-engine-epic-for-indies-setting-up-horde-distribution-for-ci-cd-and-more
- https://forums.unrealengine.com/t/understanding-the-uba-cache-service/2690257
- https://dev.epicgames.com/documentation/en-us/unreal-engine/how-to-set-up-a-cloud-type-derived-data-cache-for-unreal-engine
