---
name: statetree-mover
description: "StateTree and Mover C++/Python API in UE 5.9 - state selection rules, weak/strong execution contexts, StateTreeComponent start and linked overrides, editing StateTree assets from Python, schema filters, transition recording; Mover backends, ChaosMover, movement mode overrides, instant movement effects, layered move logic, external movement. Load for \"StateTree\", \"State Tree\", \"StateTreeComponent\", \"FStateTreeExecutionContext\", \"linked state tree\", \"StateTree python\", \"Mover\", \"MoverComponent\", \"ChaosMover\", \"movement mode\", \"GenerateMove\", \"layered move\", \"instant movement effect\", \"teleport Mover\"."
---

# StateTree and Mover API (UE 5.9)

Status and Mover vs CMC choice: gameplay-framework-networking. StateTree vs Behavior Trees: ai-navigation.

## StateTree runtime (C++)
- `EStateTreeStateSelectionRules`: `None` = pre-5.6 rules. `Default` = `CompletedTransitionStatesCreateNewStates | CompletedStateBeforeTransitionSourceFailsTransition`.
- Async task finish: `MakeWeakExecutionContext()` gives `FStateTreeWeakExecutionContext`. It has its own `FinishTask(EStateTreeFinishTaskType)`; outside tick it is buffered to the next tick.
- Instance data from a weak context: `MakeStrongExecutionContext()`, then `GetInstanceDataPtr<T>()`.
- Record transitions: construct `FStateTreeExecutionContext` with `EStateTreeRecordTransitions::Yes`; read `GetRecordedTransitions()`.
- Custom schema filters: override `IsStructAllowed`, `IsClassAllowed` and `IsExternalItemAllowed` on `UStateTreeSchema`.

## StateTreeComponent
- Manual start: `SetStartLogicAutomatically(false)` before BeginPlay, then call `StartLogic()`.
- Swap tree: `StopLogic`, then `SetStateTreeReference`, then `StartLogic`. While logic runs the new reference is not set. No getter exists.
- Linked overrides: `AddLinkedStateTreeOverrides(StateTag, StateTreeReference)` (also Remove/Set).

## Editing StateTree assets from Python
- Editor data: `unreal.StateTreeEditorData.get_editor_data(state_tree)`. `StateTree` has no `editor_data` property.
- `StateTreeState.add_transition(trigger, transition_type, target_state, event_tag)` returns a Guid; also `add_transition_condition`, `get_transition`.
- New GUIDs: `unreal.GuidLibrary.new_guid()`. `unreal.Guid` has no `new_guid`.
- C++ editor: `FStateTreeTransition::AddConditionWithOuter<T>(State, ...)` takes the owning state.

## Mover backends and modes
- Backends: `UMoverNetworkPredictionLiaisonComponent`, `UMoverStandaloneLiaisonComponent`, `UChaosMoverBackendComponent` (ChaosMover plugin).
- 5.8 removed PhysicsMover / NetworkPhysicsLiaison from Mover. Use the ChaosMover plugin.
- 5.8+ `UBaseMovementMode::GenerateMove(const FMoverSimContext&, const FMoverTickStartData&, const FMoverTimeStep&, FProposedMove&)`: sim context is the new first parameter.
- `GenerateMove` and `SimulationTick` are BlueprintNativeEvents: override `GenerateMove_Implementation` / `SimulationTick_Implementation`. `Activate` / `Deactivate` are plain virtuals.
- `OnGenerateMove`, `OnSimulationTick`, `OnActivate`, `OnDeactivate` remain only as legacy virtuals.

## Mover effects and modifiers (5.9)
- 5.9: instanced movement modifiers replace layered moves and struct modifiers (built-in and custom). Old types still work, get no new features.
- New code: register the modifier logic class on every machine, then `QueueInstancedMovementModifier(FQueueInstancedMovementModifierParams)`. A logic class implementing `IMoveProposer` proposes moves like a layered move did.
- Deprecated for 6.0: `QueueLayeredMove(TSharedPtr)`, `QueueModifier(TSharedPtr)`, `QueueInstantMovementEffect(TSharedPtr)`. Use the `FQueue*Params` overloads.
- Instant effects derive from `FInstantMovementEffect`: `FTeleportEffect` (TargetLocation), `FApplyVelocityEffect` (VelocityToApply, add or set). Queue with `QueueInstantMovementEffect(FQueueInstantMovementEffectParams)`.
- `ScheduleInstantMovementEffect` applies the effect on the same frame on all networked end points (advanced use).
- Legacy only: `ULayeredMoveLogic` is never replicated, max one per class per component; activations replicate as `FLayeredMoveInstancedData`; `RegisterMove<T>` + `QueueLayeredMoveActivation`.
- `bAcceptExternalMovement` is deprecated: external movement is always accepted. While another system drives the actor, `SetOperationalMode` to `ExternalControl`, then back to `Active`. `bWarnOnExternalMovement` finds unflagged moves.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeModule/EStateTreeStateSelectionRules
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeModule/FStateTreeWeakExecutionContext
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeModule/TStateTreeStrongExecutionContext
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeModule/FStateTreeExecutionContext
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeModule/EStateTreeRecordTransitions
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeModule/UStateTreeSchema
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/GameplayStateTreeModule/UStateTreeComponent
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StateTreeComponent?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StateTreeEditorData?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StateTree?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/StateTreeState?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GuidLibrary?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/Guid?application_version=5.9
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/StateTreeEditorModule/FStateTreeTransition
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/UMoverNetworkPredictionLiaisonCo-
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/UMoverStandaloneLiaisonComponent
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/ChaosMover/UChaosMoverBackendComponent
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-8-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/UBaseMovementMode
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/FTeleportEffect
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/FApplyVelocityEffect
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/UMoverComponent
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/ULayeredMoveLogic
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/Mover/FLayeredMoveInstancedData
- https://dev.epicgames.com/documentation/en-us/unreal-engine/upgrade-to-mover-plugin-5-9-in-unreal-engine
