---
name: gameplay-framework-networking
description: "Gameplay framework and multiplayer in UE 5.9 - Iris replication (enable, migrate, push model, subobjects), Mover vs Character Movement Component, net dormancy, server cost, Mass entities and Mass Characters crowds, DebugDraw. Load for \"Iris\", \"replication\", \"RPC\", \"dormancy\", \"relevancy\", \"push model\", \"replicated subobjects\", \"multiplayer\", \"netcode\", \"Mover\", \"CharacterMovementComponent\", \"CMC\", \"network prediction\", \"packet emulation\", \"Mass\", \"MassEntity\". UI/input: ui-input-accessibility. AI: ai-navigation. GAS: gameplay-abilities."
---

# Gameplay framework and networking (UE 5.9)

## Status
- Iris: production-ready for licensees since 5.8. Some Iris doc pages still carry the Experimental banner.
- Mover: Experimental. Intended successor of CMC. CMC stays supported; Epic promises notice before deprecation.
- StateTree: 5.8 starting states, Compiler Manager; 5.9 completion status + forced transitions.
- Mass: 5.8 overhaul (MassCore module, off-game-thread entity creation, sparse fragments). 5.9 Mass Characters (Experimental).
- Enhanced Input + Common UI unified in 5.8. 5.9 Common UI input routing Beta.

## Iris
- Opt in: enable Iris plugin in `.uproject`; `SetupIrisSupport(Target);` in Build.cs; `bUseIris = true;` in Target.cs.
- DefaultEngine.ini `[SystemSettings]`: `net.SubObjects.DefaultUseSubObjectReplicationList=1`, `net.Iris.UseIrisReplication=1`.
- `net.Iris.PushModelMode=1` needs `net.IsPushModelEnabled=1`.
- Runtime switch: `-UseIrisReplication=1` / `=0`. Net drivers need an `IrisNetDriverConfigs` entry.
- Iris aims to be push-based. Without push model it polls by `NetUpdateFrequency`.
- Subobjects: `AddReplicatedSubObject` after creating. `RemoveReplicatedSubObject` before replacing or destroying: the list holds raw pointers; GC purge then crashes.
- Non-actor/non-component subobjects: implement `RegisterReplicationFragments` (`#if UE_WITH_IRIS`), call `FReplicationFragmentUtil::CreateAndRegisterFragmentsForObject`.
- Iris is opt-in. Legacy replication stays supported, no deprecation planned. Legacy can win at low player counts: profile both.
- Iris NetSerializers must not touch the object in Deserialize/Dequantize (dispatch happens later). Avoid custom serializers when possible.
- 5.8: clearer protocol-mismatch errors, lifecycle warnings, RPC DoS detection re-enabled.
- Iris start hook: `AActor::OnReplicationStartedForIris(const FOnReplicationStartedParams&)`. `NetUpdateFrequency`: use `GetNetUpdateFrequency` / `SetNetUpdateFrequency`.

## Server cost and hitches (any replication system)
- Cut gathering first: net dormancy, relevancy/filtering. Biggest win.
- Dormancy order: call `FlushNetDormancy`, `ForceNetUpdate` or `SetNetDormancy(DORM_Awake)` BEFORE changing replicated state.
- Trap: dormant fast array changed, then flushed = change never replicates. Blueprint actors auto-flush on property set; ActorComponent BPs do not.
- Test dormant pickups, doors and inventory updates in PIE with packet emulation.
- Push model: `MARK_PROPERTY_DIRTY_FROM_NAME(AMyActor, MyProperty, this)`. All-push actors with nothing dirty are still visited unless `net.PushModelSkipUndirtiedReplication`.
- Registered subobject list has no RepKeys. Pair it with push model.
- Join-time bandwidth saturation: defaults `ConfiguredInternetSpeed`, `ConfiguredLanSpeed`, `MaxClientRate`, `MaxInternetClientRate` = 100,000 B/s. Raise within target platform limits.
- Target.cs `bWithPushModel` is always on in editor builds only. `net.IsPushModelEnabled` defaults to false.
- `COND_Dynamic` replicates always until overridden at runtime.
- Group conditions: `AddReplicatedSubObject(Obj, COND_NetGroup)`, `FNetConditionGroupManager::RegisterSubObjectInGroup`, `PlayerController->IncludeInNetConditionGroup(Group)`.

## Mover vs CMC
- 5.8: optional Iris replication in Network Prediction; adaptive time dilation cuts client predict-ahead.
- 5.9 upgrade: new callback signatures (5.8-only overrides compile but are never called).
- 5.9: `ProcessGeneratedMovement` removed (use `FMovementMixer::FinalizeMoveMix`); `FSimulationTickParams::MovingComps` removed (use `UMovementUtils::GetMovingComponentSet`).
- 5.9: layered moves and struct modifiers superseded by instanced movement modifiers. Old types get no new features.
- Migration (Epic, UEFN physics character): keep ACharacter, add MoverComponent; a `CMC_WithMover` stand-in answers CMC API queries from Mover state.
- Mover needs no ACharacter or Pawn. GAS works on any actor. CMC-based abilities (Character Jump) and some anim nodes (slope warping) need replacements.
- Decision: Mover is "yet untested" (Epic). Pick Mover only for rollback, networked physics or non-capsule movement.
- 5.8 CMC: `FMovementBaseInterfaceData` replaces `UPrimitiveComponent` movement bases (`ACharacter::GetMovementBaseObject`, `GetMovementBaseInterfaceData`). CMC subclasses and correction overrides need fixing up.

## StateTree
- C++/Python API details (execution contexts, component, asset editing) and Mover API: statetree-mover.
- 5.9: runtime completion status per state/task; forced transitions skip entry conditions.
- 5.9: global evaluators/tasks keep data across root-to-root transitions.
- 5.8: explicit starting state; out-of-date tracking; reversible property bindings.
- Debug with Rewind Debugger StateTree track (5.7+).

## Mass
- 5.8: Mass Signals in core; lock-free archetype scheduling; sparse/virtual fragments avoid archetype moves.
- 5.9 Mass Characters: per client, most significant characters replicate as full Pawns; rest as Mass entities with instanced skeletal meshes.
- Mass Characters cvars can be driven from scalability. Setup via Game Feature action.
- 5.9: layered animation and blend spaces on instanced skinned meshes for Mass.
- Modules: MassEntity and MassCore are engine runtime modules (`Runtime/Mass/MassCore`); MassGameplay stays a plugin.
- 5.9 headers: `Mass/EntityHandle.h`, `Mass/EntityElementTypes.h`, `Mass/ExternalSubsystemTraits.h`, `Mass/EntityFragments.h` (`FTransformFragment`), all in MassCore.
- Observers: set `ObservedTypes` (array) and `ObservedOperations` (`EMassObservedOperationFlags`) in the constructor.
- Parallel queries: `FMassEntityQuery::EParallelExecutionFlags` = `Default`, `Force`, `AutoBalance`.
- 5.8 commands: `FMassCommandAddElements<T...>` / `FMassCommandRemoveElements<T...>` move any mix of fragments, tags and sparse elements at once.
- 5.8: `GetOrSpawnActorFromTemplate` renamed `GetOrRequestSpawnActorFromTemplate`: it requests a spawn, not a synchronous one.

## Input and UI
- 5.8: one asset set for Enhanced Input + Common UI; Input Debugger.
- 5.9: activatable widgets switch Enhanced Input modes automatically.
- 5.9: optional gamepad input thread (off by default); menu-mode input; focus diagnostics in BP.

## Debugging
- Always test netcode under emulation: editor profiles Average/Bad, console `NetEmulation.<Setting> <Value>` (`PktLag`, `PktLoss`, `PktIncomingLagMin/Max`), or `[PacketSimulationSettings]` in DefaultEngine.ini.
- 5.9 DebugDraw plugin: lock-free, drawn after tonemapping. Use for crowd/AI debug at high volume.
- Visual Logger track in Rewind Debugger draws via DebugDraw.
- 5.8: per-mesh nav area costs via NavCollision flag + area class.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/introduction-to-iris-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/migrate-to-iris-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/mover-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/comparing-mover-and-character-movement-component-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/upgrade-to-mover-plugin-5-9-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes?application_version=5.8
- An Introduction to the Mover Plugin, Unreal Fest 2024 (linked from the Mover doc page)
- https://dev.epicgames.com/community/learning/knowledge-base/eZyq/unreal-engine-avoiding-hitches-in-networking
- https://dev.epicgames.com/community/learning/tutorials/z08b/unreal-engine-iris-faq
- https://forums.unrealengine.com/t/mover-2-0-upgrade-path/2691288
- https://dev.epicgames.com/documentation/en-us/unreal-engine/replicating-uobjects-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-network-dormancy-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/AActor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MassEntity/FMassEntityQuery
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MassCore/FTransformFragment
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MassCore/FMassEntityHandle
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MassCore/TMassExternalSubsystemTraits
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MassEntity/UMassObserverProcessor
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/MassEntity/FMassEntityQuery/EParallelExecutionFlags
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/MassRepresentation/UMassRepresentationSubsystem
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-build-tool-target-reference?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/console-commands-for-network-debugging-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/NetCore/FNetConditionGroupManager
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/ACharacter
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/UCharacterMovementComponent
