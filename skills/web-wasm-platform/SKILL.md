---
name: web-wasm-platform
description: "Web (WebAssembly + WebGPU) platform in UE 5.9, Experimental - shader tiers and which get cooked, Blueprint-only project requirement, WasmTargetSettings (query args, start mode, isolation headers), cross-origin isolation headers, deploy and stage scripts, hosting limits (Cloudflare Pages, itch.io), MCP toolset manifest in cooked web builds, networking limits. Load for \"Web platform\", \"WebAssembly\", \"Wasm\", \"WebGPU\", \"browser build\", \"HTML5\", \"itch.io\", \"COOP COEP\", \"cross-origin isolated\", \"SharedArrayBuffer\", \"WasmTargetSettings\", \"deploy.py\"."
---

# Web platform: WebAssembly + WebGPU (UE 5.9, Experimental)

SDK (emsdk), heap cap and supported-feature list: ue-release-overview.

## Tiers and cooking
- Supported tiers: mobile deferred (the desktop path) and mobile forward. Full desktop deferred is still under investigation (5.9 notes).
- Shader formats: `SP_WEBGPU_ES3_1` (mobile forward, always cooked), `SP_WEBGPU_ES3_1_DEFERRED` (`bTargetMobileDeferredTier`, on by default). `SP_WEBGPU_SM5` (`bTargetDesktopTier`) is only an exposed setting, not a supported tier.
- Forward-only cook (smaller, faster): `target_mobile_deferred_tier=False`.
- Force a renderer at load: URL `?tier=forward` or `?tier=deferred`.
- Blueprint-only project: add one C++ class before it can package for Wasm.
- Config platform name is `Wasm`: project overrides go in `<Project>/Platforms/Wasm/Config/` (e.g. `WasmEngine.ini`; `save_to_project_config` writes there).

## WasmTargetSettings
- `QueryArgs` default: `All` in Debug/Development, `Safe` in Test/Shipping.
- `Safe` allows only a map under `/Game/`, `-culture=`, `-WebQualityPreset=`, `-WebScreenPercentage=` and `-tier`.
- Shipping ignores a map override unless built with `UE_ALLOW_MAP_OVERRIDE_IN_SHIPPING=1`.
- `IntroShellScript`: page script staged through `Build/Wasm/Template`.
- `StartMode`: `Auto` lifts the cover when ready. `Click` waits for a click, which also unlocks audio.

## Hosting: cross-origin isolation
- Host must send `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` on index.html and sw.js.
- Every file also needs `Cross-Origin-Resource-Policy: same-origin`. Missing headers fail with "not cross-origin isolated".
- Host cannot set headers: `bInjectIsolationHeaders` makes the service worker add COOP/COEP and reload once.
- `bInjectIsolationHeaders` does not help inside a third-party frame (itch.io).

## Stage and deploy
- Scripts: `Engine/Platforms/Wasm/Build/Tools/deploy/` (`check_stage.py`, `webdoctor.py`, `deploy.py`); `Build/Tools/web/` (`serve.py`, `update_stage_binaries.py`).
- Stage holds `.br` copies next to some plain files. A `.br` with a plain twin may be deleted to save space; `deploy.py --host zip` leaves them out.
- Limits: Cloudflare Pages max file 25 MiB. itch.io HTML games max 1,000 files.

## Cooked MCP tools
- Cook generates one toolset manifest per module with `AIRuntimeCallable` tools, under `/ToolsetRegistry/ToolsetManifestSeed/_Generated_/<Module>`.
- Keep editor toolsets out of the web build: list AllToolsets with `TargetAllowList: ["Editor"]` (Epic's documented fix).

## Networking
- A browser cannot host a game (no raw sockets). Connect through a WebSocket relay to a native server.
- 5.9 cvar `net.SupportsListenServers` marks platforms that cannot host server sockets.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project-for-webassembly?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/WasmTargetSettings?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/WasmStartMode?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ToolsetRegistry/UToolsetManifestSeed
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
