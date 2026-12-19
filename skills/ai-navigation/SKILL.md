---
name: ai-navigation
description: "AI and navigation in UE 5.9 - World Partitioned navmesh, runtime generation, navigation invokers, Detour Crowd avoidance, StateTree vs Behavior Trees, Smart Objects, AI Perception, AI debugging. Load for \"NPC AI\", \"navmesh\", \"NavMesh\", \"navigation\", \"pathfinding\", \"World Partition navmesh\", \"navigation invoker\", \"avoidance\", \"RVO\", \"Detour Crowd\", \"StateTree\", \"Behavior Tree\", \"Blackboard\", \"Smart Objects\", \"AI Perception\", \"sight sense\", \"Gameplay Debugger\"."
---

# AI and Navigation (UE 5.9)

Crowds of thousands (Mass) and their animation: animation-systems and Mass docs.
GAS on AI pawns: gameplay-abilities (give bots a PlayerState).

## Navmesh with World Partition
- WP navmesh is Experimental (5.9 doc). Before committing a production map, test cooked traversal, cell boundaries and rebuilds.
- Building the whole WP navmesh needs a separate process: the builder commandlet. Run `WorldPartitionBuilderCommandlet` with `WorldPartitionNavigationDataBuilder`. Log: `WPNavigationBuilderLog`.
- Base Navmesh = navigation-relevant objects outside Data Layers, plus editor Data Layers.
- Runtime Data Layers count only if listed in Base Navmesh Data Layers.
- Streaming base-navmesh objects in and out does not dirty navigation.
- Base Navmesh caches collision: up to 50% cheaper tile updates. Spawned walkable geometry needs Dynamic generation.

## Navigation invokers
- Runtime Generation = Dynamic plus Generate Navigation Only Around Navigation Invokers.
- Pick generation mode per map: Static for fixed worlds; invokers for huge or changing ones.

## Avoidance
- Detour Crowd: use `DetourCrowdAIController`. Works with any Pawn. Uses the navmesh.
- Detour samples velocities biased to the agent's heading. Quality is better than RVO.

## Decision logic: StateTree vs Behavior Tree
- Global Tasks start before the root state. Use them for data needed during first selection.
- Evaluators run on start, stop and tick. They bind only to parameters, context or earlier evaluators.
- 5.9: StateTree reports completion status per state and task at runtime.
- 5.9: forced transitions jump to a state without evaluating its entry conditions.
- 5.9: new StateTree graph view.
- Behavior Trees are event-driven. Use conditional Decorators with Observer Aborts, not conditional tasks.
- BT: prefer Simple Parallel. Full parallel breaks event-driven optimizations.
- `UBehaviorTreeComponent::RequestExecution(Decorator)` is replaced by `RequestBranchEvaluation`.
- Random navigable point in BP: `K2_GetRandomLocationInNavigableRadius`. `K2_GetRandomPointInNavigableRadius` is deprecated.

## Smart Objects
- Smart Object Definition holds filter tags, activity tags and default Behavior Definitions.
- Flow: `FindSmartObjects` on the subsystem, claim a slot, check the claim handle, use, release.
- Smart Objects in a loaded Persistent Collection stay active even when their component streams out.
- The collection controls lifetime only, not whether the system uses the object.
- `SetSmartObjectEnabled` / `...ForReason` are deprecated (Blueprint pure). Use `K2_SetSmartObjectEnabled` / `K2_SetSmartObjectEnabledForReason`.

## AI Perception
- Max Age forgets actors only with Project Settings > Engine > AI System > Forget Stale Actors on. Clear stale targets yourself.
- Damage sense reacts to Any/Point/Radial Damage events via `AISense_Damage`.
- 5.6: `UAIPerceptionComponent::RefreshStimulus` replaced by `ConditionallyStoreSuccessfulStimulus(StimulusStore, NewStimulus)`.

## Debugging
- Path failures: check the Gameplay Debugger navmesh display (Numpad 0) first.
- Then (engineering checks): agent radius/height vs nav agent config, projected destination, partial paths, blocked links, crowd capacity, repeated MoveTo spam.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partitioned-navigation-mesh
- https://dev.epicgames.com/documentation/en-us/unreal-engine/navigation-system-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-navigation-invokers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-avoidance-with-the-navigation-system-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-state-tree-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/behavior-tree-in-unreal-engine---overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-perception-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-debugging-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Plugins/SmartObjectsModule/USmartObjectComponent
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-6-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/AIModule/UAIPerceptionComponent
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/AIModule/UBehaviorTreeComponent/RequestExecution
- https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/NavigationSystem/UNavigationSystemV1
