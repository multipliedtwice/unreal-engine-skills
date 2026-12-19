---
name: ui-input-accessibility
description: "UI, input, accessibility and localization in UE 5.9 - UMG performance, Common UI, UMG Viewmodel (MVVM), Enhanced Input contexts and player remapping, screen readers, color vision deficiency, text localization pipeline (FText, gather, PO, cultures). Load for \"UI\", \"UMG\", \"Slate\", \"HUD\", \"widget performance\", \"Common UI\", \"MVVM\", \"Viewmodel\", \"Enhanced Input\", \"Input Mapping Context\", \"key rebinding\", \"remapping\", \"accessibility\", \"screen reader\", \"colorblind\", \"localization\", \"FText\", \"LOCTEXT\", \"string table\", \"PO file\", \"culture\"."
---

# UI, Input, Accessibility, Localization (UE 5.9)

## UMG performance
- Rarely used, slow-to-open screens: load async, destroy on close.
- Large modal widgets: keep a small base loaded; async-load child sets per mode.
- Boxes (Horizontal, Vertical, Grid) consolidate layer IDs. Prefer them plus Overlay and Size Box.

## Common UI
- Common UI converts widgets into nodes that route input by visual and logical hierarchy.
- Setup: Game Viewport Client Class = `CommonGameViewportClient` (custom viewports must extend it).
- Focus: implement Get Desired Focus Target per activatable screen. It is a fallback if native parentage gives no target.
- Test modal push/pop, Back, controller reconnect and focus restore.
- 5.9 (Beta): activatable widgets switch active Enhanced Input modes as they open and close.
- 5.9: player controller can keep receiving input in menu mode; Blueprints can read why a widget got focus.
- 5.9: optional dedicated gamepad input thread, off by default.

## UMG Viewmodel (MVVM)
- FieldNotify getter functions convert formats without extra variables.
- Arrays: write FieldNotify add/remove/get functions on the Viewmodel.
- Viewmodels are created between PreConstruct and Construct, or assigned in Create Widget.
- 5.9 (Experimental): parent-class viewmodels are inherited by child Widget Blueprints. Unrelated widgets can share one context.
- 5.9: in-world widget components output depth and velocity, so they composite with the scene.

## Enhanced Input
- Use mutually exclusive contexts to avoid collisions (vehicle vs on-foot).
- Per-platform Mapping Context Redirect swaps contexts per platform.
- C++ custom triggers override `UpdateState_Implementation`, returning None, Ongoing or Triggered.
- Set the mapping's Player Mappable Key Settings and check Register with settings.
- `Save Settings` writes the SaveGame slot `EnhancedInputUserSettings`.
- `InputMappingContext.mappings` is deprecated: use `default_key_mappings` (`InputMappingContextMappingData`).
- Combo trigger (`UInputTriggerCombo`) deprecated in 5.8: unreliable, can corrupt mapping contexts in the editor.

## Accessibility
- Screen reader support: Windows third-party readers and VoiceOver on iOS.
- Enable accessibility features first, then the Screen Reader and Slate Screen Reader plugins.
- Slate Screen Reader vocalizes supported Slate/UMG widgets on focus. Use it for Slate UIs.
- Text To Speech plugin: lightweight option for simple UIs. English only on all platforms.
- Per widget: Accessible Behavior (Not Accessible, Summary, ...), Can Children Be Accessible.
- `bCompileWithAccessibilitySupport=false` compiles screen reader code out.
- Color vision: `Set Color Vision Deficiency Type` (Widget Blueprint Library) with Type, Severity 0-1.

## Localization
- `FText::AsNumber`, `AsCurrencyBase`, `AsDate`, `AsTime` format per culture.
- Non-UTC times: pass `FText::GetInvariantTimeZone()` to avoid a timezone shift.
- Data Table raw strings get deterministic keys on import. Custom keys: `OnPostDataImport` + `FText::ChangeKey`.
- Archives trim old sources on each gather and import.
- Spanish: `es` for Europe, `es-419` for Latin America, plus culture remapping (platforms report `es-MX`).
- Localizations to Package selects which cultures get staged.
- Internationalization Support picks the staged ICU data set. It must overlap the staged cultures.
- Asset gathers load assets with serialized text that passes `FText::ShouldGatherForLocalization`.
- CI: run the commandlet with the dashboard's gather INI: `-run=GatherText -config=Config/Localization/Game_Gather.ini`.
- Run `ReportStaleGatherCache` to verify the gather cache. Stale caches cause localization bugs.

## Checklist
1. No Canvas Panel in list rows or HUD leaves.
2. Engineering acceptance (not from Epic docs), on packaged builds: launch in every shipped culture; check fallback, fonts, formatting.
3. Also: long translations, RTL, subtitle timing and background, safe zones, remap persistence, full menu navigation without mouse.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/optimization-guidelines-for-umg-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-advanced-multiplatform-user-interfaces-with-common-ui-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-viewmodel-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine
- https://dev.epicgames.com/community/learning/tutorials/Vp69/unreal-engine-player-mappable-keys-using-enhanced-input
- https://dev.epicgames.com/documentation/en-us/unreal-engine/supporting-screen-readers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/blind-accessibility-features-overview-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/Widget/Accessibility/SetColorVisionDeficiencyType
- https://dev.epicgames.com/documentation/en-us/unreal-engine/localization-overview-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/text-localization-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/pipeline-optimization-for-localization-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/common-ui-quickstart-guide-for-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/CommonUI/UCommonActivatableWidget/BP_GetDesiredFocusTarget
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/InputMappingContext?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
