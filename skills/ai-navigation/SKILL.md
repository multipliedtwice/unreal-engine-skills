---
name: ai-navigation
description: "AI and navigation in UE 5.9 - World Partitioned navmesh, runtime generation modes, navigation invokers, RVO vs Detour Crowd avoidance, StateTree vs Behavior Trees, Smart Objects, EQS, AI Perception, AI debugging. Load for \"NPC AI\", \"navmesh\", \"NavMesh\", \"navigation\", \"pathfinding\", \"World Partition navmesh\", \"navigation invoker\", \"avoidance\", \"RVO\", \"Detour Crowd\", \"StateTree\", \"Behavior Tree\", \"Blackboard\", \"Smart Objects\", \"EQS\", \"AI Perception\", \"sight sense\", \"Gameplay Debugger\", \"Visual Logger\"."
---

# AI and Navigation (UE 5.9)

Crowds of thousands (Mass) and their animation: animation-systems and Mass docs.
GAS on AI pawns: gameplay-abilities (give bots a PlayerState).

## Navmesh with World Partition
- WP navmesh is Experimental (5.9 doc). Before committing a production map, test cooked traversal, cell boundaries and rebuilds.
- Enable Is World Partitioned Navmesh on the RecastNavMesh (Generation section). Only for WP maps.
- Navmesh splits into chunk actors that stream with WP cells.
- Building the whole WP navmesh needs a separate process: the builder commandlet.
- Offline: `WorldPartitionBuilderCommandlet` with `WorldPartitionNavigationDataBuilder`. Log: `WPNavigationBuilderLog`.
- Building a WP navmesh does not dirty the main map.
- Modes: Static, Dynamic Modifiers Only, Dynamic. All use a Base Navmesh.
- Base Navmesh = navigation-relevant objects outside Data Layers, plus editor Data Layers.
- Runtime Data Layers count only if listed in Base Navmesh Data Layers.
- Streaming base-navmesh objects in and out does not dirty navigation.
- Dynamic Modifiers Only: baked mesh; only nav modifiers, areas, links and NavModifier actors change cost or block. Never new surfaces.
- It caches collision: up to 50% cheaper tile updates. Spawned walkable geometry needs Dynamic.
- Dynamic: spawned navigation-relevant actors dirty tiles and rebuild them.
- Dynamic WP navmesh rebuilds tiles only inside loaded space.

## Navigation invokers
- Runtime Generation = Dynamic plus Generate Navigation Only Around Navigation Invokers.
- Invoker component sets Tile Generation Radius and Tile Removal Radius.
- Invokers Maximum Distance from Seed limits regeneration to invokers near players (seeds).
- Invokers beyond that distance do not regenerate tiles.
- Use invokers when a full baked navmesh is impractical. Dynamic generation costs runtime CPU.

## Avoidance
- RVO: in Character Movement. Does not use the navmesh, so agents can leave walkable bounds.
- Detour Crowd: use `DetourCrowdAIController`. Works with any Pawn. Uses the navmesh.
- Detour samples velocities biased to the agent's heading. Quality is better than RVO.
- RVO and Detour Crowd work independently. Use one of them exclusively.

## Decision logic: StateTree vs Behavior Tree
- StateTree: hierarchical states with Tasks and Transitions. Selection starts at root on first tick.
- Enter Conditions gate state selection. First successful transition wins.
- Transitions fire on task complete/succeed/fail or a monitored condition. Tick transitions test every tick.
- Global Tasks start before the root state. Use them for data needed during first selection.
- Evaluators run on start, stop and tick. They bind only to parameters, context or earlier evaluators.
- Property binding feeds tasks and conditions from parameters, context and other nodes.
- 5.9: StateTree reports completion status per state and task at runtime.
- 5.9: forced transitions jump to a state without evaluating its entry conditions.
- 5.9: new StateTree graph view.
- Behavior Trees are event-driven. Use conditional Decorators with Observer Aborts, not conditional tasks.
- BT: prefer Simple Parallel. Full parallel breaks event-driven optimizations.
- Engineering rule (not from docs): new AI on 5.9 starts in StateTree; keep working BTs.

## Smart Objects
- Smart Object Definition holds filter tags, activity tags and default Behavior Definitions.
- Slots carry a transform relative to the anchor. Slot Behavior Definitions override defaults.
- Flow: `FindSmartObjects` on the subsystem, claim a slot, check the claim handle, use, release.
- Invalid claim handle: try the next result.
- The agent must release the slot or other agents cannot claim it.
- Smart Objects in a loaded Persistent Collection stay active even when their component streams out.
- The collection controls lifetime only, not whether the system uses the object.

## EQS
- Generator makes items; Tests filter and score them in a Context.
- Filter tests run before scoring tests, regardless of order.
- Filter early so fewer items get scored.
- Custom Generators: Blueprint or C++ (faster). Custom Tests: C++ only.
- Debug with the EQS Testing Pawn and the Gameplay Debugger.

## AI Perception
- AI Perception Component = listener. Stimuli Source Component registers other actors as sources.
- Max Age: how long stimuli last. 0 = never forgotten.
- Max Age forgets actors only with Project Settings > Engine > AI System > Forget Stale Actors on. Clear stale targets yourself.
- Team Affiliation (enemy/neutral/friendly) is C++ only.
- Damage sense reacts to Any/Point/Radial Damage events via `AISense_Damage`.

## Debugging
- Gameplay Debugger: apostrophe key in game.
- Default keys: Numpad 0 navmesh, 1 general AI, 2 Behavior Tree, 3 EQS, 4 Perception.
- Visual Logger records AI and EQS data over time for offline review.
- Path failures: check Numpad 0 navmesh display first.
- Then (engineering checks): agent radius/height vs nav agent config, projected destination, partial paths, blocked links, crowd capacity, repeated MoveTo spam.

## Pipeline checklist
1. Pick generation mode per map: Static for fixed worlds; invokers for huge or changing ones.
2. Build WP navmesh with the builder commandlet on CI.
3. Pick avoidance: Detour Crowd for navmesh-bound NPCs.
4. Author decisions in StateTree; queries in EQS; interactions as Smart Objects.

## References
- https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partitioned-navigation-mesh
- https://dev.epicgames.com/documentation/en-us/unreal-engine/navigation-system-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-navigation-invokers-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/using-avoidance-with-the-navigation-system-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-state-tree-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/behavior-tree-in-unreal-engine---overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/smart-objects-in-unreal-engine---overview
- https://dev.epicgames.com/documentation/en-us/unreal-engine/environment-query-system-overview-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-perception-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/ai-debugging-in-unreal-engine
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-9-release-notes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/overview-of-how-to-modify-the-navigation-mesh-in-unreal-engine
