---
name: content-import-data-driven
description: "Content import and data-driven assets in UE 5.9 - Interchange FBX settings (ufbx parser, coordinate system policy, combine static meshes), reimport-restricted pipeline properties, reading import data back, composite DataTables, native gameplay tag definition, exact-match tag queries, save games (local player saves, in-memory saves, async save systems). Load for \"Interchange\", \"FBX import\", \"ufbx\", \"import pipeline\", \"reimport\", \"combine meshes\", \"DataTable\", \"CompositeDataTable\", \"gameplay tags\", \"tag query\", \"SaveGame\", \"save system\", \"LocalPlayerSaveGame\"."
---

# Content import and data-driven assets (UE 5.9)

Scripted editor work in general: editor-automation-mcp-python. Asset loading and memory: memory-asset-streaming.

## Interchange import
- FBX translator: `bUseUfbxParser` (Python `use_ufbx_parser`) switches from the FBX SDK to ufbx.
- Axis conversion: `coordinate_system_policy` = `MatchUpForwardAxes` (0), `MatchUpAxis` (1), `KeepXYZAxes` (2).
- Combine meshes: `CombineStaticMeshesBehavior` = `All`, `VisibleOnly`, `DoNotCombine`. `bCombineStaticMeshes` is deprecated.
- Pipeline properties tagged `meta=(ReimportRestrict="true")` (e.g. LodGroup, LOD screen sizes) are locked on reimport.
- Read import settings back: `UInterchangeAssetImportData::GetFromObject(Asset)`, then `GetPipelines()`, `GetTranslatorSettings()`, `GetNodeContainer()`.

## DataTables and gameplay tags
- `UCompositeDataTable::AppendParentTables` can be slow and hitch during gameplay: avoid calling it mid-play.
- `UE_DEFINE_GAMEPLAY_TAG` / `_COMMENT` / `_STATIC` go in a .cpp file only.
- Exact tag queries (no parent match): `FGameplayTagQuery::MakeQuery_ExactMatchAnyTags` / `MakeQuery_ExactMatchAllTags`.

## Save games
- `ULocalPlayerSaveGame::HandlePostLoad` is not called for newly created saves. `GetInvalidDataVersion` marks never saved/loaded.
- Byte-level saves: `UGameplayStatics::SaveGameToMemory` / `LoadGameFromMemory`, `SaveDataToSlot` / `LoadDataFromSlot`.
- Custom async-capable platform save backend: derive from `FBaseAsyncSaveGameSystem` (`SaveGameSystem.h`).

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeFbxTranslatorSettings?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeCoordinateSystemPolicy?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeCombineStaticMeshesBehavior?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InterchangeGenericMeshPipeline?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/InterchangePipelines/UInterchangeGenericMeshPipeline
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/InterchangeEngine/UInterchangeAssetImportData
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UCompositeDataTable
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-gameplay-tags-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/GameplayTags/FGameplayTagQuery
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ULocalPlayerSaveGame
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UGameplayStatics
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/FBaseAsyncSaveGameSystem
