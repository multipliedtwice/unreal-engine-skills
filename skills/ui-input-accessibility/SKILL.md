---
name: ui-input-accessibility
description: "UI, input, accessibility and localization in UE 5.9 - UMG performance (invalidation, Canvas Panel cost, bindings), Common UI, UMG Viewmodel (MVVM), Enhanced Input contexts and player remapping, screen readers, color vision deficiency, text localization pipeline (FText, gather, PO, cultures). Load for \"UI\", \"UMG\", \"Slate\", \"HUD\", \"widget performance\", \"Invalidation Box\", \"Retainer Box\", \"Common UI\", \"MVVM\", \"Viewmodel\", \"Enhanced Input\", \"Input Mapping Context\", \"key rebinding\", \"remapping\", \"accessibility\", \"screen reader\", \"colorblind\", \"localization\", \"FText\", \"LOCTEXT\", \"string table\", \"PO file\", \"culture\"."
---

# UI, Input, Accessibility, Localization (UE 5.9)

## UMG performance
- All children of a widget load and construct, visible or not.
- Rarely used, slow-to-open screens: load async, destroy on close.
- Fast-response screens (inventory in a shooter): keep loaded but hidden.
- Large modal widgets: keep a small base loaded; async-load child sets per mode.
- Property bindings run every tick. Replace with events (`OnHealthChanged`) or Viewmodels.
- Canvas Panels cost multiple draw calls: each child gets its own layer ID.
- Boxes (Horizontal, Vertical, Grid) consolidate layer IDs. Prefer them plus Overlay and Size Box.
- A single-element widget never needs a Canvas Panel. Never nest Canvas Panels deeply.
- Spacer is much cheaper than Size Box for fixed empty space.
- Scale Box plus Size Box can loop, flipping size every frame.

## Invalidation
- Invalidation caches layout and paint data; Slate reuses it until a change invalidates it.
- Try Invalidation Boxes first when cutting UI CPU cost.
- A widget that changes every frame re-invalidates every frame: same CPU, plus cache memory.
- Mark such widgets Volatile. Volatile widgets and their children skip paint caching.
- Global Invalidation: `Slate.EnableGlobalInvalidation 1`. Whole SWindow acts as one Invalidation Box.
- With Global Invalidation, inner Invalidation Boxes deactivate.
- Retainer Box: own render target per panel. Cuts draw calls further; costs memory.
- Retainer Panels can update at their own frame rate.

## Common UI
- Converts widgets into nodes that route input by visual and logical hierarchy.
- Built for layered menus, submenus and popups across console and PC input.
- Menu layers build on `CommonActivatableWidget`.
- Setup: Game Viewport Client Class = `CommonGameViewportClient` (custom viewports must extend it).
- Assign a Common UI Input Data asset (universal Click and Back) in Project Settings > Game > Common Input Settings.
- Focus: implement Get Desired Focus Target per activatable screen. It is a fallback if native parentage gives no target.
- Test modal push/pop, Back, controller reconnect and focus restore.
- 5.9 (Beta): activatable widgets switch active Enhanced Input modes as they open and close.
- 5.9: player controller can keep receiving input in menu mode; Blueprints can read why a widget got focus.
- 5.9: optional dedicated gamepad input thread, off by default.

## UMG Viewmodel (MVVM)
- Viewmodels are UObjects that broadcast FieldNotify changes to bound widgets.
- Without `FieldNotify` a property binds only in OneTime mode.
- FieldNotify setters show as Set W/Broadcast. One FieldNotify can broadcast others.
- FieldNotify getter functions convert formats without extra variables.
- Arrays: write FieldNotify add/remove/get functions on the Viewmodel.
- Viewmodels are created between PreConstruct and Construct, or assigned in Create Widget.
- 5.9 (Experimental): parent-class viewmodels are inherited by child Widget Blueprints. Unrelated widgets can share one context.
- 5.9: in-world widget components output depth and velocity, so they composite with the scene.

## Enhanced Input
- Input Mapping Contexts are added, removed and prioritized per user at runtime.
- Same Input Action in several contexts: only the highest-priority context counts.
- Use mutually exclusive contexts to avoid collisions (vehicle vs on-foot).
- Per-platform Mapping Context Redirect swaps contexts per platform.
- Modifiers: dead zones, swizzle axes, negate. Map WASD to one 2D action with Swizzle + Negate.
- Triggers: Hold fires after HoldTimeThreshold; Chorded Action needs another action.
- C++ custom triggers override `UpdateState_Implementation`, returning None, Ongoing or Triggered.
- Remapping (5.3+): Project Settings > Enhanced Input > User Settings > Enable User Settings (Experimental).
- Set the mapping's Player Mappable Key Settings and check Register with settings.
- `Save Settings` writes the SaveGame slot `EnhancedInputUserSettings`.

## Accessibility
- Screen reader support: Windows third-party readers and VoiceOver on iOS.
- The Screen Reader feature is Experimental.
- Enable accessibility features first, then the Screen Reader and Slate Screen Reader plugins.
- Slate Screen Reader vocalizes supported Slate/UMG widgets on focus. Use it for Slate UIs.
- Text To Speech plugin: lightweight option for simple UIs. English only on all platforms.
- Per widget: Accessible Behavior (Not Accessible, Summary, ...), Can Children Be Accessible.
- Custom Slate widget: override `SWidget::CreateAccessibleWidget()` returning an `FSlateAccessibleWidget`.
- `bCompileWithAccessibilitySupport=false` compiles screen reader code out.
- Color vision: `Set Color Vision Deficiency Type` (Widget Blueprint Library) with Type, Severity 0-1.
- Correct Deficiency shifts colors; Show Correction with Deficiency previews the result.
- Never encode meaning in color alone. Pair color with icon, shape or text.

## Localization
- All player-facing text is `FText`. Use `LOCTEXT`/`NSLOCTEXT` in C++; text properties auto-gather.
- Use `FText::Format` with named or ordered args. Never concatenate translated fragments.
- Plurals use CLDR forms: zero, one, two, few, many, other.
- `FText::AsNumber`, `AsCurrencyBase`, `AsDate`, `AsTime` format per culture.
- Non-UTC times: pass `FText::GetInvariantTimeZone()` to avoid a timezone shift.
- Data Table raw strings get deterministic keys on import. Custom keys: `OnPostDataImport` + `FText::ChangeKey`.
- Pipeline: gather to manifest, export PO, translate, import PO, compile to LocRes.
- Edit exported PO files and re-import them: Epic's recommended workflow.
- Archives trim old sources on each gather and import.
- Changing native text marks translations stale. Compile can allow stale translations.
- Set the native culture to the authoring language.
- Cultures resolve most to least specific. Use the least specific valid code.
- Spanish: `es` for Europe, `es-419` for Latin America, plus culture remapping (platforms report `es-MX`).
- Localizations to Package selects which cultures get staged.
- Internationalization Support picks the staged ICU data set. It must overlap the staged cultures.
- Asset gathers load assets with serialized text that passes `FText::ShouldGatherForLocalization`.
- CI: run the commandlet with the dashboard's gather INI: `-run=GatherText -config=Config/Localization/Game_Gather.ini`.
- Run `ReportStaleGatherCache` to verify the gather cache. Stale caches cause localization bugs.

## Checklist
1. No per-tick bindings; Invalidation where widgets are static.
2. No Canvas Panel in list rows or HUD leaves.
3. Input contexts per mode; remapping saved through User Settings.
4. Screen reader behavior set on custom widgets; color never sole cue.
5. All text FText; gather and PO round trip on CI.
6. Engineering acceptance (not from Epic docs), on packaged builds: launch in every shipped culture; check fallback, fonts, formatting.
7. Also: long translations, RTL, subtitle timing and background, safe zones, remap persistence, full menu navigation without mouse.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/optimization-guidelines-for-umg-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/invalidation-in-slate-and-umg-for-unreal-engine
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
